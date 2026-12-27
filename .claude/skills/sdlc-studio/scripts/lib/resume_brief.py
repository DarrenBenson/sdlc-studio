"""Where an open run stands and its next step, read from disk alone, and a resume brief of it.

A session that resumes a run, after a compaction or in a fresh context, needs four facts: which
lanes are building, which landed units owe a review or a repair, which wave is next, and whether
the run is ready to close. Each is already on disk, so this module derives them from the tree and
`sdlc-studio/.local/` and from nothing a process holds; two calls on one tree return one answer.

A batch unit's lane state is read from what the shipped tools write:

- `terminal`: the unit's artefact carries a terminal status for its type (`sdlc_md`).
- `in flight`: `sprint.py lane brief` recorded the unit under the run state's `lanes_in_flight`,
  and no QA brief of this lane is on disk yet.
- `landed awaiting a verdict`: `sprint lane land` wrote the unit's QA brief under
  `sdlc-studio/.local/briefs/` at or after the lane's `started_at`, and the delivery verdict
  ledger holds no verdict against that brief's fingerprint.
- `rejected`: the latest verdict against that brief is a REJECT, so a repair is owed.
- `accepted`: the latest verdict against that brief is an APPROVE and the unit is not
  terminal, as when `sprint lane accept` recorded the APPROVE and a red criterion or a refused
  transition left the unit where it was.
- `unbriefed`: none of the above.

A QA brief dated before the lane's `started_at` was written by an earlier landing, so a repair
lane briefed again after a REJECT reads `in flight`, not `rejected`.

`next_action` climbs a fixed ladder and stops at the first rung that holds: 1 await the in-flight
lanes; 2 review each landed unit, repair each rejected one, finish each accepted one; 3 brief the
first wave in the sprint plan that holds an unbriefed unit; 4 run `sprint.py close` in its own
fresh session, named only when every batch unit is terminal.

`build` renders the brief and refuses one over `BUDGET_TOKENS`, estimated as the characters
divided by four, rounded up (`estimate_tokens`); it never returns a truncated brief. `parse` reads
a brief back, keying each unit by `sdlc_md.norm_id`, so `US-01M6XQJF` and `US01M6XQJF` are one.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from lib import lanes, outside_text, run_state, sdlc_md
from lib.outside_text import say, trusted

#: The most a resume brief may cost a fresh session, in estimated tokens.
BUDGET_TOKENS = 8000
#: Where `sprint.py plan` writes the plan when the run state names none.
PLAN_REL = Path("sdlc-studio") / ".local" / "sprint-plan.json"
#: The suffix `sprint lane land` gives a unit's QA brief under `lanes.BRIEFS`.
QA_SUFFIX = "-qa.txt"

UNBRIEFED = "unbriefed"
IN_FLIGHT = "in flight"
LANDED = "landed awaiting a verdict"
REJECTED = "rejected"
ACCEPTED = "accepted"
TERMINAL = "terminal"
#: The states that hold a lane open, so the run is not at a wave boundary.
OPEN = (IN_FLIGHT, LANDED, REJECTED)
_BLOCKS = {IN_FLIGHT: "is in flight", LANDED: "is landed awaiting a verdict",
           REJECTED: "is rejected and owes a repair"}


class ResumeError(Exception):
    """No open run to read, a lane state no rung of the ladder catches, or a text that is not
    a resume brief."""


class BriefTooLong(ResumeError):
    """A brief whose estimate exceeds the budget; it is refused whole, never cut."""

    def __init__(self, estimate: int, budget: int):
        self.estimate, self.budget = estimate, budget
        super().__init__(f"the resume brief is an estimated {estimate:,} tokens (characters "
                         f"divided by four, rounded up), over the budget of {budget:,}; it was "
                         f"not returned, and nothing was cut from it")


@dataclass(frozen=True)
class Step:
    """One rung of the ladder: its number, its kind, the units it names and the step to take."""
    rung: int
    kind: str
    units: tuple[str, ...]
    text: str


@dataclass(frozen=True)
class Boundary:
    """Whether the run stands at a wave boundary; false names the first unit holding a lane open."""
    holds: bool
    blocking: str | None
    reason: str

    def __bool__(self) -> bool:
        return self.holds


@dataclass(frozen=True)
class Lane:
    unit: str
    wave: int
    state: str
    brief: str | None
    title: str
    #: it carries an in-flight marker no lane is behind (`lanes.marker_verdict`)
    stale: bool = False


def estimate_tokens(text: str) -> int:
    """The brief's cost in tokens: its characters divided by four, rounded up."""
    return math.ceil(len(text) / 4)


def _open_state(root: Path) -> dict:
    state = run_state.read(root)
    if not state.get("run_id") or state.get("outcome") != run_state.RUNNING:
        raise ResumeError(f"no open run at {run_state.path(root)}: a resume brief reads an open "
                          f"run's state")
    return state


def _batch(state: dict) -> list[str]:
    out, seen = [], set()
    for uid in state.get("batch") or []:
        key = sdlc_md.norm_id(str(uid or ""))
        if key and key not in seen:
            seen.add(key)
            out.append(str(uid).strip())
    return out


def _waves(root: Path, state: dict) -> list[list[str]]:
    """The plan's waves as normalised ids, or [] when the plan is absent, unreadable or names
    none."""
    rel = Path(str(state.get("plan") or PLAN_REL))
    try:
        plan = json.loads((rel if rel.is_absolute() else root / rel).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    waves = plan.get("waves") if isinstance(plan, dict) else None
    return [[sdlc_md.norm_id(str(u)) for u in w] for w in waves or [] if isinstance(w, list)]


def _briefs(root: Path) -> dict[str, Path]:
    """Each unit's QA brief by normalised id; of two spellings, the later landing's."""
    found: dict[str, Path] = {}
    folder = root / lanes.BRIEFS
    for p in sorted(folder.glob(f"*{QA_SUFFIX}")) if folder.is_dir() else []:
        key = sdlc_md.norm_id(p.name[:-len(QA_SUFFIX)])
        if key not in found or p.stat().st_mtime > found[key].stat().st_mtime:
            found[key] = p
    return found


def _landed_since(brief: Path, started_at) -> bool:
    """True when the brief was written at or after the lane's start, so this lane landed it,
    or when the lane record carries no start to compare it with."""
    started = sdlc_md.parse_iso8601(started_at) if started_at else None
    if started is None:
        return True
    return datetime.fromtimestamp(brief.stat().st_mtime, timezone.utc) >= started


def _approved(root: Path, unit: str, brief: Path) -> bool | None:
    """Whether the latest live verdict against this brief's fingerprint is an APPROVE; None
    when no verdict is recorded against it. The fingerprint leaves out the reviewer line a
    repair's brief opens with (`critic.saved_brief_fingerprint`)."""
    import critic  # noqa: PLC0415 - sibling script that owns the verdict ledger
    fp = critic.saved_brief_fingerprint(brief.read_text(encoding="utf-8", errors="replace"))
    rows = [r for r in critic.unit_review_rounds(root, unit) if r.get("brief") == fp]
    if not rows:
        return None
    return str(rows[-1].get("verdict") or "").strip().upper().startswith(critic.APPROVE)


def _artefact(root: Path, uid: str) -> tuple[bool, str]:
    """(terminal, title) of the unit's artefact; an artefact not found is not terminal."""
    found = sdlc_md.find_by_id(root, uid)
    if not found:
        return False, ""
    path, type_ = found
    text = sdlc_md.read_text_safe(path)
    raw = sdlc_md.extract_field(text, "Status") or ""
    status = sdlc_md.canonical_status(raw, sdlc_md.status_vocab(type_, root)) or raw
    title = sdlc_md.extract_h1_title(text) or ""
    title = re.sub(r"^\S+:\s*", "", title) if sdlc_md.ID_RE.match(title) else title
    return sdlc_md.is_terminal_status(type_, status), title


def _home(root: Path, uid: str) -> bool:
    """Whether the unit's lane is the main checkout (`Isolation: home`)."""
    import sprint  # noqa: PLC0415 - sibling script that owns the header's reader
    found = sdlc_md.find_by_id(root, uid)
    return bool(found) and sprint.lane_home_isolated(sdlc_md.read_text_safe(found[0]))


def _lanes(root: Path, state: dict) -> list[Lane]:
    """Each batch unit's lane, in plan order: wave by wave, then any unit no wave names."""
    batch = _batch(state)
    keyed = {sdlc_md.norm_id(u): u for u in batch}
    placed: dict[str, int] = {}
    for n, wave in enumerate(_waves(root, state), 1):
        for k in wave:
            if k in keyed:
                placed.setdefault(keyed[k], n)
    last = max(placed.values(), default=0) + 1
    order = list(placed.items()) + [(u, last) for u in batch if u not in placed]
    flying = {sdlc_md.norm_id(str(r.get("unit") or "")): r.get("started_at")
              for r in state.get(run_state.IN_FLIGHT) or [] if isinstance(r, dict)}
    briefs = _briefs(root)
    held = outside_text.held(root)
    out = []
    with sdlc_md.corpus_cache():
        for uid, wave in order:
            key = sdlc_md.norm_id(uid)
            terminal, title = _artefact(root, uid)
            brief = briefs.get(key)
            state_, shown = UNBRIEFED, None
            # a marker no lane is behind is never awaited; one whose brief landed is read below
            stale = (key in flying and (brief is None or not _landed_since(brief, flying[key]))
                     and lanes.marker_verdict(root, uid, flying[key], home=_home(root, uid))[0])
            if terminal:
                state_ = TERMINAL
            elif key in flying and not stale:
                state_ = IN_FLIGHT
                if brief is not None and _landed_since(brief, flying[key]):
                    # `lanes.refence` cuts again each brief older than the first stamp but the
                    # answered ones, so one with no fences has its verdict and nobody is handed it
                    shown = None if held and not lanes.fenced_brief(
                        root, uid, sdlc_md.read_text_safe(brief) or "") else (
                            brief.relative_to(root).as_posix())
                    said = _approved(root, uid, brief)
                    state_ = LANDED if said is None else ACCEPTED if said else REJECTED
            out.append(Lane(uid, wave, state_, shown, title, stale))
    return out


def _ladder(rows: list[Lane]) -> Step:
    """The next step, with each stale lane marker named beside it and the command that clears it."""
    step = _rung(rows)
    stale = [r.unit for r in rows if r.stale]
    if not stale:
        return step
    text = step.text
    for unit in stale:
        text = say("{text}; {note}", text=text, note=say(
            "{unit}'s lane marker is stale: clear it with `sprint.py lane clear --units {unit}`",
            unit=unit))
    return Step(step.rung, step.kind, step.units, text)


def _rung(rows: list[Lane]) -> Step:
    flying = tuple(r.unit for r in rows if r.state == IN_FLIGHT)
    if flying:
        lane = say("lane") if len(flying) == 1 else say("lanes")
        return Step(1, "await", flying, say("await the in-flight {lane}: {flying}", lane=lane,
                                            flying=', '.join(flying)))
    parts: list[tuple[str, str, str]] = []
    for r in rows:
        if r.state == LANDED and r.brief is None:
            parts.append(("review", r.unit, say(
                "review {unit}: its verdict is written, so hand its brief to nobody; record it with "
                "`sprint.py lane accept --unit {unit} --verdict <file> --reviewer <name>`", unit=r.unit)))
        elif r.state == LANDED:
            parts.append(("review", r.unit, say("review {unit}: hand `{brief}` to an independent "
                                                "reviewer, then record the verdict with `sprint.py lane accept --unit "
                                                "{unit} --verdict <file> --reviewer <name>`",
                                                unit=r.unit, brief=trusted(r.brief, "place"))))
    for r in rows:
        if r.state == REJECTED:
            parts.append(("repair", r.unit, say("repair {unit} after its REJECT: `sprint.py lane "
                                                "brief --units {unit}`", unit=r.unit)))
    for r in rows:
        if r.state == ACCEPTED:
            parts.append(("finish", r.unit, say("finish {unit}: its APPROVE is recorded and it is "
                                                "not terminal, so run its criteria "
                                                "(`verify_ac.py run --id {unit}`) and move it once "
                                                "they are green; one the runner refuses to run is "
                                                "the operator's to settle",
                                                unit=r.unit)))
    if parts:
        return Step(2, parts[0][0], tuple(p[1] for p in parts), "; ".join(p[2] for p in parts))
    waiting = [r for r in rows if r.state == UNBRIEFED]
    if waiting:
        wave = waiting[0].wave
        ids = tuple(r.unit for r in waiting if r.wave == wave)
        return Step(3, "brief", ids, say("brief wave {wave}: `sprint.py lane brief --units "
                                         "{ids}`", wave=wave, ids=' '.join(ids)))
    left = [r.unit for r in rows if r.state != TERMINAL]
    if left:  # every state above is caught by a lower rung; a new one must not reach the close
        raise ResumeError(f"no rung of the ladder holds and {', '.join(left)} is not terminal")
    return Step(4, "close", (), say("every batch unit is terminal: run `sprint.py close` in its own "
                                    "fresh session"))


def _boundary(rows: list[Lane]) -> Boundary:
    for r in rows:
        if r.state in OPEN:
            return Boundary(False, r.unit, say("{unit} {blocks}", unit=r.unit,
                                               blocks=say(_BLOCKS[r.state])))
    return Boundary(True, None, say("no lane is in flight and every briefed lane is accepted"))


def batch(root: Path | str) -> list[str]:
    """The open run's units, or [] with no run open."""
    try:
        return _batch(_open_state(Path(root)))
    except ResumeError:
        return []


@outside_text.one_way_out()
def action_line(root: Path | str, lead: str) -> str:
    """The open run's next step as a line that opens with `lead`, `handoff` or `resume`."""
    step = next_action(root)
    return say("{lead}: next action (rung {rung}, {kind}): {text}", lead=trusted(lead, "word"),
               rung=step.rung, kind=trusted(step.kind, "word"), text=step.text)


def next_action(root: Path | str) -> Step:
    """The open run's next step, by the ladder the module docstring states."""
    root = Path(root)
    return _ladder(_lanes(root, _open_state(root)))


def at_wave_boundary(root: Path | str) -> Boundary:
    """True only when no lane of the open run is in flight, landed awaiting a verdict or
    rejected; false names the first such unit in plan order."""
    root = Path(root)
    return _boundary(_lanes(root, _open_state(root)))


def _cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip() or "-"


def _ruling(value) -> str:
    if isinstance(value, dict):
        return "; ".join(f"{k}: {v}" for k, v in value.items())
    return str(value)


def _findings(root: Path, state: dict) -> list[str]:
    """Each open bug or CR raised in the run: one `sprint_report` places in the run by the moment
    its `Raised-in-batch` stamp records, or one whose stamp names the run.

    `file_finding` stamps a finding filed while the run is open with the run's id and the moment
    (`<run id> - raised during the run, <moment>`), and the close stamps `<run id> close,
    <moment>`; a finding from before the stamp named runs reads `none open - raised outside a
    delivery batch, <moment>`, and there the moment is what makes it the run's. It is read through the report's own placement, never a second parser
    of the stamp, so the brief places a finding by its moment exactly as the report does. With no
    recorded start nothing can be placed by its moment, and the list says so rather than none."""
    import sprint_report  # noqa: PLC0415 - sibling script that owns finding placement
    run_id = str(state["run_id"])
    out = []
    with sdlc_md.corpus_cache():
        placed, _ = sprint_report._open_findings(root, state)  # noqa: SLF001 - ONE placement
        by_moment = set(placed or ())
        for type_ in ("bug", "cr"):
            for path, text in sdlc_md.iter_artifact_files(type_, root):
                text = text if text is not None else sdlc_md.read_text_safe(path)
                uid = sdlc_md.norm_id(sdlc_md.extract_record_id(path.stem) or "")
                stamp = sdlc_md.extract_field(text, "Raised-in-batch") or ""
                if uid not in by_moment and run_id not in sprint_report._STAMP_RUN_RE.findall(
                        stamp):  # noqa: SLF001 - the report's grammar for a run id in a stamp
                    continue
                raw = sdlc_md.extract_field(text, "Status") or ""
                status = sdlc_md.canonical_status(raw, sdlc_md.status_vocab(type_, root)) or raw
                if sdlc_md.is_terminal_status(type_, status):
                    continue
                rid = sdlc_md.extract_record_id(path.stem) or path.stem
                out.append(f"{sdlc_md.extract_h1_title(text) or rid} ({status})")
    if placed is None:
        out.append("findings filed during the run cannot be placed in it: the run state records "
                   "no start time, so this list may be incomplete")
    return out


#: What a brief of a project that holds outside text says where the goal would be.
FENCED_GOAL_LINE = ("- Sprint Goal, titles, rulings and known issues: in the block at the end. "
                    f"{outside_text.RULE}")


def is_fenced(text: str) -> bool:
    """Whether a brief on disk was written for a project that holds outside text: its third line,
    which every brief gives to the goal, is the tool's own."""
    return text.split("\n")[2:3] == [FENCED_GOAL_LINE]


def again(root: Path | str, saved: str) -> str:
    """The brief `saved`, written before the project was read as holding outside text, composed
    again from the run as it stands. The agents and known issues it listed are this session's
    only here, and its lines cannot be told from project text, so they go in the block."""
    kept = [f"agent of {unit}: {agent}" for unit, agent in parse(saved)["agents"].items()]
    listed = saved.partition("\n## Known issues\n")[2].split("\n")
    now = set(_findings(Path(root), _open_state(Path(root))))
    kept += [ln[2:] for ln in listed if ln.startswith("- ") and ln != "- none"
             and ln[2:] not in now]
    return build(root, issues=kept)


@outside_text.one_way_out(rule=True)
def build(root: Path | str, agents: dict | None = None, issues: list | None = None) -> str:
    """The open run's resume brief as markdown, or `BriefTooLong` when over `BUDGET_TOKENS`.

    `agents` maps a unit (any spelling) to the agent id of its lane; `issues` are the caller's
    known issues, listed before the open findings raised in the run.

    In a project that holds text from outside it, the goal, the units' titles, the rulings and the
    known issues are in one fenced block at the end, and nothing else of the brief quotes them."""
    root = Path(root)
    fenced = outside_text.held(root)
    state = _open_state(root)
    run_id = str(state["run_id"])
    rows = _lanes(root, state)
    step, boundary = _ladder(rows), _boundary(rows)
    agent = {sdlc_md.norm_id(str(k)): str(v) for k, v in (agents or {}).items() if str(v).strip()}
    lines = [say("# Resume brief: {run_id}", run_id=run_id), "",
             (say(FENCED_GOAL_LINE) if fenced else
              say("- Sprint Goal: {goal}", goal=sdlc_md.one_line(state.get('sprint_goal') or '')
                  or say('none recorded'))),
             say("- Wave boundary: {whether} ({reason})",
                 whether=say('yes') if boundary else say('no'), reason=boundary.reason),
             say("- Next action (rung {rung}, {kind}): {text}", rung=step.rung,
                 kind=trusted(step.kind, "word"), text=step.text), "",
             say("## Units"), "",
             say("| Unit | Wave | Lane state | Agent | QA brief |") + ("" if fenced else say(" Title |")),
             say("| --- | --- | --- | --- | --- |") + ("" if fenced else say(" --- |"))]
    for r in rows:
        lines.append(say("| {cell} | {wave} | {state} | "
                         "{agent} | {brief} "
                         "|", cell=_cell(r.unit), wave=r.wave, state=trusted(r.state, "word"),
                         agent=trusted(_cell(agent.get(sdlc_md.norm_id(r.unit), '')), "given"),
                         brief=trusted(_cell(r.brief or ''), "place"))
                     + ("" if fenced else say(" {cell} |", cell=_cell(r.title))))
    pending = []
    for r in rows:
        if r.state == LANDED:
            pending += [*([say("- QA brief for {unit}: `{brief}`", unit=r.unit,
                               brief=trusted(r.brief, "place"))] if r.brief else []),
                        say("- Verdict owed on {unit}: `sprint.py lane accept --unit {unit} "
                            "--verdict <file> --reviewer <name>`", unit=r.unit)]
        elif r.state == REJECTED:
            pending.append(say("- Repair owed on {unit} after its REJECT", unit=r.unit))
    lines += ["", say("## Pending"), "", *(pending or [say("- none")])]
    rulings = [say("- {ruling}", ruling=_ruling(v)) for v in state.get("rulings") or []]
    known = [say("- {i}", i=i) for i in issues or []] + [say("- {f}", f=f) for f in _findings(root, state)]
    listed = ["", "## Rulings", "", *(rulings or ["- none"]),
              "", say("## Known issues"), "", *(known or ["- none"])]
    if fenced:
        goal = sdlc_md.one_line(state.get("sprint_goal") or "none recorded")
        listed = ["", say("## Project text"), "", outside_text.fence("\n".join(
            [f"- Sprint Goal: {goal}", "", "## Titles", "",
             *(f"- {r.unit}: {_cell(r.title)}" for r in rows), *listed]))]
    lines += listed
    text = "\n".join(lines) + "\n"
    estimate = estimate_tokens(outside_text.plain(text))
    if estimate > BUDGET_TOKENS:
        raise BriefTooLong(estimate, BUDGET_TOKENS)
    return text


_RUN_RE = re.compile(r"^# Resume brief: (\S+)\s*$", re.M)
_NEXT_RE = re.compile(r"^- Next action \(rung (\d+), ([a-z]+)\): (.*)$", re.M)
_BOUNDARY_RE = re.compile(r"^- Wave boundary: (yes|no)\b", re.M)
_GOAL_RE = re.compile(r"^- Sprint Goal: (.*)$", re.M)


def parse(text: str) -> dict:
    """A built brief read back: its run id, goal, next action, rung and kind, wave boundary, and
    each unit's lane state and agent, keyed by `sdlc_md.norm_id`."""
    run, nxt = _RUN_RE.search(text), _NEXT_RE.search(text)
    if not run or not nxt:
        raise ResumeError("not a resume brief: no `# Resume brief:` heading or no next action")
    units, agents = {}, {}
    fence = None
    for line in text.splitlines():
        # a row inside a fenced block is the project's text, never a row of this table
        fence, marks = sdlc_md.fence_step(line.strip(), fence)
        if marks or fence is not None:
            continue
        cells = sdlc_md.table_cells(line)
        hit = sdlc_md.ID_RE.match(cells[0]) if cells and len(cells) >= 4 else None
        if not hit or hit.group(1) != cells[0]:
            continue
        key = sdlc_md.norm_id(cells[0])
        units[key] = cells[2]
        if cells[3] not in ("", "-"):
            agents[key] = cells[3]
    goal, boundary = _GOAL_RE.search(text), _BOUNDARY_RE.search(text)
    return {"run_id": run.group(1), "sprint_goal": goal.group(1) if goal else None,
            "next_action": nxt.group(3), "rung": int(nxt.group(1)), "kind": nxt.group(2),
            "at_wave_boundary": bool(boundary) and boundary.group(1) == "yes",
            "units": units, "agents": agents}
