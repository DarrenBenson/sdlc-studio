"""`sprint drive`: walk a wave's lanes from build to paperwork, and wake the model only at a stop.

`walk` is `sprint.py drive --harness <cli>`. It drives the open run's current wave: the first wave
of the plan (`sdlc-studio/.local/sprint-plan.json`) holding a unit not at a terminal status, or at
one with its paperwork uncommitted, the batch units no wave names making a last wave of their
own. Each unit walks `STEPS` in order, with one line printed per step; the build, land and accept
steps run `sprint.py` through its own entry point, as an operator would:

1. build: `sprint.py lane run --harness <cli>` runs the unit's brief headless in its worktree;
2. land: `sprint.py lane land` commits it through the hooks, lands it, records the self-check
   and writes the QA brief;
3. brief: the QA brief the landing saved, and the verdict file it names;
4. review: that brief run headless in the same CLI, in the root, which writes the verdict file;
5. accept: `sprint.py lane accept` records the verdict and, on an APPROVE, runs the criteria and
   moves the unit to Done or Fixed;
6. return: the priced `lane return` that an APPROVE's accept runs, printed on its own line;
7. paperwork: one commit, through the hooks, of every change under `sdlc-studio/` outside
   `.local/`, leaving out the artefact and the verdict folder of every other batch unit; it
   names its paths, so nothing else staged in the root is committed with them.

A unit stops at the first of `STOPS` it meets: a refusal (a step that exits non-zero, or leaves
nothing for the next step to read), a WARNING line on the stderr of a step that exited 0, or a
REJECT, which is recorded and answered by no repair drive briefs or spawns. A rebase conflict at a
landing stops the wave: no unit is built, landed, reviewed or accepted after it (one already
accepted still returns and commits its paperwork, so none is left moved and uncommitted), the
landing before it stands and the lane stays committed in its worktree; drive retries nothing and
forces nothing. A wave whose every unit
completed stops at its end, and no unit of the next wave is started. Each stop prints a decision
record of at most `RECORD_LINES` lines: the unit, the step, the stop, the exit status, the lines it
quotes, the last lines of the step's output, where the whole output is kept
(`sdlc-studio/.local/drive/<unit>/<step>.log`) and the command that resumes.

Units whose Affects are disjoint build at once. A unit sharing a file with an earlier unit of the
wave starts once that unit has landed, so its worktree is made from the landing. Landings, accepts
and paperwork commits take the root one at a time; the build's session, the reviewer and drive's
own status read run beside them with git's optional locks off (`GIT_OPTIONAL_LOCKS=0` for the two
sessions, `--no-optional-locks` for the read), so a `git status` there never holds the root's
`index.lock` while one of them commits. A WARNING naming
another unit of the same wave as briefed and never returned is that unit's own lane in flight
beside it, so it stops nothing.
Re-running `walk` resumes each unit: one whose worktree holds a hand-in commit message starts at
its landing, one whose landing stopped after its commit has it finished by `lane land --resume`,
one whose landing completed starts at its brief, and a review whose verdict file is already
written is not run again. A unit at a terminal status in the working tree and not at HEAD, as a
warning at accept or a refused paperwork commit leaves it, stops each re-run again until the
paperwork commit its record names is made; the record of a refused commit names it, with its exit
status and its kept output.

`step` is `sprint.py drive step --after <agent-id>`, for an orchestrator that spawns its own agents
and hands each one's return to one command, which ends with the next prompt's path:

- a builder's or repair builder's hand-back, from the worktree `agent-<id>`, or, for a fresh
  agent in a worktree made again under an earlier agent's name, the one its transcript works
  in: `lane land --agent <agent-id>` lands it,
  records the self-check, writes the QA brief and prices the return from the agent's transcript;
  the last line is the reviewer's prompt. A landing of it that stopped after its commit is
  finished by `lane land --resume`, found by its land record once the worktree is gone. A
  repair's prompt is the round's rejoinder (`critic.py brief --rejoinder`, quoting the unanswered
  REJECT), addressed to the reviewer who rejected, so that reviewer is resumed rather than a fresh
  one spawned;
- a reviewer's hand-back, whose verdict is in the file its prompt named: `lane accept` records it.
  The reviewer is the one drive's lane record names for the unit, taken as itself without
  `--unit`, or else an agent that is not the unit's builder and whose transcript in the
  session's subagents directory names the verdict file; any other id is refused. An APPROVE whose accept stops on a warning is recorded as
  accepted, and its resume is the unit's paperwork commit and then the same step, which resumes
  from the recorded accept, or stops again while that commit is unmade. An APPROVE is verified,
  moved and returned, its paperwork committed, and the last line is the builder prompt of the
  wave's next unit not yet briefed, building or landed (one neither drive's lane record,
  `run_state.lanes_in_flight` nor a land record since the run opened names), or says the wave
  waits or has ended. A REJECT under the review round cap (`review.max_rounds`) is
  answered by the repair brief (`sprint.py lane brief --repair`), whose path is the last line. A
  REJECT at the cap stops with a decision record naming the cap and the operator's ruling owed.

A stop prints the decision record and no prompt path. Exit 2 is a refusal before anything moved
(no open run, an agent the run has no lane for, a reviewer id refused), 0 a step that ends with
a prompt or a wave's state, otherwise the stopped step's own status, at least 1. Drive's lane
record, which prompt each unit was given and which reviewer answers it, is
`sdlc-studio/.local/drive/lanes.json`.
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import traceback
from pathlib import Path

from lib import lanes, outside_text, run_state, sdlc_md
from lib.outside_text import say, tell, trusted

SCRIPTS = Path(__file__).resolve().parent.parent
#: Where drive keeps each step's whole output, the prompts it names, and its lane record.
DRIVE = Path("sdlc-studio") / ".local" / "drive"
PROMPTS = DRIVE / "prompts"
LANES = DRIVE / "lanes.json"
STEPS = ("build", "land", "brief", "review", "accept", "return", "paperwork")
#: The only points at which drive hands control back to the model; a record carries one of them.
STOPS = ("a refusal", "a warning", "a REJECT", "a rebase conflict", "a wave end")
REFUSAL, WARNED, REJECTED, CONFLICT, WAVE_END = STOPS
#: A decision record fits one screen.
RECORD_LINES = 30
#: Lines of a stopped step's output a record quotes at most; the whole output is kept on disk.
TAIL = 10
WIDTH = 300
QUOTED = 8
PATHS = 8        # paths a record names before it says how many more there are
#: The steps after an APPROVE moved the unit: a stopped wave still finishes them.
_FINISHING = ("return", "paperwork")
STEP_TIMEOUT = 3600
#: The environment a step run outside the wave's root lock adds: git then takes no optional
#: lock, so a read in the root whose index lock is optional, as `git status`'s is, never holds
#: `.git/index.lock` while another unit's land, accept or paperwork commits there under the lock.
NO_OPTIONAL_LOCKS = {"GIT_OPTIONAL_LOCKS": "0"}

_WARNING = re.compile(r"^\s*WARNING\b")
_IN_FLIGHT = re.compile(r"^\s*WARNING (\S+) was briefed at \S+ and never returned")
_CONFLICT = re.compile(r"Conflicting files: (.*?)\. The lane stays")
_VERDICT = re.compile(r"^(/.*/sdlc-studio/reviews/verdicts/.+\.txt)\nUNIT: \S+\nBRIEF: \S+\s*$",
                      re.M)
_AGENT = re.compile(r"[A-Za-z0-9_-]+")
_WHOLE = re.compile(r"The whole output is in (\S+?);")


class _Stop(Exception):
    """A step that stopped: its decision record and the exit status drive ends with."""

    def __init__(self, record: str, code: int, halt: bool = False) -> None:
        super().__init__(record)
        self.record, self.code, self.halt = record, max(int(code or 1), 1), halt


class _Refused(Exception):
    """A refusal before anything moved: exit 2."""


#: The lane record's stage for a unit `lane accept` held for its [gap] findings (US1355).
GAPS_OWED = "gaps-owed"
#: A REJECT recorded, its round spent, and the repair builder's prompt not yet handed out.
REPAIR_OWED = "repair-owed"


def _gap_stop(unit: str, status=None, output: str = "", kept: str | None = None) -> _Stop:
    """The stop for a unit held for its [gap] findings, naming the close as its resume."""
    return _Stop(decision_record(
        unit, "accept", REFUSAL, status, output, kept,
        also=[f"first: a commit naming {unit} that fixes its [gap] findings has landed"],
        resume=f"sprint.py lane accept --unit {unit}",
        quote=[f"{unit}'s APPROVE holds [gap] findings the builder fixes inside the unit; the "
               f"close moves it with no further review round"]), status or 1)


# -- shared ---------------------------------------------------------------------------------

def run_script(root: Path, script: str, *args: str, timeout: int = STEP_TIMEOUT,
               env: dict | None = None) -> subprocess.CompletedProcess:
    """A sibling script through its own entry point, as an operator runs it by hand, in `env`
    or, when None, this process's environment. Every step drive takes runs through here. A run
    past `timeout` answers exit 124 with what it said."""
    cmd = [sys.executable, str(SCRIPTS / script), *args, "--root", str(root)]
    try:
        return subprocess.run(cmd, cwd=str(root), capture_output=True, text=True,
                              timeout=timeout, check=False, env=env)
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(cmd, 124, lanes._text(exc.stdout),  # noqa: SLF001
                                           lanes._text(exc.stderr)  # noqa: SLF001
                                           + f"\nstopped at its {timeout}s timeout\n")


def keep(root: Path, unit: str, step: str, done: subprocess.CompletedProcess,
         shown: list[str] | None = None) -> str:
    """Write a step's whole output to `DRIVE/<unit>/<step>.log`; its path from the root."""
    rel = DRIVE / sdlc_md.norm_id(unit) / f"{step}.log"
    args = shown if shown is not None else done.args
    cmd = " ".join(map(str, args)) if isinstance(args, (list, tuple)) else str(args)
    sdlc_md.atomic_write(root / rel, f"$ {cmd}\nexit {done.returncode}\n--- stdout\n"
                                     f"{done.stdout or ''}\n--- stderr\n{done.stderr or ''}")
    return rel.as_posix()


def _clip(line: str) -> str:
    return line if len(line) <= WIDTH else line[:WIDTH - 3] + "..."


def _passed_on(line: str, done: subprocess.CompletedProcess) -> str:
    """A line of a sibling's output as drive prints it again: the tool's own where the sibling
    printed it outside its fences, else to be fenced as any other line is."""
    outside = {ln.strip() for ln in outside_text.unfenced(f"{done.stdout}\n{done.stderr}")}
    return outside_text.said("{line}", line=trusted(line, "text")) if line in outside else line


@outside_text.one_way_out()
def decision_record(unit: str, step: str, stop: str, status=None, output: str = "",
                    kept: str | None = None, resume: str | None = None,
                    quote=(), also=(), paths=()) -> str:
    """The one-screen record of a stop: at most `RECORD_LINES` lines naming the unit, the step,
    the stop (one of `STOPS`, else ValueError), the exit status, what it quotes, the last lines of
    the step's output, where the whole output is kept, what `also` says is done first, the `paths`
    that names, and the one command that resumes. The quotes, output and paths are in fences; the
    rest is the tool's own."""
    if stop not in STOPS:
        raise ValueError(outside_text.own(
                "{stop} is not one of drive's stops: {value}",
                stop=repr(stop),
                value=outside_text.trusted(', '.join(STOPS), "word")))
    head = [say("DRIVE STOPPED: {unit} at {step}, {stop}", unit=unit,
                step=trusted(step, "word"), stop=trusted(stop, "word"))]
    if status is not None:
        head.append(say("  exit status: {status}", status=trusted(status, "word")))
    quoted = [_clip(f"  {line}") for line in list(quote)[:QUOTED]]
    head += outside_text.fence("\n".join(quoted)).split("\n") if quoted else []
    foot = [say("  whole output: {kept}", kept=trusted(kept, "place"))] if kept else []
    foot += [say("  {line}", line=trusted(line, "command")) for line in also]
    if paths:
        named = [f"    {path}" for path in paths[:PATHS]]
        named += [f"    and {len(paths) - PATHS} more"] if len(paths) > PATHS else []
        foot += outside_text.fence("\n".join(named)).split("\n")
    if resume:
        foot.append(say("  resume: {command}", command=trusted(resume, "command")))
    room = min(TAIL, RECORD_LINES - len(head) - len(foot) - 3)     # 3: the heading and the fence
    text = outside_text.unwrapped(output or "")
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    tail = lines[-room:] if room > 0 and lines else []
    body = [say("  last lines of its output:"),
            *outside_text.fence("\n".join(map(_clip, tail))).split("\n")] if tail else []
    return "\n".join((head + body + foot)[:RECORD_LINES])


def warnings(text: str, own=frozenset()) -> list[str]:
    """The WARNING lines of `text`, less those naming a unit of `own` (normalised ids) as briefed
    and never returned: that is a lane drive itself has in flight."""
    out = []
    for line in (text or "").splitlines():
        if not _WARNING.match(line):
            continue
        flight = _IN_FLIGHT.match(line)
        if flight and sdlc_md.norm_id(flight.group(1)) in own:
            continue
        out.append(line.strip())
    return out


#: How often a unit's artefact is looked for before it is taken to be missing.
_LOOKS = 3


def _artefact(root: Path, unit: str) -> tuple[Path, str] | None:
    """`(path, type)` of `unit`'s artefact, looked for again when it is not found: a directory
    listed while another process renames a file into it can leave out a file that is there."""
    for _ in range(_LOOKS):
        if hit := sdlc_md.find_by_id(Path(root), unit):
            return hit
    return None


def _status(root: Path, unit: str, text: str | None = None) -> tuple[str, bool]:
    """`unit`'s status and whether it is terminal for its type, read from the working tree or,
    given, from `text`, another version of its artefact."""
    hit = _artefact(root, unit)
    if hit is None:
        return "not found", False
    raw = sdlc_md.extract_field(sdlc_md.read_text_safe(hit[0]) if text is None else text,
                                "Status") or ""
    status = sdlc_md.canonical_status(raw, sdlc_md.status_vocab(hit[1], root)) or raw.strip()
    return status, sdlc_md.is_terminal_status(hit[1], status)


def _finished(root: Path, unit: str) -> bool:
    """Whether `unit` is at a terminal status in the working tree and at HEAD: one moved there
    with its paperwork uncommitted is a stop not yet answered, so not finished."""
    if not _status(root, unit)[1]:
        return False
    hit = _artefact(root, unit)
    rel = Path(hit[0]).resolve().relative_to(root).as_posix()
    shown = lanes._git(root, "show", f"HEAD:{rel}")  # noqa: SLF001
    return shown.returncode == 0 and _status(root, unit, shown.stdout)[1]


def _stopped_landing(root: Path, name: str) -> dict | None:
    """The land record of the worktree `name` when its landing made its commit and stopped
    before its last step, so `lane land --resume` finishes it; None otherwise."""
    record = lanes._read_record(lanes._record_file(root, name))  # noqa: SLF001
    if (record and "commit" in record["completed"]
            and not all(s in record["completed"] for s in lanes.LAND_STEPS)):
        return record
    return None


def _affects(root: Path, unit: str) -> set[str]:
    hit = _artefact(root, unit)
    return set(sdlc_md.affects_files(sdlc_md.read_text_safe(hit[0]))) if hit else set()


def waves(root: Path, state: dict) -> list[list[str]]:
    """The open run's waves, in the batch's own spelling: the plan's, then one wave of the batch
    units no wave names."""
    from lib import resume_brief  # noqa: PLC0415
    batch = [str(u) for u in state.get("batch") or []]
    by_key = {sdlc_md.norm_id(u): u for u in batch}
    planned = [[by_key[k] for k in wave if k in by_key]
               for wave in resume_brief._waves(root, state)]  # noqa: SLF001
    planned = [wave for wave in planned if wave]
    named = {u for wave in planned for u in wave}
    rest = [u for u in batch if u not in named]
    return planned + ([rest] if rest else [])


def held_units(state: dict) -> set[str]:
    """The units the run holds Blocked for a decision (`sprint decision defer --block` lists them
    in the run state's `blocked_units`), by normalised id: `sprint drive` and its step start and
    brief no build of one, and `sprint lane run` refuses one."""
    return {sdlc_md.norm_id(str(u)) for u in state.get("blocked_units") or []}


def _depends(root: Path, unit: str) -> list[str] | None:
    """The ids `unit`'s `Depends on` names, read by the planner's reader; None where no artefact
    has `unit`'s id, so what it names is not known."""
    import sprint  # noqa: PLC0415 - sibling; it owns the `Depends on` reader
    hit = _artefact(root, unit)
    if hit is None:
        return None
    text = sdlc_md.read_text_safe(hit[0])
    raw = (sdlc_md.extract_field(text, "Depends on")
           or sdlc_md.extract_field(text, "Depends On") or "")
    return sorted(sprint._dep_ids(raw))  # noqa: SLF001


def open_dependencies(root: Path, unit: str) -> str:
    """What `unit` waits on: each id its `Depends on` names, read by the planner's reader, that
    is not delivered (Done, Fixed or its type's like) or that no artefact has; "" when none. A
    unit whose own artefact is not found waits too, since what it depends on is not known.
    The one answer `drive step`, the `drive` walk, `lane brief` and `lane run` read before a
    build is started."""
    named = _depends(root, unit)
    if named is None:
        return f"{unit} (no artefact has that id)"
    waiting = []
    for dep in named:
        found = _artefact(root, dep)
        if found is None:
            waiting.append(f"{dep} (no artefact has that id)")
            continue
        status = sdlc_md.canonical_status(
            sdlc_md.extract_field(sdlc_md.read_text_safe(found[0]), "Status") or "",
            sdlc_md.status_vocab(found[1], Path(root)))
        if not (status and sdlc_md.is_delivered_terminal(found[1], status)):
            waiting.append(f"{dep} ({status or 'no recognised status'})")
    return ", ".join(waiting)


def _needed(root: Path, state: dict, units: list[str]) -> list[str]:
    """The batch units outside `units` that one of `units` waits on, directly or through another,
    and is not held for a decision: a dependency `batch add` put in a later wave is built from
    the wave that waits on it."""
    batch = {sdlc_md.norm_id(str(u)): str(u) for u in state.get("batch") or []}
    have = {sdlc_md.norm_id(u) for u in units}
    out, queue = [], list(units)
    while queue:
        for key in _depends(root, queue.pop(0)) or []:
            if (key in batch and key not in have and key not in held_units(state)
                    and not _status(root, batch[key])[1]):
                have.add(key)
                out.append(batch[key])
                queue.append(batch[key])
    return out


def _open_run(root: Path) -> dict:
    state = run_state.read(root)
    if state.get("outcome") != run_state.RUNNING or not state.get("run_id"):
        raise _Refused(outside_text.own(
                "no run is open at {value}: open one with `sprint.py plan --write`",
                value=outside_text.trusted(run_state.path(root), "place")))
    return state


def _verdict_file(text: str) -> Path | None:
    """The verdict file a brief names, the last one when several are."""
    found = _VERDICT.findall(text or "")
    return Path(found[-1]) if found else None


def _landed_brief(root: Path, unit: str) -> str:
    """The review brief `unit`'s landing saved, cut again first when an earlier version wrote it
    without fences (`lanes.refence`); "" when there is none."""
    lanes.refence(root, [unit])
    return lanes.qa_brief(root, unit)


def recut_prompt(root: Path, unit: str) -> bool:
    """Put a brief cut again in place of the review prompt drive holds out for `unit`, when that
    was written without fences by an earlier version and is not answered, and have drive's record
    name the new one's verdict file; whether it was. A first round's prompt is the landing's
    brief; a later one's is its own, whose opening line, drive's own words, stays. A prompt that
    cannot be cut again is taken away."""
    record = _load(root)
    entry = record.get(sdlc_md.norm_id(unit)) or {}
    if entry.get("stage") != "review" or not entry.get("prompt"):
        return False
    path = root / entry["prompt"]
    text = sdlc_md.read_text_safe(path) or ""
    head, _gap, brief = text.partition("\n\n")
    later = int(entry.get("round") or 1) > 1
    if not text or _written(_verdict_file(text)) or lanes.fenced_brief(
            root, unit, brief if later else text):
        return False
    if later:
        cut = run_script(root, "critic.py", "brief", "--unit", unit, "--seat", "qa",
                         "--rejoinder", "--tier", _rejoinder_tier(root, unit))
        new = f"{head}\n\n{cut.stdout}" if not cut.returncode and cut.stdout.strip() else ""
    else:
        new = lanes.qa_brief(root, unit)
    if new and lanes.fenced_brief(root, unit, new.partition("\n\n")[2] if later else new):
        _prompt(root, path.name, new)
        entry["verdict"] = str(_verdict_file(new) or "") or None
    else:
        path.unlink(missing_ok=True)
        entry["verdict"] = None
    _save(root, record)
    return True


def _written(path) -> bool:
    try:
        return bool(path) and Path(path).read_text(encoding="utf-8").strip() != ""
    except OSError:
        return False


def _other_artefacts(root: Path, unit: str) -> set[str]:
    """The artefact of every other unit of the open run's batch, from the root."""
    others, key = set(), sdlc_md.norm_id(unit)
    for other in run_state.read(root).get("batch") or []:
        hit = sdlc_md.find_by_id(root, str(other))
        if hit and sdlc_md.norm_id(str(other)) != key:
            with contextlib.suppress(ValueError):
                others.add(Path(hit[0]).resolve().relative_to(root).as_posix())
    return others


def _derived_closes(root: Path, unit: str) -> str:
    """Close the epic and request `unit`'s close finishes (`reconcile.close_derived`), ahead of
    the paperwork commit that then carries them; what was closed or left, to be said after the
    commit, or "". The uncommitted artefact of another unit of the batch feeds no close."""
    import reconcile  # noqa: PLC0415 - sibling; it owns the derivation
    others = sorted(_other_artefacts(root, unit))
    held: set[str] = set()
    if others:
        changed = lanes._git(root, "--no-optional-locks", "status", "--porcelain", "-z",  # noqa: SLF001
                             "--untracked-files=all", "--", *others).stdout.split("\0")
        held = {entry[3:] for entry in changed if len(entry) > 3}
    closed, left = reconcile.close_derived(root, held, root, after=unit)
    said = [f"{aid} {frm} -> {to}" for aid, frm, to in closed]
    for aid, why in left:
        said.append(f"{aid} left open:\n{outside_text.block(why)}\n")
    return "; ".join(said)


def _paperwork_paths(root: Path, unit: str) -> tuple[list[str], list[str]]:
    """The paths `paperwork` commits for `unit`, and those of them git does not track yet. The
    read takes no optional lock, so it never holds the index against another walk's commit."""
    status = lanes._git(root, "--no-optional-locks", "status", "--porcelain", "-z",  # noqa: SLF001
                        "--untracked-files=all", "--", "sdlc-studio").stdout.split("\0")
    paths, new, skip = [], set(), False
    for entry in status:
        if skip or len(entry) < 4:
            skip = False
            continue
        skip = entry[0] in "RC"
        paths.append(entry[3:])
        if entry[:2] == "??":
            new.add(entry[3:])
    verdicts, key = "sdlc-studio/reviews/verdicts/", sdlc_md.norm_id(unit)
    others = _other_artefacts(root, unit)
    paths = [p for p in paths if not p.startswith("sdlc-studio/.local/") and p not in others
             and not (p.startswith(verdicts)
                      and sdlc_md.norm_id(p[len(verdicts):].split("/", 1)[0]) != key)]
    return paths, [p for p in paths if p in new]


def _paperwork_message(root: Path, unit: str) -> str:
    return f"docs({unit}): record {unit}'s review and its move to {_status(root, unit)[0]}"


def paperwork_command(root: Path, unit: str) -> str:
    """How to make `unit`'s paperwork commit by hand. A file's name is project text, so the paths
    it takes are named apart, in the record's fenced block, which holds `PATHS` of them; with
    more, the command that lists them all is named instead."""
    message = _paperwork_message(root, unit)
    status = _status(root, unit)[0]
    if not any(status in vocab for vocab in sdlc_md.STATUS_VOCAB.values()):
        # the line is the tool's own, so a status read from the unit's file is not put in it
        message = message.removesuffix(status) + "<its status>"
    end = f"`git add --` and then `git commit -m \"{message}\" --`"
    if len(_paperwork_paths(root, unit)[0]) > PATHS:
        return (f"commit {unit}'s paperwork by hand: the changes `git status --short -uall -- "
                f"sdlc-studio` lists, less another unit's artefact and verdicts, each named to "
                f"{end}")
    return f"commit {unit}'s paperwork by hand: {end}, each naming the paths in the fenced block"


def paperwork(root: Path, unit: str) -> tuple[subprocess.CompletedProcess | None, list[str]]:
    """Commit, through the hooks, every change under `sdlc-studio/` outside `.local/`, leaving
    out the artefact and the verdict folder of every other unit of the open run's batch, so a
    unit stopped beside this one keeps its move uncommitted: (the commit, or None with nothing
    to commit, and the paths). The commit names its paths, so nothing else staged in the root
    is in it and stays staged; a refused commit leaves the root's index as it was."""
    paths, new = _paperwork_paths(root, unit)
    if not paths:
        return None, []
    if new:
        # known to git, so the commit's pathspec reaches them, and nothing staged yet
        added = lanes._git(root, "add", "--intent-to-add", "--", *new)  # noqa: SLF001
        if added.returncode:
            return added, paths
    cmd = ["git", "-C", str(root), "commit", "-q", "-m", _paperwork_message(root, unit),
           "--only", "--", *paths]
    bound = lanes.commit_timeout(root)
    try:
        done = lanes._bounded(cmd, bound, stdout=subprocess.PIPE,  # noqa: SLF001
                              stderr=subprocess.PIPE)
    except subprocess.TimeoutExpired:
        done = subprocess.CompletedProcess(
            cmd, 124, "", f"the paperwork commit's hooks ran past {bound}s and were stopped; "
                          f"the bound is `sprint.commit_timeout_s`\n")
    if done.returncode and new:
        lanes._git(root, "reset", "-q", "--", *new)  # noqa: SLF001
    return done, paths


def _still_to_commit(root: Path, unit: str) -> dict:
    """What a record says of a paperwork commit still to be made: the line, and its paths."""
    return {"also": [f"first: {paperwork_command(root, unit)}"],
            "paths": _paperwork_paths(root, unit)[0]}


def _paperwork_step(root: Path, unit: str, again: str = "sprint.py resume") -> str:
    derived = _derived_closes(root, unit)
    done, paths = paperwork(root, unit)
    if done is None:
        return "nothing under sdlc-studio/ to commit"
    if done.returncode:
        kept = keep(root, unit, "paperwork", done)
        raise _Stop(decision_record(
            unit, "paperwork", REFUSAL, done.returncode, done.stdout + done.stderr, kept,
            resume=again, also=["first: repair what the hook names",
                                f"then: {paperwork_command(root, unit)}"],
            paths=_paperwork_paths(root, unit)[0]), done.returncode)
    sha = lanes._git(root, "rev-parse", "--short", "HEAD").stdout.strip()  # noqa: SLF001
    return (f"committed {sha} ({len(paths)} file(s))"
            + (f"; derived: {derived}" if derived else ""))


def _refused_paperwork(root: Path, unit: str) -> tuple[str, str] | None:
    """(the exit line, the kept log) of `unit`'s refused paperwork commit, from the log
    `_paperwork_step` keeps only for a refusal; None with no such log, or when the unit's accept
    log is newer, as a later stop at accept leaves it."""
    folder = root / DRIVE / sdlc_md.norm_id(unit)
    log, accept = folder / "paperwork.log", folder / "accept.log"
    try:
        if accept.is_file() and accept.stat().st_mtime_ns > log.stat().st_mtime_ns:
            return None
        said = log.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    return (said[1].strip() if len(said) > 1 else "exit unknown"), log.relative_to(root).as_posix()


def _uncommitted_record(root: Path, unit: str, again: str) -> str:
    """The stop of a unit at a terminal status in the working tree and not at HEAD: the stop
    that left its move uncommitted, a refused paperwork commit named as one, is unanswered."""
    refused = _refused_paperwork(root, unit)
    why = (f"its paperwork commit was refused ({refused[0]}), and" if refused else
           "the stop that left it (a warning, or a refused paperwork commit) is unanswered, so")
    return decision_record(unit, "paperwork", REFUSAL, quote=[
        f"{unit} is at {_status(root, unit)[0]} in the working tree but not at HEAD: its move "
        f"is uncommitted; {why} drive drives nothing past it"],
        kept=refused[1] if refused else None,
        resume=again, **_still_to_commit(root, unit))


def _stop_for(root: Path, unit: str, step: str, done: subprocess.CompletedProcess, resume: str,
              own=frozenset(), shown: list[str] | None = None, also=(), paths=()) -> str:
    """Keep the step's output and raise the stop it makes, if any; the kept path otherwise."""
    kept = keep(root, unit, step, done, shown)
    said = (done.stdout or "") + (done.stderr or "")
    owed = {"resume": resume, "also": also, "paths": paths}
    if done.returncode:
        conflict = _CONFLICT.search(done.stderr or "") if step == "land" else None
        if conflict:
            raise _Stop(decision_record(
                unit, step, CONFLICT, done.returncode, said, kept, **owed,
                quote=[f"conflicting files: {conflict.group(1)}",
                       "the landing before it stands; this lane stays committed in its "
                       "worktree; drive retried nothing and forced nothing"]),
                done.returncode, halt=True)
        # a refused commit keeps the hook's whole output beside the landing's hand-in
        whole = _WHOLE.search(said)
        raise _Stop(decision_record(unit, step, REFUSAL, done.returncode, said, kept, **owed,
                                    quote=[f"the commit's whole output: {whole.group(1)}"]
                                    if whole else ()), done.returncode)
    if warned := warnings(done.stderr, own):
        raise _Stop(decision_record(unit, step, WARNED, 0, said, kept, **owed,
                                    quote=warned[:3]), 1)
    return kept


def _land_bound(root: Path) -> float:
    """The outer limit of a `lane land`: its commit's limit, the wait for a gate host where the
    clone sets `sdlc.gateHost`, which `lanes` takes before the commit starts, and 600s for the
    land's other steps."""
    host = lanes._git(root, "config", "--get", "sdlc.gateHost").stdout.strip()  # noqa: SLF001
    return lanes.commit_timeout(root) + (lanes.GATE_HOST_WAIT if host else 0) + 600


def _blocking(text: str) -> list[str]:
    return [ln.strip() for ln in (text or "").splitlines() if re.match(r"\s*BLOCKING\s*:", ln)]


# -- walk -----------------------------------------------------------------------------------

class _Wave:
    """One wave's walk: the shared root lock, the landed set, each unit's outcome."""

    def __init__(self, root: Path, harness: str, model: str | None, timeout: int | None,
                 order: list[str]) -> None:
        self.root, self.harness, self.model, self.timeout = root, harness, model, timeout
        self.order = order
        self.own = {sdlc_md.norm_id(u) for u in order}
        self.root_lock, self.say_lock = threading.Lock(), threading.Lock()
        self.cond = threading.Condition()
        self.halt = threading.Event()
        self.landed: set[str] = set()
        self.records: dict[str, tuple[str, int]] = {}
        self.held: dict[str, str] = {}
        self.waiting: list[str] = []
        self.again = f"sprint.py drive --harness {harness}"

    def say(self, text: str) -> None:
        with self.say_lock:
            print(text, flush=True)

    def tell(self, template: str, /, **values: object) -> None:
        """`say` for a line of the tool's own."""
        with self.say_lock:
            tell(template, **values)
            print(end="", flush=True)

    def mark_landed(self, unit: str) -> None:
        with self.cond:
            self.landed.add(unit)
            self.cond.notify_all()


def _resume_at(root: Path, unit: str, wt: Path) -> str:
    """The step a unit's walk starts at: its brief once its landing completed, its landing when
    that landing stopped after its commit or its worktree holds a hand-in commit message, else
    its build."""
    record = lanes._read_record(lanes._record_file(root, wt.name))  # noqa: SLF001
    if (record and unit in (record.get("units") or [])
            and all(s in (record.get("completed") or []) for s in lanes.LAND_STEPS)
            and (root / lanes.BRIEFS / f"{unit}-qa.txt").is_file() and not wt.is_dir()):
        return "brief"
    stopped = _stopped_landing(root, wt.name)
    if (stopped and unit in (stopped.get("units") or [])) \
            or (wt / lanes.HAND_IN / lanes.COMMIT_MSG).is_file():
        return "land"
    return "build"


def _walk_steps(w: _Wave, unit: str) -> None:
    root = w.root
    wt = root / lanes.RUN_WORKTREES / f"lane-{unit.lower()}"
    ctx: dict = {}
    if _status(root, unit)[1]:
        # terminal in the tree and not at HEAD: the stop that left its move uncommitted is
        # unanswered, and a re-run never carries it forward
        raise _Stop(_uncommitted_record(root, unit, w.again), 1)
    if lanes.gaps_unclosed(root, unit) and not lanes.standing_reject(root, unit):
        # US1355: held for its [gap] findings (`review.gap_hold: on`, or a hold written before
        # it), so neither a fresh brief nor the old verdict again: the close moves it once the
        # fix lands. A standing REJECT goes on to its repair.
        raise _gap_stop(unit)
    first = _resume_at(root, unit, wt)
    if first != "build":
        w.tell("{unit}: resuming at {first}", unit=unit, first=trusted(first, "word"))
    if STEPS.index(first) > STEPS.index("land"):
        w.mark_landed(unit)
    for step in STEPS[STEPS.index(first):]:
        if w.halt.is_set() and step not in _FINISHING:
            w.held[unit] = step
            return
        if step == "build":
            waiting, wait = _load_lines(root, f"Run `{w.again}` again once the load falls",
                                        f"{unit}: ")
            for line in waiting:
                w.say(line)
            if wait:
                w.waiting.append(unit)
                return
            args = ["lane", "run", "--units", unit, "--harness", w.harness]
            args += ["--model", w.model] if w.model else []
            args += ["--timeout", str(w.timeout)] if w.timeout else []
            # outside the root lock for the whole session, so its git takes no optional lock
            done = run_script(root, "sprint.py", *args,
                              timeout=(w.timeout or lanes.RUN_TIMEOUT) + 600,
                              env={**os.environ, **NO_OPTIONAL_LOCKS})
            _stop_for(root, unit, step, done, w.again, w.own,
                      also=[f"or run the lane alone: sprint.py lane run --units {unit} "
                            f"--harness {w.harness}"])
            staged = next((ln.split(":", 1)[1].strip() for ln in done.stdout.splitlines()
                           if ln.strip().startswith("staged:")), "nothing")
            line = f"{w.harness} session ran in {wt.name}; staged {staged}"      # quoted already, by the command that said it
        elif step == "land":
            with w.root_lock:
                if w.halt.is_set():
                    w.held[unit] = step
                    return
                stopped = _stopped_landing(root, wt.name)
                resume = ["--resume"] if stopped and unit in (stopped.get("units") or []) else []
                done = run_script(root, "sprint.py", "lane", "land", "--worktree", str(wt),
                                  "--units", unit, *resume,
                                  timeout=_land_bound(root))
            if done.returncode == 0:
                w.mark_landed(unit)
            _stop_for(root, unit, step, done, w.again, w.own,
                      also=[f"first: repair the lane in {wt}"])
            line = next((ln.strip() for ln in done.stdout.splitlines()
                         if "fast-forwarded to" in ln), "landed")
        elif step == "brief":
            rel = lanes.BRIEFS / f"{unit}-qa.txt"
            ctx["brief"] = _landed_brief(root, unit)
            ctx["verdict"] = _verdict_file(ctx["brief"])
            if ctx["verdict"] is None:
                raise _Stop(decision_record(
                    unit, step, REFUSAL, quote=[f"{rel.as_posix()} holds no brief naming a "
                                                f"verdict file, so no review can run"],
                    also=[f"first: sprint.py lane land --worktree {wt} --units {unit}"],
                    resume=w.again), 1)
            line = f"{rel.as_posix()}, verdict file {ctx['verdict'].name}"
        elif step == "review":
            line = _review(w, unit, ctx)
        elif step == "accept":
            line = _walk_accept(w, unit, ctx)
            if line is None:
                return
        elif step == "return":
            lines = outside_text.unfenced(ctx["accepted"].stdout)
            at = next((n for n, ln in enumerate(lines) if ln.startswith(f"{unit}: moved to")),
                      None)
            said = [ln.strip() for ln in lines[at + 1:] if ln.strip()] if at is not None else []
            if not said:
                raise _Stop(decision_record(unit, step, REFUSAL, quote=[
                    "lane accept printed no lane return after the move"],
                    kept=keep(root, unit, "accept", ctx["accepted"]),
                    resume=f"sprint.py lane return --units {unit}"), 1)
            line = _clip(" ".join(said))
        else:
            with w.root_lock:
                line = _paperwork_step(root, unit, w.again)
        w.say(f"{unit} {step}: {line}")


def _review(w: _Wave, unit: str, ctx: dict) -> str:
    verdict, brief = ctx["verdict"], ctx["brief"]
    if _written(verdict):
        return f"the verdict file {verdict.name} is already written; no reviewer is run again"
    binary = shutil.which(lanes.BINARIES[w.harness])
    if binary is None or len(brief.encode("utf-8")) > lanes.BRIEF_MAX_BYTES:
        why = (f"{lanes.BINARIES[w.harness]} is not on PATH" if binary is None
               else f"the brief is over {lanes.BRIEF_MAX_BYTES:,} bytes")
        raise _Stop(decision_record(unit, "review", REFUSAL, quote=[why], resume=w.again), 2)
    stamp = lanes.stamped_effort(w.root, unit, "reviewer")
    carried = lanes.effort_carried(w.harness, stamp)[1]
    cmd = lanes.headless_command(w.harness, brief, w.model, w.root, effort=stamp)
    cmd[0] = binary
    lanes.record_review(w.root, unit, w.harness, stamp, carried,
                        (run_state.read(w.root) or {}).get("run_id"))
    shown = ["<brief>" if a == brief else a for a in cmd]
    # the reviewer reads the root outside the root lock, so its git takes no optional lock
    try:
        done = lanes._run_in_group(cmd, timeout=w.timeout or lanes.RUN_TIMEOUT,  # noqa: SLF001
                                   cwd=w.root,
                                   env={**lanes._child_env(), **NO_OPTIONAL_LOCKS})  # noqa: SLF001
    except subprocess.TimeoutExpired as exc:
        done = subprocess.CompletedProcess(cmd, 124, lanes._text(exc.stdout),  # noqa: SLF001
                                           lanes._text(exc.stderr)  # noqa: SLF001
                                           + "\nthe reviewer ran past its timeout\n")
    kept = _stop_for(w.root, unit, "review", done, w.again, w.own, shown)
    if not _written(verdict):
        raise _Stop(decision_record(unit, "review", REFUSAL, done.returncode,
                                    done.stdout + done.stderr, kept, resume=w.again,
                                    quote=[f"the reviewer wrote no verdict to {verdict}"]), 1)
    return f"{w.harness} reviewer wrote {verdict.name}"


def _walk_accept(w: _Wave, unit: str, ctx: dict) -> str | None:
    """The accept step's line, or None when the wave stopped while it waited for the root."""
    with w.root_lock:
        if w.halt.is_set():
            w.held[unit] = "accept"
            return None
        given = getattr(w, "timeout", None)
        limit = ["--timeout", str(given)] if given else []
        done = run_script(w.root, "sprint.py", "lane", "accept", "--unit", unit, "--verdict",
                          str(ctx["verdict"]), "--reviewer", f"qa-seat-{unit}-{w.harness}",
                          *limit, timeout=_accept_bound(w.root, unit, given))
    ctx["accepted"] = done
    rejected = re.search(rf"^{re.escape(unit)}: REJECT recorded, round \S+", done.stdout, re.M)
    if rejected:
        raise _Stop(decision_record(
            unit, "accept", REJECTED, done.returncode, "", keep(w.root, unit, "accept", done),
            resume=f"sprint.py lane brief --repair --units {unit}",
            quote=[rejected.group(0).rstrip(";"), *_blocking(done.stdout),
                   "drive briefs and spawns no repair: the repair-scope brief is the "
                   "command under resume"]), done.returncode)
    if done.returncode and lanes.gap_hold_said(done.stdout, unit):
        raise _gap_stop(unit, done.returncode, done.stdout + done.stderr,
                        keep(w.root, unit, "accept", done))
    # a warning from an accept that exited 0 follows the move: committing the paperwork answers it
    warned = done.returncode == 0 and warnings(done.stderr, w.own)
    _stop_for(w.root, unit, "accept", done,
              w.again if warned else
              " ".join([f"sprint.py lane accept --unit {unit} --verdict {ctx['verdict']} "
                        f"--reviewer qa-seat-{unit}-{w.harness}", *limit]),
              w.own, **(_still_to_commit(w.root, unit) if warned else {}))
    moved = next((ln.split(": ", 1)[1] for ln in done.stdout.splitlines()
                  if ln.startswith(f"{unit}: moved to")), "moved")
    return f"APPROVE recorded; {moved}"


def _walk(w: _Wave, unit: str) -> None:
    try:
        _walk_steps(w, unit)
    except _Stop as stop:
        w.records[unit] = (stop.record, stop.code)
        if stop.halt:
            w.halt.set()
    except Exception:  # noqa: BLE001
        w.records[unit] = (decision_record(unit, "walk", REFUSAL, "crashed",
                                           traceback.format_exc(), resume=w.again), 1)
    finally:
        with w.cond:
            w.cond.notify_all()


def _run_wave(w: _Wave) -> list[str]:
    """Walk each unit of the wave, starting a unit once every earlier unit sharing a file with it
    has landed; the units never started. An earlier unit still waiting on a dependency holds its
    place while anything runs that may deliver it, and is passed over once nothing does."""
    files = {u: _affects(w.root, u) for u in w.order}
    pending, threads = list(w.order), []
    # asked only of a unit still to build: one already built resumes whatever its dependencies say
    def waits(unit: str) -> str:
        wt = w.root / lanes.RUN_WORKTREES / f"lane-{unit.lower()}"
        return open_dependencies(w.root, unit) if _resume_at(w.root, unit, wt) == "build" else ""

    with w.cond:
        while True:
            # read before the dependencies: a unit finishing in between is then still waited for
            running = any(t.is_alive() for t in threads)
            started = False
            if not w.halt.is_set():
                waiting = {u for u in pending if waits(u)}
                # with a unit running, a waiting one holds its place; with none, it does not,
                # unless some other unit can start all the same
                for passed in (set(), set() if running else waiting):
                    for unit in list(pending):
                        ahead = w.order[:w.order.index(unit)]
                        if unit in waiting or any(files[p] & files[unit] and p not in w.landed
                                                  and p not in passed for p in ahead):
                            continue
                        pending.remove(unit)
                        thread = threading.Thread(target=_walk, args=(w, unit), daemon=True,
                                                  name=f"drive-{unit}")
                        threads.append(thread)
                        thread.start()
                        started = True
                    if started:
                        break
            # asked of the top of the pass: a unit that ended during it has freed what only
            # another pass can start
            if not running and not started:
                break
            w.cond.wait(timeout=0.5)
    for thread in threads:
        thread.join()
    return pending


@outside_text.one_way_out()
def wave_end_record(index: int, total: int, states: dict[str, str], harness: str) -> str:
    """The record of a wave whose every unit completed: each unit's state, and what is next."""
    lines = [say("DRIVE STOPPED: wave {index} of {total} ended, {end}", index=index, total=total,
                 end=trusted(WAVE_END, "word"))]
    lines += [say("  {unit}: {state}", unit=unit, state=trusted(state, "word"))
              for unit, state in states.items()][:RECORD_LINES - 2]
    lines.append(say("  next: write the resume brief with `sprint.py handoff`; in a fresh "
                     "session `sprint.py drive --harness {harness}` drives wave {next}",
                     harness=trusted(harness, "word"), next=index + 1) if index < total else
                 say("  next: every wave has ended; the close runs next, in a fresh session"))
    return "\n".join(lines)


def walk(root: Path | str, harness: str, model: str | None = None,
         timeout: int | None = None) -> int:
    """Drive the open run's current wave from build to paperwork; the exit status."""
    root = Path(root).resolve()
    try:
        state = _open_run(root)
        if harness not in lanes.BINARIES:
            raise _Refused(outside_text.own(
                    "unknown harness {harness}; expected one of {value}",
                    harness=repr(harness),
                    value=outside_text.trusted(', '.join(lanes.BINARIES), "word")))
        if shutil.which(lanes.BINARIES[harness]) is None:
            raise _Refused(outside_text.own(
                    "{value} is not on PATH, so no {harness} lane can run",
                    value=outside_text.trusted(lanes.BINARIES[harness], "word"),
                    harness=harness))
        every = waves(root, state)
        if not every:
            raise _Refused(outside_text.own("the open run's batch is empty, so there is no wave to drive"))
    except _Refused as exc:
        outside_text.refused("sprint drive", "sprint drive: {exc}", exc=exc, to=sys.stderr)
        return 2
    blocked = held_units(state)
    undone = [[u for u in wave if not _finished(root, u)] for wave in every]
    index = next((n for n, left in enumerate(undone)
                  if any(sdlc_md.norm_id(u) not in blocked for u in left)), None)
    if index is None:
        held = [u for left in undone for u in left]
        if not held:
            tell("drive: every unit of the open run's {waves} wave(s) is at a terminal status; "
                 "nothing is left to drive", waves=len(every))
            return 0
        for unit in held:
            tell("{unit}: held for a decision (`blocked_units`); no build is started", unit=unit)
        tell("drive: every unit left in the open run is held for a decision; "
             "`sprint.py decision list` lists them")
        return 0
    wave = every[index]
    kept = [u for u in undone[index] if sdlc_md.norm_id(u) not in blocked]
    kept = [u for u in _needed(root, state, kept) if not _finished(root, u)] + kept
    for unit in undone[index]:
        if sdlc_md.norm_id(unit) in blocked:
            tell("{unit}: held for a decision (`blocked_units`); no build is started", unit=unit)
    w = _Wave(root, harness, model, timeout, kept)
    w.tell("drive: wave {n} of {of}: {units} ({harness})", n=index + 1, of=len(every),
           units=", ".join(w.order), harness=trusted(harness, "word"))
    never = _run_wave(w)
    for unit in w.order:
        if unit in w.records:
            print(w.records[unit][0])
    for unit, step in w.held.items():
        tell("{unit}: held before its {step} step, as the wave stopped at a rebase conflict",
             unit=unit, step=trusted(step, "word"))
    for unit in never:
        why = open_dependencies(root, unit)
        if why:
            tell("{unit}: not started; it waits on {why}", unit=unit, why=why)
        else:
            tell("{unit}: not started; an earlier unit of the wave sharing a file with it did "
                 "not land", unit=unit)
    if w.records or w.held or (never and not w.waiting):
        return max([code for _, code in w.records.values()] or [1])
    if w.waiting:
        return 0    # withheld for load, as `drive step` withholds: nothing failed
    print(wave_end_record(index + 1, len(every), {u: _status(root, u)[0] for u in wave},
                          harness))
    return 0


# -- step -----------------------------------------------------------------------------------

def _load(root: Path) -> dict:
    try:
        data = json.loads((root / LANES).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _save(root: Path, record: dict) -> None:
    sdlc_md.atomic_write(root / LANES, json.dumps(record, indent=2, sort_keys=True) + "\n")


def _this_run(state: dict, record: dict) -> dict:
    """The lane record's entries of the open run (US1387): the units of its batch and those it
    dropped from the batch, less an entry another run stamped. The rest are of earlier runs, and
    nothing waits on them; `step`'s next save leaves them out of the file."""
    units = {sdlc_md.norm_id(str(u)) for u in state.get("batch") or []}
    units |= {sdlc_md.norm_id(str(c.get("id") or "")) for c in state.get("batch_changes") or []
              if isinstance(c, dict) and c.get("action") == "drop"}
    return {k: e for k, e in record.items()
            if k in units and e.get("run") in (None, state.get("run_id"))}


def _prompt(root: Path, name: str, text: str) -> Path:
    path = root / PROMPTS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    sdlc_md.atomic_write(path, text if text.endswith("\n") else text + "\n")
    return path


def _agent_worktree(root: Path, agent: str) -> Path | None:
    listed = lanes._git(root, "worktree", "list", "--porcelain").stdout  # noqa: SLF001
    for line in listed.splitlines():
        if line.startswith("worktree ") and Path(line[9:]).name == f"agent-{agent}":
            return Path(line[9:])
    return None


def _stopped_landing_of(root: Path, agent: str) -> dict | None:
    """The stopped land record (`_stopped_landing`) naming `agent` as the one that worked in
    its worktree, else that of the worktree `agent-<agent>`."""
    for path in sorted((root / lanes.LANDED).glob(lanes.LAND_RECORD.format(name="*"))):
        land = lanes._read_record(path) or {}  # noqa: SLF001
        for name, who in (land.get("agents") or {}).items():
            if who == agent and (stopped := _stopped_landing(root, name)):
                return stopped
    return _stopped_landing(root, f"agent-{agent}")


def _handed_in(wt: Path) -> list[str]:
    """The units worktree `wt` hands in a self-check for, by id."""
    hand_in = wt / lanes.HAND_IN
    return sorted({p.name[:-len(suffix)] for suffix in ("-claims.json", "-mutants.json")
                   for p in (hand_in.glob(f"*{suffix}") if hand_in.is_dir() else [])})


def _taken_over_worktree(root: Path, agent: str, record: dict) -> Path | None:
    """The `agent-<id>` worktree, made again under an earlier agent's name, that fresh agent
    `agent` works in: the one its transcript works in (`run_state._works_in`) that hands in a
    unit awaiting its builder or repair. None when its transcript names a pending verdict file
    (a reviewer's), or no such worktree; `_Refused` when there are several."""
    source = run_state.agent_transcript_tokens(root, agent).get("source")
    if not source or any(
            e.get("stage") == "review" and e.get("verdict")
            and _briefed(root, agent, e["verdict"]) is None for e in record.values()):
        return None
    awaited = {k for k, e in record.items() if e.get("stage") in ("build", "repair")}
    listed = lanes._git(root, "worktree", "list", "--porcelain").stdout  # noqa: SLF001
    found = [wt for wt in (Path(ln[9:]) for ln in listed.splitlines()
                           if ln.startswith("worktree "))
             if lanes.AGENT_WORKTREE.fullmatch(wt.name) and awaited & set(_handed_in(wt))
             and run_state._works_in(Path(source), str(wt))]  # noqa: SLF001
    if len(found) > 1:
        raise _Refused(outside_text.own(
                "agent {agent} works in {value}, each awaiting a builder: land its lane with "
                "`sprint.py lane land --agent {agent}`",
                agent=agent,
                value=', '.join(map(str, found))))
    return found[0] if found else None


def _rejoinder_tier(root: Path, unit: str, seat: str = "qa") -> str:
    """The tier `seat`'s round-2 handover brief is taken at: the deeper of the unit's risk
    band and the tier its standing REJECT was recorded at, never the lighter one
    `critic.rejoinder_tier` derives for a bounded repair, which `sprint sign` later refuses on a
    full-band unit. An unreadable or unrecorded REJECT tier leaves the band's."""
    import critic  # noqa: PLC0415 - sibling; the band's tier and the REJECT's
    tier = critic.tier_for(root, unit)
    try:
        taken = str(critic.seat_standing_reject(root, unit, seat).get("tier") or "").split(" ", 1)[0]
    except (OSError, ValueError):
        return tier
    if taken in critic.TIERS and critic.TIERS.index(taken) < critic.TIERS.index(tier):
        return taken
    return tier


def _rejecters(root: Path, unit: str) -> list[tuple[str, str, dict, bool]]:
    """Each reviewer whose REJECT of `unit` stands, as `(who, seat, row, cut)`: `who` the agent
    id where a qa row's name holds one, else the name as recorded; `seat` the one the ledger
    gives it, "qa" where it gives none; `cut` whether that seat's rejoinder quotes this row."""
    import critic  # noqa: PLC0415 - sibling; it owns the ledger
    import persona_resolve  # noqa: PLC0415 - sibling; the seat vocabulary
    try:
        standing = critic._unanswered_rejects(critic.delivery_rounds(root, unit), root)  # noqa: SLF001
        if critic._top_class(root, unit):  # noqa: SLF001 - there a passed REJECT binds nobody
            standing = [r for r in standing if not critic.seat_passed(root, unit, r)]
    except (OSError, ValueError):
        return []
    roles = {role for role, _ in critic._declared_reviewers(root)}  # noqa: SLF001
    found = []
    for name, row in {str(r.get("reviewer") or "").strip(): r for r in standing}.items():
        if not name:
            continue
        seat = critic.verdict_seat(root, name)
        seat = seat if seat in roles or seat in persona_resolve.SEATS else "qa"
        try:
            cut = critic.seat_standing_reject(root, unit, seat).get("reviewer") == row.get("reviewer")
        except (OSError, ValueError):
            cut = False
        held = re.match(rf"qa-seat-{re.escape(unit)}-(\S+)", name) if seat == "qa" else None
        found.append((held[1] if held and _AGENT_ID.fullmatch(held[1]) else name, seat, row, cut))
    return found


def _after_builder(root: Path, agent: str, wt: Path, state: dict, record: dict) -> list[str]:
    """A builder's hand-back landed: a landing of its worktree that stopped after its commit is
    resumed with `lane land --resume` for the units its land record names."""
    stopped = _stopped_landing(root, wt.name)
    keys = (sorted({sdlc_md.norm_id(str(u)) for u in stopped.get("units") or []}) if stopped
            else _handed_in(wt))
    batch = {sdlc_md.norm_id(u): u for u in state.get("batch") or []}
    if not keys or any(k not in batch for k in keys):
        raise _Refused(outside_text.own(
                "agent {agent}'s worktree {wt} hands in {value}, not units of the open run "
                "{value2}, so nothing was landed",
                agent=agent,
                wt=wt,
                value=', '.join(keys) if keys else outside_text.own("no self-check"),
                value2=state.get('run_id')))
    units = list(stopped["units"]) if stopped else [batch[k] for k in keys]
    for finished in units:
        # the hand-back is where the builder's work ended, so its prompt cache starts to cool here
        lanes.record_agent(root, finished, "builder", "finish")
    done = run_script(root, "sprint.py", "lane", "land", "--worktree", str(wt), "--units",
                      *units, "--agent", agent, *(["--resume"] if stopped else []),
                      timeout=_land_bound(root))
    _stop_for(root, units[0], "land", done, f"sprint.py drive step --after {agent}", set(batch),
              also=[f"first: repair the lane in {wt}"])
    out = [ln.strip() for ln in done.stdout.splitlines()
           if "fast-forwarded to" in ln or "self-check recorded" in ln or "return priced" in ln
           or lanes.LEFT_FOR_PAPERWORK in ln]
    out += [ln.strip() for ln in done.stderr.splitlines() if "UNPRICED" in ln]
    out = [_passed_on(line, done) for line in out]
    paths = []
    import critic  # noqa: PLC0415 - sibling; the ledger holds the rounds
    for unit in units:
        key = sdlc_md.norm_id(unit)
        entry = record.get(key) or {}
        # the ledger's count, which a carry and a `batch add` leave standing (US1380)
        # the round after the one this repair answers, so no earlier round's prompt is written
        # over; with no round held, the ledger's count, which a carry and a `batch add` leave
        # standing (US1380)
        owed = entry.get("stage") in ("repair", "capped")
        rnd = (int(entry.get("round") or 1) + 1 if owed
               else critic.rounds_spent(critic.delivery_rounds(root, unit)) + 1)
        carried = critic.carried_line(root, unit)
        # a repair briefed by hand may leave no stage saying so: the ledger's REJECTs do
        rejecters = _rejecters(root, unit)
        if owed and entry.get("reviewer") and (
                not rejecters or [(seat, cut) for _, seat, _, cut in rejecters] == [("qa", True)]):
            rejecters = [(entry["reviewer"], "qa", rejecters[0][2] if rejecters else {}, True)]
        handed = []  # (agent id or None, lead, prompt path, verdict file) for each prompt
        for n, (who, seat, standing, cut) in enumerate(rejecters):
            name = f"{key}-review-r{rnd}{f'-{n + 1}' if n else ''}.txt"
            agent_id = who if _AGENT_ID.fullmatch(str(who)) else None
            resumable = agent_id is not None and seat == "qa"
            text = ""
            if cut:
                brief = run_script(root, "critic.py", "brief", "--unit", unit, "--seat", seat,
                                   "--rejoinder", "--tier", _rejoinder_tier(root, unit, seat))
                kept = keep(root, unit, "rejoinder", brief)
                if brief.returncode == 0 and brief.stdout.strip():
                    text = brief.stdout
                elif resumable:
                    raise _Stop(decision_record(
                        unit, "rejoinder", REFUSAL, brief.returncode,
                        brief.stdout + brief.stderr, kept,
                        resume=f"critic.py brief --unit {unit} --seat qa --rejoinder"),
                        brief.returncode)
            verdict = _verdict_file(text)
            if not (text and resumable):
                # no agent drive can resume, or nothing to resume it with: the reviewer is
                # named, and records the verdict under that name
                shown = (trusted(verdict, "place") if verdict
                         else outside_text.own("<verdict file>"))
                # `lane accept` takes only a seat the unit was briefed for
                command = (outside_text.own("sprint.py lane accept --unit {unit} --verdict {shown}",
                                            unit=unit, shown=shown) if text else
                           outside_text.own("critic.py record --unit {unit} --from-verdict {shown} "
                                            "--author <builder>", unit=unit, shown=shown))
                head = outside_text.beside(lambda: say(
                    "Round {rnd} of {unit} answers the REJECT of the reviewer named below, and "
                    "only that reviewer's verdict is recorded. They re-check the findings "
                    "(`critic.py show --unit {unit}`) against the repair and record the verdict: "
                    "`{command} --reviewer <name>`\n"
                    "reviewer: {who}", rnd=rnd, unit=unit, who=_agent(who), command=command))
                if not text:
                    head = "\n".join([head, outside_text.said(
                        "No re-review brief could be cut for this reviewer, and no other "
                        "reviewer's brief answers that REJECT.")])
                path = _prompt(root, name, "\n".join([head, *carried]) + f"\n\n{text}")
                lead = outside_text.said(
                    "{unit}: repair landed; reviewer {who}'s REJECT stands, and only {who} "
                    "records round {rnd}:", unit=unit, who=_agent(who), rnd=rnd)
                handed.append((None, lead, path, verdict))
                continue
            reviewer = who
            cache = lanes.cache_decision(root, unit, "reviewer", "reviewer")
            if cache["state"] == lanes.COLD:
                # past the cache lifetime: a fresh reviewer of the same seat answers the REJECT
                # from this prompt alone, the unit's re-review brief quoting the REJECT
                lanes.record_agent(root, unit, "reviewer", "fresh", round=rnd,
                                   state=cache["state"],
                                   reject_reviewer=standing.get("reviewer"),
                                   reject_date=standing.get("date"))
                note = lanes.resume_line(cache, outside_text.own("reviewer agent {reviewer}",
                                                                 reviewer=_agent(reviewer)))
                head = outside_text.beside(lambda: say(
                    "For a fresh reviewer of round {rnd} of {unit}: {note}. Its verdict answers "
                    "reviewer {reviewer}'s REJECT, quoted below.", rnd=rnd, unit=unit,
                    note=note, reviewer=_agent(reviewer)))
                head = "\n".join([head, *carried])
                path = _prompt(root, name, f"{head}\n\n{text}")
                lead = outside_text.said("{unit}: repair landed; {note}; round {rnd} handover prompt for a "
                            "fresh reviewer:", unit=unit, note=note, rnd=rnd)
                reviewer = None
            else:
                lanes.record_agent(root, unit, "reviewer", "resume", round=rnd,
                                   state=cache["state"])
                head = outside_text.beside(lambda: say(
                    "For reviewer agent {reviewer}, resumed for round {rnd} of {unit}: this "
                    "re-review answers that reviewer's own REJECT, so resume agent {reviewer} "
                    "with it rather than spawning a fresh reviewer.", rnd=rnd, unit=unit,
                    reviewer=_agent(reviewer)))
                head = "\n".join([head, *carried])
                path = _prompt(root, name, f"{head}\n\n{text}")
                unknown = (" (its finish time was not recorded, so whether its cache is warm "
                           "is UNKNOWN)" if cache["state"] == lanes.UNKNOWN else "")
                lead = outside_text.said("{unit}: repair landed; resume reviewer agent {reviewer} with its "
                            "round {rnd} prompt:{unknown}", unit=unit, rnd=rnd,
                            reviewer=_agent(reviewer), unknown=trusted(unknown, "text"))
            handed.append((reviewer, lead, path, verdict))
        if not rejecters:
            text = "\n\n".join([*carried, _landed_brief(root, unit)])
            path = _prompt(root, f"{key}-review-r{rnd}.txt", text)
            lead = outside_text.said("{unit}: landed; the reviewer's prompt (round {rnd}):", unit=unit, rnd=rnd)
            handed = [(None, lead, path, _verdict_file(text))]
        # one entry: the prompt drive can take a hand-back for, else the first
        reviewer, _lead, path, verdict = next((h for h in handed if h[0]), handed[0])
        record[key] = {"unit": unit, "stage": "review", "round": rnd, "builder": agent,
                       "run": state.get("run_id"),
                       "reviewer": reviewer, "verdict": str(verdict) if verdict else None,
                       "prompt": str(path.relative_to(root))}
        for _reviewer, lead, path, _verdict in handed:
            paths += [lead, _place(path)]
    _save(root, record)
    return out + paths


def _place(path: Path) -> str:
    """A path of drive's own making, on a line of its own, as an orchestrator reads it."""
    return outside_text.said("{path}", path=trusted(path, "place"))


def _briefed(root: Path, agent: str, verdict) -> str | None:
    """Why agent `agent` is not the reviewer a brief reached, or None when it is: its transcript
    in the session's subagents directory, where the builder's return is priced from, names the
    verdict file the review's brief named, as reading that brief or writing the verdict leaves
    it."""
    got = run_state.agent_transcript_tokens(root, agent)
    path = Path(got["source"]) if got.get("source") else (
        Path(got["searched"]) / f"agent-{agent}.jsonl")
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return got.get("reason") or f"agent {agent!r} has no transcript at {path}"
    named = {str(verdict), json.dumps(str(verdict))[1:-1]}
    if verdict and any(form in text for form in named):
        return None
    return f"agent {agent}'s transcript {path} does not name the verdict file {verdict}"


def _by_hand(root: Path, entry: dict) -> dict | None:
    """The REJECT already recorded by hand that answers the review `entry` awaits, or None
    (`lanes.recorded_reject`), read against its verdict file where one is written."""
    path = entry.get("verdict")
    return lanes.recorded_reject(root, entry["unit"],
                                 Path(path) if _written(path) else None, entry.get("round"))


def _why_not_taken(root: Path, agent: str, entry: dict, batch: set[str]) -> str:
    """Why agent `agent`'s hand-back, naming no unit, was not taken for the awaiting `entry`."""
    unit, verdict = entry["unit"], entry.get("verdict")
    if entry.get("reviewer"):
        return outside_text.own("it awaits reviewer agent {reviewer}",
                                reviewer=_agent(entry["reviewer"]))
    if not verdict:
        return outside_text.own("its review brief names no verdict file")
    if why := _briefed(root, agent, verdict):
        return why
    if not _written(verdict) and not _by_hand(root, entry):
        return outside_text.own(
                "no verdict is written to {verdict}, and no REJECT recorded by hand stands "
                "for it", verdict=verdict)
    if sdlc_md.norm_id(unit) not in batch:
        return outside_text.own(
                "it is out of the open run's batch, as a unit carried at the review round cap "
                "is: name it with `--unit {unit}`", unit=unit)
    return outside_text.own(
            "another unit's written verdict is taken first: name it with `--unit {unit}`",
            unit=unit)


def _not_taken(root: Path, agent: str, waiting: dict, batch: set[str], keys) -> str:
    """One line for each awaiting unit in `keys`: the unit, and why it was not taken."""
    lines = outside_text.own("")
    for key in keys:
        lines = outside_text.own("{lines}\n  {unit} not taken: {why}", lines=lines,
                                 unit=waiting[key]["unit"],
                                 why=_why_not_taken(root, agent, waiting[key], batch))
    return lines


def _resolve_reviewer(root: Path, agent: str, unit: str | None, record: dict,
                      batch: set[str]) -> str:
    """The key of the unit whose verdict `agent` hands back. A unit whose accept stopped on a
    warning, or whose repair is still to be handed out, is taken up by the reviewer drive's record
    names for it, with or without `--unit`,
    and without `--unit` so is a unit awaiting a verdict from the reviewer a rejoinder resumed.
    Any other id is refused when it is the unit's builder, or when its transcript does not name
    the verdict file the unit's brief named, so no reviewer is recorded."""
    waiting = {k: e for k, e in record.items() if e.get("stage") == "review"}
    resumed = [k for k, e in record.items()
               if e.get("stage") in ("accepted", GAPS_OWED, REPAIR_OWED)
               and e.get("reviewer") == agent]
    others = outside_text.own("")
    if unit:
        key = sdlc_md.norm_id(unit)
        if key in resumed:
            return key
        if key not in waiting:
            raise _Refused(outside_text.own(
                    "{unit} awaits no verdict in drive's lane record, so nothing was recorded",
                    unit=unit))
    elif resumed:
        return resumed[0]
    else:
        mine = [k for k, e in waiting.items() if e.get("reviewer") == agent]
        if mine:
            return mine[0]
        ready = [k for k, e in waiting.items() if not e.get("reviewer")
                 and k in batch and _written(e.get("verdict"))]
        if not ready:
            # A REJECT recorded by hand readies a unit only where no written verdict does, and
            # only for the agent whose brief named its verdict file. Its file may be unwritten,
            # and a carry at the cap has dropped its unit from the batch.
            ready = [k for k, e in waiting.items() if not e.get("reviewer")
                     and _by_hand(root, e) and not _briefed(root, agent, e.get("verdict"))]
        if not ready and not waiting:
            raise _Refused(outside_text.own(
                    "the open run has no lane for agent {agent}: no worktree is named "
                    "agent-{agent}, and no unit awaits a verdict from it, so nothing was changed",
                    agent=agent))
        if not ready:
            raise _Refused(outside_text.own(
                    "the open run has no lane for agent {agent}: no worktree is named "
                    "agent-{agent}, and no awaiting unit was taken for it, so nothing was "
                    "changed{others}",
                    agent=agent,
                    others=_not_taken(root, agent, waiting, batch, waiting)))
        if len(ready) > 1:
            raise _Refused(outside_text.own(
                    "{value} each await a written verdict: name the unit agent {agent} reviewed "
                    "with --unit{others}",
                    value=', '.join(waiting[k]['unit'] for k in ready),
                    agent=agent,
                    others=_not_taken(root, agent, waiting, batch,
                                      [k for k in waiting if k not in ready])))
        key = ready[0]
        others = _not_taken(root, agent, waiting, batch, [k for k in waiting if k != key])
    entry = waiting[key]
    if agent == entry.get("builder"):
        raise _Refused(outside_text.own(
                "agent {agent} is {unit}'s builder, and a builder does not review its own unit, "
                "so nothing was recorded{others}",
                agent=agent,
                unit=entry['unit'],
                others=others))
    if not entry.get("verdict"):
        raise _Refused(outside_text.own(
                "{unit}'s review brief has no fences, as an earlier version wrote it, and could "
                "not be cut again, so there is no brief to answer and nothing was recorded: put "
                "right what `critic.py brief --unit {unit} --seat qa` refuses, then run "
                "`sprint.py handoff`, which cuts it again{others}",
                unit=entry['unit'],
                others=others))
    if why := _briefed(root, agent, entry.get("verdict")):
        raise _Refused(outside_text.own(
                "{why}, so no brief naming {unit}'s verdict file reached it and nothing was "
                "recorded. A reviewer outside this session records its verdict with `sprint.py "
                "lane accept --unit {unit} --verdict {value} --reviewer <name>`{others}",
                why=why,
                unit=entry['unit'],
                value=entry.get('verdict'),
                others=others))
    return key


def _accept_bound(root: Path, unit: str, timeout: int | None) -> float:
    """The outer limit of a `lane accept`, which runs the criteria twice, before the move and in
    the return, each Verify line under `timeout`, by default the accept's own (US1378)."""
    import gate  # noqa: PLC0415 - sibling; the default `lane accept` reads
    return STEP_TIMEOUT + 2 * lanes.criteria_bound(root, unit, timeout or gate._verify_timeout())  # noqa: SLF001


def _after_reviewer(root: Path, agent: str, unit: str | None, state: dict,
                    record: dict, cannot_restart: str | None = None,
                    timeout: int | None = None) -> list[str]:
    own = {sdlc_md.norm_id(u) for u in state.get("batch") or []}
    key = _resolve_reviewer(root, agent, unit, record, own)
    entry = record[key]
    unit, verdict = entry["unit"], Path(entry.get("verdict") or "")
    limit = ["--timeout", str(timeout)] if timeout else []
    again = " ".join([f"sprint.py drive step --after {agent}", *limit])
    if entry.get("stage") == "accepted":
        # the verdict is recorded and the unit moved; the warning that stopped the accept is
        # answered once the paperwork commit is made, as a re-run of `sprint.py drive` holds
        if not _finished(root, unit):
            raise _Stop(_uncommitted_record(root, unit, again), 1)
        entry["stage"] = "done"
        _save(root, record)
        return ([f"{unit} accept: recorded already; its paperwork is committed"]
                + _next_prompt(root, unit, state, record, cannot_restart, agent))
    if entry.get("stage") == GAPS_OWED:
        # held for its [gap] findings: the same stop until the close has moved it, then on as
        # an accepted unit is
        if not _status(root, unit)[1]:
            raise _gap_stop(unit)
        if not _finished(root, unit):
            raise _Stop(_uncommitted_record(root, unit, again), 1)
        entry["stage"] = "done"
        _save(root, record)
        return ([f"{unit} accept: its [gap] findings are closed; its paperwork is committed"]
                + _next_prompt(root, unit, state, record, cannot_restart, agent))
    if entry.get("stage") == REPAIR_OWED:
        # the REJECT is recorded: no second accept, only the repair's hand-out
        return _repair_prompt(root, key, record, agent)
    if row := _by_hand(root, entry):
        # recorded by hand already: no accept, which would refuse it or record it twice
        return _after_reject(root, key, record, agent,
                             f"{unit}: REJECT recorded already, round {row['round']}, so "
                             f"nothing is recorded again", lanes.blocking_in(row))
    if not _written(verdict):
        raise _Refused(outside_text.own(
                "agent {agent} has written no verdict to {verdict}, so nothing was recorded",
                agent=agent,
                verdict=verdict))
    done = run_script(root, "sprint.py", "lane", "accept", "--unit", unit, "--verdict",
                      str(verdict), "--reviewer", f"qa-seat-{unit}-{agent}", *limit,
                      timeout=_accept_bound(root, unit, timeout))
    rejected = re.search(rf"^{re.escape(unit)}: REJECT recorded, round \S+", done.stdout, re.M)
    if not rejected:
        if done.returncode and lanes.gap_hold_said(done.stdout, unit):
            # saved first, so a re-run takes the entry up again without accepting twice
            entry.update(stage=GAPS_OWED, reviewer=agent)
            _save(root, record)
            raise _gap_stop(unit, done.returncode, done.stdout + done.stderr,
                            keep(root, unit, "accept", done))
        warned = done.returncode == 0 and warnings(done.stderr, own)
        if warned:
            # recorded and moved: this step, run again, resumes from the recorded accept
            entry.update(stage="accepted", reviewer=agent)
            _save(root, record)
        _stop_for(root, unit, "accept", done,
                  again if warned else
                  " ".join([f"sprint.py lane accept --unit {unit} --verdict {verdict} "
                            f"--reviewer qa-seat-{unit}-{agent}", *limit]), own,
                  **(_still_to_commit(root, unit) if warned else {}))
        entry["stage"] = "done"
        _save(root, record)
        lines = [ln.strip() for ln in outside_text.unfenced(done.stdout) if ln.strip()]
        accepted = f"{unit} accept: {'; '.join(lines)}"[:WIDTH]    # lines the accept said
        out = [outside_text.said("{line}", line=trusted(accepted, "text"))]
        gaps = [ln.strip() for ln in done.stdout.splitlines() if ln.strip().startswith("[gap]")]
        if gaps:     # the line above leaves out what stood in a fence
            out += [outside_text.said("{unit}'s [gap] findings:", unit=unit),
                    outside_text.block("\n".join(gaps))]
        paperwork_said = _paperwork_step(root, unit, again)
        out.append(outside_text.said("{unit} paperwork: {done}", unit=unit,
                        done=trusted(paperwork_said, "text") if "derived:" not in paperwork_said
                        else paperwork_said))
        return out + _next_prompt(root, unit, state, record, cannot_restart, agent)
    return _after_reject(root, key, record, agent, rejected.group(0).rstrip(";"),
                         _blocking(done.stdout), done.returncode,
                         keep(root, unit, "accept", done))


def _after_reject(root: Path, key: str, record: dict, agent: str, recorded: str,
                  blocking: list[str], status: int | None = None,
                  kept: str | None = None) -> list[str]:
    """What follows a recorded REJECT: at the review round cap the stop that says so, naming the
    bug the unit is carried as; under it the repair builder's prompt."""
    import critic  # noqa: PLC0415 - sibling; the rounds, the cap and the carry
    entry = record[key]
    unit = entry["unit"]
    entry["reviewer"] = agent
    # the round the REJECT took, which a second seat shares with an APPROVE held for it
    # counted from the run's base, so a carry that has dropped the unit reads no earlier run's rows
    rounds = critic.rounds_spent(critic.delivery_rounds(root, unit, run_state.read(root)))
    cap = critic.review_ceiling(root)
    found = [recorded, *blocking]
    if rounds >= cap:
        entry["stage"] = "capped"
        _save(root, record)
        bug = critic.carried_by(root, unit)
        ruling = "authorise one more round with a recorded decision (critic.py record --ruling DNNNN)"
        owed = (f"nothing is briefed for {unit}, carried as {bug}; only the operator's ruling "
                f"can {ruling}" if bug else
                f"the operator's ruling: carry {unit} as a known issue, or {ruling}")
        raise _Stop(decision_record(
            unit, "accept", REJECTED, status, "", kept, also=[f"first: {owed}"],
            resume=f"sprint.py lane brief --repair --units {unit}",
            quote=[*found, f"round {rounds} is at the review round cap of {cap} "
                           f"(review.max_rounds), so no repair is briefed: "
                   + (f"{unit} is carried as a known issue in {bug}" if bug else
                      "the operator's ruling is owed")]), status or 1)
    # saved before the hand-out, so a re-run resumes from the recorded REJECT
    entry.update(stage=REPAIR_OWED, round=rounds)
    _save(root, record)
    return ([outside_text.said("{line}", line=trusted(recorded, "text")),    # the accept's own line
             *([outside_text.block("\n".join(blocking))] if blocking else [])]
            + _repair_prompt(root, key, record, agent))


def _repair_prompt(root: Path, key: str, record: dict, agent: str) -> list[str]:
    """The repair builder's prompt for the REJECT `record[key]` holds, or, under
    `sprint.drive_load_mode` wait and a load over the threshold, the waiting line, the entry left
    at `REPAIR_OWED` so `drive step --after <agent>` run again hands it out."""
    import critic  # noqa: PLC0415
    entry = record[key]
    unit, rounds = entry["unit"], entry["round"]
    waiting, held = _load_lines(root)
    if held:
        return waiting
    brief = run_script(root, "sprint.py", "lane", "brief", "--repair", "--units", unit)
    if brief.returncode or not brief.stdout.strip():
        raise _Stop(decision_record(
            unit, "repair brief", REFUSAL, brief.returncode, brief.stdout + brief.stderr,
            keep(root, unit, "repair-brief", brief),
            resume=f"sprint.py lane brief --repair --units {unit}"), brief.returncode)
    path = _prompt(root, f"{key}-repair-r{rounds}.txt", brief.stdout)
    entry.update(stage="repair", prompt=str(path.relative_to(root)))
    _save(root, record)
    return waiting + [outside_text.said("{unit}: the repair builder's prompt (round {rounds} of a cap of "
                           "{cap}):", unit=unit, rounds=rounds, cap=critic.review_ceiling(root)),
                      _place(path)]


def _taken(root: Path, state: dict) -> dict[str, str]:
    """The units the run has a lane for that drive's own record may not name, each with what it
    is: those `lane brief` sent out and no `lane return` has cleared
    (`run_state.lanes_in_flight`), and those a land record written since the run opened names."""
    taken = {sdlc_md.norm_id(str(r.get("unit") or "")): "in flight"
             for r in run_state.lanes_in_flight(root)}
    opened = sdlc_md.parse_iso8601(state.get("started_at"))
    for path in sorted((root / lanes.LANDED).glob(lanes.LAND_RECORD.format(name="*"))):
        land = lanes._read_record(path)  # noqa: SLF001
        if land and (opened is None or path.stat().st_mtime >= opened.timestamp()):
            taken.update({sdlc_md.norm_id(str(u)): "landed" for u in land.get("units") or []})
    return taken


def _skip_handover(root: Path, wave: int, reason: str) -> list[str]:
    """Record that the handover at the end of `wave` was skipped, and why, in the run's
    `handover_skips`, where `sprint.py report` reads it; the run goes on."""
    entry = {"wave": wave, "reason": reason, "at": sdlc_md.now_iso8601()}

    def apply(state: dict) -> dict:
        state = state or {}
        state["handover_skips"] = list(state.get("handover_skips") or []) + [entry]
        return state

    run_state._mutate(root, apply)  # noqa: SLF001 - the locked read-modify-write `update` wraps
    return [outside_text.said("handover skipped after wave {wave}: {reason}; the run continues in this context",
                 wave=wave, reason=reason)]


def _handover(root: Path, wave: int, cannot_restart: str | None = None) -> tuple[list[str], bool]:
    """At the end of wave `wave`: nothing below `sprint.orchestrator_context_budget`; past it,
    the resume brief written and the order to continue in a fresh context with `sprint.py
    resume`, with True beside the lines. A context the meter cannot read, or an orchestrator
    that `cannot_restart` (its reason), skips the handover and records it (`_skip_handover`)."""
    from lib import cost_anatomy, resume_brief  # noqa: PLC0415 - only a wave end needs them
    got = cost_anatomy.session_context(root)
    context, budget = got["context"], cost_anatomy.orchestrator_budget(root)
    if context is None:
        return _skip_handover(root, wave, f"the orchestrator's context could not be read "
                                          f"({got['reason']})"), False
    if context <= budget:
        return [], False
    if cannot_restart:
        return _skip_handover(root, wave, f"the orchestrator cannot restart ({cannot_restart}); "
                                          f"its context is {context:,} tokens, over "
                                          f"{budget:,}"), False
    lanes.refence(root, resume_brief.batch(root))
    try:
        text = resume_brief.build(root)
    except resume_brief.ResumeError as exc:
        return _skip_handover(root, wave, f"the resume brief could not be written ({exc})"), False
    path = root / "sdlc-studio" / ".local" / "resume-brief.md"
    sdlc_md.atomic_write(path, text)
    return [outside_text.said("handover: the orchestrator holds {context:,} tokens of context, over the "
                 "{budget:,}-token budget; wrote {path}. Continue in a fresh context with "
                 "`sprint.py resume`", context=context, budget=budget,
                 path=trusted(path, "place"))], True


LOAD_MODES = ("wait", "warn", "off")
LOAD_MODE_DEFAULT, LOAD_THRESHOLD_DEFAULT = "warn", 4.0


def _configured(root: Path, key: str, default=None):
    import config  # noqa: PLC0415 - sibling script; only the load probe reads the config here
    return config.get(root, key, default)


def _is_pytest(words: list[str]) -> bool:
    """True when a command line runs pytest: `pytest ...` or `python -m pytest ...`."""
    head = [w.rsplit("/", 1)[-1] for w in words[:3]]
    return bool(head) and (head[0] in ("pytest", "py.test") or head[1:3] == ["-m", "pytest"])


def _outside_test_runs(exclude=()) -> list[str]:
    """`pid command` of each pytest process on the host that is not this process, one of its
    ancestors or a pid in `exclude` (a caller inside a test run names its own siblings); an
    unreadable /proc reads as none."""
    mine, pid = set(exclude), os.getpid()
    while pid > 1 and pid not in mine:
        mine.add(pid)
        try:
            pid = int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    found = []
    for entry in Path("/proc").glob("[0-9]*"):
        try:
            argv = entry.joinpath("cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        words = [a.decode("utf-8", "replace") for a in argv if a]
        if int(entry.name) not in mine and _is_pytest(words):
            found.append(f"{entry.name} {' '.join(words)[:120]}")
    return sorted(found)


def load_probe(root: Path | str, mode: str | None = None, threshold: float | None = None,
               *, load: float | None = None, runs: list[str] | None = None,
               exclude=()) -> dict:
    """The one reading of the host's load, for every caller that gates on it (`sprint drive`; the
    verify_ac timeout label, US1405; the release gate's solo retry, US1470). `mode` and
    `threshold` default to `sprint.drive_load_mode` (wait | warn | off) and
    `sprint.drive_load_threshold`; an unknown mode reads as warn (an unquoted YAML `off`, loaded
    as False, as off), a threshold that is not a
    positive number as 4.0. Returns {mode, threshold, load, runs, over}: `over` is True only when
    the one-minute load average is above the threshold. Mode `off` reads neither the load nor
    the outside test runs (load None, runs []). `load` and `runs` inject a reading; `exclude` names pids the run scan leaves out."""
    root = Path(root)
    mode = mode if mode is not None else _configured(root, "sprint.drive_load_mode",
                                                     LOAD_MODE_DEFAULT)
    mode = "off" if mode is False else mode  # an unquoted YAML `off` loads as False
    mode = mode if mode in LOAD_MODES else LOAD_MODE_DEFAULT
    raw = threshold if threshold is not None else _configured(
        root, "sprint.drive_load_threshold", LOAD_THRESHOLD_DEFAULT)
    ok = isinstance(raw, (int, float)) and not isinstance(raw, bool) and raw > 0
    threshold = float(raw) if ok else LOAD_THRESHOLD_DEFAULT
    if mode == "off":
        return {"mode": mode, "threshold": threshold, "load": None, "runs": [], "over": False}
    if load is None:
        try:
            load = os.getloadavg()[0]
        except OSError:
            load = 0.0
    over = load > threshold
    seen = list(runs) if runs is not None else (_outside_test_runs(exclude) if over else [])
    return {"mode": mode, "threshold": threshold, "load": load, "runs": seen, "over": over}


def _load_lines(root: Path, again: str = "Run the step again once the load falls",
                lead: str = "") -> tuple[list[str], bool]:
    """What `drive step` says before it prints a builder start, and `drive --harness` before it
    starts one, `again` naming how a withheld start is taken up: ([], False) under the threshold
    or with the probe off; over it, the warning lines and False under `warn`, or the waiting
    lines and True under `wait`, which withholds the start."""
    got = load_probe(root)
    if not got["over"]:
        return [], False
    # the runs are other processes' command lines, so a line naming one is fenced
    load = outside_text.said("the one-minute load average is {load}, over the {threshold} threshold; outside "
                "test runs: {runs}", load=f"{got['load']:.2f}", threshold=f"{got['threshold']:g}",
                runs=", ".join(got["runs"]) if got["runs"] else trusted("none found", "word"))
    load = outside_text.unwrapped(load)
    if got["mode"] == "wait":
        template = "{lead}waiting: {load}; no builder is started. {again}"
    else:
        template = "{lead}WARNING {load}; the start follows"
    return [outside_text.said(template, lead=trusted(lead, "text"), again=trusted(again, "command"),
                 load=load if got["runs"] else trusted(load, "text"))], got["mode"] == "wait"


#: An agent's id, up to two letters and then hex digits: too little to carry a sentence.
_AGENT_ID = re.compile(r"[a-z]{0,2}[0-9a-f]{1,62}")


def _agent(recorded: object) -> object:
    """`recorded`, an agent's id read back from the lane record, as the tool's own when it is
    shaped as one; anything else is left to the fence."""
    if _AGENT_ID.fullmatch(str(recorded)):
        return trusted(recorded, "word")
    return recorded


def _tools_own(line: str, states) -> str:
    """`line`, of ids, numbers and `states`, as the tool's own when every state is one the code
    knows: a status is read from the unit's file, which may hold anything."""
    known = {word for vocab in sdlc_md.STATUS_VOCAB.values() for word in vocab}
    if not all(state in known for state in states):
        return line
    return outside_text.said("{line}", line=trusted(line, "text"))


def _next_prompt(root: Path, unit: str, state: dict, record: dict,
                 cannot_restart: str | None = None, agent: str | None = None) -> list[str]:
    """After `unit` is accepted: the builder prompt of its wave's next unit not yet briefed,
    building or landed (one neither drive's lane record nor `_taken` names), or what the wave
    waits on, or that it has ended. Under `sprint.drive_load_mode` wait and a load over the
    threshold the start is withheld, and `unit`'s entry goes back to `accepted` under `agent`,
    so `drive step --after <agent>` run again takes it up and prints the start."""
    every = waves(root, state)
    key = sdlc_md.norm_id(unit)
    k = next((n for n, wave in enumerate(every)
              if key in {sdlc_md.norm_id(u) for u in wave}), None)
    if k is None:
        return [outside_text.said("{unit} is in no wave of the open run, so no next unit is named",
                     unit=unit)]
    blocked = held_units(state)
    # an earlier wave left open on this unit is taken up again: `batch add` put it in a later one
    k = next((n for n, wave in enumerate(every[:k])
              if any(key in (_depends(root, u) or []) and not _status(root, u)[1] for u in wave)), k)
    wave = every[k]
    left = [u for u in wave if not _status(root, u)[1] and sdlc_md.norm_id(u) not in blocked]
    if not left:
        more = k + 1 < len(every)
        over, handed = _handover(root, k + 1, cannot_restart) if more else ([], False)
        nxt = ("every wave has ended: the close runs next" if not more else
               "the next wave starts in a fresh context with `sprint.py resume`" if handed
               else "the next wave starts in this context")
        ended = (f"wave {k + 1} of {len(every)} has ended: "
                 + "; ".join(f"{u} {_status(root, u)[0]}" for u in wave)
                 + "".join(f"; {u} is held for a decision" for u in wave
                           if sdlc_md.norm_id(u) in blocked and not _status(root, u)[1])
                 + f". {nxt}")
        return over + [_tools_own(ended, (_status(root, u)[0] for u in wave))]
    building = set().union(*[_affects(root, u) for u in left
                             if (record.get(sdlc_md.norm_id(u)) or {}).get("stage")
                             in ("build", "repair", REPAIR_OWED)])
    taken = _taken(root, state)
    for row in run_state.lanes_in_flight(root):
        key_ = sdlc_md.norm_id(str(row.get("unit") or ""))
        if (taken.get(key_) == "in flight" and key_ not in record
                and lanes.marker_verdict(root, key_, row.get("started_at"))[0]):
            taken[key_] = (f"a stale lane marker: clear it with `sprint.py lane clear --units "
                           f"{key_}`")
    waiting = {sdlc_md.norm_id(u): open_dependencies(root, u) for u in left}
    fresh = [u for u in [*left, *_needed(root, state, left)]
             if not _status(root, u)[1] and sdlc_md.norm_id(u) not in record
             and not waiting.get(sdlc_md.norm_id(u), open_dependencies(root, u))
             and sdlc_md.norm_id(u) not in taken and not (_affects(root, u) & building)]
    if not fresh:
        stages = {sdlc_md.norm_id(u): (record.get(sdlc_md.norm_id(u)) or {}).get("stage")
                or taken.get(sdlc_md.norm_id(u))
                or (f"waits on {waiting[sdlc_md.norm_id(u)]}" if waiting[sdlc_md.norm_id(u)]
                    else "not started") for u in left}
        held_up = (f"wave {k + 1} of {len(every)} waits on "
                   + ", ".join(f"{u} ({stages[sdlc_md.norm_id(u)]})" for u in left)
                   + "; no unit is left to brief now")
        return [_tools_own(held_up, ())
                if all(stages[u] in STEPS + ("not started", "done", "accepted", "in flight")
                       for u in stages) else held_up]
    nxt = fresh[0]
    waiting, held = _load_lines(root)
    if held:
        if agent and sdlc_md.norm_id(unit) in record:
            record[sdlc_md.norm_id(unit)].update(stage="accepted", reviewer=agent)
            _save(root, record)
        return waiting
    brief = run_script(root, "sprint.py", "lane", "brief", "--units", nxt)
    if brief.returncode or not brief.stdout.strip():
        raise _Stop(decision_record(nxt, "builder brief", REFUSAL, brief.returncode,
                                    brief.stdout + brief.stderr,
                                    keep(root, nxt, "builder-brief", brief),
                                    resume=f"sprint.py lane brief --units {nxt}"),
                    brief.returncode)
    path = _prompt(root, f"{sdlc_md.norm_id(nxt)}-build.txt", brief.stdout)
    record[sdlc_md.norm_id(nxt)] = {"unit": nxt, "stage": "build", "run": state.get("run_id"),
                                    "prompt": str(path.relative_to(root))}
    _save(root, record)
    return waiting + [outside_text.said("{nxt}: the next unit's builder prompt:", nxt=nxt), _place(path)]


def step(root: Path | str, after: str, unit: str | None = None,
         cannot_restart: str | None = None, timeout: int | None = None) -> int:
    """Handle one agent's hand-back as one command; the exit status, the last line printed the
    next prompt's path unless the step stopped. At a wave's end, past the orchestrator's
    context budget, it writes the handover (`_handover`); `cannot_restart` names why this
    orchestrator cannot restart, which records the handover as skipped. `timeout` is handed to
    the `lane accept` of a reviewer's hand-back as its per-verifier `--timeout` (US1378)."""
    root = Path(root).resolve()
    after = (after or "").strip()
    try:
        if not _AGENT.fullmatch(after):
            raise _Refused(outside_text.own(
                    "{after} is not an agent id (letters, digits, `_` and `-`)",
                    after=repr(after)))
        state = _open_run(root)
        record = _this_run(state, _load(root))
        wt = _agent_worktree(root, after)
        if wt is None and (stopped := _stopped_landing_of(root, after)):
            # the landing removed the worktree and then stopped: its land record names it
            wt = Path(stopped["paths"][0])
        if wt is None:
            # a fresh agent in a worktree made again under the first agent's name
            wt = _taken_over_worktree(root, after, record)
        lines = (_after_builder(root, after, wt, state, record) if wt is not None
                 else _after_reviewer(root, after, unit, state, record, cannot_restart,
                                      timeout))
    except _Refused as exc:
        outside_text.refused("sprint drive step", "sprint drive step: {exc}", exc=exc, to=sys.stderr)
        return 2
    except _Stop as stop:
        print(stop.record)
        return stop.code
    for line in lines:
        print(line)
    return 0
