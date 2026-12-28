"""`sprint cost --anatomy`: where a session's tokens went, by role and by tool output.

It reads the transcripts the token meter reads (`run_state`): the session's own file and each
subagent's `agent-<id>.jsonl` beside it, a Workflow's agents' among them
(`run_state.subagent_files`), and over a run's window every other session its stamps name
(`run_sessions`), through the meter's own reader, so each message is counted once
at its largest usage record and each component is weighted by `TOKEN_WEIGHTS`, a fixed-weight
comparison unit, not what a token costs: dollars come from the price table.

A subagent's role comes from the run's own records and from nothing else: an agent `sprint lane
return --agent` recorded against a unit is that unit's builder, or its repair when the unit's
first verdict names another agent as the author (the first agent returned for it when no verdict
names one); an agent a recorded verdict names as its reviewer, which is the record `sprint lane
accept` writes, is a reviewer. So is an agent no verdict names whose own transcript records a
review: the harness's `agent-<id>.meta.json` names its `agentType` `sdlc-reviewer`, or its first
prompt carries the sections `critic.py brief` assembles (`spawned_reviewer`). An agent no record
names is `other`. Wording is never read for a role: a prompt that merely sounds like a review's
is not a record.

Each role's spend is also split by the model its messages name (`models` on a role and on the
whole): tokens, priced tokens and US dollars from the price table. A model the table does not
price is named `unpriced` with its tokens, never summed in as $0, and the priced total states
that it excludes them.

A context figure (the first call's, and the average per call) is the prompt a call was billed
for: input + cache write + cache read. It is None, printed `not available`, wherever no per-call
record exists: a harness reading that gives only a session total, a transcript whose usage records
carry no message id, or a role with no calls. It is never 0. The main thread's start context is its
first call's context, which the header names: what the session paid before any tool output.
A subagent whose first call's context exceeds `cost.agent_start_budget` is flagged with its start
and the budget: the first call, not the largest, because the start is what its definition and
brief cost before it did any work. The first call is its transcript's first, whatever the window;
the window decides only which subagents are judged. One whose records give no per-call start is
named `not available`, and the whole check is when none can be judged. The main thread is not
judged against it.

A tool output is costed as its size in characters times the later calls of its own transcript,
each of which re-reads it as context. The transcript records no token count per tool output, so
the size is stated in characters rather than converted at a guessed ratio.

The anatomy is the open run's (`run_window`): only the records timestamped after its `started_at`
count, each message, tool output and later call among them, and a subagent with no call in that
window is not one of its agents. It is the whole session under `--session`, when no run is open,
and when a usage record carries no timestamp, since such a record cannot be placed against the
start and a window that dropped it would understate the run. The header names which, and why.
The start context alone is read over the whole session: it is what the session paid first.

Each role's cache writes are split into growth and re-writes after the cache lifetime
(`_cache_writes`): a call's 5-minute writes are re-written when its gap, from the first usage
record of the call before it in its transcript, is longer than 5 minutes, and its 1-hour writes
when it is longer than 60. A re-write counts the call's whole write, since the transcript cannot
tell its new turn from the prefix written again. Gaps are measured over the whole transcript and
only the calls the window keeps are summed. A role's split is None, printed `not available`, when
any agent in it has a model call's usage record with no readable timestamp or no message id.
"""
from __future__ import annotations

import bisect
import json
import os
import re
from pathlib import Path

from lib import prices, run_state, sdlc_md

ORCHESTRATOR, BUILDER, REVIEWER, REPAIR, OTHER = (
    "orchestrator", "builder", "reviewer", "repair", "other")
ROLES = (ORCHESTRATOR, BUILDER, REVIEWER, REPAIR, OTHER)
TOP_OUTPUTS = 10
NOT_AVAILABLE = "not available"
#: the tool input fields that name what produced an output, the first present one wins
PRODUCER_FIELDS = ("command", "file_path", "notebook_path", "path", "pattern", "url", "query",
                   "description")
PRODUCER_WIDTH = 100
_PLAIN = re.compile(r"[A-Za-z0-9_-]+")
#: a trailing `(<role>)` or `(<role> seat)` group after a space: the group `critic.recorded_seat`
#: reads, here only at the end
_SEAT_SUFFIX = re.compile(r"\s+\(\s*([a-z][a-z0-9-]*)(?:\s+seat)?\s*\)\Z", re.I)
_WRITES = ("cache_write_5m", "cache_write_1h")
GROWTH = "growth"
#: Each cache write kind's lifetime in seconds, and the key its writes after a longer gap are
#: counted under; a write within it is growth.
CACHE_LIFETIMES = {"cache_write_5m": (300, "rewrite_5m"), "cache_write_1h": (3_600, "rewrite_1h")}
CACHE_WRITE_KEYS = (GROWTH, *(key for _life, key in CACHE_LIFETIMES.values()))
START_BUDGET_KEY = "cost.agent_start_budget"
#: The orchestrator's average context a call above which the anatomy flags the run:
#: run six's orchestrator averaged 407k, and a run handed off at each wave boundary
#: starts each wave from a small context.
ORCHESTRATOR_CONTEXT_BUDGET = 150_000
#: The model Claude Code names on a record no model call made, every usage count 0.
SYNTHETIC_MODEL = "<synthetic>"


class AnatomyError(Exception):
    """Why no anatomy can be had. `store` is False when no session transcript was found."""

    def __init__(self, message: str, store: bool = True) -> None:
        super().__init__(message)
        self.store = store


def project_seats(repo_root: Path | str) -> frozenset[str]:
    """The seats `repo_root` resolves, as `sprint lane accept` knows them: the shipped ones and
    every role a card under `sdlc-studio/personas/seats` or `sdlc-studio/personas/amigos`
    declares (`<!-- role: security -->`). critic's reader skips a card that is not valid UTF-8,
    warning once on stderr, and reads the cards beside it, so the anatomy still prints."""
    import critic  # noqa: PLC0415 - sibling; its reader of the project's seat cards
    import persona_resolve  # noqa: PLC0415 - sibling; the shipped seat vocabulary
    declared = [role for role, _ in critic._declared_reviewers(repo_root)]  # noqa: SLF001
    return frozenset((*persona_resolve.seat_roster(repo_root), *declared))


def agent_key(name, seats=None) -> str | None:
    """The agent id `name` carries, with or without its `agent-` prefix and before a trailing
    `(<seat>)` or `(<seat> seat)` group after a space naming a seat in `seats`, the form `sprint
    lane accept` records a reviewer in (`agent-<id> (qa)`); None when what is left is not a plain
    id (letters, digits, `_` and `-`), as `build lane` or `self-review (lock-in)` is not, or is a
    seat name alone (`qa`). `seats` is the shipped seats when None; `project_seats` gives a
    project's own."""
    if seats is None:
        import persona_resolve  # noqa: PLC0415 - sibling; the shipped seat vocabulary
        seats = persona_resolve.SEATS
    s = str(name or "").strip()
    m = _SEAT_SUFFIX.search(s)
    if m and m.group(1).lower() in seats:
        s = s[:m.start()]
    if s.lower() in seats:
        return None
    s = s[len("agent-"):] if s.startswith("agent-") else s
    return s if _PLAIN.fullmatch(s) else None


def agent_roles(state: dict, verdicts: list[dict], seats=None) -> dict[str, str]:
    """`{agent id: role}` from the run's delegated records and the recorded verdicts, whose
    author and reviewer cells are read against `seats` (`agent_key`).

    Per unit, the agents `lane return --agent` recorded, in the order they landed: the one its
    first verdict names as the author is the builder, else the first; every other is a repair.
    An agent a verdict names as its reviewer is a reviewer, whatever else names it."""
    by_unit: dict[str, list[str]] = {}
    for r in run_state.delegated_records(state):
        key = agent_key(r.get("agent")) or agent_key(Path(str(r.get("transcript") or "")).stem)
        unit = sdlc_md.norm_id(str(r.get("unit") or ""))
        if key and unit and key not in by_unit.setdefault(unit, []):
            by_unit[unit].append(key)
    first_author: dict[str, str | None] = {}
    for v in verdicts:
        first_author.setdefault(sdlc_md.norm_id(str(v.get("unit") or "")),
                                agent_key(v.get("author"), seats))
    roles: dict[str, str] = {}
    for unit, agents in by_unit.items():
        named = first_author.get(unit)
        builder = named if named in agents else agents[0]
        for a in agents:
            roles.setdefault(a, BUILDER if a == builder else REPAIR)
    for v in verdicts:
        key = agent_key(v.get("reviewer"), seats)
        if key:
            roles[key] = REVIEWER
    return roles


def _context(parts: dict) -> int:
    return parts["input"] + parts["cache_write_5m"] + parts["cache_write_1h"] + parts["cache_read"]


def _records_of(path: Path, side: str) -> list:
    """One transcript's usage records through the meter's reader (`run_state._file_records`), a
    whole read, so each record keeps its timestamp for the window (`_after`); `_largest` and
    `_aggregate` read a message's repeats once, at its largest. RAISES `AnatomyError` on a
    malformed or unreadable transcript, as the meter refuses one."""
    out: list = []
    try:
        run_state._file_records(path, side, out)
    except run_state._MeterError as exc:
        raise AnatomyError(str(exc)) from exc
    return out


def _whole(reason: str | None) -> dict:
    return {"run_id": None, "since": None, "whole_session": True, "reason": reason}


def run_window(state: dict, session: bool = False) -> dict:
    """The window the anatomy reads: the open run's, every record after its `started_at`, or the
    whole session, with the reason, under `session` (`--session`) or when no run is open (a
    closed run, or none recorded)."""
    if session:
        return _whole("--session names the whole session")
    if (state or {}).get("outcome") == run_state.RUNNING and state.get("started_at"):
        return {"run_id": state.get("run_id"), "since": state["started_at"],
                "whole_session": False, "reason": None}
    return _whole("no run is open")


def _after(readings: list[list], since) -> list[list] | None:
    """Each transcript's records timestamped after `since` (a datetime), as the meter's opening
    reading holds the ones at or before it; None when any record carries no timestamp, which no
    window can place."""
    out = []
    for records in readings:
        kept = []
        for rec in records:
            moment = sdlc_md.parse_iso8601(rec[2]) if rec[2] else None
            if moment is None:
                return None
            if moment > since:
                kept.append(rec)
        out.append(kept)
    return out


def _largest(readings: list[list]) -> dict:
    """`{message id: components}`, each component at its largest over every transcript's records,
    as `run_state._aggregate` reads a message read on more than one transcript."""
    largest: dict = {}
    for records in readings:
        for _side, msg_id, _at, parts, _model in records:
            if msg_id is not None:
                held = largest.get(msg_id)
                largest[msg_id] = parts if held is None else {
                    c: max(held[c], parts[c]) for c in run_state.TOKEN_COMPONENTS}
    return largest


def _usage_of(path: Path, records: list, seen: set,
              largest: dict) -> tuple[dict, list[int] | None, dict, dict, int]:
    """`(components, contexts, booked, by_model, copies)` of one transcript's `records`: its components once per
    message at the message's largest usage over every transcript (`largest`, then `_aggregate`),
    each call's context in the order the calls first appear, None when a usage record carries no
    message id, and `{message id: components}` of the calls booked here. A message id already
    read on an earlier transcript stays booked there, at that largest usage, as the meter books
    it to the side it was first read on. `by_model` is the components split by the model each
    message names (`run_state.BY_MODEL`), {} when the transcript adds nothing. `copies` counts
    the calls an earlier transcript holds (`run_state.copied_calls`), a record with no usage
    being no call."""
    copies = run_state.copied_calls((rec[1] for rec in records), seen)
    kept = [(side, msg_id, at, parts if msg_id is None else largest[msg_id], model)
            for side, msg_id, at, parts, model in records if msg_id not in copies]
    booked = {rec[1]: rec[3] for rec in kept if rec[1] is not None}
    calls: dict = {}
    for _side, msg_id, _at, parts, model in kept:
        if msg_id is not None:
            # the collapse leaves a repeat only for a last line still being written
            held = calls.get((msg_id, model))
            calls[(msg_id, model)] = parts if held is None else {
                c: max(held[c], parts[c]) for c in run_state.TOKEN_COMPONENTS}
    try:
        agg = run_state._aggregate({"source": path, "records": kept, "files": 0,
                                    "note": None}) if kept else None
    except run_state._MeterError:
        agg = None  # no usage, or none that counts: the transcript adds nothing
    comps = dict(agg["components"]) if agg else run_state._zero()
    per_call = all(rec[1] is not None for rec in kept)
    return (comps, ([_context(p) for p in calls.values()] if per_call else None), booked,
            dict(agg[run_state.BY_MODEL]) if agg else {},
            len({rec[1] for rec in records if rec[1] in copies and any(rec[3].values())}))


def _cache_writes(every: list, booked: dict) -> dict | None:
    """`{"growth", "rewrite_5m", "rewrite_1h"}` of the calls `booked` (`_usage_of`), each kind's
    write a re-write when the call's gap is longer than that kind's lifetime (`CACHE_LIFETIMES`),
    else growth. A call's gap runs from the first usage record of the call before it to its own
    first, in file order over `every`, the transcript's whole records whatever the window; the
    first call has none, and a gap below 0 is within either lifetime. Every call of the
    transcript ends a gap, one booked to an earlier transcript too, and a call is timed on the
    transcript it is booked to; a synthetic record (`SYNTHETIC_MODEL`) is no call and ends none.
    None when a call's usage record in `every` carries no message id or no timestamp
    `sdlc_md.parse_iso8601` reads, as then no gap can be measured."""
    gaps: dict = {}
    prev = None
    for _side, msg_id, at, _parts, model in every:
        if model == SYNTHETIC_MODEL:
            continue
        moment = sdlc_md.parse_iso8601(at)  # None for a stamp missing, empty or not ISO-8601
        if msg_id is None or moment is None:
            return None
        if msg_id not in gaps:
            gaps[msg_id] = None if prev is None else (moment - prev).total_seconds()
            prev = moment
    out = dict.fromkeys(CACHE_WRITE_KEYS, 0)
    for msg_id, parts in booked.items():
        gap = gaps.get(msg_id)  # a synthetic call has none, and writes nothing
        for kind, (life, key) in CACHE_LIFETIMES.items():
            out[key if gap is not None and gap > life else GROWTH] += parts[kind]
    return out


def _producer(block: dict) -> str:
    """What a tool call ran or read: its tool's name and the first `PRODUCER_FIELDS` input."""
    name = str(block.get("name") or "tool")
    inp = block.get("input") if isinstance(block.get("input"), dict) else {}
    value = next((inp[f] for f in PRODUCER_FIELDS if isinstance(inp.get(f), str) and inp[f]), "")
    text = f"{name}: {' '.join(value.split())}" if value else name
    return text if len(text) <= PRODUCER_WIDTH else text[:PRODUCER_WIDTH - 3] + "..."


def _size(content) -> int:
    """A tool result's size in characters: its text, or the text of its text blocks."""
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(len(b["text"]) for b in content
                   if isinstance(b, dict) and isinstance(b.get("text"), str))
    return 0


def _outputs_of(path: Path, role: str, agent: str, since=None, until=None) -> list[dict]:
    """Every tool output of one transcript, each with the later calls of that transcript; given
    `since` (a datetime), only the records timestamped after it, a record with none outside,
    and given `until` with it, none timestamped after that."""
    producers: dict[str, str] = {}
    call_lines: list[int] = []
    ids: set = set()
    results: list[tuple[int, str, int]] = []
    try:
        with path.open(encoding="utf-8") as fh:
            for n, line in enumerate(fh):
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                msg = rec.get("message") if isinstance(rec, dict) else None
                if not isinstance(msg, dict):
                    continue
                if since is not None:
                    at = rec.get("timestamp")
                    moment = sdlc_md.parse_iso8601(at) if isinstance(at, str) else None
                    if moment is None or moment <= since or (until and moment > until):
                        continue
                if isinstance(msg.get("usage") or rec.get("usage"), dict):
                    msg_id = msg.get("id")
                    if not (isinstance(msg_id, str) and msg_id) or msg_id not in ids:
                        call_lines.append(n)
                        ids.add(msg_id)
                blocks = msg.get("content")
                for b in blocks if isinstance(blocks, list) else []:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "tool_use" and isinstance(b.get("id"), str):
                        producers[b["id"]] = _producer(b)
                    elif b.get("type") == "tool_result":
                        results.append((n, str(b.get("tool_use_id") or ""), _size(b.get("content"))))
    except (OSError, UnicodeDecodeError) as exc:
        raise AnatomyError(f"transcript {path} unreadable ({type(exc).__name__}: {exc})") from exc
    out = []
    for n, tid, size in results:
        later = len(call_lines) - bisect.bisect_right(call_lines, n)
        out.append({"producer": producers.get(tid, "tool (its call is not in the transcript)"),
                    "size": size, "later_calls": later, "cost": size * later,
                    "role": role, "agent": agent})
    return out


#: What a review's agent type is called in the harness's own record of it, and the sections
#: `critic.py brief` assembles that no other prompt carries.
REVIEWER_AGENT_TYPE = "sdlc-reviewer"
BRIEF_MARKS = ("--- VERIFY COMMAND (run it from the repo root", "VERDICT: APPROVE or REJECT")
UNPRICED = "unpriced"


def _first_prompt(path: Path) -> str:
    """The text of the first user record of the transcript `path`, "" when it has none or cannot
    be read; only the lines up to it are read."""
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                msg = rec.get("message") if isinstance(rec, dict) else None
                if not (isinstance(msg, dict) and msg.get("role") == "user"):
                    continue
                content = msg.get("content")
                if isinstance(content, list):
                    content = "\n".join(str(b.get("text") or "") for b in content
                                        if isinstance(b, dict))
                if isinstance(content, str):
                    return content
    except OSError:
        return ""
    return ""


def spawned_reviewer(path: Path) -> bool:
    """Did the agent whose transcript is `path` run a review? True when the harness's
    `<transcript>.meta.json` names its `agentType` `sdlc-reviewer`, or its first prompt carries
    every section `critic.py brief` assembles (`BRIEF_MARKS`). Neither reads wording."""
    try:
        meta = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8"))
        if isinstance(meta, dict) and meta.get("agentType") == REVIEWER_AGENT_TYPE:
            return True
    except (OSError, ValueError):
        pass
    prompt = _first_prompt(path)
    return all(mark in prompt for mark in BRIEF_MARKS)


def _row(role: str) -> dict:
    return {"role": role, "agents": 0, "agent_ids": [], "calls": 0,
            "components": run_state._zero(), "contexts": [], "firsts": [], "per_call": True,
            "cache_writes": dict.fromkeys(CACHE_WRITE_KEYS, 0), "by_model": {}}


def _add_models(into: dict, by_model: dict | None) -> None:
    """Sum the per-model split `by_model` into `into`."""
    for model, comps in (by_model or {}).items():
        held = into.setdefault(model, run_state._zero())
        for c in run_state.TOKEN_COMPONENTS:
            held[c] += int((comps or {}).get(c) or 0)


def model_rows(by_model: dict, table) -> list[dict]:
    """`by_model` as rows, one per model holding tokens, in model order: `{model, tokens,
    components, priced, usd, unpriced}`. `tokens` is every component, cache reads among them;
    `priced` is the input-equivalent figure `TOKEN_WEIGHTS` gives; `usd` is the price table's
    dollar figure, None with `unpriced` naming why when `table` does not price the model (or is
    None). A model with no tokens has no row; a model and its long-context id are one row."""
    split = (run_state._priced_split(by_model, table)  # noqa: SLF001
             if table is not None else by_model)
    out = []
    for model in sorted(split):
        comps = split[model]
        tokens = sum(int(comps.get(c) or 0) for c in run_state.TOKEN_COMPONENTS)
        if not tokens:
            continue
        got = run_state.usd({model: comps}, table) if table is not None else None
        if got is not None and got["usd"] is not None:
            usd, why = got["usd"], None
        else:
            usd = None
            why = (got["unpriced"][0]["reason"] if got and got["unpriced"] else
                   "the price table could not be read" if got is None else got["reason"])
        name = (model.split(prices.LONG_CONTEXT_ID)[0] or "no model named")
        held = next((r for r in out if r["model"] == name), None)
        if held is None:
            out.append({"model": name, "tokens": tokens, "components": dict(comps),
                        "priced": run_state.price(comps), "usd": usd, "unpriced": why})
            continue
        # a long-context request is the same model at another rate: one row, the dollars summed
        for c in run_state.TOKEN_COMPONENTS:
            held["components"][c] += int(comps.get(c) or 0)
        held["tokens"] += tokens
        held["priced"] = run_state.price(held["components"])
        held["usd"] = None if held["usd"] is None or usd is None else held["usd"] + usd
        held["unpriced"] = held["unpriced"] or why
    return out


def _model_total(models: list[dict]) -> dict:
    """The priced total over `models` (`model_rows`): `{usd, unpriced_tokens, unpriced,
    excludes}`. `usd` sums the models the table prices, None when none is; `excludes` is the
    sentence saying which tokens it leaves out, None when it leaves none."""
    gone = [m for m in models if m["usd"] is None]
    priced = [m["usd"] for m in models if m["usd"] is not None]
    tokens = sum(m["tokens"] for m in gone)
    text = None
    if gone:
        text = (f"the priced total excludes {tokens:,} tokens of unpriced model(s) "
                + ", ".join(f"{m['model']} ({m['tokens']:,})" for m in gone))
    return {"usd": sum(priced) if priced else None, "unpriced_tokens": tokens,
            "unpriced": [m["model"] for m in gone], "excludes": text}


def _role_usd(models: list[dict]) -> float | None:
    """A role's dollars from the price table: its priced models' dollars summed, None when it
    has no model the table prices (a model it does not price is never summed in as $0)."""
    got = [m["usd"] for m in models if m["usd"] is not None]
    return sum(got) if got else None


def _finish(rows: dict, table=None) -> list[dict]:
    """The rows as the anatomy reports them: priced, shared, split and their contexts."""
    weights = run_state.TOKEN_WEIGHTS
    priced = {r: run_state.price(row["components"]) for r, row in rows.items()}
    whole = sum(priced.values())
    out = []
    for role in [*(r for r in ROLES if r in rows), *(r for r in rows if r not in ROLES)]:
        row = rows[role]
        comps = row["components"]
        weighed = {c: comps[c] * weights[c] for c in run_state.TOKEN_COMPONENTS}
        spend = sum(weighed.values())
        models = model_rows(row["by_model"], table)
        per_call = row["per_call"] and bool(row["contexts"])
        out.append({
            "role": role, "agents": row["agents"], "agent_ids": row["agent_ids"],
            "calls": row["calls"] if row["per_call"] else None,
            "priced": priced[role], "share": priced[role] / whole if whole else None,
            "components": comps, "cache_writes": row["cache_writes"],
            "models": models, "usd": _role_usd(models),
            "split": ({"cache_read": weighed["cache_read"] / spend,
                       "cache_write": sum(weighed[c] for c in _WRITES) / spend,
                       "output": weighed["output"] / spend}
                      if spend and role != DIFFERENCE else None),
            "first_context": sum(row["firsts"]) / len(row["firsts"]) if per_call else None,
            "avg_context": sum(row["contexts"]) / len(row["contexts"]) if per_call else None})
    return out


def _orchestrator_budget(finished: list[dict]) -> dict:
    """The orchestrator row's average context a call against `ORCHESTRATOR_CONTEXT_BUDGET`:
    over it True, at or under it False, and None when the row has no per-call average, which
    is neither."""
    avg = next(r["avg_context"] for r in finished if r["role"] == ORCHESTRATOR)
    return {"orchestrator_context_budget": ORCHESTRATOR_CONTEXT_BUDGET,
            "orchestrator_over_context_budget":
                None if avg is None else avg > ORCHESTRATOR_CONTEXT_BUDGET}


def session_context(repo_root, transcripts_dir=None, env=None) -> dict:
    """The current session's size, as the sprint entry checks it: `{"context",
    "source", "reason"}`, `context` the newest call's context (input + cache write + cache read)
    in the transcript the meter reads (`run_state.resolve_session`: `transcripts_dir`, else
    `run_state.TRANSCRIPTS_ENV`, else the live session's), at its largest usage
    record. Claude Code's synthetic records (model `SYNTHETIC_MODEL`, every usage count 0, as
    "No response requested." or a spend-limit notice) are no call and are skipped, so the newest
    call is the newest real one. `context` is None with the `reason` when no size can be read:
    the meter chose a harness other than Claude Code (`token_meters.select`), no transcript is
    there, it cannot be read or holds no usage record but synthetic ones, or its newest real
    usage record carries no message id."""
    import types  # noqa: PLC0415 - only the harness choice needs it

    from lib import token_meters  # noqa: PLC0415 - only the session size reads the choice
    env = os.environ if env is None else env
    claude = types.SimpleNamespace(
        store=lambda root, e: run_state._claude_store(root, transcripts_dir, e))
    chosen = token_meters.select(repo_root, claude, env)
    harness = chosen.get(token_meters.HARNESS)
    if harness != token_meters.CLAUDE:
        return {"context": None, "source": None, "reason": chosen.get("reason") or (
            f"the token meter reads {harness} ({chosen.get('selected_by')}), whose store "
            f"gives no per-call context")}
    main, _folder, why = run_state.resolve_session(repo_root, transcripts_dir, env)
    if main is None:
        return {"context": None, "source": None, "reason": why}
    try:
        records = [rec for rec in _records_of(main, "main") if rec[4] != SYNTHETIC_MODEL]
    except AnatomyError as exc:
        return {"context": None, "source": str(main), "reason": str(exc)}
    if not records:
        return {"context": None, "source": str(main),
                "reason": f"transcript {main.name} carries no usage record of a model call"}
    newest = records[-1][1]
    if newest is None:
        return {"context": None, "source": str(main),
                "reason": f"the newest real usage record in {main.name} carries no message id, so "
                          f"it gives no per-call context"}
    return {"context": _context(_largest([records])[newest]), "source": str(main),
            "reason": None}


def start_budget(repo_root) -> int | None:
    """`cost.agent_start_budget` as a whole number of tokens, or None when it is off, unset or
    not one, which flags no agent."""
    import config  # noqa: PLC0415 - sibling script; only the start budget reads the config
    raw = config.get(repo_root, START_BUDGET_KEY)
    return raw if isinstance(raw, int) and not isinstance(raw, bool) and raw > 0 else None


ORCHESTRATOR_BUDGET_KEY = "sprint.orchestrator_context_budget"


def _configured_budget(repo_root):
    import config  # noqa: PLC0415 - sibling script; only the handover budget reads the config
    return config.get(repo_root, ORCHESTRATOR_BUDGET_KEY)


def orchestrator_budget(repo_root) -> int:
    """`sprint.orchestrator_context_budget` as a whole number of tokens: the context past which
    the run hands over at its next wave boundary. Unset, `off` or not a positive whole number
    reads as `ORCHESTRATOR_CONTEXT_BUDGET`, the figure the anatomy flags against."""
    raw = _configured_budget(repo_root)
    return (raw if isinstance(raw, int) and not isinstance(raw, bool) and raw > 0
            else ORCHESTRATOR_CONTEXT_BUDGET)


#: The sections `sprint lane brief` prints that no other prompt carries, and the one a repair's
#: brief adds.
LANE_BRIEF_MARKS = ("Obligations on this lane:", "Hand in, under ")
REPAIR_MARK = "--- REPAIR: what this repair of "


def spawned_lane_role(path: Path) -> str | None:
    """The role a lane agent was briefed for, read from its first prompt: `repair` when it
    carries `lane brief`'s repair section, `builder` when it carries every section of the lane
    brief, else None. Read for a subagent no delegated record names, as a hand-spawned
    general-purpose agent landed with `lane land` has none; wording is never read."""
    prompt = _first_prompt(path)
    if not all(mark in prompt for mark in LANE_BRIEF_MARKS):
        return None
    return REPAIR if REPAIR_MARK in prompt else BUILDER


#: The role of a run's lost spend: records a transcript no longer holds that a reading counted.
CARRIED = "carried forward"
#: The role, before the session's name, of a session whose transcript is gone: the figure its
#: stamps recorded.
GONE = "gone"
#: The role of what the run's total holds less what every other row does, which may be below 0.
DIFFERENCE = "difference"


def run_sessions(state: dict, current: Path) -> tuple[list[tuple[Path, object]], list[str]]:
    """The Claude sessions `state`'s stamps name besides `current`, as `(others, gone)`:
    `others` holds `(transcript, until)` per session, `until` the moment its newest reading
    ran to (None when no reading records one), and `gone` the id of each session none of
    whose named paths is a file. One session named by two paths is one (`session_key`)."""
    named: dict[str, list[dict]] = {}
    for s in state.get(run_state.TOKEN_STAMPS) or []:
        if (isinstance(s, dict) and run_state.harness_of(s) == run_state.CLAUDE
                and str(s.get("source") or "").endswith(".jsonl")):
            named.setdefault(run_state.session_key(s["source"]), []).append(s)
    named.pop(run_state.session_key(str(current)), None)
    others, gone = [], []
    for name, rows in named.items():
        path = next((Path(str(r["source"])) for r in reversed(rows)
                     if Path(str(r["source"])).is_file()), None)
        if path is None:
            gone.append(Path(name).stem)
            continue
        times = [t for r in rows if (t := run_state._reading_time(r)) is not None]  # noqa: SLF001
        others.append((path.resolve(), max(times, default=None)))
    return others, gone


def _unread_row(role: str, comps: dict, by_model: dict) -> dict:
    """A row of spend no transcript gives a role, its calls and contexts not available."""
    row = _row(role)
    row.update(components=comps, per_call=False, cache_writes=None, by_model=by_model)
    return row


def _less(whole: dict, part: dict) -> dict:
    return {c: int((whole or {}).get(c) or 0) - int((part or {}).get(c) or 0)
            for c in run_state.TOKEN_COMPONENTS}


def _reconcile(total: dict, rows: dict, read: dict, gone: list[str]) -> list[str]:
    """Add to `rows` what makes them sum to the run's total (`run_token_total`): a `GONE` row
    for each of the `gone` sessions the total counts, the `CARRIED` row for what the total
    holds of a session whose transcript is short of it, and the `DIFFERENCE` row for the rest.
    `read` holds, per session key, the `(components, by_model)` its transcripts gave. Returns
    the names of the gone sessions given a row; nothing is added when the total is unpriced, or
    when the run's stamps measured no spend at all, which is no total to sum to."""
    if not any((total.get("components") or {}).values()):
        return []
    lost, lost_models, recorded = run_state._zero(), {}, []  # noqa: SLF001
    for share in total.get("shares") or []:
        key = run_state.session_key(share["session"])
        name = Path(key).stem
        harness = share.get(run_state.HARNESS)
        if harness:  # no transcript here is another harness's: its spend is named as its own
            role = f"harness {harness}"
            row = rows.setdefault(role, _unread_row(role, run_state._zero(), {}))  # noqa: SLF001
            for c in run_state.TOKEN_COMPONENTS:
                row["components"][c] += share["components"][c]
            _add_models(row["by_model"], share[run_state.BY_MODEL])
        elif name in gone:
            role = f"{GONE} {name}"
            rows[role] = _unread_row(role, dict(share["components"]),
                                     dict(share[run_state.BY_MODEL]))
            recorded.append(name)
        elif share["lost"]:
            comps, by_model = read.get(key) or ({}, {})
            for c, n in _less(share["components"], comps).items():
                lost[c] += max(0, n)
            _add_models(lost_models, {
                m: {c: max(0, n) for c, n in _less(parts, by_model.get(m)).items()}
                for m, parts in share[run_state.BY_MODEL].items()})
    if any(lost.values()):
        rows[CARRIED] = _unread_row(CARRIED, lost, lost_models)
    held = run_state._zero()  # noqa: SLF001
    for row in rows.values():
        for c in run_state.TOKEN_COMPONENTS:
            held[c] += row["components"][c]
    rest = _less(total["components"], held)
    if any(rest.values()):
        # no model split: a part below 0 has no price to be given
        rows[DIFFERENCE] = _unread_row(DIFFERENCE, rest, {})
    return recorded


def build(main: Path, subagents: list[Path], roles: dict[str, str],
          window: dict | None = None, budget: int | None = None, table=None,
          others: list | None = None, total_of=None, gone: list | None = None) -> dict:
    """The anatomy of the session whose transcript is `main`, its subagents' transcripts
    `subagents`, each subagent's role read from `roles` (`agent_roles`) and `other` when absent,
    over `window` (`run_window`; the whole session when None). Each subagent the window counts
    (one with a call inside it) whose start, the context of its transcript's first call whatever
    the window, exceeds `budget` (`start_budget`) is named in `over_start_budget`, and each whose
    records give no per-call start in `start_not_available`; `over_start_budget` is None with no
    budget, or when no subagent the window counts can be judged. Each role's `cache_writes` sums
    its agents' splits (`_cache_writes`), None when any one of them is None. RAISES
    `AnatomyError` on a transcript the meter would refuse. A subagent no record in `roles` names
    is a reviewer when its own transcript records a review (`spawned_reviewer`), a builder or
    repair when its first prompt is a lane brief (`spawned_lane_role`), else `other`.
    `table` (`run_state.price_table`) prices each role's models; without one every model is
    unpriced.

    `others` holds `(transcript, subagent transcripts, until)` for each of the run's other
    sessions (`run_sessions`), read beside `main` over the same window and up to `until`; a
    message two sessions hold is counted once. `total_of`, called for a run window, gives the
    run's `run_token_total`, and the rows are made to sum to it (`_reconcile`, which `gone`,
    the sessions with no transcript, is for)."""
    rows = {r: _row(r) for r in ROLES}
    seen: set = set()
    over: list[dict] | None = [] if budget is not None else None
    outputs: list[dict] = []
    sources = [(main, "main")] + [(f, "subagents") for f in subagents]
    cuts = [None] * len(sources)
    for other, files, until in others or []:
        added = [(other, "main")] + [(f, "subagents") for f in files]
        sources += added
        cuts += [until] * len(added)
    window, since = dict(window or _whole(None)), None
    # read before any transcript, and the current session no further than this reading did: what
    # is written while the anatomy is built is then in neither
    held = (total_of() if total_of is not None and window["since"] is not None
            and sdlc_md.parse_iso8601(window["since"]) is not None else {})
    whole = [_records_of(path, side) for path, side in sources]
    # each transcript's first call, whatever the window: in the order the calls first appear
    largest_whole = _largest(whole)
    starts = [_usage_of(path, records, set(), largest_whole)[1]
              for (path, _side), records in zip(sources, whole)]
    start = starts[0][0] if starts[0] else None
    unjudged: list[dict] = []
    judged = 0
    readings = whole
    if window["since"] is not None:
        since = sdlc_md.parse_iso8601(window["since"])
        cut = _after(whole, since) if since is not None else None
        if cut is None:
            why = ("a usage record carries no timestamp" if since is not None
                   else f"its start {window['since']!r} does not parse")
            window, since = _whole(f"the open run {window['run_id']}'s window cannot be applied: "
                                   f"{why}"), None
        else:
            readings = [records if until is None else
                        [r for r in records if sdlc_md.parse_iso8601(r[2]) <= until]
                        for records, until in zip(cut, cuts)]
    if window["since"] is None:  # a whole session is the current one alone
        keep = 1 + len(subagents)
        sources, readings, whole = sources[:keep], readings[:keep], whole[:keep]
        starts, cuts = starts[:keep], cuts[:keep]
    stop = (sdlc_md.parse_iso8601(held[run_state.READ_AT])
            if since is not None and held.get(run_state.READ_AT) else None)
    if stop is not None:
        for i in range(1 + len(subagents)):
            readings[i] = [r for r in readings[i] if sdlc_md.parse_iso8601(r[2]) <= stop]
            cuts[i] = stop
    largest = _largest(readings)
    read: dict = {}  # per session, what its transcripts gave
    session = ""
    copied = 0
    for (path, side), records, firsts, every, until in zip(sources, readings, starts, whole,
                                                           cuts):
        if side == "main":  # each session's transcript is followed by its subagents'
            session = run_state.session_key(str(path))   # set before a transcript is passed over
        if since is not None and (side == "subagents" or path != main) and not records:
            continue  # no call in the run's window: not one of its agents
        key = agent_key(path.stem) if side == "subagents" else None
        role = ORCHESTRATOR if side == "main" else roles.get(key or "", OTHER)
        if role == OTHER and side == "subagents" and spawned_reviewer(path):
            role = REVIEWER
        if role == OTHER and side == "subagents":
            role = spawned_lane_role(path) or OTHER
        agent = ("session" if path == main else path.stem)
        comps, contexts, booked, by_model, copies = _usage_of(path, records, seen, largest)
        copied += copies
        writes = _cache_writes(every, booked)
        if side == "subagents" and over is not None:
            if not firsts:  # no message id, or no call: neither flagged nor cleared
                unjudged.append({"agent": agent, "role": role, "reason": (
                    "a usage record carries no message id" if firsts is None
                    else "its transcript carries no call")})
            else:
                judged += 1
                if firsts[0] > budget:
                    over.append({"agent": agent, "role": role, "start": firsts[0]})
        kept = read.setdefault(session, (run_state._zero(), {}))  # noqa: SLF001
        for c in run_state.TOKEN_COMPONENTS:
            kept[0][c] += comps[c]
        _add_models(kept[1], by_model)
        row = rows[role]
        row["agents"] += 1
        row["agent_ids"].append(agent)
        _add_models(row["by_model"], by_model)
        for c in run_state.TOKEN_COMPONENTS:
            row["components"][c] += comps[c]
        if writes is None:
            row["cache_writes"] = None
        elif row["cache_writes"] is not None:
            for k in CACHE_WRITE_KEYS:
                row["cache_writes"][k] += writes[k]
        if contexts is None:
            row["per_call"] = False
        else:
            row["calls"] += len(contexts)
            row["contexts"].extend(contexts)
            row["firsts"].extend(contexts[:1])
        outputs.extend(_outputs_of(path, role, agent, since, until))
    outputs.sort(key=lambda o: (-o["cost"], -o["size"]))
    if since is None:  # a window that could not be applied reads no run to reconcile to
        held = {}
    recorded = _reconcile(held, rows, read, gone or [])
    total = run_state._zero()
    for row in rows.values():
        for c in run_state.TOKEN_COMPONENTS:
            total[c] += row["components"][c]
    finished = _finish(rows, table)
    if over is not None and unjudged and not judged:
        over = None  # no subagent the window counts gives a start: the check cannot be read
    return {"source": str(main), "subagent_files": len(subagents), "start_context": start,
            "start_budget": budget, "over_start_budget": over,
            "start_not_available": unjudged if budget is not None else None, "window": window,
            "roles": finished, "total": _total(finished, total), "floor": held.get("floor"),
            "recorded_sessions": recorded, "copies_left_out": copied,
            **_models_of(rows, table),
            **_orchestrator_budget(finished), "outputs": outputs[:TOP_OUTPUTS], "note": None}


def _models_of(rows: dict, table) -> dict:
    """`{"models", "model_total"}` over every role's models: each model's row (`model_rows`) and
    the priced total with what it excludes (`_model_total`)."""
    whole: dict = {}
    for row in rows.values():
        _add_models(whole, row["by_model"])
    models = model_rows(whole, table)
    return {"models": models, "model_total": _model_total(models)}


def _total(finished: list[dict], comps: dict) -> dict:
    calls = [r["calls"] for r in finished]
    agents = [r["agents"] for r in finished]
    return {"agents": None if None in agents else sum(agents),
            "calls": None if None in calls else sum(calls),
            "priced": run_state.price(comps), "components": comps}


def from_reading(reading: dict, table=None) -> dict:
    """The anatomy a harness reading with no per-call records gives: its whole under `other`, no
    role attributed and every count, context and cache-write split not available, never 0."""
    comps = {c: int((reading.get("components") or {}).get(c) or 0)
             for c in run_state.TOKEN_COMPONENTS}
    rows = {r: _row(r) for r in ROLES}
    rows[OTHER]["components"] = dict(comps)
    split = reading.get(run_state.BY_MODEL)
    _add_models(rows[OTHER]["by_model"], split if isinstance(split, dict) and split else
                {reading.get("model") or "": comps})
    finished = _finish(rows, table)
    for row in finished:
        row["calls"] = row["cache_writes"] = None
        if row["role"] != OTHER:
            row.update(agents=None, priced=None, share=None, split=None)
        else:
            row["agents"] = None
            if isinstance(reading.get("priced"), int):
                row["priced"] = reading["priced"]
    harness = reading.get("harness") or "harness"
    return {"source": harness, "subagent_files": None, "start_context": None,
            "start_budget": None, "over_start_budget": None, "start_not_available": None,
            "start_check": "no per-call record exists",
            "window": _whole(f"the {harness} reading is one session total, which no window "
                             f"divides"), "roles": finished,
            "total": _total(finished, comps) | {"priced": finished[-1]["priced"]},
            **_models_of(rows, table), **_orchestrator_budget(finished), "outputs": [],
            "note": f"the {harness} reading is one session total with no per-call records, so no "
                    f"role is attributed: it is counted under other"}


def anatomy(repo_root: Path | str, transcripts_dir: Path | str | None = None,
            env=None, session: bool = False) -> dict:
    """The anatomy of the CURRENT session, from the transcript the meter reads
    (`run_state.resolve_session`: `transcripts_dir`, else `run_state.TRANSCRIPTS_ENV`, else the
    live session's, wherever the store files it), and of every other session the open run's
    stamps name (`run_sessions`), over the open run's window (`run_window`; the current
    session whole under `session`), with roles from the open run's records and the recorded
    verdicts. `other_sessions` names the other transcripts read, `missing_sessions` each named
    one that is gone, and `recorded_sessions` those of them the run's total counts, which have
    a row of their own; the rest are left out. RAISES `AnatomyError`, `store` False when no
    current session transcript is found."""
    import critic  # noqa: PLC0415 - sibling script; only the roles need its verdict reader
    env = os.environ if env is None else env
    main, _folder, why = run_state.resolve_session(repo_root, transcripts_dir, env)
    if main is None:
        raise AnatomyError(why, store=False)
    folder = main.parent / main.stem / run_state.SUBAGENTS_DIR
    files = run_state.subagent_files(folder)
    state = run_state.read(repo_root)
    roles = agent_roles(state, critic.read_verdicts(repo_root), project_seats(repo_root))
    window = run_window(state, session)
    found, gone = run_sessions(state, main) if not window["whole_session"] else ([], [])
    others = [(path, run_state.subagent_files(path.parent / path.stem / run_state.SUBAGENTS_DIR),
               until) for path, until in found]

    def total_of() -> dict:
        """The run's total with the current session read now, held and not written."""
        probe = dict(state)
        stamp = run_state._stamp(repo_root, "cost", transcripts_dir)  # noqa: SLF001
        if stamp:
            run_state._append_stamp(probe, stamp,  # noqa: SLF001
                                    run_state._rederivations(state, stamp))  # noqa: SLF001
        return {**run_state.run_token_total(probe),
                run_state.READ_AT: (stamp or {}).get(run_state.READ_AT)}

    got = build(main, files, roles, window=window, budget=start_budget(repo_root),
                table=run_state.price_table(repo_root)[0], others=others, total_of=total_of,
                gone=gone)
    return {**got, "other_sessions": [str(path) for path, _f, _u in others],
            "missing_sessions": gone}


def closing_reading(repo_root: Path | str, transcripts_dir: Path | str | None = None) -> dict:
    """`run_state.read_cost_roles`' reading with each role's `models` and the whole's `models`
    and `model_total` kept beside it, which is what the close records and the sprint report
    states of spend by role and model. Never raises: `{"reason"}` when the anatomy cannot be
    had."""
    try:
        got = anatomy(repo_root, transcripts_dir)
    except Exception as exc:  # noqa: BLE001 - AnatomyError, or a reader that cannot load
        return {"reason": f"the spend by role could not be read: {exc}"}
    t = got.get("total") or {}
    keys = (*run_state._ROLE_KEYS, "models")  # noqa: SLF001
    return {"source": Path(str(got.get("source"))).stem,
            "subagent_files": got.get("subagent_files"),
            "roles": [{k: r.get(k) for k in keys} for r in got.get("roles") or []],
            "total": {k: t.get(k) for k in ("agents", "calls", "priced")},
            **run_state.other_sessions(got),
            "models": got.get("models") or [], "model_total": got.get("model_total") or {}}


def _cell(value, kind: str = "int") -> str:
    if value is None:
        return NOT_AVAILABLE
    if kind == "pct":
        return f"{100 * value:.1f}%"
    return f"{round(value):,}"


def _window_text(window: dict) -> str:
    if not window["whole_session"]:
        return (f"the open run {window['run_id']}, the records after its start "
                f"{window['since']}; --session reads the whole session")
    return "the whole session" + (f" ({window['reason']})" if window["reason"] else "")


def _orchestrator_line(got: dict) -> str:
    """The line under the role table judging the orchestrator's average context a call. Its
    first word is never a role name, so a reader that takes each line opening with one as a
    table row does not take this line for the orchestrator's."""
    budget = got.get("orchestrator_context_budget") or ORCHESTRATOR_CONTEXT_BUDGET
    over = got.get("orchestrator_over_context_budget")
    avg = next((r["avg_context"] for r in got["roles"] if r["role"] == ORCHESTRATOR), None)
    if over is None or avg is None:
        return (f"  Context check: the orchestrator's average context against {budget:,} tokens "
                f"a call is {NOT_AVAILABLE} (no per-call record)")
    if not over:
        return (f"  Context check: the orchestrator averaged {_cell(avg)} tokens of context a "
                f"call, within {budget:,}")
    return (f"  Context check: the orchestrator averaged {_cell(avg)} tokens of context a call, "
            f"over the {budget:,} "
            f"budget: hand off at each wave boundary with `sprint.py handoff` and resume each "
            f"wave in a fresh session with `sprint.py resume`")


def _cache_writes_lines(got: dict) -> list[str]:
    """The block under the role table giving each role's cache-write split. Each role's line
    opens with its role and a colon, so a reader taking a line whose first word is a role name
    for a table row does not take one of these for the table's."""
    lines = ["Cache writes by role, in tokens: growth is written within its kind's lifetime (5 "
             "minutes, or 1 hour) of the call before it in its transcript; a re-write follows a "
             "longer gap and counts the call's whole write, so it overstates by one turn; a role "
             "is not available when any agent in it has a model call's usage record with no "
             "readable timestamp or no message id:"]
    for row in got["roles"]:
        w = row["cache_writes"]
        lines.append(f"  {row['role']}: " + (NOT_AVAILABLE if w is None else (
            f"{_cell(w[GROWTH])} growth, {_cell(w['rewrite_5m'])} re-written after 5-minute "
            f"expiry, {_cell(w['rewrite_1h'])} re-written after 1-hour expiry")))
    return lines


def _usd(value) -> str:
    return NOT_AVAILABLE if value is None else f"${value:,.2f}"


#: The mark a dollars cell carries when it sums some of its models and leaves out one the price
#: table does not price: the figure is the priced part, a lower bound, never the whole.
PARTIAL_MARK = "+"


def _partial(row: dict) -> bool:
    """Does a role's dollars leave out a model the price table does not price?"""
    return any(m["usd"] is None for m in row.get("models") or [])


def _usd_cell(value, partial: bool) -> str:
    """A dollars cell: `NOT_AVAILABLE` when nothing is priced, else the figure, marked
    `PARTIAL_MARK` when it is the priced part of a spend that holds an unpriced model."""
    return _usd(value) + (PARTIAL_MARK if value is not None and partial else "")


def _total_usd(roles: list[dict]) -> tuple[float | None, bool]:
    """The total row's dollars: every role's priced dollars summed, None when no role has any,
    and whether that sum is partial (a role holds a model the price table does not price)."""
    got = [r["usd"] for r in roles if r.get("usd") is not None]
    return (sum(got) if got else None), any(_partial(r) for r in roles)


def _models_lines(got: dict) -> list[str]:
    """The block under the role table giving each role's spend on each model: tokens, priced
    tokens and dollars. Each line is indented, so a reader taking a line whose first word is a
    role name for a table row does not take one of these for the table's. A model the price
    table does not know is named `unpriced`, and the last line says what the total excludes."""
    lines = ["Spend by role and model (dollars come from the price table and lead; tokens are "
             "all five components; priced is " + run_state.PRICED_COMPARISON + "):"]
    for row in got["roles"]:
        if row.get("models"):
            lines.append(f"  dollars of {row['role']}: {_usd_cell(row.get('usd'), _partial(row))}"
                         + ("" if all(m["usd"] is not None for m in row["models"]) else
                            "; a model the table does not price is left out, never $0"))
        for m in row.get("models") or []:
            lines.append(f"  spend of {row['role']} on {m['model']}: {m['tokens']:,} tokens, "
                         f"{m['priced']:,} priced, "
                         + (_usd(m["usd"]) if m["usd"] is not None else
                            f"{UNPRICED} ({m['unpriced']})"))
    if len(lines) == 1:
        lines.append(f"  {NOT_AVAILABLE}: no model-named usage record")
    total = got.get("model_total") or {}
    lines.append(f"  priced total: {_usd(total.get('usd'))}"
                 + (f"; {total['excludes']}" if total.get("excludes") else
                    "; every model's tokens are priced"))
    return lines


def render(got: dict) -> str:
    """The anatomy as `sprint cost --anatomy` prints it."""
    w = len(NOT_AVAILABLE)
    head = ("role", "dollars", "agents", "calls", "priced", "share", "cache read", "cache write", "output",
            "first context", "avg context")
    lines = [f"Cost anatomy of {Path(got['source']).stem}"
             + (f" ({got['subagent_files']} subagent transcript(s))"
                if got.get("subagent_files") is not None else ""),
             "  dollars come from the price table, each model at its own prices, priced models only "
             "(a model it does not price is left out, never $0, and a cell that leaves one out "
             "is marked " + PARTIAL_MARK + ": the priced part only; spend by role and model, "
             "below); priced is input-equivalent tokens from TOKEN_WEIGHTS, "
             + run_state.PRICED_COMPARISON + ", each message counted once at its largest usage "
             "record; split is each part's share of the role's priced figure; context is input "
             "+ cache write + cache read per call",
             "  roles from the open run's lane returns and the recorded verdicts; an agent no "
             "record names is other",
             "  window: " + _window_text(got.get("window") or _whole(None)),
             "  main thread start context: "
             + (f"{got['start_context']:,} tokens (its first call's input + cache write + cache "
                "read: what the session paid before any tool output)"
                if got.get("start_context") is not None else NOT_AVAILABLE)]
    if got.get("note"):
        lines.append(f"  {got['note']}")
    if got.get("other_sessions"):
        lines.append("  also the run's other session(s), each up to the run's last reading of "
                     "it: " + ", ".join(Path(x).stem for x in got["other_sessions"]))
    recorded = got.get("recorded_sessions") or []
    if recorded:
        lines.append("  gone, so counted as their stamps recorded, a row each: "
                     + ", ".join(recorded))
    left = [x for x in got.get("missing_sessions") or [] if x not in recorded]
    if left:
        lines.append("  gone and left out, so their spend is not in this table: "
                     + ", ".join(left))
    if got.get("copies_left_out"):
        lines.append(f"  {got['copies_left_out']:,} copied call(s) left out: a call more than "
                     f"one transcript holds is counted once")
    if any(r["role"] == DIFFERENCE for r in got["roles"]):
        lines.append(f"  {DIFFERENCE}: what the run's total holds less what the other rows do, "
                     f"below 0 where they hold more: a call copied from a session that could not "
                     f"be read when the run was stamped is twice in the total, and records before "
                     f"a session's first reading or in a session read once are in the rows "
                     f"alone. It names no model, so "
                     f"dollars leave it out")
    if got.get("floor"):
        lines.append(f"  the run's cost is {got['floor']}")
    lines += ["", f"{head[0]:<12}" + "".join(f"  {h:>{w}}" for h in head[1:])]
    for row in got["roles"]:
        split = row["split"] or {}
        usd = _usd_cell(row.get("usd"), _partial(row))
        cells = (usd, _cell(row["agents"]), _cell(row["calls"]), _cell(row["priced"]),
                 _cell(row["share"], "pct"), _cell(split.get("cache_read"), "pct"),
                 _cell(split.get("cache_write"), "pct"), _cell(split.get("output"), "pct"),
                 _cell(row["first_context"]), _cell(row["avg_context"]))
        lines.append(f"{row['role']:<12}" + "".join(f"  {c:>{w}}" for c in cells))
    t = got["total"]
    lines.append(f"{'total':<12}" + "".join(f"  {c:>{w}}" for c in (
        _usd_cell(*_total_usd(got["roles"])), _cell(t["agents"]), _cell(t["calls"]),
        _cell(t["priced"]))))
    lines.append(_orchestrator_line(got))
    lines += ["", *_models_lines(got)]
    lines += ["", *_cache_writes_lines(got)]
    lines += ["", f"Subagent starts (each one's first call's context) against "
                  f"`{START_BUDGET_KEY}`:"]
    budget, over = got.get("start_budget"), got.get("over_start_budget")
    unjudged = got.get("start_not_available") or []
    if budget is None:
        lines.append(f"  not available: {got.get('start_check') or 'no budget is configured'}")
    elif over is None:
        lines.append("  not available: no subagent's transcript gives a per-call start")
    else:
        for o in over:
            lines.append(f"  {o['agent']} ({o['role']}) started at {o['start']:,} tokens, over "
                         f"the start budget of {budget:,} tokens")
        for o in unjudged:
            lines.append(f"  {o['agent']} ({o['role']}): not available, {o['reason']}")
        if not over:
            lines.append(f"  none {'of the others ' if unjudged else ''}started over the start "
                         f"budget of {budget:,} tokens")
    lines += ["", "Heaviest tool outputs (size in characters x the later calls of its own "
                  "transcript that re-read it):"]
    if not got["outputs"]:
        lines.append("  none: no tool output in the session's transcripts")
    for n, o in enumerate(got["outputs"], 1):
        lines.append(f"  {n:>2}. {o['cost']:>13,} = {o['size']:,} x {o['later_calls']}  "
                     f"{o['role']} {o['agent']}  {o['producer']}")
    return "\n".join(lines)
