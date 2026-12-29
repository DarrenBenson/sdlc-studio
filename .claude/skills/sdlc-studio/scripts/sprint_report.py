#!/usr/bin/env python3
"""The sprint report: what a sprint delivered, what it cost, and whether the estimate held.

Almost all of it is COMPOSITION, not new measurement - the retro holds Delivered, the lessons and
the tickets raised; `retro.accuracy` holds the honest estimate-vs-actual and the velocity;
`telemetry` holds model, tokens and per-attempt cost. This module reads those and lays them out as
one end-of-sprint page. Built as a deterministic SCRIPT, so it costs no model tokens - only an agent
writing narrative prose would.

Two honesty rules it will not bend:

  ACTUAL SPEND is a MEASUREMENT: tokens x the configured/estimated model rate, summed over every
  ATTEMPT (rework included), priced offline from the repo's `pricing.*` config. A model with no
  price is UNPRICED - its tokens are still counted, its dollars are not; the report never invents a
  number. No avoided-cost / savings headline: "the cheap model saved X" asks what a model that never
  ran would have cost, which is a model, not a measurement, and this project has been burned by
  exactly that confusion. If a saving is ever shown it is a labelled estimate against a named
  baseline, never summed into a total beside a measured figure.

  RENDERING is switchable (`report.enabled: false` for a token-conscious project); RECORDING is NOT.
  The switch controls only whether the TEXT PAGE is drawn - json data remains available under it
  (`show --format json` returns the composed report either way), and telemetry keeps recording
  regardless, because a report not generated can be generated later, but a measurement not taken
  is gone forever (and turning telemetry off is how the estimator became unfalsifiable the last
  time).
"""
from __future__ import annotations

import argparse
import dataclasses
import difflib
import hashlib
import importlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import model_family, outside_text, prices, run_state, sdlc_md  # noqa: E402
import retro  # noqa: E402


def _flow_summary(root: Path) -> dict | None:
    """The schedule axis beside the cost axis: median cycle time and weekly throughput
    from flow.compute. None (line omitted) when nothing is measurable or flow errors -
    the report never fails on its garnish."""
    try:
        import flow
        rep = flow.compute(root)
        cycles = sorted(u["cycle_days"] for u in rep["units"].values() if "cycle_days" in u)
        w = rep["throughput"]["window"]
        if not cycles or not w:
            return None
        return {"median_cycle_days": round(flow._median(cycles), 1), "weeks": w["weeks"],
                "per_week": round(sum(rep["throughput"]["weekly"].values()) / max(1, w["weeks"]), 1)}
    except Exception as exc:  # noqa: BLE001 - advisory garnish, never breaks the report
        outside_text.tell(
            "note: flow summary unavailable ({__name__}: {exc})",
            __name__=outside_text.trusted(type(exc).__name__, "word"),
            exc=exc,
            to=sys.stderr)
        return None


#: How many previous runs the trailing history shows. Enough to read a trend from; short enough
#: that the page stays a page.
MUTATION_HISTORY = 4


def _mutation_row(mut, root: Path, row: dict) -> dict:
    """One series row rendered as cost BESIDE yield.

    Cost is the run's wall-clock. Yield is the artefacts filed against it, never its survivor
    count: a survivor is a hypothesis, and RUN-01KY03GS raised three of which two became bugs -
    counting survivors would have overstated that run by half. `cost_per_finding_s` is derived
    ONLY when both halves are present; otherwise it is None and the note says why, because a
    blank there reads as free and a zero divisor is not an answer."""
    y = mut.run_yield(root, row.get("run_id"))
    elapsed = row.get("elapsed_s")
    filed = y.get("filed") or []
    cost, note = None, None
    if not row.get("evidence"):
        note = "no evidence, so nothing to divide"
    elif not elapsed:
        note = "the run recorded no wall-clock"
    elif not filed:
        note = "nothing was filed from this run, so it has no cost per finding (not a free run)"
    else:
        cost = round(float(elapsed) / len(filed), 1)
    return {"run_id": row.get("run_id"), "at": row.get("at"), "elapsed_s": elapsed,
            "tree": row.get("tree") or {},
            "applied": row.get("applied"), "killed": row.get("killed"),
            "survived": row.get("survived"), "evidence": bool(row.get("evidence")),
            "outcome": row.get("outcome"),
            "no_evidence_reason": row.get("no_evidence_reason"),
            "filed": filed, "yield": len(filed),
            "cost_per_finding_s": cost, "cost_per_finding_note": note}


def _tracked_records(root: Path) -> dict[str, dict]:
    """Every run record filed at `run_state.tracked_path`, by run id: the copies a commit holds,
    so every clone reads them. One that cannot be read (bytes that are not UTF-8, JSON that does
    not parse or is not an object, or `{}`) is skipped, as `run_state.archived` skips an entry
    whose JSON does not parse: the report stays renderable and the close gate owns that failure."""
    out = {}
    for p in sorted((Path(root) / run_state.TRACKED_REL).glob("*.json")):
        try:
            rec = run_state.read_tracked(root, p.stem)
        except (run_state.RunStateError, ValueError) as exc:  # ValueError: not UTF-8
            sdlc_md.debug("sprint_report.tracked_records", exc)
            continue
        if rec:
            out[p.stem] = rec
    return out


def _newest_first(item: tuple[str, dict]) -> tuple[str, int, str]:
    """The key `_run_record` sorts each `(run id, record)` by, descending, so the newest comes
    first: the start, then the cycle index, then the run id. Two cycles of a fast run start in
    the same second, and which copy holds a record differs between clones, so each term is one
    the record carries and every clone holding the same records orders a tie the same way. The
    cycle index is read as `run_state.archived` reads it, a whole number, or 0 where it is absent
    or will not convert, and a start that is not a string sorts as "", so one malformed record
    cannot raise from the sort."""
    rid, rec = item
    start = rec.get("started_at")
    try:
        index = int(rec["cycle"]["index"])
    except (ArithmeticError, LookupError, TypeError, ValueError):
        index = 0
    return (start if isinstance(start, str) else "", index, rid)


def _run_record(root: Path, unit_ids: list[str]) -> dict | None:
    """The run record that delivered THIS sprint, or None.

    The selection rule lives here, ONCE, and both readers share it: `_run_window` wants the
    span, the overhead ratio wants the record's own review rounds and idle gaps, and a second
    copy of "which run was this sprint's" would drift into a second answer. See `_run_window`
    for why closeness rather than overlap decides it.

    Same guard as `_sprint_goal`: a run record counts only when its batch names this sprint's
    units. Where more than one does, the CLOSEST record wins - most of this sprint's units
    covered, then fewest units that are not this sprint's - live or archived alike. Overlap
    alone was not enough: a superset batch ties an exact one, so a foreign run touching every
    unit of this sprint took the window. Trying the live record first regardless was the same defect one level up: a run that
    merely RE-TOUCHES one unit of an old sprint supplied that sprint's window, and an open run
    has no end, so every later project-wide row read as this sprint's again.

    Each run is read from ONE copy, in the order `_run_state_for` reads one: the live record,
    else the record filed at `run_state.tracked_path` that a commit holds (`_tracked_records`),
    else the `.local` archive's. The committed record is what makes a clean clone, which holds
    no `.local`, see the run at all. Ties keep the live record, then order the rest, committed
    and archived together, newest first by `_newest_first`, whose key the record itself holds.
    `ended_at` may be None - an open run has a start and no end, and a row after its start
    still belongs to it."""
    want = {sdlc_md.norm_id(u) for u in unit_ids}
    records = []
    live: dict = {}
    try:
        live = run_state.read(root) or {}
    except run_state.RunStateError:
        pass                      # the report stays renderable; the close gate owns that failure
    if live:
        records.append(live)
    # `archived` skips an entry whose JSON does not parse rather than raising, so nothing is
    # caught here. A committed copy replaces this clone's archived copy of the same run.
    others = {str(s.get("run_id")): s for s in run_state.archived(root)}
    others.update(_tracked_records(root))
    others.pop(str(live.get("run_id")), None)
    records.extend(s for _rid, s in sorted(others.items(), key=_newest_first, reverse=True))
    best = None                   # ((cover, -extraneous), state)
    for state in records:
        batch = {sdlc_md.norm_id(u) for u in (state.get("batch") or [])}
        cover = len(batch & want)
        if not cover:
            continue
        start = telemetry._parse_iso(state.get("started_at"))  # noqa: SLF001 - ONE stamp reader
        if start is None:
            continue              # a run with no start bounds nothing
        # SCORE BY CLOSENESS, NOT OVERLAP. `cover` alone is bounded above by len(want), so ANY
        # run whose batch is a SUPERSET of this sprint's units ties the run that actually
        # delivered them - and with live tried first, an open run touching all of them took the
        # window, which is the defect one round earlier. Worst for a one-unit sprint, where any
        # run touching that unit ties. Breaking the tie on FEWEST extraneous units makes an
        # exact batch beat a superset, and leaves the live-first rule to decide only a genuine
        # tie on both terms.
        score = (cover, -len(batch - want))
        if best is None or score > best[0]:
            best = (score, state)
    return best[1] if best else None


def _run_window(root: Path, unit_ids: list[str]) -> tuple | None:
    """`(started_at, ended_at)` of the run that delivered THIS sprint, or None.

    Derived from `_run_record`, whose docstring holds the selection rule. `ended_at` may be
    None - an open run has a start and no end, and a row after its start still belongs to it.
    """
    state = _run_record(root, unit_ids)
    if state is None:
        return None
    return (telemetry._parse_iso(state.get("started_at")),        # noqa: SLF001 - ONE stamp reader
            telemetry._parse_iso(state.get("ended_at")))          # noqa: SLF001


#: Said when no run record can be joined to this sprint. The series is project-wide, so without
#: a window every row in it belongs to SOME run and none of them provably to this one.
NO_ATTRIBUTION = ("no run state names this sprint's units, so no mutation run can be attributed "
                  "to it")


def _mutation_summary(root: Path, unit_ids: list[str]) -> dict:
    """The mutation gate's cost against its yield, for THIS run and the ones before it.

    The series is PROJECT-WIDE, so the newest row in it is whatever the project last proved -
    not what this sprint proved. It is joined to the run being reported by the run's own
    measured window, and a row outside that window is never this sprint's: a sprint that ran no
    mutation was republishing the previous sprint's cost and yield as its own, unlabelled,
    while the rows beneath it were correctly prefixed `previous run`.

    `current` is None when this run has no row of its own - the step was skipped, refused
    before it could write, or never run. That is NOT a run of zero survivors, and the renderer
    says so rather than printing counts of zero, which would read as a gate that looked and
    found nothing.

    An UNSTAMPED row is a further case and is counted, not folded into those three: it exists and
    carries counts, so saying the step was skipped or killed would be false. It cannot be
    placed in or out of the window either, so it is named and left unattributed."""
    try:
        import mutation
        rows = mutation.series_rows(root)
    except Exception as exc:  # noqa: BLE001 - the report never fails on its evidence being absent
        outside_text.tell(
            "note: mutation series unavailable ({__name__}: {exc})",
            __name__=outside_text.trusted(type(exc).__name__, "word"),
            exc=exc,
            to=sys.stderr)
        return {"current": None, "trailing": [], "attribution": None, "unstamped": 0}
    if not rows:
        return {"current": None, "trailing": [], "attribution": None, "unstamped": 0}
    window = _run_window(root, unit_ids)
    if window is None:
        # Nothing can be claimed as this sprint's. The rows are still SHOWN, as the previous
        # runs they are, and the reason no `current` was picked is said out loud.
        return {"current": None, "attribution": NO_ATTRIBUTION, "unstamped": 0,
                "trailing": [_mutation_row(mutation, root, r)
                             for r in reversed(rows[-MUTATION_HISTORY:])]}
    start, end = window
    mine, before = [], []
    unstamped = 0
    for r in rows:
        at = telemetry._parse_iso(r.get("at"))  # noqa: SLF001 - ONE stamp reader
        if at is None:
            unstamped += 1        # an unstamped row cannot be placed in or out of the window
            continue
        if at < start:
            before.append(r)
        elif end is None or at <= end:
            mine.append(r)
        # a row AFTER this run closed belongs to a LATER sprint and is not this report's
    # The trailing history is every EARLIER mutation run, whether it ran inside this sprint (a
    # second pass over the same diff) or in one before it. Both are prior runs of the gate,
    # which is the trend the history exists to show; only `current` is a claim about ownership.
    trailing = (before + mine[:-1]) if mine else before
    # With no row of this run's own, an unstamped row is the REASON, and it is not the same
    # reason as a step that never ran. Said here so the renderer never asserts a skip.
    attribution = None
    if not mine and unstamped:
        attribution = (f"{unstamped} series row(s) carry no timestamp, so they cannot be placed "
                       f"in or out of this run's window")
    return {"current": _mutation_row(mutation, root, mine[-1]) if mine else None,
            "attribution": attribution, "unstamped": unstamped,
            "trailing": [_mutation_row(mutation, root, r)
                         for r in reversed(trailing[-MUTATION_HISTORY:])]}


def _sprint_goal(root: Path, unit_ids: list[str]) -> tuple[str | None, dict | None]:
    """The Sprint Goal + verdict of the run that delivered THIS sprint, live or archived.

    Read through `_run_record`, the one rule for which run was this sprint's, so a run from a
    different batch says nothing about this report. Reading the live record alone lost a
    recorded verdict the moment the next run opened and archived this one."""
    state = _run_record(root, unit_ids) or {}
    if not state.get("sprint_goal"):
        return None, None
    return state["sprint_goal"], state.get("sprint_goal_verdict")
import telemetry  # noqa: E402


def _spend(root: Path, unit_ids: list[str]) -> dict:
    """True spend over the batch, summed per ATTEMPT so rework is counted. Returns
    `{tokens, cost, unpriced, priced_units, models}`. `unpriced` names any model no price covered
    (its tokens are still in the token total), so the dollar figure never silently drops spend."""
    actuals = telemetry.latest_actuals(telemetry.read_all(root))
    want = {sdlc_md.norm_id(u) for u in unit_ids}
    tokens, cost, unpriced, measured_units, models = 0, 0.0, [], 0, []
    for uid, rec in actuals.items():
        if sdlc_md.norm_id(uid) not in want:
            continue
        c = telemetry.unit_cost(root, rec)
        if c["tokens"] <= 0:
            continue   # a record with no TOKEN telemetry (interactive) is not a measured spend
        tokens += c["tokens"]
        cost += c["cost"]
        measured_units += 1
        for m in c["unpriced"]:
            if m not in unpriced:
                unpriced.append(m)
        for a in telemetry.attempts_of(rec):
            if a.get("model") and a["model"] not in models:
                models.append(a["model"])
    return {"tokens": tokens, "cost": round(cost, 4), "unpriced": unpriced,
            "measured_units": measured_units, "models": sorted(models)}


def report(root: Path, retro_id: str, *, sprint_tokens: int | None = None,
           elapsed_hours: float | None = None) -> dict:
    """Compose the sprint report from the retro, the accuracy pass, and telemetry. Read-only."""
    acc = retro.accuracy(root, retro_id, sprint_tokens=sprint_tokens, elapsed_hours=elapsed_hours)
    if not acc.get("ok"):
        return {"ok": False, "id": retro_id, "errors": acc.get("errors") or ["retro not found"]}
    unit_ids = [u["id"] for u in acc["units"]]
    val = retro.validate(root, retro_id)  # lessons + dispositioned findings (tickets raised)
    b = acc["batch"]
    goal, goal_verdict = _sprint_goal(Path(root), unit_ids)
    # Composed ONCE and read twice - the overhead block reads the execution and mutation
    # summaries rather than re-deriving them, so the close cannot report one cost here and a
    # different one three lines down.
    mut = _mutation_summary(Path(root), unit_ids)
    execution = _execution_actuals(Path(root), unit_ids)
    overhead = overhead_split(Path(root), unit_ids, execution=execution, mutation=mut)
    out = {
        "ok": True, "id": retro_id, "date": acc.get("date", ""),
        "sprint_goal": goal, "sprint_goal_verdict": goal_verdict,
        "flow": _flow_summary(Path(root)),
        "mutation": mut,
        "execution": execution,
        "overhead": overhead,
        "units": unit_ids,
        "seams": _seam_coverage(Path(root), unit_ids),
        "proof": _proof_coverage(Path(root), unit_ids),
        "delivered_points": b.get("delivered_points"),
        "spend": _spend(root, unit_ids),
        "sprint_actual_tokens": b.get("sprint_actual_tokens"),
        "velocity": {
            "points_per_elapsed_hour": b.get("points_per_elapsed_hour"),
            "elapsed_hours": b.get("sprint_elapsed_hours"),
            "elapsed_source": b.get("elapsed_source"),
            "points_per_worker_hour": b.get("points_per_worker_hour"),
            "tokens_per_point": b.get("tokens_per_point"),
            "sprint_tokens_per_point": b.get("sprint_tokens_per_point"),
            # The overhead ratio belongs WITH the velocity figures, not in a block of its own:
            # it is the same question (what an hour of this loop buys) and a reader of the
            # velocity record must meet it without knowing to look. Read off the one composed
            # block above, never recomputed, so the two readings cannot disagree.
            "overhead_ratio": overhead["ratio"],
            "overhead_bound": overhead["bound"],
            "overhead_excludes": overhead["unmeasured"],
        },
        "accuracy": {"ratio": b.get("ratio"), "refused": b.get("refused"),
                     "n_measured": acc.get("n_measured"), "models": acc.get("models")},
        "lessons": [ln if isinstance(ln, str) else (ln.get("title") or ln.get("gist") or "")
                    for ln in val.get("lessons", [])],
        "waivers": _waiver_kinds(root),
        "tickets": val.get("filed", []),
        "declined": val.get("declined", []),
        "agent_starts": _agent_start_counts(Path(root)),
    }
    # The compulsory checklist, composed from the same `out` rather than a second pass: a
    # checklist that re-derived the delivered points could disagree with the line above it,
    # and a close cannot be certified by a page that contradicts itself.
    out["checklist"] = checklist(root, retro_id, unit_ids=unit_ids, rep=out)
    return out


def _agent_start_counts(root: Path) -> dict | None:
    """`{resumed, fresh}` for the run the state holds (`lanes.agent_counts`), from this clone's
    agent log, or None when it holds no run, the state cannot be read, or the run logged neither
    choice: the line and the json key then carry nothing, as before the lane chose."""
    from lib import lanes, run_state  # noqa: PLC0415 - only the report reads the agent log
    try:
        run_id = (run_state.read(root) or {}).get("run_id")
    except Exception as exc:  # noqa: BLE001 - a report must not die on a state read
        sdlc_md.debug("sprint_report._agent_start_counts", exc)
        return None
    if not run_id:
        return None
    counts = lanes.agent_counts(root, run_id)
    return counts if counts["resumed"] or counts["fresh"] else None


def _waiver_kinds(root: Path) -> dict:
    """How many waivers were CHOSEN against how many were forced, kept apart.

    A waiver whose window had already closed when the item fired is a process failure; one
    taken on purpose is a decision. Summing them reports a sprint as having made N decisions
    when some of them were made for it by the clock, and only one of those is worth repeating.

    Unreadable is not empty: an unresolvable log returns None so the renderer can say it could
    not look, rather than printing zeroes that read as nothing to report.
    """
    try:
        import decisions  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
        return decisions.waiver_kind_counts(root)
    except Exception as exc:  # noqa: BLE001 - a report must not die on a log read
        sdlc_md.debug("sprint_report._waiver_kinds", exc)
        return None


def _waiver_lines(rep: dict) -> list[str]:
    counts = rep.get("waivers")
    if counts is None:
        return ["WAIVERS: the decision log could not be read - not zero, unread"]
    if not any(counts.values()):
        return []
    parts = [f"{counts.get('deliberate', 0)} deliberate",
             f"{counts.get('expired', 0)} expired before anyone was asked"]
    if counts.get("unkinded"):
        parts.append(f"{counts['unkinded']} recorded before kinds existed")
    return [f"WAIVERS: {', '.join(parts)}"]


def _spend_line(sp: dict, sprint_tokens: int | None) -> str:
    if not sp["measured_units"]:
        supplied = (f" Sprint total supplied: {sprint_tokens:,} tokens (harness-tracked)."
                    if sprint_tokens else "")
        return ("Cost: no per-unit token telemetry for this batch (interactive sprint)." + supplied
                + " Supply the sprint total with `--tokens N` for a token figure.")
    dollars = f"~${sp['cost']:,.2f} at configured/estimated rates" if sp["cost"] else "no priced models"
    unpriced = (f"; {len(sp['unpriced'])} unpriced model(s) counted in tokens but not dollars: "
                f"{', '.join(sp['unpriced'])}" if sp["unpriced"] else "")
    return (f"Cost (rework included): {sp['tokens']:,} tokens over {sp['measured_units']} unit(s), "
            f"{dollars}{unpriced}. Set `pricing.<model>` in .config.yaml for your contract rate.")


def _mutation_lines(m: dict | None) -> list[str]:
    """The mutation gate's trade, in one place: what it cost against what it produced.

    A gate that cannot show its yield gets cut on a bad day and kept on a good one, so this is
    rendered at the close, where the decision is actually taken. A run with no evidence is NAMED
    - never rendered as a tidy row of zeros, which reads as a gate that looked and found
    nothing rather than one that never looked - and never handed a PREVIOUS run's numbers to
    stand in for the ones it does not have. The trailing history renders either way: those runs
    are the same facts whether or not this sprint proved anything of its own."""
    trailing: list[str] = []
    for prev in (m or {}).get("trailing") or []:
        if not prev["evidence"]:
            trailing.append(f"  previous run {prev['run_id']}: {prev['elapsed_s']}s, no "
                            f"evidence ({prev['no_evidence_reason']}).")
            continue
        pper = (f", {prev['cost_per_finding_s']}s per finding" if prev["cost_per_finding_s"]
                else f", {prev['cost_per_finding_note']}")
        trailing.append(f"  previous run {prev['run_id']}: {prev['elapsed_s']}s, "
                        f"{prev['survived']} survived, yield {prev['yield']}{pper}.")
    if (m or {}).get("unstamped") and (m or {}).get("current"):
        # Named rather than dropped in silence. With no `current` the same fact is the
        # attribution below, so it is said once either way.
        trailing.append(f"  {m['unstamped']} series row(s) carry no timestamp, so they could "
                        f"not be placed in this run's window.")
    if not m or not m.get("current"):
        why = (m or {}).get("attribution")
        return [(f"Mutation gate: no mutation evidence recorded for this run - {why}." if why
                 else "Mutation gate: no mutation evidence recorded for this run (the step was "
                      "skipped, or was killed before it could record anything) - not a run "
                      "that found nothing."), *trailing]
    cur = m["current"]
    if not cur["evidence"]:
        return [f"Mutation gate: no mutation evidence recorded for this run - "
                f"{cur['no_evidence_reason']} ({cur['elapsed_s']}s spent). "
                f"Not a run that found nothing.", *trailing]
    filed = ", ".join(cur["filed"]) if cur["filed"] else "nothing filed"
    per = (f" - {cur['cost_per_finding_s']}s per finding" if cur["cost_per_finding_s"]
           else f" - {cur['cost_per_finding_note']}")
    # The tree the counts were measured in, BESIDE them. A survivor measured in a tree another
    # reviewer was cleaning up in is not the same evidence as one measured in a checkout of its
    # own, and the close is exactly where that difference has to be legible: this is the page
    # the reviewer of record signs off from. Silent for a confirmed isolated tree.
    tree = cur.get("tree") or {}
    qualifier = ""
    if tree.get("isolated") is False:
        qualifier = f" MEASURED IN A SHARED TREE: {tree.get('why', '')}"
    elif tree.get("isolated") is None:
        why = tree.get("why") or "no isolation evidence was recorded for this run"
        qualifier = f" TREE UNESTABLISHED: {why}"
    return [f"Mutation gate: {cur['elapsed_s']}s, {cur['applied']} applied, "
            f"{cur['killed']} killed, {cur['survived']} survived; "
            f"yield {cur['yield']} filed artefact(s) ({filed}){per}.{qualifier}", *trailing]


#: The ONE mode that ran nothing. Everything else ran something and its seconds count.
#:
#: STATED AS AN EXCLUSION, not as a list of what counts. It was `("full", "selected", "none")`,
#: and US0639 then added a fifth mode - `preflight` - to the ledger without this reader learning
#: of it. Six preflight rows carrying 623.2 measured seconds were reported as "6 execution
#: event(s) ... none carries a duration", while `sprint.close_cost` read the same six rows and
#: reported 623.2s. Two readers of one ledger disagreeing, and the report's sentence was false
#: about the bytes on disk. Worse than silent: `_overhead_ratio` derives delivery by SUBTRACTION,
#: so 600s of measured, attributed gate time was credited to delivery.
#:
#: LL0043 - an enumeration of a rule is a lower bound, not a boundary. An allow-list must be
#: extended by whoever adds a mode; an exclusion is right by default, and the direction it fails
#: in is counting a new mode's real seconds rather than discarding them.
#:
#: `reuse` is excluded because it ran nothing: folding it into the run count would report a
#: saving as a cost, and it is still counted separately so a reader can see a decision was taken.
_REUSE_MODE = "reuse"

#: The ONE spelling of "this was not measured". Declared rather than repeated at each site: an
#: independent seat mutated one of four open-coded copies to `0` and the whole module stayed
#: green, and a zero in a cost column reads as a sprint that cost nothing rather than as one
#: nobody metered. A component added later cannot invent a second spelling by accident.
UNMEASURED = "UNMEASURED"

#: How each cost component reads on the operator's page. A component with no entry still prints,
#: as `<key> <value>` - the renderer must never be the reason a measured figure goes unseen.
_COST_PHRASE = {
    "tokens": lambda v: f"{v} tokens",
    "delivered_points": lambda v: f"over {v} points",
    "elapsed_hours": lambda v: f"{v} elapsed hours",
    "overhead_ratio": lambda v: f"overhead {v}",
}


def _execution_actuals(root: Path, unit_ids: list[str]) -> dict:
    """What test execution actually cost this sprint, beside what the policy declared.

    The ledger is PROJECT-WIDE, so it is joined to this sprint by the run's own measured
    window - the same confounder `_mutation_summary` had to learn, and for the same reason: a
    sprint that ran nothing would otherwise republish the previous sprint's cost as its own.

    `measured` is False whenever nothing can be attributed, and `seconds` is then None. Never
    0: a total of zero reads as a sprint that tested for free, which is precisely the reading
    that let 218 minutes of re-running go unremarked in a retro that said the sprint went well.
    """
    empty = {"measured": False, "full_runs": 0, "selected_runs": 0, "reused_runs": 0,
             "seconds": None, "declared": _declared_policy(root), "runs": 0}
    try:
        import sprint  # noqa: PLC0415 - deferred; the report never pays for the plan graph
        rows = sprint.read_execution_ledger(root)
    except Exception as exc:  # noqa: BLE001 - the report never fails on its evidence
        outside_text.tell(
            "note: test-execution ledger unavailable ({__name__}: {exc})",
            __name__=outside_text.trusted(type(exc).__name__, "word"),
            exc=exc,
            to=sys.stderr)
        return {**empty, "why": f"the test-execution ledger could not be read ({exc}), so what "
                                f"the suites cost is UNKNOWN, not zero"}
    window = _run_window(Path(root), unit_ids)
    if window is None:
        return {**empty, "why": ("no run state names this sprint's units, so no test-execution "
                                 "row can be attributed to it - the cost is UNKNOWN, not zero")}
    start, end = window
    mine = []
    for r in rows:
        at = telemetry._parse_iso(r.get("at"))  # noqa: SLF001 - ONE stamp reader
        if at is None or at < start:
            continue
        if end is None or at <= end:
            mine.append(r)
    if not mine:
        return {**empty, "why": "no test execution was recorded inside this run's window, so "
                                "what the suites cost is NOT CAPTURED - which is not the same "
                                "as a sprint that ran none, and is not zero"}
    counted = [r for r in mine if str(r.get("mode")) != _REUSE_MODE]
    seconds = [float(r["seconds"]) for r in counted
               if isinstance(r.get("seconds"), (int, float))]
    # DERIVED from the ledger, not enumerated over the modes this file happens to know. The
    # first repair inverted the `seconds` rule to an exclusion and left the three counts beside
    # it as an allow-list, so a preflight-only ledger rendered `0 full run(s), 0 selected - 623s
    # of test time` - a sentence contradicting itself, with the LL0043 note three lines above.
    # An independent seat found that: the lesson had been written down and then not applied to
    # the code beside the one it was written about. `by_mode` names whatever ran, so a mode
    # added later appears in the sentence without anyone remembering to add it.
    by_mode: dict[str, int] = {}
    for r in mine:
        key = str(r.get("mode") or "unrecorded")
        by_mode[key] = by_mode.get(key, 0) + 1
    return {
        "measured": bool(seconds),
        "runs": len(mine),
        "by_mode": by_mode,
        # Derived views of `by_mode`, kept for compatibility with any consuming project reading
        # this dict by field name. A seat checked and there is no non-test reader in this repo,
        # so do not read these as evidence of demand - they are no longer the source of the
        # rendered sentence, which is the property that matters.
        "full_runs": by_mode.get("full", 0),
        "selected_runs": by_mode.get("selected", 0),
        "reused_runs": by_mode.get(_REUSE_MODE, 0),
        "seconds": round(sum(seconds), 1) if seconds else None,
        "declared": _declared_policy(root),
        "why": ("" if seconds else
                f"{len(mine)} execution event(s) are recorded for this run but none carries a "
                f"duration, so the cost is NOT CAPTURED - not zero"),
    }


def _declared_policy(root: Path) -> dict | None:
    """The execution policy the PLAN recorded, or None when it recorded none.

    Read back rather than re-derived: the actuals are judged against what was agreed at plan
    time, never against a config that may have moved since.
    """
    try:
        import sprint  # noqa: PLC0415
        strat = sprint.recorded_test_strategy(root) or {}
    except Exception as exc:  # noqa: BLE001 - the report never fails on a plan read
        sdlc_md.debug("sprint_report._declared_policy", exc)
        return None
    declared = (strat.get("execution") or {}).get("declared")
    return declared if isinstance(declared, dict) and declared else None


def _execution_lines(rep: dict) -> list[str]:
    """The execution block. A sprint that ran the suite fifty times shows it here, beside the
    policy that was supposed to govern how often it would."""
    act = rep.get("execution")
    if not act:
        return []
    declared = act.get("declared")
    against = (" Declared policy: "
               + "; ".join(f"{k.replace('_', ' ')} {str(v).upper()}"
                           for k, v in declared.items()) + "."
               if declared else
               " The plan recorded NO execution policy, so there is nothing to judge these "
               "against.")
    if not act.get("measured"):
        return [f"Test execution: NOT CAPTURED - {act.get('why')}.{against}"]
    # Every row on the ledger is named, so the counts in this sentence sum to `runs` and cannot
    # sit beside a duration they do not account for. `reuse` is annotated rather than dropped:
    # it ran nothing, and a reader has to be able to see that a decision was taken.
    by_mode = act.get("by_mode") or {}
    parts = [f"{n} {mode}" + (" (ran nothing)" if mode == _REUSE_MODE else "")
             for mode, n in sorted(by_mode.items(), key=lambda kv: (-kv[1], kv[0]))]
    ran = ", ".join(parts) if parts else f"{act.get('runs', 0)} run(s)"
    return [f"Test execution: {ran} - {act['seconds']:,.0f}s of test time.{against}"]


# ---------------------------------------------------------------------------
# OVERHEAD AGAINST DELIVERY: the ratio that tests the product's own claim.
# ---------------------------------------------------------------------------
# The close already reports what a sprint delivered and what it cost in tokens. It did not
# report the number an operator actually decides on: how much of the run went on the process
# rather than on the work. On one run that ratio was about 9:1 - roughly 35 minutes of delivery
# against roughly 316 minutes of gate, review and re-running - and it surfaced only because the
# operator said it felt slow and it was then computed by hand.
#
# Two rules it will not bend, and they are the same two the rest of this file lives by:
#
#   EVERY COMPONENT IS READ BACK FROM A RECORD THE RUN WROTE - the test-execution ledger, the
#   mutation series, the run's own start and end. Nothing here is
#   estimated at close time. A figure invented at the close is a claim about a sprint, not a
#   measurement of one, and it would be indistinguishable from the hand-computed number this
#   exists to replace.
#
#   AN UNMEASURED COMPONENT READS UNMEASURED, NEVER ZERO, and the ratio names what it excludes.
#   A zero there reports overhead that was never measured as overhead that never happened,
#   which understates the ratio in the one direction that flatters the tool.


def _component_test_execution(ctx: dict) -> dict:
    """Gate time: the test-execution ledger, already joined to this run's window."""
    act = ctx.get("execution") or {}
    seconds = act.get("seconds")
    if act.get("measured") and isinstance(seconds, (int, float)):
        return {"seconds": float(seconds), "measured": True, "bound": "exact",
                "source": "the test-execution ledger", "why": ""}
    return {"seconds": None, "measured": False, "bound": None,
            "source": "the test-execution ledger",
            "why": act.get("why") or "no test-execution row is attributed to this run"}


def _component_mutation(ctx: dict) -> dict:
    """Gate time: the mutation run attributed to this sprint, wall-clock as the series recorded
    it. A refused run still spent its time, so its elapsed still counts as overhead."""
    mut = ctx.get("mutation") or {}
    elapsed = (mut.get("current") or {}).get("elapsed_s")
    if isinstance(elapsed, (int, float)):
        return {"seconds": float(elapsed), "measured": True, "bound": "exact",
                "source": "the mutation series", "why": ""}
    # The REASON is stated once, by the mutation block, and pointed at rather than repeated:
    # the same sentence written by two renderers is how a reader starts counting one fact twice.
    return {"seconds": None, "measured": False, "bound": None,
            "source": "the mutation series",
            "why": "no mutation run is attributed to this run (see the mutation gate line), so "
                   "what that gate cost is NOT CAPTURED, not zero"}


def _component_review(ctx: dict) -> dict:
    """Review and repair: NOT CAPTURED, never zero. No record the run writes times a review -
    the per-unit verdict rows carry no duration - so the ratio names it as the part it excludes
    rather than crediting that time to delivery."""
    return {"seconds": None, "measured": False, "bound": None, "source": "the verdict ledger",
            "why": "no record the run writes times a review, so the review and repair time is "
                   "NOT CAPTURED, not zero"}


#: The overhead components, defined ONCE as a table of extractors. The sum, the unmeasured
#: list and the rendered breakdown are all derived from this table by iteration, so a component
#: added here reaches all three readers - a hand-typed second list is how one of them silently
#: exempts the component it forgot.
_OVERHEAD_COMPONENTS = (
    ("test execution", _component_test_execution),
    ("mutation", _component_mutation),
    ("review and repair", _component_review),
)


def _overhead_ratio(root: Path, unit_ids: list[str], execution: dict, mutation: dict) -> dict:
    """Overhead time against delivery time for THIS run, from what the run recorded.

    Delivery is what the measured wall-clock has LEFT once the recorded overhead comes out of
    it - the run's own idle-deducted span, never a figure supplied at close. It is therefore an
    upper bound whenever a component is unmeasured, which makes the ratio a lower bound, and
    `bound` says so rather than letting the number read as exact.
    """
    state = _run_record(root, unit_ids)
    blank = {"measured": False, "ratio": None, "delivery_s": None, "overhead_s": None,
             "total_s": None, "components": [], "unmeasured": [], "bound": None}
    if state is None:
        return {**blank, "why": "no run state names this sprint's units, so how long it spent "
                                "on delivery and on overhead is UNKNOWN, not zero"}
    ctx = {"execution": execution, "mutation": mutation, "state": state}
    components = [{"name": name, **fn(ctx)} for name, fn in _OVERHEAD_COMPONENTS]
    measured = [c for c in components if c["measured"]]
    unmeasured = [c["name"] for c in components if not c["measured"]]
    overhead = round(sum(c["seconds"] for c in measured), 1) if measured else None
    span = telemetry.elapsed_excluding_idle(state.get("started_at"), state.get("ended_at"), state)
    total = None if span.get("hours") is None else round(span["hours"] * 3600.0, 1)
    # A ratio is a floor, not an equality, unless every component is measured AND exact. It
    # qualifies a RATIO, so it stays None while there is no ratio to qualify - a bound beside a
    # null figure reads as a claim about a number nobody has.
    bound = ("exact" if not unmeasured and all(c["bound"] == "exact" for c in measured)
             else "lower")
    base = {**blank, "components": components, "unmeasured": unmeasured,
            "overhead_s": overhead, "total_s": total}
    if total is None:
        return {**base, "why": "the run records no closed wall-clock span (it is still open, or "
                               "its stamps do not parse), so delivery time is UNKNOWN, not zero"}
    if overhead is None:
        return {**base, "why": "no overhead component was measured, so the split between "
                               "delivery and overhead is UNKNOWN, not zero"}
    if overhead >= total:
        return {**base, "why": f"the recorded overhead ({overhead:,.0f}s) meets or exceeds the "
                               f"run's measured wall-clock ({total:,.0f}s), so the components "
                               f"overlap or fell outside it and delivery time cannot be derived "
                               f"- it is UNKNOWN, not zero"}
    delivery = round(total - overhead, 1)
    return {**base, "measured": True, "delivery_s": delivery, "bound": bound,
            "ratio": round(overhead / delivery, 1), "why": ""}


def overhead_split(root: Path | str, unit_ids: list[str], *,
                   execution: dict | None = None, mutation: dict | None = None) -> dict:
    """The overhead-against-delivery split for these units, with EVERY component supplied.

    The one way in for anything outside this module. `_overhead_ratio` takes the execution and
    mutation summaries as arguments, and a caller that has neither to hand passed empty dicts -
    which does not fail, it silently blanks two of the three components and returns a smaller
    ratio computed from the third. The velocity record did exactly that, so the file the next
    sprint plans from disagreed with the close report it was copied from, which is the one
    disagreement the shared computation exists to prevent.

    A caller that has already composed a summary passes it, so the close does not read the
    ledger twice and cannot report one cost in two places."""
    root = Path(root)
    ids = list(unit_ids or [])
    execution = _execution_actuals(root, ids) if execution is None else execution
    mutation = _mutation_summary(root, ids) if mutation is None else mutation
    return _overhead_ratio(root, ids, execution, mutation)


def _overhead_component_lines(ov: dict) -> list[str]:
    """One line per component, derived from the same table the sum is - a measured one shows
    its minutes, an unmeasured one shows why it has none."""
    out = []
    for c in ov.get("components") or []:
        if c["measured"]:
            floor = " (a floor)" if c.get("bound") == "lower" else ""
            out.append(f"  {c['name']}: {c['seconds'] / 60:,.0f} min{floor}, from "
                       f"{c['source']}.")
        else:
            out.append(f"  {c['name']}: UNMEASURED - {c['why']}.")
    return out


def _overhead_lines(rep: dict) -> list[str]:
    """The overhead block, drawn with the velocity figures because it is read with them."""
    ov = rep.get("overhead")
    if not ov:
        return []
    if not ov.get("measured"):
        return [f"Overhead vs delivery: UNMEASURED - {ov.get('why')}.",
                *_overhead_component_lines(ov)]
    # DELIVERY IS DERIVED BY SUBTRACTION, so every minute of overhead the instruments failed
    # to attribute is credited to delivery - the ratio flatters the loop exactly in proportion
    # to how poorly it is measured. Saying which components are missing is not the same as
    # saying where their time WENT, and only the second warns a reader that the delivery figure
    # is inflated rather than merely incomplete.
    excludes = (f" It EXCLUDES {', '.join(ov['unmeasured'])}; delivery is derived by "
                f"SUBTRACTION, so that unattributed time is counted as delivery and both the "
                f"ratio and the delivery figure flatter the loop."
                if ov["unmeasured"] else "")
    floor = "at least " if ov.get("bound") == "lower" else ""
    # The ratio said "at least" and the delivery figure beside it said a bare number, so the
    # same sentence carried a qualified claim and an unqualified one about the same arithmetic.
    # Delivery is TOTAL MINUS OVERHEAD: every minute the instruments failed to attribute lands
    # in it, which makes it an upper bound by exactly the amount the ratio is a lower one.
    ceiling = "at most " if ov.get("bound") == "lower" else ""
    return [f"Overhead vs delivery: {floor}{ov['ratio']}:1 - {ov['overhead_s'] / 60:,.0f} min of "
            f"gate, review and repair against {ceiling}{ov['delivery_s'] / 60:,.0f} min of "
            f"delivery, within a measured {ov['total_s'] / 60:,.0f} min run.{excludes}",
            *_overhead_component_lines(ov)]


def _proof_coverage(root: Path, unit_ids: list[str]) -> dict:
    """What the plan's test strategy DEMANDED of this batch against what the delivery produced.

    RUN-01KYJZGZ named six units owing mutation-plus-unit proof; zero mutation runs were
    recorded, and all six reached terminal with both suites green, the gate passed and the
    close run. No lane, gate or close ever compared the two sides, so an obligation voided by a
    reasonable decision - lanes were told not to mutation-test in the working tree, after a
    reviewer doing exactly that silently reverted a shipped repair - removed the strategy's
    central proof with nothing anywhere to notice the trade.
    """
    try:
        import sprint  # noqa: PLC0415 - deferred sibling
        rows = []
        for uid in unit_ids:
            proof = sprint.lane_proof(root, uid)
            if proof.get("available") and proof.get("undischarged"):
                rows.append({"unit": uid,
                             "unmet": [u["obligation"] for u in proof["undischarged"]]})
        return {"available": True, "units": len(unit_ids), "unmet": rows}
    except Exception as exc:  # noqa: BLE001 - a proof read must never break a close report
        sdlc_md.debug("sprint_report._proof_coverage", exc)
        return {"available": False, "units": 0, "unmet": []}


def _proof_lines(rep: dict) -> list[str]:
    """Declared proof against delivered proof. An unmet obligation is NAMED with its unit: a
    count says how much went unproven and not what, and the trade is only reviewable if the
    reader can see which proof was dropped."""
    cov = rep.get("proof") or {}
    if not cov.get("available"):
        return []
    if not cov["unmet"]:
        return [f"Proof: every obligation the test strategy assigned this batch was "
                f"discharged across {cov['units']} unit(s)."]
    out = [f"Proof: {len(cov['unmet'])} of {cov['units']} unit(s) reached terminal with a "
           f"DECLARED obligation nobody discharged. Both suites can be green and the gate can "
           f"pass while this is true - nothing else compares the two sides:"]
    out.extend(f"  {r['unit']}: {', '.join(r['unmet'])}" for r in cov["unmet"])
    return out


def _seam_coverage(root: Path, unit_ids: list[str]) -> dict:
    """Which pairs of this batch shared a surface, and which of those nobody owned.

    Reported at the CLOSE because that is where a batch can still be judged as a batch. A run
    that shipped with unowned seams is not the same as one whose pairs were all accounted for,
    and a report that omits the difference lets the second read like the first."""
    try:
        import refine  # noqa: PLC0415 - deferred sibling
        seams = refine.seam_map(root, unit_ids)
    except Exception as exc:  # noqa: BLE001 - a seam read must never break a close report
        sdlc_md.debug("sprint_report._seam_coverage", exc)
        return {"available": False, "total": 0, "unowned": []}
    return {"available": True, "total": len(seams),
            "unowned": [s for s in seams if not s["owned"]]}


def _seam_lines(rep: dict) -> list[str]:
    """Seam coverage beside the points. An unowned seam is NAMED rather than counted: a number
    tells a reader how many pairs went unaccounted for and not which ones, and the whole value
    of the report is that somebody can go and look."""
    cov = rep.get("seams") or {}
    if not cov.get("available"):
        return []
    if not cov["total"]:
        return ["Seams: no pair in this batch shared a declared file."]
    unowned = cov["unowned"]
    if not unowned:
        return [f"Seams: {cov['total']}, all owned - each pair stated what it must not regress."]
    out = [f"Seams: {cov['total']}, of which {len(unowned)} shipped with NO OWNER - a pair "
           f"nobody was asked about, which is the state every contradicting pair of "
           f"RUN-01KYKVZM was in:"]
    out.extend(f"  {' + '.join(s['units'])} share {', '.join(s['shared'])}" for s in unowned)
    return out


# --- The compulsory sprint checklist ---------------------------------------------------
#
# A sprint's compulsory items were stated nowhere, so nothing could hold them and the close
# became an interview: what was dropped, what crept in and what is carried were known only to
# whoever ran it. The set below is not a list somebody thought of. It is one row per STAGE of
# the cycle this project actually runs, plus the FIGURES a close re-derives every time.
#
# All but one row is DERIVED. A checklist that asks an agent to retype what the tree already
# holds gets filled in with what the agent REMEMBERS, which is the failure the derived index
# exists to prevent. The exception is the carried known issues: whether an open defect stops
# the ship is a judgement, so it is recorded in the retro and read back here, and its absence
# is reported rather than assumed benign.

#: The waiver subject family, read by `decisions.record_waiver` / `waiver_for`. A close may
#: proceed without one compulsory item, but only on a recorded waiver naming the item and its
#: reason - on the same terms as a conformance waiver, and through the SAME primitive rather
#: than a second one that drifts. Scope tail is the item id: `rule:sprint-checklist:<item>`.
WAIVABLE_RULES = ("rule:sprint-checklist",)
WAIVER_SUBJECT = "rule:sprint-checklist"


def waiver_command(item: str = "<item>") -> str:
    """The checklist waiver remedy, with `<why>` and `<the operator>` left for its reader to
    fill. Every surface that prints one prints this, so none can drop `--authorised-by`, which
    `decisions.py waive` refuses a checklist waiver without."""
    return (f"decisions.py waive --subject {WAIVER_SUBJECT}:{item} --rationale '<why>' "
            f"--authorised-by '<the operator>'")

#: A STAGE row is exactly one of these three. Evidence that cannot be READ is `not-run`, with
#: the reason in `detail`: this checklist certifies that a stage can be SHOWN to have happened,
#: and an unreadable record shows nothing. That is the conservative direction - the alternative
#: reports a ceremony as held on the strength of a file nobody could open.
RAN, NOT_RUN, WAIVED = "ran", "not-run", "waived"
#: Unsatisfied, and PAST the last command that could still have satisfied it. Reported with the
#: command that should have enforced it, and never held against the close: a gate whose only
#: exit at firing time is a waiver is a receipt rather than a gate.
EXPIRED = "expired"
#: The window that is still open when the checklist runs. Every other window has shut by then,
#: because the checklist is composed BY the close.
CLOSE_WINDOW = "sprint close"
#: A FIGURE row is answered when its value could be derived, unanswered when it could not.
ANSWERED, UNANSWERED = "answered", "unanswered"
#: A row whose figure this run gives nothing to measure - no cost meter, no run record to join.
#: Neither answered nor outstanding: nothing is known to be wrong, so it is no known issue, and
#: nothing is known to be right, so it is never read as ok. The report's appendix lists it as
#: `not measured`, with the reason.
UNMEASURABLE = "not-measured"
#: A row whose question does not arise for this project at all. Omitted from the checklist
#: rather than reported: a row that cannot apply is not a gap and not a measurement.
NOT_APPLICABLE = "not-applicable"

STAGE, FIGURE = "stage", "figure"
DERIVED, RECORDED = "derived", "recorded"

#: `sprint` verbs that are NOT a stage of the cycle: the close container itself, and the
#: mechanics a run uses between stages. EVERY OTHER sprint verb must map to a checklist row -
#: which is what makes the drift guard non-circular. Add a ceremony verb tomorrow and the guard
#: fails until it is either given a row or declared here as mechanics; a guard that compared
#: the checklist against a list derived from the checklist would pass by construction.
#: Verbs of the ceremony scripts that are NOT a stage of the cycle - a query, a repair, or the
#: close itself. Keyed by script, because the guard walks every script the rows name and a flat
#: list would exempt `show` everywhere on the strength of one script having it.
#:
#: The direction of failure is deliberate. A ceremony verb missing from a row appears in
#: `uncovered` and the guard fires; a NON-ceremony verb missing from here does the same and
#: somebody adds it. The list can over-report, never under-report - which is the opposite of
#: an enumerated list that silently exempts what it forgot. The other direction is `stale`:
#: an entry naming a verb its script no longer exposes is reported, not silently kept.
NON_CEREMONY_VERBS = {
    # `next` sits with `plan` on the OPENING side of a run, not the closing one: it resolves a
    # queued charter into a batch and opens from it. A close-checklist row would be asking the
    # close to certify something that happened before the run began.
    # `sign` is the close's own last act: the operator's one signature over the report this
    # checklist feeds, recorded on the report page and the run. A checklist row for it could
    # only ever read pending when the page is composed.
    # `cost` is a read-only report of where a session's tokens went; it certifies nothing.
    # `handoff` and `resume` carry an open run into a fresh session through its resume brief;
    # they move no unit and certify nothing.
    # `drive` runs the `lane` verbs in sequence during the run, as `lane` itself does; the close
    # certifies their results, never the command that chained them.
    # `spend-correction` appends a corrected spend for a run already sealed to a ledger beside
    # the reports; the run it corrects was certified at its own close.
    "sprint": ("appetite", "close", "boundary", "report", "sign",
               "reopen", "stop", "decision", "batch", "lane", "next", "queue", "call", "cost",
               "handoff", "resume", "drive", "spend-correction"),
    # `approach` reviews an approach note before code; the close certifies the code review.
    "critic": ("approach", "brief", "caller-check", "correct", "self-check", "show",
               "supersede"),
    "handoff": ("show",),
    # `evidence` renders the signed reports onto a page after the runs are signed; it reads
    # the record and certifies nothing a close could hold.
    "sprint_report": ("evidence", "disclose"),
    # `trace` reads an escaped bug back to the unit and verdict that let it through, and
    # `to-class` turns its root cause into a failure class; both are post-release records, run
    # after a defect is found, so no close can certify them. `failure-rate` reads the release
    # records and incidents into an advisory figure; it certifies nothing either.
    "escape": ("failure-rate", "to-class", "trace"),
    # A persona's learnings are recorded and read between runs; no verb certifies a close.
    "persona_memory": ("add", "approve", "approve-brief", "learn-brief", "list", "propose",
                       "recall"),
    "lessons": ("add", "carried", "carry", "class-add", "class-files", "classes", "list",
                "propose", "prune", "rank", "recall", "repeats", "revalidate", "violated"),
    "retro": ("accuracy", "collate", "cost-baseline", "dispose", "estimator", "extract",
              "known-issues", "seats", "velocity"),
}

#: The compulsory set. `resolver` is resolved through `globals()` at call time, like the close
#: chain's steps, so a test can patch one row without rebuilding the table. `command` is the
#: shipped command that HOLDS the stage, and the drift guard checks it still resolves.
CHECKLIST = (
    {"id": "reconciled-before-plan", "kind": STAGE, "authority": DERIVED,
     "window": "sprint plan",
     "title": "Index drift zero before the plan", "command": "sprint plan",
     "resolver": "_ck_reconciled"},
    {"id": "goal-seat-reviewed", "kind": STAGE, "authority": DERIVED,
     "window": "sprint plan",
     "title": "Sprint Goal stated and seat-reviewed BEFORE the plan",
     "command": "sprint goal-review", "resolver": "_ck_goal_seat_review"},
    {"id": "batch-groomed", "kind": STAGE, "authority": DERIVED,
     "window": "sprint plan",
     "title": "Batch groomed - nothing ungroomed admitted", "command": "sprint breakdown",
     "resolver": "_ck_batch_groomed"},
    {"id": "run-opened", "kind": STAGE, "authority": DERIVED,
     "window": "sprint plan",
     "title": "Batch approved and the run opened", "command": "sprint plan",
     "resolver": "_ck_run_opened"},
    {"id": "closing-review", "kind": STAGE, "authority": DERIVED,
     "title": "Closing full-diff review", "command": "critic record",
     "resolver": "_ck_closing_review"},
    {"id": "tick-verification", "kind": STAGE, "authority": DERIVED,
     "title": "Ticked criteria the tree supports", "command": "sprint report",
     "resolver": "_ck_tick_verification"},
    {"id": "goal-judged", "kind": STAGE, "authority": DERIVED,
     "title": "Sprint Goal judged", "command": "sprint goal-verdict",
     "resolver": "_ck_goal_judged"},
    {"id": "retro", "kind": STAGE, "authority": DERIVED,
     "title": "Retro written and structurally complete", "command": "retro validate",
     "resolver": "_ck_retro"},
    {"id": "lessons", "kind": STAGE, "authority": DERIVED,
     "title": "Lessons extracted from the batch", "command": "lessons summary",
     "resolver": "_ck_lessons"},
    {"id": "planned-vs-delivered", "kind": FIGURE, "authority": DERIVED,
     "title": "Planned against delivered", "command": "sprint report",
     "resolver": "_ck_planned_vs_delivered"},
    {"id": "not-delivered", "kind": FIGURE, "authority": DERIVED,
     "title": "Dropped, held and carried over, each with its reason", "command": "sprint batch",
     "resolver": "_ck_not_delivered"},
    {"id": "scope-creep", "kind": FIGURE, "authority": DERIVED,
     "title": "Scope creep, as a count and a ratio", "command": "sprint report",
     "resolver": "_ck_scope_creep"},
    {"id": "coverage-consistency", "kind": FIGURE, "authority": DERIVED,
     "title": "Coverage computed once, and the two readings agree",
     "command": "sprint report", "resolver": "_ck_coverage_consistency"},
    {"id": "doc-surface", "kind": FIGURE, "authority": DERIVED,
     "title": "Verbs the tooling ships that the documentation does not name",
     "command": "sprint report", "resolver": "_ck_doc_surface"},
    {"id": "review-attribution", "kind": FIGURE, "authority": DERIVED,
     "title": "Who reviewed what, under which seat, over how many lenses",
     "command": "critic record", "resolver": "_ck_review_attribution"},
    {"id": "impediments", "kind": FIGURE, "authority": DERIVED,
     "title": "Blocked units and unresolved operator decisions", "command": "sprint decision",
     "resolver": "_ck_impediments"},
    {"id": "known-issues", "kind": FIGURE, "authority": RECORDED,
     "title": "Known issues carried, each with its stop-ship ruling",
     "command": "retro validate", "resolver": "_ck_known_issues"},
    {"id": "cost", "kind": FIGURE, "authority": DERIVED,
     "title": "Cost, velocity and estimate accuracy", "command": "sprint report",
     "resolver": "_ck_cost"},
)

#: The states that leave a compulsory item OUTSTANDING, and so hold the close.
_OUTSTANDING = (NOT_RUN, UNANSWERED)


def _terminal(root: Path, uid: str) -> tuple[str, bool]:
    """`(status, is_terminal)` for a unit id. `("", False)` when the unit cannot be found -
    unknown is never terminal, because counting an unreadable unit as delivered is the one
    error that inflates every figure above it."""
    found = sdlc_md.find_by_id(root, uid)
    if not found:
        return "", False
    path, type_ = found
    status = (sdlc_md.extract_field(sdlc_md.read_text_safe(path), "Status") or "").strip()
    return status, status in sdlc_md.terminal_statuses(type_)


def _planned_ids(run: dict | None) -> list[str]:
    """The batch as APPROVED, reconstructed from the run's own change ledger.

    `batch` holds the batch as it stands NOW: a drop removes from it and an add appends. So the
    planned set is the current batch, minus everything added during the run, plus everything
    dropped from it - which is the only way a report can put commitment beside actual without
    an operator retyping the plan from memory.
    """
    if not run:
        return []
    ids = [sdlc_md.norm_id(u) for u in (run.get("batch") or [])]
    added, dropped = set(), []
    for change in run.get("batch_changes") or []:
        uid = sdlc_md.norm_id(change.get("id") or "")
        if not uid:
            continue
        if change.get("action") == "add" and not change.get("note"):
            added.add(uid)
        elif change.get("action") == "drop":
            dropped.append(uid)
    # Rebuilt by filtering rather than mutating in place: the confinement roster's write
    # detector is deliberately over-inclusive and cannot tell `list.remove` from `os.remove`,
    # so a read-only module was being censused as a workspace writer.
    kept = [u for u in ids if u not in added]
    return kept + [u for u in dropped if u not in kept]


def _ck_reconciled(ctx: dict) -> tuple:
    rec = (ctx["run"] or {}).get("preplan_reconcile")
    if not isinstance(rec, dict):
        return (NOT_RUN, "no record",
                "the run carries no pre-plan reconcile record, so a drift-free census before "
                "the plan cannot be shown (`sprint plan` records one from v5)")
    drift = rec.get("drift")
    if drift:
        return (RAN, f"{drift} drift item(s)",
                "the plan read a census that had drifted; selection reads file Status, so a "
                "stale index misleads it")
    return (RAN, "drift 0", "")


def _ck_goal_seat_review(ctx: dict) -> tuple:
    # The SPRINT GOAL, not the run's `goal` field - that one holds the pipeline RUNG
    # (plan/design/done), and reviewing the goal-review record against "done" reported every
    # sprint as having had its goal reviewed for a different goal.
    goal = ctx.get("sprint_goal") or (ctx["run"] or {}).get("sprint_goal")
    if not goal:
        return (NOT_RUN, "no goal",
                "the plan recorded no Sprint Goal, so there was nothing for a seat to review; "
                "the batch is judged as a batch")
    try:
        import sprint  # noqa: PLC0415 - deferred, like every sibling read here
        status = sprint.goal_review_status(ctx["root"], goal)
    except Exception as exc:  # noqa: BLE001 - a checklist row never fails the report
        sdlc_md.debug("sprint_report._ck_goal_seat_review", exc)
        return (NOT_RUN, "unreadable", f"the goal-review record could not be read ({exc})")
    if not status.get("reviewed"):
        return (NOT_RUN, "no seat reviewed the goal",
                str(status.get("reason") or "")
                or "a goal no seat judged achievable before the plan is a goal the batch was "
                   "never sized against")
    seats = status.get("seats") or []
    detail = ("objections: " + "; ".join(str(o.get("seat")) for o in status["objections"])
              if status.get("objections") else "")
    return (RAN, f"{len(seats)} seat(s), {status.get('rounds', 0)} round(s)", detail)


def _ck_batch_groomed(ctx: dict) -> tuple:
    plan = ctx.get("plan") or {}
    bd = plan.get("breakdown")
    if not isinstance(bd, dict):
        return (NOT_RUN, "no plan record",
                "the plan record is absent or carries no breakdown, so the grooming gate's "
                "verdict on this batch cannot be shown")
    ungroomed = bd.get("ungroomed") or []
    if ungroomed:
        names = ", ".join(str(u.get("id")) for u in ungroomed[:6])
        return (RAN, f"{len(ungroomed)} ungroomed admitted",
                f"the gate flagged {names} and the batch was planned anyway")
    return (RAN, "0 ungroomed", "")


def _ck_run_opened(ctx: dict) -> tuple:
    run = ctx["run"] or {}
    if not run.get("run_id"):
        return (NOT_RUN, "no run",
                "no run state names this sprint's units, so the batch it was approved with "
                "cannot be recovered - every planned-against-delivered figure below is blind")
    return (RAN, f"{run['run_id']} ({len(run.get('batch') or [])} unit(s))", "")


#: The one verdict that COVERS a unit. Compared against an upper-cased cell, because the
#: ledgers are written by two different recorders and a case-sensitive match against one
#: spelling is how a recorded approval comes to satisfy nothing.
_APPROVE = "APPROVE"


def _verdict_entries(ctx: dict) -> list[tuple]:
    """Every batch verdict in `ctx['sprint_reviews']` and each unit's per-unit verdict in
    `ctx['unit_verdicts']`, as `(sort_key, verdict, units)`, in order.

    Ordered by the recorded stamp with a stable tiebreak: append order between batch rows, and
    the verdict for a per-unit row (below). NOT by date alone: `record_verdict` writes a date
    with no time, so two verdicts recorded in one sitting tie, and a date-keyed `max()` would
    pick either, which turns "the later verdict wins" into a coin toss on exactly the case
    US0593's AC3 is about.
    """
    entries: list[tuple] = []
    for i, row in enumerate(ctx.get("sprint_reviews") or []):
        cell = str(row.get("units") or "")
        units = [sdlc_md.norm_id(u) for u in re.split(r"[,;\s]+", cell) if u.strip()]
        entries.append(((str(row.get("date") or ""), 0, i),
                        str(row.get("verdict") or "").strip().upper(), units))
    # BG0962: the per-unit ledger too. The batch ledger is frozen history, so folding it alone
    # left a unit REJECTed there unresolved after any number of per-unit APPROVEs, and a run whose
    # every unit was approved could not close. Each unit contributes `critic.verdict_for`'s answer,
    # which keeps the rule for what answers a REJECT, ordered by its date against the batch rows.
    # The ledgers record days, not times, so a same-day tie cannot say which came second: a
    # per-unit APPROVE sorts before that day's batch rows and any other verdict after them, so the
    # tie fails closed while the batch rows keep their own append order between themselves.
    for unit, row in (ctx.get("unit_verdicts") or {}).items():
        if not row:
            continue
        verdict = str(row.get("verdict") or "").strip().upper()
        entries.append(((str(row.get("date") or ""), -1 if verdict == _APPROVE else 1, 0),
                        verdict, [sdlc_md.norm_id(unit)]))
    entries.sort(key=lambda e: e[0])
    return entries


def _coverage(ctx: dict) -> dict | None:
    """THE coverage reading, computed once and cached on the context.

    One question - is this unit covered by an independent pass? - was being answered by three
    computations that could disagree, and did: one close reported `9/9 covered`, `0 covered, 37
    uncovered` and `71 recorded passes` about the same batch. A report that contradicts itself
    is a fact about the report, and the reader has no way to tell which number to believe.

    `sprint.review_coverage` is the canonical one: it reads the per-unit verdict and the frozen
    batch review, each proving independence the same way, and it is already what the close chain
    refuses on. Making the checklist rows read it means the close
    and the page it prints cannot diverge.

    None is not an empty reading. An unresolvable answer must not read as "nothing is covered",
    which would refuse every close for a reason that is really "we could not look".
    """
    if "_coverage" in ctx:
        return ctx["_coverage"]
    try:
        import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
        out = sprint.review_coverage(ctx["root"], list(ctx.get("units") or []))
    except Exception as exc:  # noqa: BLE001 - a report must not die on a ledger read
        sdlc_md.debug("sprint_report._coverage", exc)
        out = None
    ctx["_coverage"] = out
    return out


def _ck_coverage_consistency(ctx: dict) -> tuple:
    """Do the two readings of coverage agree?

    The shared reading is the authority; `critic.coverage_counts` is the independent one the
    attribution row's breakdown rests on. If they disagree, the report is contradicting itself
    and NOTHING previously noticed - so the disagreement is the finding, named with both
    figures, rather than a silently-picked winner.
    """
    units = list(ctx.get("units") or [])
    if not units:
        return (ANSWERED, "no units", "")
    cov = _coverage(ctx)
    if cov is None:
        return (UNANSWERED, "unreadable",
                "the coverage reading could not be taken, so the two cannot be compared - "
                "which is not the same as their agreeing")
    shared = sum(1 for u in units if (cov.get(u) or {}).get("covered"))
    try:
        import critic  # noqa: PLC0415
        states = critic.coverage_counts(ctx["root"], units)
        other = len(states[critic.COVERAGE_APPROVED])
    except Exception as exc:  # noqa: BLE001
        sdlc_md.debug("sprint_report._ck_coverage_consistency", exc)
        return (UNANSWERED, "unreadable", f"the verdict ledger could not be read ({exc})")
    if shared != other:
        return (UNANSWERED, f"{shared} vs {other} of {len(units)}",
                f"two readings of one question disagree: the shared reading says {shared} "
                f"unit(s) covered, the verdict ledger says {other}. A report contradicting "
                f"itself is a fact about the report - decide which lane is wrong before "
                f"believing either figure")
    return (ANSWERED, f"{shared}/{len(units)} covered, both readings agree", "")


def _carries_answered_through_bug(ctx: dict, units: list[str]) -> set[str]:
    """The units of `units` carried at the review cap whose carrying bug answers the carry
    (`_carry_bug_answered`) inside the run: their own latest REJECT is the carry, not an open
    verdict, so the closing review does not name them."""
    run = ctx.get("run") or {}
    changes = [c for c in run.get("batch_changes") or [] if isinstance(c, dict)]
    if not changes:
        return set()
    try:
        import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
        verdicts = critic.read_verdicts(ctx["root"])
    except Exception as exc:  # noqa: BLE001 - a report must not die on a ledger read
        sdlc_md.debug("sprint_report.carries_answered", exc)
        return set()
    bug_rows = _carry_bug_rows(ctx["root"], run, verdicts,
                               (run.get("started_at"), run.get("ended_at")))

    wanted = set(units)
    return {u for c in changes
            if (u := sdlc_md.norm_id(c.get("id") or "")) in wanted
            and _carry_bug_answered(ctx["root"], c, run.get("batch"), bug_rows)}


def _ck_closing_review(ctx: dict) -> tuple:
    """Does an APPROVE cover EVERY unit in the batch?

    This row counted recorded passes and reported `ran` over four rounds of which three
    rejected. A count cannot see a verdict, and a batch of twelve with one approval is not a
    reviewed batch - so the quantifier is every unit, and the answer is the LAST verdict
    recorded against each, because a REJECT is a verdict on a revision rather than a property
    of the work.
    """
    entries = _verdict_entries(ctx)
    latest: dict[str, str] = {}
    for _key, verdict, units in entries:
        for unit in units:
            latest[unit] = verdict
    units = [sdlc_md.norm_id(u) for u in (ctx.get("units") or [])]
    # WHETHER a unit is covered comes from the shared reading; the verdict fold only says WHY,
    # because `review_coverage` reports a rejection and an absence identically and the operator
    # needs those apart. One computation decides, the other explains - never two deciding.
    # Consulted even when neither batch ledger holds a row: the lean loop reviews each unit
    # once, with `critic record`, and that per-unit verdict is what the shared reading counts.
    cov = _coverage(ctx) if (entries or units) else None
    if not entries and not any((cov or {}).get(u, {}).get("covered") for u in units):
        return (NOT_RUN, "none recorded",
                "no full-diff pass over this batch is recorded; the close certifies that a "
                "review happened, it does not perform one")
    if cov is None:
        return (NOT_RUN, "coverage unreadable",
                "the coverage reading could not be taken, so this row cannot say whether the "
                "batch was reviewed - which is not the same as its not having been")
    # BOTH, never one. The shared reading is the authority on COVERAGE - that is US0596 - but
    # a recorded non-APPROVE verdict is terminal for the unit, which is US0593, and delegating
    # the whole decision voided it: `review_coverage`'s negative test reads only the per-unit
    # verdict ledger, so an adversarial-evidence row or a stale APPROVE under a later sprint
    # REJECT cleared the row and printed "N unit(s) approved" over a batch nobody had cleared.
    # A delivery review caught it by executing the case; two of US0593's own mutants had gone
    # from killed to surviving in the commit that was supposed to unify the readings.
    carried = _carries_answered_through_bug(ctx, units)
    open_units = [u for u in units if u not in carried
                  and (not (cov.get(u) or {}).get("covered")
                       or (latest.get(u) and latest[u] != _APPROVE))]
    rejected = [u for u in open_units if latest.get(u) and latest[u] != _APPROVE]
    # EVERY open unit lands in one of the two buckets. The residue - uncovered, verdict present,
    # verdict is an APPROVE - matched neither test, so it fell through both and the row reported
    # `ran` over a unit the shared coverage reading calls uncovered. That is the row certifying a
    # review the coverage reading says did not happen, which is the one thing it exists to refuse.
    # An APPROVE recorded against a unit no independent pass covers is not coverage; it is a
    # verdict with nothing behind it.
    rejected_set = set(rejected)
    unreviewed = [u for u in open_units if u not in rejected_set]
    if rejected or unreviewed:
        # The VALUE has to say which of the two outstanding states this is. Outstanding because
        # the verdicts were read and did not clear is a different fact from outstanding because
        # nothing was found, and only the first means somebody should go and re-review.
        parts = []
        if rejected:
            parts.append(f"{len(rejected)} unresolved")
        if unreviewed:
            parts.append(f"{len(unreviewed)} unreviewed")
        named = ", ".join(sorted(rejected + unreviewed)[:6])
        return (NOT_RUN, f"{', '.join(parts)} of {len(units)} unit(s)",
                f"no APPROVE covers: {named} - the row reads each unit's latest verdict, so a "
                f"batch is reviewed only when every unit in it is")
    return (RAN, f"{len(units)} unit(s) approved", "")


#: A criterion the author ticked. The `[x]` is a human saying "I checked this"; the row below
#: asks whether the tree agrees.
_TICKED_RE = re.compile(r"^\s*[-*]\s+\[[xX]\]\s+(?:\*\*(AC\d+)[^*]*\*\*[:\s]*)?(.*)$")


#: "This tree has no commits", as distinct from `None` - "the diff could not be taken". A row
#: that cannot tell them apart certifies the same way for a repository nobody has committed to
#: and for one it simply failed to read.
NO_HISTORY = "no-history"


def _changed_paths(root: Path, base_ref: str):
    """The paths this run changed, or None when the diff cannot be taken.

    THE SEAM. It is drawn around the SOURCE of the changed set, never around the comparison the
    row makes with it: a fixture that patches the comparison patches away the very thing under
    test, and both of this row's mutants with it.

    None is not an empty set. "The diff could not be taken" and "nothing changed" lead to
    opposite verdicts here - the first means the row cannot judge, the second means every tick
    is contradicted - and collapsing them is how a row comes to certify what it could not check.
    """
    if not str(base_ref or "").strip():
        return None
    try:
        import subprocess  # noqa: PLC0415 - deferred, like every sibling read here
        # VERIFY THE REF FIRST, and pass it after `--`. `f"{base_ref}...HEAD"` builds one argv
        # token from an unvalidated string, so a ref of `--output=<path>` is parsed by git as an
        # OPTION: it writes that file, exits 0, and returns an empty diff - which this row would
        # read as "nothing changed" and report every tick contradicted. A guard that can be
        # turned into a file write by its own input is not a guard.
        ok = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{base_ref}^{{commit}}"],
                            cwd=str(root), capture_output=True, text=True, timeout=30)
        if ok.returncode != 0:
            # WHY the ref did not resolve, asked of GIT and never of the filesystem. `git init`
            # with no commits leaves a `.git` an `exists()` probe calls present while `rev-parse`
            # still fails, so a filesystem answer reports "there is history here" for the one
            # case that has none. NO_HISTORY is a distinct verdict from None: "this tree has no
            # commits" is a fact about the tree, while None is the row admitting it could not
            # look, and collapsing them is how a preview came to say `diff unreadable` about a
            # repository that was simply empty.
            head = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "HEAD"],
                                  cwd=str(root), capture_output=True, text=True, timeout=30)
            return NO_HISTORY if head.returncode != 0 else None
        # `check=True`, so a failing diff raises into the handler below rather than taking a
        # second return path of its own. One way out for every "cannot look", because the branch
        # that had its own `return` was unreachable once the ref is verified first - and an
        # unreachable branch that flips None to an empty set is a hazard nothing can pin.
        out = subprocess.run(["git", "diff", "--name-only", f"{base_ref}...HEAD", "--"],
                             cwd=str(root), capture_output=True, text=True, timeout=60,
                             check=True)
        return {ln.strip() for ln in out.stdout.splitlines() if ln.strip()}
    except Exception as exc:  # noqa: BLE001 - an unreadable diff judges nothing
        sdlc_md.debug("sprint_report._changed_paths", exc)
        return None


#: A story's claim is not a checkbox. `### ACn` headings are stamped `- **Verified:** yes (date)`
#: by `verify_ac.py`; the `- [x]` box is the BUG convention. Reading only the box made this row
#: inert for every story in the corpus - 0 of 651 - including the very unit whose two false
#: ticks are the rationale this row cites.
_VERIFIED_RE = re.compile(r"^\s*[-*]\s+\*\*Verified:\*\*\s*(yes|true)\b", re.I)


def _ticked_criteria(text: str) -> list[str]:
    """The criteria this unit's own body claims are done, named, in every convention.

    A `- **ACn:**` bullet (or an unticked `- [ ] **ACn**`) stands where a `### ACn` heading
    stands: the `Verified: yes` stamp under it is the claim, and the bullet alone is not. The
    lean story shape is written that way, and reading only headings and boxes examined none of
    a batch written in it. Each bullet closes the one before it, so a stamp is never credited to
    an earlier, unstamped criterion.

    Returns the criterion ids, so a caller reporting them names `AC2` rather than a line index.
    """
    out, heading = [], None
    for line in sdlc_md.criteria_section(text).splitlines():
        h = sdlc_md.AC_HEADING_RE.match(line.strip())
        if h:
            heading = h.group(1)
            continue
        m = _TICKED_RE.match(line)
        bullet = sdlc_md.AC_BULLET_RE.match(line)
        if m:
            out.append(m.group(1) or heading or "an unnamed criterion")
            if bullet:
                heading = None      # a ticked bullet is its own claim; its stamp adds nothing
            continue
        if bullet:
            heading = bullet.group(1)
            continue
        if heading and _VERIFIED_RE.match(line):
            out.append(heading)
            heading = None
    return out


def _ticks_on_a_design_rung(ctx: dict, rung: str) -> tuple:
    """The tick question a `design` rung actually owes.

    A tick asserts a criterion is MET. A `design` rung's PRODUCT is authored criteria that are
    deliberately RED - every one unticked by definition - so "do the ticks match the diff?"
    cannot be ANSWERED here, only waived. The row therefore held every design close as a
    compulsory unanswered item and printed the waiver command as its own remedy. D0144 waived
    it once; a row whose only exit is a waiver trains the operator to waive.

    So it asks the question this rung DOES owe - that nothing is ticked yet - converting an
    unanswerable item into one that would catch a criterion ticked before the behaviour
    existed, which nothing checks today.

    NEVER BLOCKING where a unit was actually read. `checklist` is not in
    `_DEFERRABLE_CLOSE_STAGES`, so an outstanding row here is a hard refusal with no bounded
    exit - the shape this exists to remove, not to relocate. A tick on a design rung is worth
    SAYING, and refusing it is a job for the rung's own gates rather than this row's.

    SCOPED TO `design`, NOT TO "not `done`", and the distinction is a review finding against the
    first cut of this repair - the SECOND time this repository has made it, after BG0582's
    sibling readers were rejected for exactly it at their own round two. `plan` and `triage` are
    also non-build rungs and their product is NOT grooming: `--goal plan` selects, sequences and
    estimates already-groomed units, so telling such a run that "a plan rung's exit is criteria
    that are authored and still RED" is false, and switching this gate off for it lets an
    unsupported tick ship. That is the filed defect MOVED one rung over rather than closed. Those
    rungs keep exactly the behaviour they already had, which is the bar.
    """
    ticked: list[str] = []
    read = 0
    for uid in (ctx.get("units") or []):
        found = sdlc_md.find_by_id(ctx["root"], uid)
        if not found:
            continue
        read += 1
        ticked.extend(f"{uid} {ac}"
                      for ac in _ticked_criteria(sdlc_md.read_text_safe(found[0])))
    units = len(ctx.get("units") or [])
    if not read:
        # A PASS OVER NOTHING IS NOT A PASS - the same rule the build-rung branch twenty lines
        # below states and obeys. Reporting "every criterion is unticked" having opened zero
        # artefacts is the affirmative-over-an-empty-set shape this row already exists to
        # refuse, and it refuses it identically on either rung. Found by a review of the first
        # cut, which had written the honest rule beside the branch that broke it.
        return (NOT_RUN, "no unit artefact could be read",
                f"none of the {units} unit(s) in the batch resolves to a file, so nothing was "
                f"examined - which is not the same as nothing being ticked")
    if ticked:
        return (RAN, f"{len(ticked)} criterion/criteria ticked on a {rung} rung",
                f"a {rung} rung's exit is criteria that are authored and still RED, so a tick "
                f"here claims a behaviour the rung did not build: {', '.join(ticked[:8])} - "
                f"reported, not blocking, because the rung's own gate is `transition`")
    return (RAN, f"no criteria ticked, which is the {rung} rung's exit",
            f"all {units} unit(s) carry criteria that are unticked, which is what a {rung} rung "
            f"delivers; the tick-versus-diff comparison is the BUILD rung's question and is not "
            f"asked of a run that never targeted it")


def read_root(ctx: dict):
    """The tree a READ-ONLY probe should ask.

    ONE accessor, because the alternative is every probe deciding for itself and one of them
    getting it wrong: `_ck_doc_surface` asked `ctx["root"]` - a scratch holding only
    `sdlc-studio/` under a dry run - and answered `not applicable` where the same row answers
    `ran` outside a preview. That is the degradation this exists to remove, one probe over from
    where it was found.

    Defaults to `root`, so a caller that supplies no read root behaves exactly as before.
    """
    return ctx.get("read_root") or ctx["root"]


def _ck_tick_verification(ctx: dict) -> tuple:
    """Does the tree support what the units say they did?

    A tick is the author asserting a criterion is met. Two units of one run were closed on
    ticks the diff contradicted, and the checklist passed them - because nothing compared the
    claim against the surfaces the unit itself declared.
    """
    # THE RUNG IS READ FIRST, ahead of the base ref and the diff. Both of those branches return
    # NOT_RUN, and the real close resolved this row as `diff unreadable` - so a rung check
    # placed at `not examined` satisfies a fixture and leaves the observed wall standing.
    # The record comes from `ctx["run"]`, which `_run_record` already resolved as the run
    # covering THESE units, so the rung read is the one this sprint was driven to rather than
    # whatever run happens to be open now.
    try:
        import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
        rung = sprint.run_rung(ctx.get("run") or {})
    except Exception as exc:  # noqa: BLE001 - a report must not die on a state read
        sdlc_md.debug("sprint_report._ck_tick_verification.rung", exc)
        rung = "done"
    if rung == "design":
        return _ticks_on_a_design_rung(ctx, rung)
    base = ""
    try:
        base = run_state.base_ref(ctx["root"])
    except Exception as exc:  # noqa: BLE001
        sdlc_md.debug("sprint_report._ck_tick_verification.base", exc)
    if not str(base).strip():
        # REFUSE on an unrecorded base ref rather than falling back to HEAD. A fallback treats
        # everything as changed, passes every tick, and reproduces the exact defect this row
        # exists to catch - while reporting itself green.
        return (NOT_RUN, "no base ref",
                "the run recorded no base ref, so no diff can be taken and no tick can be "
                "checked against one; this row refuses rather than assuming everything changed")
    changed = _changed_paths(read_root(ctx), base)
    if changed is NO_HISTORY:
        # NAMED, not folded into "unreadable". The remedies are opposite: an unreadable diff is
        # something to investigate, while a tree with no commits is a state to commit out of.
        return (NOT_RUN, "no git history here",
                f"this tree carries no commits, so there is nothing for {base} to diff against - "
                "which is a fact about the tree, not this row failing to read it")
    if changed is None:
        return (NOT_RUN, "diff unreadable",
                f"the diff against {base} could not be taken, so the ticks are unjudged - "
                "which is not the same as supported")
    contradicted, examined = [], 0
    for uid in (ctx.get("units") or []):
        found = sdlc_md.find_by_id(ctx["root"], uid)
        if not found:
            continue
        text = sdlc_md.read_text_safe(found[0])
        ticked = _ticked_criteria(text)
        if not ticked:
            continue
        declared = [a.strip() for a in
                    str(sdlc_md.extract_field(text, "Affects") or "").split(",") if a.strip()]
        if not declared:
            continue
        examined += len(ticked)
        if any(any(c == d or c.startswith(d.rstrip("/") + "/") for c in changed)
               for d in declared):
            continue
        contradicted.extend(f"{uid} {ac}" for ac in ticked)
    if contradicted:
        return (NOT_RUN, f"{len(contradicted)} ticked criterion/criteria unsupported",
                f"ticked while the surfaces the unit declared are unchanged since {base}: "
                f"{', '.join(contradicted[:8])}")
    if not examined:
        # A PASS OVER NOTHING is not a pass. Reporting `ticks supported` having read zero ticks
        # is the affirmative-over-an-empty-set shape the sibling rows refuse by design, and it
        # is how this row read green across a whole batch while understanding one of the two
        # conventions its corpus is written in.
        return (NOT_RUN, "no ticked criteria found",
                f"none of the {len(ctx.get('units') or [])} unit(s) carries a criterion this "
                f"row can read, so nothing was checked - which is not the same as everything "
                f"being supported")
    return (RAN, f"{examined} ticked criterion/criteria supported by the diff since {base}", "")


def _ck_goal_judged(ctx: dict) -> tuple:
    if not ctx.get("sprint_goal"):
        return (NOT_RUN, "no goal to judge",
                "the plan set no goal, so the run is judged as a batch - `goal-verdict` "
                "refuses to invent alignment after the fact")
    gv = ctx.get("goal_verdict")
    if not gv or not gv.get("verdict"):
        return (NOT_RUN, "unjudged",
                "the goal was stated and never judged, which is the state a green unit count "
                "reads as success from")
    judged = (ctx.get("run") or {}).get(CLOSE_GOAL_JUDGEMENT)
    if not isinstance(judged, dict):
        if ctx.get("closing"):
            return (NOT_RUN, "goal panel not yet read",
                    f"the author judged the goal {gv['verdict']}; the close records the goal "
                    f"panel after this step and reads the checklist again once it has, so "
                    f"this row is held back from the verdict only until then")
        return (RAN, str(gv["verdict"]), str(gv.get("note") or ""))
    panel = str(judged.get("panel") or "")
    if panel.upper().startswith("UNANSWERED"):
        return (NOT_RUN, "goal panel silent",
                f"the author judged the goal {gv['verdict']}, but the goal panel was "
                f"UNANSWERED with every seat silent: {panel} - answer the panel, or waive "
                f"this row on the record")
    return (RAN, str(gv["verdict"]), str(gv.get("note") or ""))


def _ck_retro(ctx: dict) -> tuple:
    val = ctx.get("retro_validate") or {}
    if not val:
        return (NOT_RUN, "no retro", "no retro was resolved for this close")
    # A retro that was never WRITTEN is not a retro that ran badly. `retro.validate` reports a
    # missing file as an error like any other, so the row read RAN - the ceremony reporting
    # itself as performed on the strength of a file that does not exist. `path` is None only in
    # that case, which is the distinction every other row in this table already draws.
    if val.get("path") is None:
        return (NOT_RUN, "no retro file",
                "; ".join(val.get("errors") or ["the retro named for this close was never written"]))
    if val.get("errors"):
        return (RAN, f"{len(val['errors'])} structural error(s)", "; ".join(val["errors"][:3]))
    return (RAN, "complete", "")


def _ck_lessons(ctx: dict) -> tuple:
    lessons = (ctx.get("retro_validate") or {}).get("lessons") or []
    if not lessons:
        return (NOT_RUN, "none recorded",
                "a sprint that recorded no lesson either learned nothing or wrote nothing "
                "down, and only one of those is worth repeating")
    return (RAN, f"{len(lessons)} recorded", "")


def close_report(summary: dict) -> str:
    """What the close TELLS the operator: shipped, carried, cost, findings.

    Being informed is the operator's half of human-in-the-lead. If they are not a step in the
    machine, the machine has to reach them - so the close says what happened rather than
    leaving a file to be discovered.

    An absent figure is NAMED absent, never dropped. A missing line reads as nothing to
    report, and "not attributable" and "nothing happened" are different facts - only one of
    them means somebody should go and look.
    """
    def _listing(items, empty: str) -> str:
        items = [str(i) for i in (items or []) if str(i).strip()]
        return "\n".join(f"    - {i}" for i in items) if items else f"    {empty}"

    cost = summary.get("cost") or {}
    tokens = cost.get("tokens")
    points = cost.get("points")
    priced = cost.get("priced")
    if isinstance(priced, int):
        # D0390: the headline is the priced cost, the input + output + cache-write sum a
        # component beside it.
        cost_line = f"    {priced:,} {run_state.PRICED_LABEL}"
        if isinstance(points, int) and points:
            cost_line += f" over {points} points ({priced // points:,}/point)"
        if cost.get("supplied"):
            # The run's token actual adds a supplied delegated total; this figure does not.
            cost_line += (f"; the {cost['supplied']:,} tokens supplied by {cost.get('agents')} "
                          f"delegated agent(s) are not in it")
        cost_line += f"\n    components: {run_state.cost_components(cost)}"
        if run_state.rebased_note(cost):
            cost_line += f"\n    re-derived: {run_state.rebased_note(cost)}"
        if cost.get("floor"):
            cost_line += f"\n    {cost['floor']}"
        if not cost.get("includes_subagents"):
            cost_line += ("\n    main thread only: no subagent transcript was read, so this is "
                          "a lower bound")
    elif isinstance(tokens, int):
        cost_line = f"    {tokens:,} tokens"
        if isinstance(points, int) and points:
            cost_line += f" over {points} points ({tokens // points:,}/point)"
    else:
        cost_line = "    not attributable - no per-run figure was captured for this close"

    run = summary.get("run_id") or "this run"
    lines = [
        f"CLOSE REPORT - {run}",
        "",
        "  SHIPPED",
        _listing(summary.get("shipped"), "none - this close shipped no units"),
        "",
        "  CARRIED",
        _listing(summary.get("carried"), "none carried"),
        "",
        "  COST",
        cost_line,
        "",
        "  FINDINGS",
        _listing(summary.get("findings"), "none raised by the reviews"),
    ]
    # DEFERRED appears only on a close that deferred something. A section reading "none
    # deferred" on every ordinary close trains the eye past it, and this is the line that
    # matters on the one route where it is ever non-empty - `--file-and-close`, the exit for a
    # close that could not complete cleanly. Deferred is not waived, and the wording says so
    # here as well as in the retro, because the report is what the operator actually reads.
    if deferred := [str(d) for d in (summary.get("deferred") or []) if str(d).strip()]:
        lines += ["", "  DEFERRED (filed, not waived)", _listing(deferred, "")]
    return "\n".join(lines)


def _ck_planned_vs_delivered(ctx: dict) -> tuple:
    planned = ctx["planned"]
    if not planned:
        return (UNMEASURABLE, "unknown",
                "no run record names this sprint's units, so what it COMMITTED to cannot be "
                "recovered - only what it happened to finish")
    delivered = [u for u in ctx["units"] if _terminal(ctx["root"], u)[1]]
    pts = ctx.get("delivered_points")
    # PLANNED points too, or the row states commitment in units and actual in points and an
    # operator is left doing the arithmetic the row exists to have done. Summed from the
    # planned units' own artefacts, so it needs no plan-time forecast - an interactive sprint
    # records none, and a figure only some sprints can show is a figure nobody relies on.
    planned_pts = _planned_points(ctx["root"], planned)
    return (ANSWERED,
            f"{len(delivered)}/{len(planned)} unit(s), "
            f"{pts if pts is not None else 'unknown'}/"
            f"{planned_pts if planned_pts is not None else 'unknown'} point(s) delivered", "")


def _planned_points(root: Path, planned: list) -> int | None:
    """Summed `Points` of the PLANNED units, from their artefacts. None when not one resolves -
    an absent total and a genuine zero are different facts, and rendering both as 0 would let a
    sprint whose units all vanished read as one that committed to nothing."""
    total, seen = 0, False
    for uid in planned:
        hit = sdlc_md.find_by_id(root, uid)
        if not hit:
            continue
        seen = True
        pts = sdlc_md.read_points(sdlc_md.read_text_safe(hit[0]))
        if isinstance(pts, int) and pts > 0:
            total += pts
    return total if seen else None


def _ck_not_delivered(ctx: dict) -> tuple:
    run = ctx["run"] or {}
    if not run.get("run_id"):
        return (UNMEASURABLE, "unknown", "no run record, so no batch-change ledger to read")
    dropped = [c for c in (run.get("batch_changes") or []) if c.get("action") == "drop"]
    dropped_ids = {sdlc_md.norm_id(c.get("id") or "") for c in dropped}
    # HELD is a live state, not a log entry. `deferred_units` is append-only and `decision
    # resolve` never removes from it, so a unit whose decision was answered and which then
    # shipped rendered "held (operator decision pending)" AND counted delivered on the same
    # page. A unit is held only while a decision on it is genuinely outstanding.
    pending = {sdlc_md.norm_id(d.get("unit") or "")
               for d in (run.get("pending_decisions") or []) if not d.get("resolution")}
    held = [sdlc_md.norm_id(u) for u in (run.get("deferred_units") or [])
            if sdlc_md.norm_id(u) in pending and not _terminal(ctx["root"], u)[1]
            and sdlc_md.norm_id(u) not in dropped_ids]
    # Carried is measured against the PLANNED set, not the retro's Batch. Reading the retro
    # made a planned unit that never reached it invisible here, so the row asserted "every
    # planned unit was delivered" while planned-vs-delivered above read 1/2 on the same page.
    seen = {sdlc_md.norm_id(u) for u in ctx["units"]}
    # DISJOINT, or a unit is reported twice under two headings and the counts stop adding up -
    # the shape an independent seat found in the dropped-versus-carried pair. A planned unit
    # the retro never lists is UNACCOUNTED; one it lists but nobody finished is CARRIED.
    # ...and held, or a deferred unit the retro does not list is emitted under BOTH headings and
    # one undelivered unit reads "1 held, 1 UNACCOUNTED". Every bucket here excludes the ones
    # decided before it: dropped wins over held, held over unaccounted, unaccounted over
    # carried. One unit, one heading, or the counts stop meaning anything.
    unaccounted = [u for u in (ctx["planned"] or [])
                   if sdlc_md.norm_id(u) not in seen
                   and sdlc_md.norm_id(u) not in dropped_ids
                   and sdlc_md.norm_id(u) not in held]
    unaccounted_ids = {sdlc_md.norm_id(u) for u in unaccounted}
    carried = [u for u in (ctx["planned"] or ctx["units"])
               if not _terminal(ctx["root"], u)[1]
               and sdlc_md.norm_id(u) not in held
               and sdlc_md.norm_id(u) not in dropped_ids
               and sdlc_md.norm_id(u) not in unaccounted_ids]
    bits = []
    for c in dropped:
        bits.append(f"dropped {c.get('id')}: {c.get('reason') or 'NO REASON RECORDED'}")
    for u in held:
        bits.append(f"held {u} (operator decision pending)")
    for u in carried:
        bits.append(f"carry-over {u} ({_terminal(ctx['root'], u)[0] or 'status unreadable'})")
    for u in unaccounted:
        bits.append(f"UNACCOUNTED {u} (planned, and the retro does not list it)")
    if not bits:
        return (ANSWERED, "none", "every planned unit was delivered")
    more = len(bits) - 12
    return (ANSWERED,
            f"{len(dropped)} dropped, {len(held)} held, {len(carried)} carried over"
            + (f", {len(unaccounted)} UNACCOUNTED" if unaccounted else ""),
            "; ".join(bits[:12]) + (f" (+{more} more)" if more > 0 else ""))


def _ck_scope_creep(ctx: dict) -> tuple:
    planned = ctx["planned"]
    filed = ctx["filed_in_run"]
    if not planned:
        return (UNMEASURABLE, "unknown",
                "the planned set is unknown, so a ratio against it would be arithmetic on a "
                "number nobody can check")
    ratio = round(len(filed) / len(planned), 2)
    return (ANSWERED, f"{len(filed)} filed against {len(planned)} planned (ratio {ratio})",
            ", ".join(filed[:12]) + (f" (+{len(filed) - 12} more)" if len(filed) > 12 else ""))


#: A round is at least two reviewers on distinct lenses, whatever the diff size, because the
#: defects a lone reviewer misses are the ones that reviewer's one lens does not point at.
MIN_LENSES = 2


def _ck_doc_surface(ctx: dict) -> tuple:
    """How many enumerated verbs carry no invocable form in the hand-written documentation.

    DERIVED by calling the measurement, never a number typed into a report - a figure written
    down is one that stops being true the day after. It is the same call the gate lane makes,
    so the two cannot disagree.
    """
    import doc_coverage  # noqa: PLC0415 - the ONE applicability reader, shared with the gate lane
    if not doc_coverage.is_skill_repo(str(read_root(ctx))):
        return (NOT_APPLICABLE, "not applicable",
                "the verb surface is the skill's own documentation, which this project does not "
                "have - the row is undefined here rather than unmeasurable")
    try:
        import command_audit  # noqa: PLC0415
        r = command_audit.verb_coverage(str(read_root(ctx)))
    except Exception as exc:  # noqa: BLE001 - a report must not die on a measurement
        return (NOT_RUN, "unreadable",
                f"the verb surface could not be measured ({type(exc).__name__}: {exc})")
    return (RAN, f"{r['documented']} of {r['verbs']} verb(s) documented ({r['ratio']}%), "
                 f"{r['undocumented']} not",
            "a verb with no invocable form in the documentation is one a reader cannot find as "
            "something they could type - reported, never blocking")


def _ck_review_attribution(ctx: dict) -> tuple:
    units = ctx["units"]
    if not units:
        return (UNANSWERED, "no units", "the batch named no units")
    try:
        import critic  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001
        sdlc_md.debug("sprint_report._ck_review_attribution", exc)
        return (UNANSWERED, "unreadable", f"the verdict log could not be read ({exc})")
    def _lens(who: str) -> str:
        """The LENS a reviewer looks through: their seat, or - failing that - themselves.

        A lens is a point of view, and two reviewers sharing seat `qa` bring one. Counting
        distinct NAMES reported them as two and let a single-lens round escape the
        under-covered mark, contradicting this row's own title, `MIN_LENSES`, and the shipped
        doctrine. The fallback matters as much: a reviewer with no declared seat is not
        interchangeable with another seat-less reviewer, so they count separately rather than
        collapsing into one anonymous lens.
        """
        seat = critic.seat_for(ctx["root"], who) if who else None
        return f"seat:{seat}" if seat else f"who:{who}"

    # Approved, rejected and never opened are three different facts, so the unreviewed bucket
    # is split below by whether a verdict exists.
    states = critic.coverage_counts(ctx["root"], units)
    # A seat-less reviewer is an omission only where the project declares seats: with none
    # declared there is no seat to stand in, so the row names the reviewer and claims nothing.
    seats_declared = bool(critic._declared_reviewers(ctx["root"]))  # noqa: SLF001
    covered, rejected, uncovered, reviewers = [], [], [], set()
    # UNCOVERED comes from the shared reading, not from a second walk of the verdict ledger.
    # This row and the closing-review row above were each deciding the same question their own
    # way, which is how one close reported three different answers to it.
    shared = _coverage(ctx) or {}
    by_lane = []
    for uid in units:
        v = critic.verdict_for(ctx["root"], uid)
        # A unit with a VERDICT falls through to the covered/rejected split below - the shared
        # reading marks a rejection as not-covered, and short-circuiting here lost the
        # rejected-versus-never-opened distinction this row exists to draw. What the shared
        # reading decides is the NO-VERDICT case: covered by another lane, or covered by nothing.
        if not (shared.get(uid) or {}).get("covered") and not v:
            uncovered.append(uid)
            continue
        if not v:
            # Covered, by a lane that carries no per-unit verdict. Counted and NAMED as that
            # rather than folded into `covered` beside the verdicted ones: the first attempt did
            # fold it, and the row then printed "2 unreviewed" next to "US0001 by adversarial
            # evidence" because its figures come from a counter with no evidence lane. A row
            # that contradicts itself in one line is the thing this unit exists to remove.
            by_lane.append(f"{uid} by {(shared.get(uid) or {}).get('by') or 'an independent pass'}")
            continue
        who = (v.get("reviewer") or "").strip()
        reviewers.add(who)
        seat = critic.seat_for(ctx["root"], who) if who else None
        label = f"{uid} by {who or 'unnamed'}" + (f" ({seat or 'NO DECLARED SEAT'})"
                                                  if seats_declared else "")
        (covered if str(v.get("verdict") or "").strip().upper() == "APPROVE"
         else rejected).append(label)
    # The reviewers of the batch as a whole count too: a full-diff pass covers every unit at
    # once, so counting only per-unit rows would report a two-lens round as one-lens.
    reviewers |= {str(r.get("reviewer") or "").strip()
                  for r in ctx["sprint_reviews"]}
    lenses = len({_lens(r) for r in reviewers if r})
    under = lenses < MIN_LENSES
    # The uncovered bucket holds two DIFFERENT facts and the operator needs both: a rejection
    # nobody has answered, and a unit nobody has opened. Calling the first "unreviewed" would be
    # the same collapse this row exists to undo, one level down - it WAS reviewed, and rejected.
    # `never` excludes anything the SHARED reading covered by a non-verdict lane. Without that,
    # the row printed "UNREVIEWED US0001" beside "US0001 by adversarial evidence" - contradicting
    # itself in one line, which is the failure this unit exists to remove. The rejected/unopened
    # split is untouched: those are the two facts the bucket has to keep apart.
    lane_ids = {s.split(" by ")[0] for s in by_lane}
    unanswered = [u for u in states[critic.COVERAGE_UNREVIEWED]
                  if critic.verdict_for(ctx["root"], u)]
    never = [u for u in states[critic.COVERAGE_UNREVIEWED]
             if not critic.verdict_for(ctx["root"], u) and u not in lane_ids]
    value = (f"{len(states[critic.COVERAGE_APPROVED])} approved, "
             f"{len(unanswered)} rejected, {len(never)} unreviewed"
             + (f", {len(by_lane)} by a non-verdict lane" if by_lane else "")
             + f"; {lenses} lens(es)"
             + (" - UNDER-COVERED" if under else ""))
    # The unreviewed units are NAMED, never only counted: the failure being repaired is one real
    # gap hidden inside a crowd of false ones, so a count alone leaves the operator to find it.
    shown = ([f"UNREVIEWED {u}" for u in never]
             + covered[:6] + by_lane[:6] + [f"REJECTED {r}" for r in rejected[:6]])
    dropped_from_view = (len(covered) - len(covered[:6])) + (len(rejected) - len(rejected[:6]))
    detail = "; ".join(shown) + (f" (+{dropped_from_view} more)" if dropped_from_view else "")
    if under:
        detail = (f"a round under {MIN_LENSES} distinct reviewers is recorded as under-covered: "
                  f"one lens does not point at what it does not point at. " + detail)
    return (ANSWERED, value, detail)


def _ck_impediments(ctx: dict) -> tuple:
    run = ctx["run"]
    if run is None:
        return (UNMEASURABLE, "unreadable",
                "no run record could be read, so whether anything was blocked is unknown - "
                "which is not the same as nothing having been blocked")
    pending = [d for d in (run.get("pending_decisions") or []) if not d.get("resolution")]
    blocked = []
    for uid in ctx["units"]:
        status = _terminal(ctx["root"], uid)[0]
        if status.strip().lower() == "blocked":
            blocked.append(uid)
    if not pending and not blocked:
        return (ANSWERED, "none", "nothing blocked and no operator question outstanding")
    # The BLOCKER, read through the same convention the blocker sweep uses. "Blocked" on its
    # own tells an operator that something stopped and not what to go and unstick, and a
    # blocked unit RECORDING no blocker is a different and worse fact - it is an impediment
    # nobody can act on, so it is named rather than rendered identically to a known one.
    def _blocker(uid: str) -> str:
        try:
            import blocker_sweep  # noqa: PLC0415
            found = sdlc_md.find_by_id(ctx["root"], uid)   # (path, type), not a bare path
            path = found[0] if found else None
            refs = blocker_sweep._referents(sdlc_md.read_text_safe(path)) if path else []
        except Exception as exc:  # noqa: BLE001 - a report must not die on one unreadable unit
            sdlc_md.debug("sprint_report._ck_impediments", exc)
            return f"blocked {uid} (blocker UNREADABLE)"
        return (f"blocked {uid} by {', '.join(refs)}" if refs
                else f"blocked {uid} with NO RECORDED BLOCKER - nothing says what to unstick")

    bits = [_blocker(u) for u in blocked]
    bits += [f"open question on {d.get('unit')}: {d.get('question')}" for d in pending]
    dropped_from_view = max(len(bits) - 12, 0)
    return (ANSWERED, f"{len(blocked)} blocked, {len(pending)} open question(s)",
            "; ".join(bits[:12])
            + (f" (+{dropped_from_view} more)" if dropped_from_view else ""))


def _ck_known_issues(ctx: dict) -> tuple:
    rows = ctx["carried_issues"]
    open_findings = ctx["open_filed_in_run"]
    # BLINDNESS FIRST. Either source coming back None means the scan could not run, and a scan
    # that saw nothing must never render as a workspace with nothing to see. The impediments
    # row draws exactly this distinction on the same page; this one used to contradict it.
    if rows is None or open_findings is None:
        why = ("the retro's carried-issues table could not be read" if rows is None
               else "the run record carries no start time, so no finding could be dated to "
                    "this run")
        return (UNANSWERED, "unreadable",
                f"{why} - so whether this sprint leaves an open finding is UNKNOWN, which is "
                f"not the same as leaving none")
    ruled = {r["id"] for r in rows if r["ok"]}
    unruled = [u for u in open_findings if u not in ruled]
    # The same join the gate applies. Reporting every stop-ship row while the gate discharges
    # some of them printed "2 STOP-SHIP" beside a close that proceeded over one - the operator
    # reads this row, not the gate's dict.
    stop = [r["id"] for r in rows
            if r["ok"] and r["ruling"] == retro.STOP_SHIP and not r.get("terminal")]
    discharged = [r["id"] for r in rows
                  if r["ok"] and r["ruling"] == retro.STOP_SHIP and r.get("terminal")]
    broken = [f"{r['id'] or '(no id)'}: {r['why']}" for r in rows if not r["ok"]]
    undatable = ctx.get("undatable_findings") or []
    if not rows and not open_findings:
        if undatable:
            # "None carried" is a claim about everything, and this scan could not judge these.
            # Saying it anyway is how a visible over-count becomes a silent clean sheet.
            return (UNANSWERED, f"none carried, but {len(undatable)} finding(s) undatable",
                    f"the window could not judge {', '.join(undatable[:12])}"
                    + (f" (+{len(undatable) - 12} more)" if len(undatable) > 12 else "")
                    + " - each carries a `Raised-in-batch` stamp recording no moment and no "
                      "`Created` to fall back on, so whether this sprint left them open is "
                      "UNKNOWN, which is not the same as leaving none")
        return (ANSWERED, "none carried",
                "the scan ran and this sprint left no finding open - a scan that could NOT "
                "run reports unreadable above, so this row means what it says")
    if unruled or broken:
        # A graduation CR is named with its lesson class, the stable name a retro rules it by:
        # its own id is minted at the close, so the row is the first place a reader meets it.
        classes = {cr: code for code, cr in retro.graduation_crs(ctx["root"]).items()}
        bits = [f"UNRULED {u}" + (f" (the {classes[u]} graduation CR - rule it as {classes[u]} "
                                  f"in the retro's carried table)" if u in classes else "")
                for u in unruled] + broken
        return (UNANSWERED, f"{len(unruled)} unruled, {len(broken)} malformed row(s)",
                "; ".join(bits[:12]) + " - an open finding nobody ruled on is not a carried "
                "issue, it is one nobody looked at")
    detail = "; ".join(f"{r['id']} {r['ruling']} by {r['by']}" for r in rows[:12])
    if discharged:
        # Named, because a ruling that stopped holding is a fact the signer is entitled to -
        # silently dropping it from the count is how a hold disappears with nobody told.
        detail += (f" - DISCHARGED (their findings reached a terminal status): "
                   f"{', '.join(discharged)}")
    return (ANSWERED, f"{len(rows)} ruled" + (f", {len(stop)} STOP-SHIP" if stop else "")
            + (f", {len(discharged)} discharged" if discharged else ""), detail)


def _ck_cost(ctx: dict) -> tuple:
    """An operator's supplied total overrides; else the run's measured total, the figure the
    Estimates section states; else per-unit telemetry. The measured total is read over the
    window the run's first filed page ended at, as a re-filed page reads it."""
    import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    spend, run = ctx.get("spend") or {}, ctx.get("run") or {}
    metered = _metered(run, _at(run.get(sprint.REPORT_WINDOW_END)))
    current = None
    if run and not (run.get(run_state.TOKEN_STAMPS) or []) and run.get(run_state.TOKEN_BASELINE):
        # The legacy single baseline has no closing reading of its own: the page reads the
        # transcript for it, so the row does too.
        current = run_state.session_tokens(ctx["root"])
    total = run_state.run_token_total(metered, current) if run else {}
    measured, agents = _run_tokens_actual(run, total) if run else (None, 0)
    rebased = (f"; {run_state.rebased_note(total)}" if run_state.rebased_note(total) else "")
    if total.get("floor"):
        rebased += f"; {total['floor']}"
    priced = (f"; priced, the report's headline"
              + (", which the supplied totals are outside" if agents else "")
              + f": {total['priced']:,} {run_state.PRICED_LABEL} "
                f"({run_state.cost_components(total)})"
              if _num(total.get("priced")) else "")
    supplied = ctx.get("sprint_actual_tokens")
    if supplied:
        return (ANSWERED, f"{supplied:,} tokens, supplied",
                "an operator's figure from `retro.py accuracy --tokens`, overriding "
                + (f"the run's measured {measured:,}" if measured else
                   "a run that measured no total"))
    named = _meters_named(total)
    if measured:
        if total.get("includes_subagents"):
            return (ANSWERED, f"{measured:,} tokens, measured",
                    "the run's meter, "
                    + (named or "which reads the main thread and every subagent transcript, "
                                "so the subagents are already in it")
                    + (f" plus {agents} lane run total(s), each a session no reading holds"
                       if agents else "")
                    + ", as the report's Estimates section states it" + rebased + priced)
        return (ANSWERED, f"{measured:,} tokens, measured",
                "the run's meter" + (f" plus {agents} delegated agent(s)' reported totals"
                                     if agents else "")
                + ", as the report's Estimates section states it - a lower bound" + rebased
                + priced + (f"; {named}" if named else ""))
    if not spend.get("measured_units"):
        return (UNMEASURABLE, "unattributed",
                "no per-unit telemetry, no measured run total and no supplied sprint total, "
                "so what this sprint cost is not attributable - which is not zero")
    return (ANSWERED, f"{spend.get('tokens', 0):,} token(s) over "
                      f"{spend.get('measured_units', 0)} measured unit(s)", "")


#: An ISO-8601 timestamp anywhere in a `Raised-in-batch` stamp. Anchored on the SHAPE of a date
#: rather than on position: the stamp is a bare timestamp when a batch claimed the finding and
#: prose when none did, so position says nothing and only the shape is reliable.
_STAMP_TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?")


def _stamp_timestamp(stamp: str) -> str:
    """The moment a `Raised-in-batch` stamp records, or `""` when it records none.

    `""` is the honest answer for a prose stamp, and the caller treats it exactly as it treats an
    empty field - undatable, therefore outside every window. Taking the last token instead read
    the word `batch` as a date.
    """
    m = _STAMP_TS_RE.search(stamp or "")
    return m.group(0) if m else ""


#: A date, or a full timestamp, at the START of a `Created` value.
_CREATED_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?)?")


def _created_date(text: str) -> str:
    """The `Created` field, the fallback when a `Raised-in-batch` stamp carries no timestamp.

    `file_finding` wrote `none open - raised outside a delivery batch` for a finding raised
    with no batch open, and until it appended the moment of filing that stamp recorded none -
    but the artefact still does, to the day, in `Created`. Reading it is what keeps a
    prose-stamped finding attributable instead of invisible, and `sprint.py`'s reader of the
    same field already resolves it this way.
    """
    value = (sdlc_md.extract_field(text, "Created") or "").strip()
    # Guarded BY SHAPE, exactly as `_stamp_timestamp` is. `Created: TBD` sorts after every ISO
    # date, so an unguarded read would attribute it to any open run - and it would not appear in
    # the undatable set either, so nothing would disclose it. That is this bug's own arithmetic
    # moved one layer over.
    m = _CREATED_DATE_RE.match(value)
    return m.group(0) if m else ""


def _as_utc(stamp: str) -> str:
    """`stamp`, marked UTC when it carries no offset of its own. Every writer here stamps UTC, and
    a moment read without an offset cannot be compared with one read with it."""
    at = _at(stamp)
    return _iso(at.replace(tzinfo=timezone.utc)) if at is not None and at.tzinfo is None else stamp


def _undatable_findings(root: Path, *, open_only: bool = True) -> list[str]:
    """Findings whose `Raised-in-batch` stamp carries no timestamp, by artefact id.

    Reported rather than silently skipped: a finding excluded without trace is the same defect as
    one attributed wrongly, one direction over. The close names these so a reader can see what the
    window could not judge.

    Scoped to NON-TERMINAL findings by default, and the scoping is the difference between a
    disclosure and noise. This corpus holds 45 of them once both sources are read; naming every
    artefact that merely lacks a stamp would tell a reader nothing they can act on, while these are
    exactly the set a stop-ship question could be asked about.
    """
    out = []
    for type_ in ("bug", "cr"):
        for path in sdlc_md.artifact_files(type_, Path(root)):
            uid = sdlc_md.norm_id(sdlc_md.extract_record_id(path.stem) or "")
            if not uid:
                continue
            text = sdlc_md.read_text_safe(path)
            stamp = (sdlc_md.extract_field(text, "Raised-in-batch") or "").strip()
            # Undatable means a stamp EXISTS and neither it nor `Created` carries a moment. An
            # artefact with no stamp at all is not an undatable stamp - it predates the mechanism
            # that writes one, and `_open_findings` skips it for the same reason. The two readers
            # must apply the same rule or the row would disclose a set the scan never considered.
            if not stamp or _stamp_timestamp(stamp) or _created_date(text):
                continue
            if open_only:
                status = (sdlc_md.extract_field(text, "Status") or "").strip()
                if status in sdlc_md.terminal_statuses(type_):
                    continue
            out.append(uid)
    return sorted(out)


def _in_run(when: str, started: str | None, ended: str | None) -> bool:
    """Is a moment something was raised or recorded at inside the run's window?

    Judged at the granularity the value HAS: a date-only value to the day, against the days
    the run spans; a full stamp in the half-open `[start, end)` the DORA figures use. One rule,
    read by the open findings and the unit review rounds alike, so the two cannot place the
    same day in different runs."""
    started = started or ""
    if len(when) == 10:
        return not (when < started[:10] or (ended and when > ended[:10]))
    return _in_window(_as_utc(when), _at(_as_utc(started)), _at(_as_utc(ended or "")))


#: A run id as a `Raised-in-batch` stamp names one (`RUN-01M3...`, `RUN-LEAN0001`).
_STAMP_RUN_RE = re.compile(r"(?<![\w-])RUN-[A-Z0-9]+(?![\w-])")


def _raised_at_the_close(stamp: str, when: str, run_id: str | None, started: str | None,
                         ended: str | None) -> bool:
    """A finding this run's own CLOSE raised at the window's closing instant: its moment is the
    window's end, and its stamp names this run's close (`<run id> close, <moment>`, as a
    lesson's graduation CR is stamped) and no other run.

    The page's window is half-open, and the close files its graduation CR in the very second it
    derives the page, so the CR dropped off the page that should list it. The end stays open to
    every other stamp: one naming another run (opened in that same second) is never this run's,
    and any other finding may have been filed after the page in its own second, which is what
    the half-open end exists to keep out of an unsigned page's re-derivation. Only the close
    stamps `<run id> close`, and it files before it derives, so the page and every
    re-derivation place the CR alike."""
    if not ended or len(when) == 10:
        return False
    moment, end = _at(_as_utc(when)), _at(_as_utc(ended))
    if moment is None or end is None or moment != end or not _in_run(when, started, None):
        return False
    return bool(run_id) and bool(re.search(
        rf"(?<![\w-]){re.escape(str(run_id))} close\b", stamp or "")) and set(
        _STAMP_RUN_RE.findall(stamp or "")) == {str(run_id)}


def _open_findings(root: Path, run: dict | None,
                   at_the_close: bool = False) -> tuple[list[str], list[str]]:
    """`(filed during the run, of those the ones still open)`, by artefact id.

    Joined on the `Raised-in-batch` stamp `file_finding` writes, so a finding counts against
    the run that produced it rather than against whatever happened to be open when someone
    last edited the file. `at_the_close` also counts a finding this run raised at the window's
    closing instant (`_raised_at_the_close`): the page's derivation asks it.
    """
    if not run or not run.get("started_at"):
        # None, not []. An empty result and a scan that could not run are different facts, and
        # returning [] for both let the known-issues row render ANSWERED "none carried" over a
        # workspace with open findings on disk - a gate reporting green over something it never
        # looked at, which is the one thing the checklist exists to stop.
        return None, None
    started, ended = run.get("started_at"), run.get("ended_at")
    filed, still_open = [], []
    for type_ in ("bug", "cr"):
        for path in sdlc_md.artifact_files(type_, Path(root)):
            uid = sdlc_md.norm_id(sdlc_md.extract_record_id(path.stem) or "")
            if not uid:
                continue
            text = sdlc_md.read_text_safe(path)
            stamp = (sdlc_md.extract_field(text, "Raised-in-batch") or "").strip()
            # A stamp naming no batch still carries the moment it was raised, and a raise
            # inside the window is this run's whether or not a batch span claimed it. But the
            # moment has to be PARSED, not taken as the last whitespace-separated token: the
            # stamp `file_finding` writes outside a batch ends in the word `batch`, and a word
            # sorts after every ISO timestamp, so with an OPEN run - `ended` None, which is the
            # state a close runs in - it passed both comparisons and the finding was attributed
            # to whichever run happened to be open. One run filed two findings and its close
            # demanded stop-ship rulings for 81.
            if not stamp:
                # No stamp AT ALL predates the mechanism that writes one: nothing ever claimed
                # this finding for a run, and counting it would attribute the whole historical
                # backlog to whichever run is open - 558 of them here, 402 of which carry no
                # `Created` either. Only a stamp that EXISTS
                # but records no moment is the case this bug is about.
                continue
            when = _stamp_timestamp(stamp) or _created_date(text)
            if not when:
                # Undatable: no timestamp in the stamp and no `Created` to fall back on.
                # NOT attributed - attributing them handed the close 47 findings to rule on that
                # no run had touched. But not silently dropped either: `_undatable_findings`
                # collects them and the known-issues row reads it, so the close can never
                # certify "none carried" over a set it was unable to judge. Excluding them with
                # nothing said is what made a visible over-count into a silent under-count.
                continue
            # Compare at the granularity the value HAS. A date-only `Created` can only be judged
            # to the day, but a stamp carrying a real moment must be compared in full: truncating
            # both sides for every input gave a 4h22m run 45 findings raised elsewhere that day,
            # and made two different runs each claim the same eleven. 15 days in this corpus
            # carry more than one run, so the loss is live rather than theoretical.
            # A moment is placed in the half-open `[start, end)` the DORA figures use: with the
            # end inclusive, a finding stamped in the page's own generation second entered the
            # re-derivation and not the page, so `check` read INVALID on a page nobody touched.
            if not _in_run(when, started, ended) and not (
                    at_the_close and _raised_at_the_close(stamp, when, run.get("run_id"),
                                                          started, ended)):
                continue
            filed.append(uid)
            status = (sdlc_md.extract_field(text, "Status") or "").strip()
            if status not in sdlc_md.terminal_statuses(type_):
                still_open.append(uid)
    return sorted(filed), sorted(still_open)


def checklist(root: Path | str, retro_id: str, *, unit_ids: list[str] | None = None,
              rep: dict | None = None, read_root: Path | str | None = None,
              live_gate: bool = False) -> dict:
    """The compulsory checklist for a sprint, one row per item. Read-only. `live_gate`: the
    close's own calls, which judge the batch's delivered findings by the gate asked now
    (`delivered_batch`); every other caller reads the verdict the filed page states.

    Every row carries `state`, and only `state` decides whether the close may proceed: a row is
    OUTSTANDING when it is `not-run` or `unanswered` and no waiver names it. A resolver that
    raises is reported as outstanding with the exception in `detail` - a checklist row that
    fails open is a row that certifies the thing it could not check.
    """
    root = Path(root)
    rep = rep if rep is not None else report(root, retro_id)
    units = unit_ids if unit_ids is not None else list(rep.get("units") or [])
    run = _run_record(root, units)
    try:
        import critic  # noqa: PLC0415
        sprint_reviews = critic.sprint_reviews(root)
    except Exception as exc:  # noqa: BLE001 - a report must not die on a log read
        sdlc_md.debug("sprint_report.checklist.reviews", exc)
        sprint_reviews = []
    unit_verdicts: dict = {}
    for uid in units:
        try:
            unit_verdicts[uid] = critic.verdict_for(root, uid)
        except Exception as exc:  # noqa: BLE001 - verdict_for raising leaves no per-unit verdict
            sdlc_md.debug("sprint_report.checklist.unit_verdicts", exc)
    filed, still_open = _open_findings(root, run)
    if still_open is not None:
        # The page leaves the batch's delivered findings out of the findings that need a
        # ruling, so the checklist does too: two answers to which findings need one made the
        # close hand over `2 unruled` beside a page listing one.
        done = delivered_batch(root, run or {}, live=live_gate)
        still_open = [u for u in still_open if u not in done]
    ctx = {
        # `read_root` is the tree a READ-ONLY probe should ask, and it differs from `root` in
        # exactly one caller: `close_dry_run`, whose `root` is a scratch copy holding only
        # `sdlc-studio/`. A probe reading `.git`, `.claude/skills/`, `tools/` or `changelog.d/`
        # from that copy finds nothing and degrades to a softer verdict than the close it
        # previews. Carrying the real tree separately keeps every write confined to the scratch
        # - a symlinked `.git` was tried first and let `git add` reach the real object database.
        # Defaults to `root`, so every other caller is unchanged.
        "root": root, "read_root": Path(read_root) if read_root else root,
        "retro_id": retro_id, "units": units, "run": run,
        "planned": _planned_ids(run),
        "plan": sdlc_md.read_json(Path(root) / "sdlc-studio" / ".local" / "sprint-plan.json", {}),
        "sprint_goal": rep.get("sprint_goal"), "goal_verdict": rep.get("sprint_goal_verdict"),
        "delivered_points": rep.get("delivered_points"), "spend": rep.get("spend"),
        # The total passed here, else the one `retro.py accuracy --tokens N --write` recorded.
        "sprint_actual_tokens": (rep.get("sprint_actual_tokens")
                                 or retro.supplied_sprint_tokens(root, retro_id)),
        "sprint_reviews": sprint_reviews, "unit_verdicts": unit_verdicts,
        "filed_in_run": filed, "open_filed_in_run": still_open,
        "carried_issues": _carried_issues(root, retro_id),
        # Named in the checklist so the close can SAY what its window could not
        # judge. An uncalled derivation is a claim nobody can read.
        "undatable_findings": _undatable_findings(Path(root)),
        "retro_validate": _retro_validate(root, retro_id),
        "closing": live_gate,
    }
    rows = []
    for item in CHECKLIST:
        row = {**{k: v for k, v in item.items() if k != "resolver"}, **_resolve_item(item, ctx)}
        if (item["id"] == "goal-judged" and ctx["closing"] and row["state"] == NOT_RUN
                and row["value"] == "goal panel not yet read"):
            row["discharged_by"] = "close"
        if row["state"] != NOT_APPLICABLE:
            rows.append(row)
    unmet = [r for r in rows if r["state"] in _OUTSTANDING]
    return {"ok": True, "id": retro_id, "items": rows,
            "expired": [r["id"] for r in rows if r["state"] == EXPIRED],
            "not_measured": [r["id"] for r in rows if r["state"] == UNMEASURABLE],
            "outstanding": [r["id"] for r in unmet if not r.get("discharged_by")],
            # `discharged_by: close` marks a compulsory item the CLOSE ITSELF produces: reported
            # like every other row but never held against a close that has not got there yet. A
            # gate whose only exit is the step it blocks is not a gate, it is a deadlock.
            "pending_in_close": [r["id"] for r in unmet if r.get("discharged_by") == "close"],
            **_known_issue_rulings(ctx)}


def delivered_batch(root, state: dict, live: bool = False) -> set[str]:
    """The batch units the page states as delivered. `live`, inside a close attempt: the
    terminal gate asked now (`sprint._report_gate_verdicts`, the close's own reader), because
    the attempt's PREPARE freezes its verdict only after the checklist runs and a frozen one is
    the PREVIOUS attempt's - a re-close then judged its checklist by attempt 1 and its page by
    attempt 2 (D0308). Otherwise PREPARE's frozen verdict (`report_gate_clear`), the one the
    filed page states, when the record holds one."""
    gate = state.get("report_gate_clear")
    if not live and isinstance(gate, list):
        return {sdlc_md.norm_id(u) for u in gate}
    if not state.get("batch"):
        return set()
    import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    return {sdlc_md.norm_id(u) for u, why in sprint._report_gate_verdicts(Path(root), state).items()
            if not why}


def _known_issue_rulings(ctx: dict) -> dict:
    """The carried stop-ship rulings, split by whether each still holds.

    A finding ruled stop-ship is ANSWERED - the answer is that it stops the ship. It is carried
    separately because a ruling that changes nothing is a note, and the ruling that matters most
    is the one that must be able to stop something.

    Each ruling is re-judged against its finding's CURRENT status, which is the whole of BG0730.
    A finding that has reached a terminal status has had its ruling answered by the work, so it
    is DISCHARGED rather than blocking forever - before this, a ruling outlived its finding and
    blocked every later close with hand-editing a retro the only escape. A finding that cannot be
    read at all still BLOCKS: an id resolving to nothing is a typo or a deletion, and in neither
    case has anybody discharged anything, so releasing it silently would turn a typo into a
    released hold.
    """
    rows = [i for i in (ctx["carried_issues"] or [])
            if i["ok"] and i["ruling"] == retro.STOP_SHIP]
    return {
        "stop_ship": [i["id"] for i in rows if not i.get("terminal")],
        "stop_ship_discharged": [i["id"] for i in rows if i.get("terminal")],
        "stop_ship_unreadable": [i["id"] for i in rows if i.get("unreadable")],
    }


def _window(item: dict) -> str:
    """The last command by which this item could still have been satisfied.

    Defaults to the close: a row that declares no earlier window is one the close itself owns,
    which is the safe direction - the alternative would quietly stop gating anything nobody had
    got round to labelling.
    """
    return str(item.get("window") or CLOSE_WINDOW)


def _expired(item: dict) -> bool:
    """Has this item's window already shut by the time the checklist runs?

    The checklist is composed BY the close, so every window that is not the close's own has
    passed. Nothing else needs to be inspected - a row whose enforcer was `sprint plan` cannot
    be satisfied at a close where the batch has already been delivered.
    """
    return _window(item) != CLOSE_WINDOW


def _resolve_item(item: dict, ctx: dict) -> dict:
    """One row's state, value and detail. A waiver overrides whatever the resolver found, and
    is recorded on the row, so closing without an item and forgetting it are different events
    in the record. An exception is OUTSTANDING, never silently benign."""
    waiver = _waiver_for(ctx["root"], item["id"])
    resolver = globals().get(item["resolver"])
    try:
        state, value, detail = resolver(ctx)
    except Exception as exc:  # noqa: BLE001 - one bad row must not cost the other seventeen
        sdlc_md.debug(f"sprint_report.{item['resolver']}", exc)
        state = NOT_RUN if item["kind"] == STAGE else UNANSWERED
        value, detail = "unresolved", f"{type(exc).__name__}: {exc}"
    if waiver and state in _OUTSTANDING:
        return {"state": WAIVED, "value": value, "detail": detail, "waiver": waiver}
    if state in _OUTSTANDING and _expired(item):
        # REPORTED, not held. The item cannot be satisfied here - its enforcer ran long ago -
        # so refusing the close leaves a waiver as the only exit, and a gate whose only exit is
        # a waiver is a receipt. The command that SHOULD have enforced it goes in the detail,
        # because the actionable fact is where to put the gate, not that it is missing now.
        return {"state": EXPIRED, "value": value, "waiver": None,
                "detail": (f"{detail} - past its window: `{_window(item)}` is the last command "
                           f"that could still have satisfied this, and it has already run"
                           ).strip(" -")}
    return {"state": state, "value": value, "detail": detail, "waiver": None}


def _waiver_for(root: Path, item_id: str) -> str | None:
    try:
        import decisions  # noqa: PLC0415
        return decisions.waiver_for(root, f"{WAIVER_SUBJECT}:{item_id}")
    except Exception as exc:  # noqa: BLE001 - an unreadable log waives nothing
        sdlc_md.debug("sprint_report._waiver_for", exc)
        return None


def _carried_issues(root: Path, retro_id: str) -> list[dict]:
    try:
        path = retro.find_retro(root, retro_id)
        # A retro that cannot be LOCATED is blindness, not an empty table: `find_retro` answers
        # None rather than raising, so returning [] here dressed "we could not look" as "there
        # was nothing to see" one layer above the exception handler.
        # `root` is what lets each row be joined to its artefact's CURRENT status. Without it
        # a stop-ship ruling could never be discharged, so a ruling on a finding that had since
        # been Fixed blocked every later close with hand-editing a retro the only escape.
        return retro.carried_issues(sdlc_md.read_text_safe(path), root=root) if path else None
    except Exception as exc:  # noqa: BLE001
        sdlc_md.debug("sprint_report._carried_issues", exc)
        return None  # unreadable, NOT empty - the caller must be able to tell them apart


def _retro_validate(root: Path, retro_id: str) -> dict:
    try:
        return retro.validate(root, retro_id)
    except Exception as exc:  # noqa: BLE001
        sdlc_md.debug("sprint_report._retro_validate", exc)
        return {}


#: Returned by the verb lookup for a script that ships but exposes no `build_parser()`, so its
#: verbs cannot be enumerated without running it. Distinct from "no such script", because an
#: absence is not an answer: one is a broken row, the other is a row the guard cannot judge,
#: and reporting the second as the first would fail a green tree over the checker's own reach.
UNVERIFIABLE = "unverifiable"


def scope_tail_error(scope: str) -> str | None:
    """Why `scope` names no checklist item, or None when it names one.

    The CONSUMER's own check, published so `decisions.record_waiver` can refuse a waiver that
    covers nothing rather than re-deriving the grammar here - a second reading of it would be a
    copy that drifts, and the copy that drifts is the one that accepts what the consumer
    rejects. Without it `rule:sprint-checklist:not-a-real-item` recorded clean and was read by
    nothing, so the close stayed blocked by an item the log said had been waived: exactly the
    defect the conformance scope check was written for, in the next rule along.
    """
    scope = (scope or "").strip()
    known = [item["id"] for item in CHECKLIST]
    if not scope:
        return (f"a {WAIVER_SUBJECT} waiver must name the item it covers "
                f"({', '.join(known)})")
    if scope not in known:
        return (f"{scope!r} is not a checklist item, so a waiver of it would cover nothing - "
                f"known items: {', '.join(known)}")
    return None


def cycle_drift() -> dict:
    """`{unresolved, uncovered, unverifiable, stale}` - how the checklist and the cycle part.

    `unresolved`: a checklist row whose holding command no longer resolves to a shipped script
    and verb, so the row certifies a ceremony that has been renamed or removed.
    `uncovered`: a `sprint` verb that is neither a checklist row's command nor declared
    mechanics, so a stage was added to the cycle and the checklist grew no row for it.
    `unverifiable`: a row whose script ships but publishes no parser to enumerate - reported
    with its reason, never counted as either green or broken.
    `stale`: a NON_CEREMONY_VERBS entry naming a verb its script's parser does not expose, so
    the exemption list keeps a verb that has gone and subtracting it could never say so.

    The `uncovered` half is what makes this a drift guard rather than a tautology: it is
    derived from the SHIPPED CLI, not from the checklist, so the two can genuinely disagree.

    All FOUR buckets are the guard. `unverifiable` was non-empty on the shipped tree and
    asserted by nothing, so two rows were certified unchecked while a caller reading the first
    two saw green; `uncovered` walked `sprint` alone while six rows hold a stage in `critic`,
    `retro`, `lessons` or `handoff`. Both are closed, and the verifier asserts all four.
    """
    scripts = Path(__file__).resolve().parent
    unresolved, unverifiable, verbs_by_script = [], [], {}

    def verbs(script: str):
        if script in verbs_by_script:
            return verbs_by_script[script]
        found = None
        if (scripts / f"{script}.py").is_file():
            found = UNVERIFIABLE
            try:
                mod = importlib.import_module(script)
                if hasattr(mod, "build_parser"):
                    found = set()
                    for action in mod.build_parser()._actions:   # noqa: SLF001 - argparse's own
                        if isinstance(action, argparse._SubParsersAction):  # noqa: SLF001
                            found |= set(action.choices or {})
            except Exception as exc:  # noqa: BLE001 - an unimportable script resolves nothing
                sdlc_md.debug(f"sprint_report.cycle_drift.{script}", exc)
                found = None
        verbs_by_script[script] = found
        return found

    covered: dict[str, set] = {}
    # WINDOWS are checked on the same terms as commands. A row's window names the last command
    # that could still have satisfied it, and a window naming a verb nothing exposes is the same
    # inert-mechanism defect as a command that does - but it was outside this walk entirely, so
    # a window of `sprint totally-not-a-verb` passed every test in the file.
    for item in CHECKLIST:
        win_script, _, win_verb = _window(item).partition(" ")
        if not verbs(win_script):
            unresolved.append(f"{item['id']}: window `{_window(item)}` names no shipped script")
        elif win_verb and win_verb not in verbs(win_script):
            unresolved.append(f"{item['id']}: window `{_window(item)}` names no verb of "
                              f"{win_script}.py")
    for item in CHECKLIST:
        script, _, verb = item["command"].partition(" ")
        if verb:
            covered.setdefault(script, set()).add(verb)
        known = verbs(script)
        if known is None:
            unresolved.append(f"{item['id']}: `{item['command']}` names no shipped script")
        elif known == UNVERIFIABLE:
            unverifiable.append(f"{item['id']}: {script}.py ships but publishes no "
                                f"build_parser(), so `{item['command']}` cannot be checked")
        elif verb and verb not in known:
            unresolved.append(f"{item['id']}: `{item['command']}` names no verb of {script}.py")
    # EVERY script the rows name, not `sprint` alone. Six of the rows hold a stage in `critic`,
    # `retro`, `lessons` or `handoff`, and walking only `sprint` meant a ceremony added to any
    # of those grew no row and nothing said so.
    uncovered = []
    for script in sorted({item["command"].partition(" ")[0] for item in CHECKLIST}):
        known = verbs(script)
        if not isinstance(known, set):
            continue                     # unresolved or unverifiable, already reported above
        extra = known - covered.get(script, set()) - set(NON_CEREMONY_VERBS.get(script, ()))
        uncovered += [f"{script} {v}" for v in sorted(extra)]
    stale = []
    for script, listed in sorted(NON_CEREMONY_VERBS.items()):
        known = verbs(script)
        stale += [f"{script} {v}" for v in sorted(listed)
                  if not isinstance(known, set) or v not in known]
    return {"unresolved": unresolved, "uncovered": uncovered, "unverifiable": unverifiable,
            "stale": stale}


#: The states that hold the sign: what holds the close, and what is past its window. A waived
#: row has state `waived` and a `not-measured` row has state `not-measured`, so neither is here.
_HOLDS_THE_SIGN = (NOT_RUN, UNANSWERED, EXPIRED)


def readiness(ck: dict) -> dict:
    """Is the run ready to sign? The ONE reader of the checklist's verdict: the close records
    it (`CLOSE_READINESS`) and files it with the report (`READINESS`), and the report's lead
    line, in the Markdown twin and the HTML page's DRAFT mark read that record, never their own
    count.

    Returns `{"ready": bool, "items": [{"id", "state"}], "ids": [id, ...], "count": int,
    "line": str}`. `items` holds every row not waived whose state is `not-run`, `unanswered` or
    `expired`, in checklist order. A waived row is never listed, and a `not-measured` row (no
    priced history, no CI remote, no release cut) is never counted, so a project without them
    can reach READY. `line` is `READY TO SIGN` or `NOT READY TO SIGN: <n> item(s): <ids>`."""
    # A row the close itself discharges (`discharged_by`) is not yet answered while the close
    # judges, so it is left out of the verdict here. Today only `goal-judged` carries the mark,
    # at the close's checklist step before the goal panel is recorded; the close then reads the
    # checklist again, with the panel on record, and that verdict is the one it files.
    items = [{"id": r["id"], "state": r["state"]} for r in ck.get("items") or []
             if r.get("state") in _HOLDS_THE_SIGN and not r.get("discharged_by")]
    ids = [i["id"] for i in items]
    line = ("READY TO SIGN" if not items
            else f"NOT READY TO SIGN: {len(items)} item(s): {', '.join(ids)}")
    return {"ready": not items, "items": items, "ids": ids, "count": len(items), "line": line}


def readiness_lines(ck: dict) -> list[str]:
    """The verdict of `ck` as it leads the Markdown report; see `verdict_lines`."""
    return verdict_lines(readiness(ck))


def verdict_lines(got: dict) -> list[str]:
    """A `readiness` verdict as it leads the Markdown report: the line, and when not ready the
    waiver command, then a blank line."""
    if got["ready"]:
        return [got["line"], ""]
    return [got["line"], "", f"Answer each, or waive it on the record: `{waiver_command()}`.", ""]


def render_checklist(ck: dict) -> str:
    """The checklist as the report's own section. One line per item, state first, because the
    column a reader scans is the one that says whether something happened."""
    lines = ["", "## Sprint checklist", ""]
    for row in ck["items"]:
        mark = {RAN: "ran", ANSWERED: "ok", WAIVED: "WAIVED", EXPIRED: "EXPIRED",
                NOT_RUN: "NOT RUN", UNANSWERED: "UNANSWERED",
                UNMEASURABLE: "not measured"}[row["state"]]
        line = f"[{mark}] {row['title']}: {row['value']}"
        if row.get("waiver"):
            line += f" (waived by {row['waiver']})"
        lines.append(line)
        if row["detail"]:
            lines.append(f"      {row['detail']}")
    if ck["outstanding"]:
        lines += ["", f"{len(ck['outstanding'])} compulsory item(s) OUTSTANDING: "
                      f"{', '.join(ck['outstanding'])}. Each holds the sign until it is "
                      f"answered or waived on the record (`{waiver_command()}`)."]
    if ck.get("expired"):
        lines += ["", f"{len(ck['expired'])} item(s) PAST THEIR WINDOW, each holds the sign: "
                      + "; ".join(f"{r['id']} (enforce at `{_window(r)}`)"
                                  for r in ck["items"] if r["state"] == EXPIRED)
                      + ". Each names the command that should have enforced it - gate it "
                        "there, and past its window waive it on the record to release it."]
    if ck.get("stop_ship"):
        lines += ["", f"{len(ck['stop_ship'])} carried finding(s) ruled STOP-SHIP: "
                      f"{', '.join(ck['stop_ship'])}. The close refuses: a ruling that cannot "
                      f"stop anything is a note."]
    if ck.get("stop_ship_discharged"):
        lines += ["", f"{len(ck['stop_ship_discharged'])} carried STOP-SHIP ruling(s) "
                      f"DISCHARGED: {', '.join(ck['stop_ship_discharged'])}. Their findings "
                      f"reached a terminal status, so the ruling has been answered by the work "
                      f"rather than by anybody standing it down."]
    if ck.get("stop_ship_unreadable"):
        lines += ["", f"{len(ck['stop_ship_unreadable'])} carried STOP-SHIP ruling(s) name an "
                      f"artefact that cannot be read: "
                      f"{', '.join(ck['stop_ship_unreadable'])}. These still refuse - an id "
                      f"resolving to nothing is a typo or a deletion, and neither discharges "
                      f"anything."]
    if ck.get("pending_in_close"):
        lines += ["", f"{len(ck['pending_in_close'])} item(s) this close will discharge "
                      f"itself: {', '.join(ck['pending_in_close'])}. Reported, not held - a "
                      f"gate whose only exit is the step it blocks is a deadlock."]
    return "\n".join(lines)


def operator_summary(root: Path, retro_id: str, rep: dict | None = None) -> dict:
    """The decision-grade page an operator LEADS from, derived entirely from the record.

    Human-in-the-lead rather than human-in-the-loop: the seats judge at their speed, and the
    operator reads what happened and reverses what they disagree with, at theirs. That only
    works if the summary is a READ of the ledgers - what shipped, what was rejected, what is
    carried and where it is filed, what it cost - and never prose the signing party composes
    about its own decision. A seat writing its own summary is a seat marking its own homework,
    and the operator would be leading from an account with a stake in the answer.

    So every field here comes from `report`, the verdict log and the findings scan. There is NO
    parameter through which anybody's free text reaches this page, which is the property the
    test pins by varying a verdict's `issues` and asserting the summary does not move.

    A component with no record reads UNMEASURED. Omitting it would let a run that measured
    nothing read as a run that cost nothing.
    """
    rep = rep if rep is not None else report(root, retro_id)
    if not rep.get("ok"):
        return {"ok": False, "id": retro_id, "errors": rep.get("errors") or []}
    root = Path(root)
    units = list(rep.get("units") or [])
    run = _run_record(root, units)
    filed, still_open = _open_findings(root, run)
    import critic  # noqa: PLC0415 - deferred, like the report's other ledger reads

    shipped, rejected, reversal = [], [], []
    for uid in units:
        v = critic.verdict_for(root, uid)
        verdict = str((v or {}).get("verdict") or "").upper()
        if verdict == critic.REJECT:
            rejected.append({"unit": uid})
            # A standing REJECT is the likeliest thing an operator would rule differently:
            # somebody said this was wrong and no round-2 APPROVE says otherwise. Naming it is
            # what makes leading a bounded act.
            reversal.append({"unit": uid, "why": "rejected, and no round-2 APPROVE from its "
                                                 "reviewer answers it"})
        elif verdict == critic.APPROVE:
            shipped.append({"unit": uid})

    cost = _sprint_cost_line(rep)
    return {
        "ok": True, "id": retro_id, "run_id": (run or {}).get("run_id"),
        "sprint_goal": rep.get("sprint_goal"),
        "goal_verdict": (rep.get("sprint_goal_verdict") or {}).get("verdict"),
        "shipped": shipped,
        "rejected": rejected,
        # CARRIED, with the id it was filed under. "Some findings were carried" is not something
        # an operator can act on; a list of ids is.
        "carried": list(still_open or []),
        "filed": list(filed or []),
        "filed_by_origin": findings_by_origin(root, filed or []),
        "cost": cost,
        "reversal_candidates": reversal,
    }


#: The origins a run's filed bugs are counted under, in the order the page prints them; a bug
#: with no Origin line, one outside the vocabulary or one a writer derived counts as
#: `unrecorded`.
UNRECORDED_ORIGIN = "unrecorded"

#: The lead both the operator summary and the report page print the origin counts under.
FILED_BY_ORIGIN_LEAD = "Filed bugs by origin"


def origin_phrase(counts: dict[str, int]) -> str:
    """`findings_by_origin`'s counts as one phrase, `<origin> <count>` for every origin in the
    order the counts hold them: the operator summary's line and the report's `filed_by_origin`
    figure are both this phrase, so the two cannot count a run's bugs differently."""
    return ", ".join(f"{origin} {n}" for origin, n in counts.items())


def findings_by_origin(root: Path | str, ids: list[str]) -> dict[str, int]:
    """The bugs among `ids` (the findings a run filed, `_open_findings`) counted by the origin
    their `Origin` line records: regression, gap and pre-existing, and `unrecorded` for a bug
    with none (a legacy one), with a value outside the vocabulary, or with one derived because
    its filer named none (`validate.DERIVED_ORIGIN_MARK`), so a filing that named nothing does
    not skew the trend. Change requests record no
    origin and are not counted. Every key is present, so a nought reads as nought."""
    import validate  # noqa: PLC0415 - validate owns the vocabulary and the Origin reader
    counts = {origin: 0 for origin in (*validate.BUG_ORIGINS, UNRECORDED_ORIGIN)}
    for uid in ids:
        if not sdlc_md.norm_id(uid).startswith("BG"):
            continue
        found = sdlc_md.find_by_id(Path(root), uid)
        text = sdlc_md.read_text_safe(found[0]) if found else ""
        origin = validate.bug_origin(text)
        if validate.DERIVED_ORIGIN_MARK in (sdlc_md.extract_field(text, "Origin") or ""):
            origin = None
        counts[origin if origin in validate.BUG_ORIGINS else UNRECORDED_ORIGIN] += 1
    return counts


def _sprint_cost_line(rep: dict) -> dict:
    """What the sprint cost, or a STATED absence for each component that was not measured.

    EVERY component states its absence, and the test asserts that over `.keys()` rather than
    over a list of field names. An independent seat found this criterion met for two of its four
    components: `tokens` fell back to zero under mutation and `delivered_points` had no absent
    branch at all, so the shipped page rendered `over None points`. The negative test named two
    fields and the positive control only exercises values that are present, so neither could see
    it - LL0013, in a test written to catch this very class one round earlier.

    Nought delivered points is an ANSWER, not an absence: a run whose units all sat at Review
    accepted nothing, and saying UNMEASURED there would hide a real and unwelcome number behind
    a word that means nobody looked. Nought tokens or nought hours cannot be true of a sprint
    that ran, so for those the two collapse.
    """
    vel = rep.get("velocity") or {}
    ov = rep.get("overhead") or {}
    points = rep.get("delivered_points")
    return {
        "tokens": rep.get("sprint_actual_tokens") or UNMEASURED,
        "delivered_points": points if isinstance(points, (int, float)) else UNMEASURED,
        "elapsed_hours": vel.get("elapsed_hours") or UNMEASURED,
        "overhead_ratio": ov.get("ratio") if ov.get("measured") else UNMEASURED,
    }


def render_operator_summary(s: dict) -> str:
    """The summary as a page. Every line is a read; nothing here is composed about anybody."""
    if not s.get("ok"):
        return f"operator summary unavailable: {'; '.join(s.get('errors') or ['unknown'])}"
    lines = [f"# Operator summary - {s['id']}" + (f" ({s['run_id']})" if s.get("run_id") else ""),
             "", f"Sprint goal: {s.get('sprint_goal') or 'none recorded'}",
             f"Goal verdict: {s.get('goal_verdict') or 'unjudged'}", ""]
    lines.append(f"Shipped ({len(s['shipped'])}): " + (", ".join(
        r["unit"] for r in s["shipped"]) or "none"))
    lines.append(f"Rejected ({len(s['rejected'])}): " + (", ".join(
        r["unit"] for r in s["rejected"]) or "none"))
    lines.append(f"Carried, still open: " + (", ".join(s["carried"]) or "none"))
    # FILED was computed, returned and never printed, while the verb's own --help and the
    # changelog both promised "what is carried and where it is filed". A finding raised and
    # closed inside the run reached the dict and never the page - the derivation was right and
    # the operator could not see it, which is the state `critic brief --tier` was in for a whole
    # sprint. Found by an independent seat reading the renderer against the help text.
    lines.append(f"Filed this run: " + (", ".join(s.get("filed") or []) or "none"))
    # The run's filed bugs by where each defect came from, so the trend reads run over run.
    if s.get("filed_by_origin"):
        lines.append(f"{FILED_BY_ORIGIN_LEAD}: {origin_phrase(s['filed_by_origin'])}")
    # DERIVED from the cost line's own keys, so a component added to `_sprint_cost_line`
    # reaches the page. A seat proved the completeness claim true of the dict and false of the
    # page: the derivation asserted over `.keys()` while the renderer hand-enumerated four field
    # names, so a fifth component was computed correctly and silently never printed. An unknown
    # key renders as `<key> <value>` rather than vanishing.
    c = s["cost"]
    lines.append("Cost: " + ", ".join(_COST_PHRASE.get(k, lambda v, k=k: f"{k} {v}")(v)
                                      for k, v in c.items()))
    lines += ["", "What to overturn if you disagree:"]
    lines += [f"  - {r['unit']}: {r['why']}" for r in s["reversal_candidates"]] or ["  - nothing"]
    return "\n".join(lines)


def render(rep: dict) -> str:
    if not rep.get("ok"):
        return f"sprint report {rep['id']}: unavailable ({'; '.join(rep.get('errors', []))})"
    v = rep["velocity"]
    lines = [f"# Sprint report - {rep['id']} ({rep['date']})", ""]
    if rep.get("checklist"):
        lines.extend(readiness_lines(rep["checklist"]))
    if rep.get("sprint_goal"):
        gv = rep.get("sprint_goal_verdict")
        judged = (f"{gv['verdict']}" + (f" - {gv['note']}" if gv.get("note") else "")
                  if gv else "not judged (record with `sprint goal-verdict`)")
        lines.append(f"Sprint Goal: {rep['sprint_goal']} [{judged}]")
        for c in (gv or {}).get("clauses") or []:
            # Per clause, because a goal reached in two parts of three is a real outcome and
            # one word cannot express it. Printed under the goal it belongs to, so a reader
            # meets the detail without knowing to look for it.
            lines.append(f"  clause: {c.get('clause', '')} -> {c.get('verdict') or 'not judged'}")
    if not rep["units"]:
        # BG0362: an unreadable Batch line yielded no units and the report then stated the
        # sprint delivered nothing. Zero units is an empty MEASUREMENT presented as a finding -
        # the two readings call for opposite responses (fix the retro, versus explain a sprint
        # that shipped nothing), and the report must not pick the alarming one by default.
        lines.append("Delivered: the Batch field named no unit ids, so what this sprint "
                     "delivered is UNREADABLE, not zero. Name the units individually in the "
                     "retro's `> **Batch:**` field, then re-run.")
    else:
        lines.append(f"Delivered: {len(rep['units'])} unit(s), "
                     f"{rep['delivered_points']} points.")
    lines.extend(_seam_lines(rep))
    lines.extend(_proof_lines(rep))
    # A GREEN UNIT COUNT IS NOT A GOAL. Every unit reaching terminal while the goal was not
    # achieved is the most misreadable state a close can be in - the numbers all look like
    # success - so it is stated in the headline rather than left to be inferred from a verdict
    # printed above it. Silence here is what let a run report completion it had not earned.
    if rep.get("sprint_goal"):
        verdict = ((rep.get("sprint_goal_verdict") or {}).get("verdict") or "").strip().lower()
        if verdict and verdict not in ("achieved", "reached", "met"):
            lines.append(f"  ... and the goal was {verdict}: every unit reached a terminal "
                         f"status, which is not the same as the sprint having done what it "
                         f"set out to do.")
    lines.append(_spend_line(rep["spend"], rep.get("sprint_actual_tokens")))
    if starts := rep.get("agent_starts"):
        lines.append(f"Agent starts: {starts['resumed']} resumed, {starts['fresh']} fresh "
                     f"(a resume within the role's cache lifetime or with no finish time "
                     f"recorded; a fresh start past it).")
    if v["points_per_elapsed_hour"]:
        lines.append(f"Velocity: {v['points_per_elapsed_hour']} points/elapsed-hour "
                     f"({v['elapsed_hours']}h, {v['elapsed_source']}, ceremony included) - "
                     f"descriptive, never a target.")
    else:
        lines.append("Velocity (points/elapsed-hour): UNMEASURED - supply `--elapsed-hours H`.")
    if v["sprint_tokens_per_point"]:
        lines.append(f"Tokens/point: {v['sprint_tokens_per_point']:,} (sprint total over delivered "
                     f"points, harness-tracked).")
    elif v["tokens_per_point"]:
        lines.append(f"Tokens/point: {v['tokens_per_point']:,} (over rated units).")
    lines.extend(_overhead_lines(rep))
    acc = rep["accuracy"]
    if acc["refused"]:
        lines.append(f"Estimate vs actual: {acc['refused']}")
    elif acc["ratio"]:
        lines.append(f"Estimate vs actual: {acc['ratio']}x (>1 = over-forecast), over "
                     f"{acc['n_measured']} measured unit(s).")
    if acc["models"]:
        lines.append(f"Models: {', '.join(acc['models'])}.")
    lines.extend(_mutation_lines(rep.get("mutation")))
    lines.extend(_execution_lines(rep))
    lines.extend(_waiver_lines(rep))
    if rep.get("checklist"):
        # The checklist IS the report, not a second document beside it. Two close-time
        # documents that both claim to record the run is the drift this repo keeps filing bugs
        # about, so the compulsory set is rendered here rather than in an artefact of its own.
        lines.append(render_checklist(rep["checklist"]))
    lines.append(f"Tickets raised: {', '.join(rep['tickets']) if rep['tickets'] else 'none'}.")
    lines.append(f"Lessons: {len(rep['lessons'])} recorded.")
    fl = rep.get("flow")
    if fl:
        lines.append(f"Flow (schedule axis - measured, feeds no gate): median cycle "
                     f"{fl['median_cycle_days']}d, throughput ~{fl['per_week']}/week "
                     f"over {fl['weeks']} week(s).")
    return "\n".join(lines)


def rendering_enabled(root: Path) -> bool:
    """Whether the report PAGE is drawn. The page only: with it off, json data remains available
    (`show --format json` still returns the whole composed report) and measurement is never gated -
    telemetry keeps recording. A page is a rendering choice; the data and the measurement are not."""
    import config
    val = config.get(root, "report.enabled", True)
    return not (val is False or str(val).strip().lower() in ("false", "0", "no", "off"))


def cmd_show(args: argparse.Namespace) -> int:
    root = Path(args.root)
    # Page versus data: the switch withholds the TEXT PAGE only. `--format json` is exempt by
    # design - json data remains available so a tool or a later read still gets the composed
    # report - and measurement is never gated either way.
    if not rendering_enabled(root) and args.format != "json":
        outside_text.tell(
            "sprint report: text page rendering disabled (report.enabled=false); json data "
            "remains available via `--format json`. Telemetry is unaffected - measurement keeps "
            "recording; re-enable to draw the page.")
        return 0
    rep = report(root, args.id, sprint_tokens=args.tokens, elapsed_hours=args.elapsed_hours)
    print(json.dumps(rep, indent=2) if args.format == "json" else render(rep))
    return 0 if rep.get("ok") else 1


def cmd_operator_summary(args: argparse.Namespace) -> int:
    s = operator_summary(Path(args.root), args.id)
    print(json.dumps(s, indent=2) if args.format == "json" else render_operator_summary(s))
    return 0 if s.get("ok") else 1


def cmd_checklist(args: argparse.Namespace) -> int:
    """The compulsory checklist alone, without the cost and velocity page around it.

    Exits non-zero while any compulsory item is outstanding, so the same command answers "is
    this sprint closeable" for a reader and for the close chain - one authority, not two.
    """
    root = Path(args.root)
    ck = checklist(root, args.id)
    print(json.dumps(ck, indent=2) if args.format == "json" else render_checklist(ck))
    return 1 if (ck["outstanding"] or ck["stop_ship"]) else 0



# =============================================================================================
# THE REPORT OF RECORD
#
# A second, separate artefact from the close report above it: that one is the operator's
# terminal page at the moment of the close; this one is the FILEABLE document a run leaves
# behind - JSON of record, a committed Markdown twin, and an HTML rendering generated on
# demand and never written into the tree (D2a).
#
# Two rules hold the whole thing up, and everything below is machinery for them:
#
#   EVERY FIGURE CARRIES ITS SOURCE. A leaf figure is `{"value", "source"}` and a build whose
#   deriver produced no source REFUSES, naming the figure and its section. Without that the
#   Provenance section's claim - that a disputed number can be re-derived rather than argued -
#   reads as satisfied while being false.
#
#   A SECTION WITH NO DATA SAYS SO BY NAME. `NOT MEASURED` with the reason and the source it
#   could not read, never `0`, `-`, `None` or an empty cell. Separating a measured zero from a
#   measurement nobody took is the one distinction this report exists to preserve.
# =============================================================================================

#: What an unmeasured figure or section READS. A word, in the output, not an absence.
NOT_MEASURED = "NOT MEASURED"
#: What a per-unit token actual reads, under the run-level attribution ruling: the meter is
#: cumulative per session and interleaved work cannot be split between units honestly, so the
#: split is named UNMEASURED rather than divided up.
UNMEASURED = "UNMEASURED"

#: D2a: the JSON is of record, the Markdown twin is committed, the HTML is generated on demand.
D2A = ("D2a: the JSON is the artefact of record and the Markdown twin is committed beside it; "
       "the HTML is generated on demand and never written into the tree, because a "
       "three-hundred-line generated page churns in git on every re-prepare")

REPORTS_REL = "sdlc-studio/reports"


class ReportError(RuntimeError):
    """A report that cannot be built or rendered honestly. Every message names what is missing
    and where, because the caller's next move is to go and look at it."""


def fig(key: str, value, source: str, reason: str | None = None, **extra) -> dict:
    """ONE figure: a value and the source it can be re-derived from.

    Every leaf in the report passes through here, so `source` is never optional by accident.
    A figure that is not measured carries `NOT_MEASURED` as its value, a `reason`, and the
    source it CONSULTED - the reader has to be able to go and look at the thing that had no
    answer, not merely be told there was none.
    """
    out = {"key": key, "value": value, "source": source}
    if reason is not None:
        out["reason"] = reason
    out.update(extra)
    return out


def unmeasured(key: str, source: str, reason: str, **extra) -> dict:
    return fig(key, NOT_MEASURED, source, reason=reason, **extra)


def _section(key: str, title: str, figures: dict | None = None, rows: list | None = None,
             not_measured: dict | None = None) -> dict:
    return {"key": key, "title": title, "figures": figures or {},
            "rows": rows or [], "not_measured": not_measured}


#: Figures the digest does NOT cover, and why. These are the run's own LIFECYCLE - set by the
#: act of closing and sealing rather than derived from the delivered work - so including them
#: would mean the signature changed the fingerprint it had just recorded, and every sealed run
#: would read INVALIDATED from the moment it was signed. Exactly the reason `fingerprint` already
#: excludes the signature block and the generation timestamp. A unit's delivered state is read
#: from the gate PREPARE recorded rather than its status for the same reason: the seal moves
#: statuses.
OUTSIDE_THE_DIGEST = (("goal", "ended_at"), ("goal", "duration_hours"))
#: Whole sections the digest does not cover. The lessons appendix reads the class store, which
#: every later close moves; in the digest, the next run's close would invalidate this signed
#: page. The page still shows the store as the close left it, from the JSON of record. The lane
#: yield reads a per-clone log whose refusals are classed by commits that land later, so it
#: moves for the same reason.
SECTIONS_OUTSIDE_THE_DIGEST = ("lessons", "lane_yield", "agent_starts")


def in_the_digest(section: str, key: str) -> bool:
    """Is this figure one the signature is over? One predicate, so what is COMPARED on
    revalidation and what is SIGNED can never be two different sets."""
    return (section not in SECTIONS_OUTSIDE_THE_DIGEST
            and (section, key.split("[", 1)[0]) not in OUTSIDE_THE_DIGEST)


def _page_readings(page: dict | None) -> dict:
    """The readings a filed page took of sources that move on their own after the run, keyed by
    what places each one in the run. Re-derivation replays these from the page rather than
    re-reading the source.

    One ruling covers every such figure. A finding's status, severity and title move with
    triage; a unit's Points line is re-sized; a waiver's rationale and decision text are amended
    in place and its status is rewritten when it is superseded. Re-reading any of them judged a
    signed page against today's backlog rather than the run, and RPT0006-RPT0008 read INVALID
    within a day. WHICH findings and waivers the page lists is a reading too: a finding closed
    before the page and reopened after it, or a date-only finding filed later on the page's own
    day, moved the set without the run doing anything. What still re-derives from the tree is
    what places a reading in the run: a listed finding raised inside the window, a unit in the
    run's ledger, a listed waiver dated inside the window. The page is the one its signing commit
    holds (`_signed_page`), never the file on disk, and the readings stay IN the digest, so an
    edit to one on disk is named against the signed page. With no page (a first derivation, or a
    page no commit holds signed) every map is None and every source is read.
    """
    if page is None:
        return {"points": None, "findings": None, "carried": None, "waivers": None, "roles": None,
                "cache_writes": None, "price_table": None, "effort": None, "release_cfr": None,
                "origins": None, "reviewer_family": None}
    rows = {s.get("key"): s.get("rows") or [] for s in page.get("sections") or []}

    def val(row: dict, key: str):
        f = row.get(key)
        return f.get("value") if isinstance(f, dict) else None

    findings: dict[str, dict] = {}
    for row in rows.get("known_issues", []):
        if val(row, "issue_priority") not in ("carried unit", "close gap", "STOP-SHIP"):
            # Keyed by the comparison key: a page prints an id in its file's spelling, and a
            # page signed before that printed the key itself; both must replay.
            findings.setdefault(sdlc_md.norm_id(str(val(row, "issue_id") or "")), row)
    # Where the page handed each carried unit, read once from its own Priority when the page was
    # built: a unit re-graded after the close does not move the signed page.
    carried = {sdlc_md.norm_id(str(val(row, "issue_id") or "")): val(row, "issue_handover")
               for row in rows.get("known_issues", [])
               if val(row, "issue_priority") == "carried unit" and "issue_handover" in row}
    return {"points": {sdlc_md.norm_id(str(val(r, "unit_id") or "")): val(r, "unit_points")
                       for r in rows.get("delivered", []) if "unit_points" in r},
            "findings": findings,
            "carried": carried,
            "waivers": {val(r, "waiver_id"): r for r in rows.get("waivers", [])},
            # The spend by role reads a transcript that grows after the run, and the prices
            # move when the table is revised: both are the page's, replayed.
            "roles": next((s for s in page.get("sections") or []
                           if s.get("key") == "cost_roles"), None),
            "cache_writes": next((s for s in page.get("sections") or []
                                  if s.get("key") == "cost_cache_writes"), None),
            "price_table": page.get(PRICE_TABLE),
            # The plan the effort was read from is overwritten by the next run's plan.
            # The release records and incident issues move when a release is cut or an incident
            # is triaged after the run.
            "release_cfr": next((s for s in page.get("sections") or []
                                 if s.get("key") == "release_cfr"), None),
            "effort": {key: f for s in page.get("sections") or [] if s.get("key") == "cost"
                       for key, f in (s.get("figures") or {}).items()
                       if key in dict(EFFORT_FIGURES).values()} or None,
            # A bug's Origin line can be corrected after the run: the signed count is replayed.
            "origins": (_section_of(page, "known_issues").get("figures") or {}).get(
                "filed_by_origin"),
            # The later bugs charged to an approval and the Risk-class tags and component map
            # move after the run: the signed escapes and high-risk figures are replayed.
            "reviewer_family": next((s for s in page.get("sections") or []
                                     if s.get("key") == "reviewer_family"), None)}


def leaf_figures(report: dict):
    """Every `(section key, figure key, figure)` in the report's figure set, IN ORDER.

    The order is the fingerprint's input, so it is the section list's order, then each
    section's figures in insertion order, then its rows and per-unit rows. A `not_measured`
    marker is a figure too: a section that stops being measured has moved, and a fingerprint that could not see
    that would certify a report whose facts had gone.
    """
    for sec in report.get("sections") or []:
        nm = sec.get("not_measured")
        if nm:
            yield sec["key"], "not_measured", nm
        for key, f in (sec.get("figures") or {}).items():
            yield sec["key"], key, f
        for rows in ("rows", "unit_rows"):
            for i, row in enumerate(sec.get(rows) or []):
                for key, f in row.items():
                    yield sec["key"], f"{key}[{i}]", f


def digest_entries(report: dict) -> list[tuple[str, str, object]]:
    """Every `(section, key, value)` the fingerprint is over, in order: the figures
    `in_the_digest`, then, on a page under `TABLE_RULE`, its price table as the one entry of
    the `envelope`. One list, so what revalidation compares and what is signed are one set.
    A figure that is not a mapping, such as a `not_measured` marker held as a bare string,
    is its own value."""
    out = [(section, key, f.get("value") if isinstance(f, dict) else f)
           for section, key, f in leaf_figures(report) if in_the_digest(section, key)]
    if report.get(TABLE_RULE) == TABLE_REPLAYED:
        out.append(("envelope", PRICE_TABLE, report.get(PRICE_TABLE)))
    return out


def fingerprint(report: dict) -> str:
    """A digest of the ordered FIGURE SET - not of the JSON file.

    The signature block and the generation timestamp are excluded deliberately. Fingerprinting
    the whole file would mean that signing a report changes the fingerprint the signature just
    recorded, so every sealed run would read INVALIDATED from the moment it was signed. A page
    under `TABLE_RULE` adds the price table it replays (`digest_entries`); every other page
    digests exactly the figures it always did.
    """
    payload = [[section, key, value] for section, key, value in digest_entries(report)]
    blob = json.dumps(payload, sort_keys=False, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


# --- reading the run's artefacts -------------------------------------------------------------

def _rel(root: Path, path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(Path(root).resolve()))
    except ValueError:
        return str(path)


def _run_state_for(root: Path, run_id: str | None,
                   record: dict | None = None) -> tuple[dict, str]:
    """The run record this report describes, and the relative path it was read from.

    The live record when it names the run, else the sealed record `sprint sign` tracked beside
    the report (every clone has it), else the `.local` archive (a project not yet migrated).
    Returned as recorded: `build_report` decides whether a page reads it through
    `run_state.portable` (`PORTABLE_PATHS`). `record` is a tracked record not yet filed, read in
    place of every copy this clone holds: what a clean clone would read once it is filed."""
    if record is not None:
        return record, _rel(root, run_state.tracked_path(root, record["run_id"]))
    rel = _rel(root, run_state.path(root))
    try:
        live = run_state.read(root) or {}
    except run_state.RunStateError as exc:
        raise ReportError(outside_text.own("the run record at {rel} could not be read: {exc}", rel=rel, exc=exc)) from exc
    if not run_id or sdlc_md.norm_id(str(live.get("run_id") or "")) == sdlc_md.norm_id(run_id):
        if live.get("run_id"):
            return live, rel
    tracked = run_state.tracked_path(root, run_id) if run_id else None
    if tracked is not None:
        try:
            record = run_state.read_tracked(root, run_id)
        except run_state.RunStateError as exc:
            raise ReportError(str(exc)) from exc
        if record:
            return record, _rel(root, tracked)
    for archived in run_state.archived(root):
        if str(archived.get("run_id") or "") == run_id:
            return archived, _rel(root, run_state.archive_path(root, run_id))
    looked = f"{_rel(root, tracked)}, " if tracked is not None else ""
    raise ReportError(outside_text.own(
            "no run record names {value} - looked in {rel}, {looked}and the run archive beside it",
            value=run_id or outside_text.own("a run"),
            rel=rel,
            looked=looked))


def _cited_record(root: Path, state: dict, read_rel: str) -> str:
    """The path a page cites for every figure it derives from the run record.

    The record the close files at `run_state.tracked_path`, committed beside the page, so the
    citation opens in any clone. `read_rel` is where `_run_state_for` read the record, which at
    a close is the live `.local/run-state.json` no other clone holds; it stays the path
    revalidation judges by. A record read from the `.local` run archive, which no commit holds,
    is cited where it was read. Sources are outside the fingerprint, so a page filed citing
    `.local` still checks VALID."""
    run_id = state.get("run_id")
    if not run_id or read_rel == _rel(root, run_state.archive_path(root, run_id)):
        return read_rel
    return _rel(root, run_state.tracked_path(root, run_id))


def _retro_for_run(root: Path, state: dict) -> str:
    """The retro whose Batch names this run's units. The report is keyed by retro because the
    retro is the artefact a close produces; the run record is what it is checked against."""
    want = {sdlc_md.norm_id(u) for u in (state.get("batch") or [])}
    best = None
    for p in sorted((root / "sdlc-studio" / "retros").glob("*.md")):
        if p.name == "_index.md":
            continue
        text = sdlc_md.read_text_safe(p)
        batch = {sdlc_md.norm_id(u.strip())
                 for u in (sdlc_md.extract_field(text, "Batch") or "").split(",") if u.strip()}
        cover = len(batch & want)
        if cover and (best is None or cover > best[0]):
            best = (cover, sdlc_md.any_record_id(p.stem))
    if best is None:
        raise ReportError(outside_text.own(
                "no retro under sdlc-studio/retros/ names any unit of {value}'s batch",
                value=state.get('run_id')))
    return best[1]


def _table_rows(text: str, header: str) -> list[list[str]]:
    """Every data row of the first table whose header row carries `header` (case-folded).

    Routed through `sdlc_md.iter_tables`, the ONE structural boundary rule every table parser
    in this project shares - a hand-rolled scan re-imports the tallied-into-the-wrong-table
    defect class, and a fenced example table would be read as real rows.
    """
    want = header.lower()
    for table in sdlc_md.iter_tables(text):
        cells = table.get("header") or []
        if want in " | ".join(cells).lower():
            return [[c.strip() for c in row] for _line, row in table.get("rows") or []]
    return []


# --- the forge, and the git history behind it ------------------------------------------------

#: The run record's field holding the CI runs PREPARE read from the forge for the run's window,
#: as `{"source": ..., "runs": [...]}`. Frozen there, not in a per-clone cache: a cache written
#: once and read forever served a week-old answer to every later run, and a clone without it
#: read the live forge, whose answer moves a signed page. The record is sealed and tracked, so
#: every clone re-derives from the runs the page was built from.
CI_RUNS = "ci_runs"
_CI_FIELDS = "databaseId,event,conclusion,headBranch,headSha,workflowName,createdAt,updatedAt"


def fetch_ci_runs(root: Path) -> tuple[list[dict], str]:
    """Every CI run the forge answers now, and the source: `gh run list`, or `gh run list - `
    and why it could not answer, in which case there are no runs."""
    if shutil.which("gh") is None:
        return [], "gh run list - gh is not installed"
    try:
        proc = subprocess.run(["gh", "run", "list", "--limit", "100", "--json", _CI_FIELDS],
                              capture_output=True, text=True, cwd=str(root), timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return [], f"gh run list - {type(exc).__name__}"
    if proc.returncode != 0:
        return [], f"gh run list - exit {proc.returncode}"
    try:
        rows = json.loads(proc.stdout or "[]")
    except ValueError:
        return [], "gh run list - the answer is not JSON"
    if not isinstance(rows, list):
        # An error object (`{"message": "HTTP 403"}`) is an answer the forge did not give, not a
        # window with no runs.
        return [], f"gh run list - the answer is not a list of runs ({type(rows).__name__})"
    return [r for r in rows if isinstance(r, dict)], "gh run list"


def freeze_ci_runs(root: Path) -> dict:
    """PREPARE's reading of the forge, recorded on the live run as `CI_RUNS`: the runs created
    since the run opened, fetched fresh on every prepare. Returns what was recorded."""
    try:
        start = _at((run_state.read(root) or {}).get("started_at"))
        rows, source = fetch_ci_runs(root)
        frozen = {"source": source,
                  "runs": [r for r in rows if _in_window(r.get("createdAt"), start, None)]}
        run_state.update(root, **{CI_RUNS: frozen})
    except (run_state.RunStateError, OSError) as exc:
        raise ReportError(outside_text.own("the CI runs could not be frozen on the run record: {exc}", exc=exc)) from exc
    return frozen


def _ci_runs(root: Path, state: dict, state_rel: str, run_id: str | None
             ) -> tuple[list[dict], str]:
    """The CI runs this page reads, and their source. From the record whenever it froze them,
    cited to the record first and then the forge reading that filled it (`gh run list`, or why
    it could not answer); none for a named run or a sealed record that froze none, so `check`
    never reads the forge; live from the forge only for an unfrozen preview of the open run."""
    frozen = state.get(CI_RUNS)
    if isinstance(frozen, dict):
        reading = str(frozen.get("source") or "")
        return ([r for r in frozen.get("runs") or [] if isinstance(r, dict)],
                f"{state_rel}, {reading}" if reading else state_rel)
    if run_id or state.get("ended_at"):
        return [], state_rel
    return fetch_ci_runs(root)


def _metered(state: dict, end: "datetime | None") -> dict:
    """`state` keeping only the meter stamps taken at or before `end`, or all when it is None.

    A stamp taken after the window (a unit moved In Progress after the close, a span the
    re-close settled) is not the run's cost, and counting it moved a re-filed page, every
    re-derivation of a filed one, and the close checklist's cost row beside the page."""
    return {**state, run_state.TOKEN_STAMPS: [
        s for s in state.get(run_state.TOKEN_STAMPS) or []
        if not (isinstance(s, dict) and end and _at(s.get("at")) and _at(s.get("at")) > end)]}


#: The run record's note of a close that re-read the meter after `sprint reopen`,
#: `{"reopened_at", "read_at"}`. A reopen lets run work in, not paperwork, so that close measures
#: the page from the run's open to itself; a record without the note was never re-read so, and
#: its page reads as it did. A close after a reopen that could not read the meter records
#: `{"reopened_at", "read_at": None, "missing", "window_end"}`: why, and the window it kept.
METER_REREAD = "meter_reread_after_reopen"


def reopened_since(state: dict, window_end: str | None) -> str | None:
    """The time of the run's latest reopen after `window_end`, the window its filed page
    measured to; None when no page was filed or the run has not been reopened since."""
    end = _at(window_end)
    for rec in reversed(state.get("reopened") or [] if end else []):
        at = _at(rec.get("at")) if isinstance(rec, dict) else None
        if at and at > end:
            return rec["at"]
    return None


def _reread_note(state: dict) -> str | None:
    """The Priced cost row's word that a close after a reopen re-read the meter (`METER_REREAD`),
    or that it could not, so the page kept the window it filed before the reopen."""
    got = state.get(METER_REREAD)
    if isinstance(got, dict) and not got.get("read_at") and got.get("missing"):
        return (f"the run was reopened at {got.get('reopened_at')} and the close after it could "
                f"not read the meter ({got['missing']}), so the second reading is missing: this "
                f"figure runs to {got.get('window_end')}, the window filed before the reopen, "
                f"and leaves out the work since")
    if not isinstance(got, dict) or not got.get("read_at"):
        return None
    return (f"the meter was re-read at the close of {got['read_at']}, after the run was "
            f"reopened at {got.get('reopened_at')}, so this figure runs from the run's open to "
            f"that close")


def _at(value) -> "datetime | None":
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None


def _in_window(stamp, start, end) -> bool:
    """Is `stamp` inside the run window `[start, end)`?

    HALF-OPEN. The end is the page's generation instant (or the run's end, when that came
    first), and both it and every commit or CI stamp are read to the second. Anything stamped
    in the end's own second is therefore at or after the moment the page was derived - the
    commit that files the page, the CI run its push triggers - and with the end inclusive it
    entered the re-derivation alone, so `check` read INVALID on a page nobody touched.
    Excluding that second at derivation and re-derivation alike keeps the two the same.
    """
    at = _at(stamp)
    if at is None or start is None:
        return False
    return at >= start and (end is None or at < end)


def _git_commits(root: Path, start, end) -> list[tuple[str, "datetime"]]:
    """`(sha, committed at)` for every commit inside the run's window, oldest first."""
    try:
        proc = subprocess.run(["git", "log", "--format=%H%x09%cI"], capture_output=True,
                              text=True, cwd=str(root), timeout=30)
    except (OSError, subprocess.SubprocessError):
        return []
    if proc.returncode != 0:
        return []
    out = []
    for line in (proc.stdout or "").splitlines():
        sha, _, stamp = line.partition("\t")
        if _in_window(stamp, start, end):
            out.append((sha, _at(stamp)))
    return sorted(out, key=lambda r: r[1])


def _hms(seconds: float) -> str:
    total = int(seconds)
    return f"{total // 3600}h {total % 3600 // 60}m"


#: A deployment in THIS project, stated rather than assumed. The report prints the sentence
#: beside every DORA figure, because a figure whose definition is unstated cannot be compared
#: with anyone else's - and an unmeasured key printed as 0% against an elite band of 0-15%
#: reads as the best possible result.
DEPLOY_MAPPING = ("a push to main IS the deployment in this trunk-based repository: there is no "
                  "separate deploy step, and CI on that commit is what decides whether the "
                  "change stood up")
_NO_FORGE = "no forge run data"


def _restore_incidents(pushes: list[dict], failed: list[dict]) -> list[tuple]:
    """The window's incidents in creation order, each `(red, green)`: a red streak's first
    failure and the first push-triggered success CREATED after it, or None while the streak is
    unrestored. `gh run list` answers newest first, so the list's order is not time: walked as
    given, RPT0014 paired its 16:10 failure with the 12:22 success and printed -4h 20m. A run
    neither failed nor successful (still running) neither opens nor ends a streak."""
    def created(r):
        return _at(r.get("createdAt"))
    incidents: list[list] = []
    for run in sorted((r for r in pushes if created(r)), key=created):
        open_ = bool(incidents) and incidents[-1][1] is None
        if run in failed:
            if not open_:
                incidents.append([run, None])
        elif str(run.get("conclusion") or "").lower() == "success" and open_:
            incidents[-1][1] = run
    return [(red, green) for red, green in incidents]


def _restore_seconds(red: dict, green: dict) -> float | None:
    """The restore span: the success's conclusion less the failure's, floored at zero - a newer
    commit's run can go green before an older failure reports - or None when either is
    unreadable."""
    a, b = _at(red.get("updatedAt")), _at(green.get("updatedAt"))
    return max(0.0, (b - a).total_seconds()) if a and b else None


#: The conclusions a failed deployment has, under `CANCELLED_RULE`: a cancelled or skipped run
#: did not fail, and a run still in progress has not concluded.
FAILED_CONCLUSIONS = ("failure", "timed_out")

#: The time-to-restore mapping a page marked `RESTORE_RULE` states (`_restore_incidents`).
RESTORE_MAP = ("per red streak on main, in creation order, the span from its first failure's "
               "conclusion to the conclusion of the first push-triggered run created after it "
               "that concluded success, floored at zero; the median over the window's restored "
               "streaks, or not restored while the window's last streak is still red")


def _dora_rows(root: Path, start, end, runs: list[dict], ci_source: str,
               restore_rule: bool = True, cancelled_rule: bool = True) -> list[dict]:
    """The four keys, each with its value, this project's mapping, the elite band and a source.

    Deployment frequency and change failure rate count PUSH-TRIGGERED runs alone. Counting
    every run in the window would let a `workflow_dispatch` or a schedule stand as a
    deployment, which is not a change reaching the trunk, and the rate it produces is a
    different number about a different thing.

    Under `cancelled_rule` a failed deployment is a run that concluded failure or timed out
    (`FAILED_CONCLUSIONS`): a cancelled or skipped run neither fails nor restores. Without it (a
    page filed before the rule) every conclusion but success counts as a failure.
    """
    windowed = [r for r in runs if _in_window(r.get("createdAt"), start, end)]
    pushes = [r for r in windowed if str(r.get("event") or "") == "push"]
    failed = [r for r in pushes
              if (str(r.get("conclusion") or "").lower() in FAILED_CONCLUSIONS if cancelled_rule
                  else str(r.get("conclusion") or "").lower() not in ("success", ""))]
    ids = "/".join(str(r.get("databaseId")) for r in pushes)

    def forge(detail: str) -> str:
        return f"forge runs {ids} - {detail}" if ids else f"forge runs (none readable); {detail}"

    rows: list[dict] = []
    if pushes:
        rows.append({"dora_key": fig("dora_key", "Deployment frequency", ci_source),
                     "dora_value": fig("dora_value", len(pushes), ci_source),
                     "dora_mapping": fig("dora_mapping", DEPLOY_MAPPING, ci_source),
                     "dora_band": fig("dora_band", "on demand", ci_source),
                     "dora_source": fig("dora_source", forge(
                         f"{len(pushes)} push-triggered run(s) on main in the run window"),
                         ci_source)})
    else:
        commits = _git_commits(root, start, end)
        mapping = (DEPLOY_MAPPING + "; with no forge run data a deployment is counted as a "
                                    "commit on main inside the run window")
        if commits:
            rows.append({"dora_key": fig("dora_key", "Deployment frequency", "git log"),
                         "dora_value": fig("dora_value", len(commits), "git log"),
                         "dora_mapping": fig("dora_mapping", mapping, "git log"),
                         "dora_band": fig("dora_band", "on demand", "git log"),
                         "dora_source": fig("dora_source",
                                            f"git history - {len(commits)} commit(s) on main "
                                            f"inside the run window", "git log")})
        else:
            rows.append({"dora_key": fig("dora_key", "Deployment frequency", "git log"),
                         "dora_value": unmeasured("dora_value", "git log", _NO_FORGE),
                         "dora_mapping": fig("dora_mapping", mapping, "git log"),
                         "dora_band": fig("dora_band", "on demand", "git log"),
                         "dora_source": fig("dora_source", "git history - no commit inside the "
                                                           "run window", "git log")})

    lead_map = ("the span from the run's first commit on main to its last - per-commit lead "
                "time is not derived, because the work is committed locally and pushed in "
                "batches")
    commits = _git_commits(root, start, end)
    if len(commits) >= 2:
        span = _hms((commits[-1][1] - commits[0][1]).total_seconds())
        rows.append({"dora_key": fig("dora_key", "Lead time for changes", "git log"),
                     "dora_value": fig("dora_value", span, "git log"),
                     "dora_mapping": fig("dora_mapping", lead_map, "git log"),
                     "dora_band": fig("dora_band", "under a day", "git log"),
                     "dora_source": fig("dora_source", f"git history - first to last of "
                                                       f"{len(commits)} commit(s)", "git log")})
    elif len(pushes) >= 2:
        first, last = _at(pushes[0].get("createdAt")), _at(pushes[-1].get("createdAt"))
        rows.append({"dora_key": fig("dora_key", "Lead time for changes", ci_source),
                     "dora_value": fig("dora_value", _hms((last - first).total_seconds()),
                                       ci_source),
                     "dora_mapping": fig("dora_mapping", lead_map, ci_source),
                     "dora_band": fig("dora_band", "under a day", ci_source),
                     "dora_source": fig("dora_source",
                                        forge("first to last push-triggered run"), ci_source)})
    else:
        rows.append({"dora_key": fig("dora_key", "Lead time for changes", ci_source),
                     "dora_value": unmeasured("dora_value", ci_source, _NO_FORGE),
                     "dora_mapping": fig("dora_mapping", lead_map, ci_source),
                     "dora_band": fig("dora_band", "under a day", ci_source),
                     "dora_source": fig("dora_source", "no commit and no push-triggered run "
                                                       "inside the run window", ci_source)})

    cfr_map = (DEPLOY_MAPPING + ("; the rate is the share of push-triggered CI runs on main "
                                 "that concluded failure or timed out - a cancelled or skipped "
                                 "run is not a failed deployment" if cancelled_rule else
                                 "; the rate is the share of push-triggered CI runs on main "
                                 "that did not conclude success"))
    if pushes:
        pct = f"{round(100 * len(failed) / len(pushes))}%"
        shas = "/".join(str(r.get("headSha") or "?") for r in failed) or "none"
        rows.append({"dora_key": fig("dora_key", "Change failure rate", ci_source),
                     "dora_value": fig("dora_value", pct, ci_source),
                     "dora_mapping": fig("dora_mapping", cfr_map, ci_source),
                     "dora_band": fig("dora_band", "0-15%", ci_source),
                     "dora_source": fig("dora_source", forge(
                         f"{len(pushes)} deployment(s); {len(failed)} failed on {shas}"),
                         ci_source)})
    else:
        rows.append({"dora_key": fig("dora_key", "Change failure rate", ci_source),
                     "dora_value": unmeasured("dora_value", ci_source, _NO_FORGE),
                     "dora_mapping": fig("dora_mapping", cfr_map, ci_source),
                     "dora_band": fig("dora_band", "0-15%", ci_source),
                     "dora_source": fig("dora_source", "no push-triggered CI run is readable "
                                                       "for this run window", ci_source)})

    restore_map = ("the span from a push-triggered run concluding failure on main to the next "
                   "push-triggered run concluding success")
    restored, unrestored, timed = None, None, None
    if restore_rule:
        restore_map = RESTORE_MAP
        incidents = _restore_incidents(pushes, failed)
        if incidents and incidents[-1][1] is None:
            unrestored = incidents[-1][0]
        elif incidents:
            timed = [(red, green, secs) for red, green in incidents
                     if (secs := _restore_seconds(red, green)) is not None]
    else:
        # A page filed before BG0891 (no `RESTORE_RULE` mark) re-derives as it was signed.
        for i, run in enumerate(pushes):
            if run in failed:
                for later in pushes[i + 1:]:
                    if str(later.get("conclusion") or "").lower() == "success":
                        red, green = _at(run.get("updatedAt")), _at(later.get("updatedAt"))
                        if red and green:
                            restored = (_hms((green - red).total_seconds()), run, later)
                        break
                break
    if unrestored is not None:
        rid = unrestored.get("databaseId")
        rows.append({"dora_key": fig("dora_key", "Time to restore", ci_source),
                     "dora_value": fig("dora_value", "not restored", ci_source),
                     "dora_mapping": fig("dora_mapping", restore_map, ci_source),
                     "dora_band": fig("dora_band", "under an hour", ci_source),
                     "dora_source": fig("dora_source",
                                        f"forge runs {rid} - main went red at run {rid}, and no "
                                        f"push-triggered run created after it concluded success "
                                        f"in the run window", ci_source)})
    elif timed is not None:
        if timed:
            median = statistics.median(secs for _r, _g, secs in timed)
            value = _hms(median) + (f" (median of {len(timed)} incidents)"
                                    if len(timed) > 1 else "")
            pairs = ", ".join(f"{r.get('databaseId')}/{g.get('databaseId')}"
                              for r, g, _secs in timed)
            source = (f"forge runs {pairs} - each red streak on main restored by the first "
                      f"push-triggered run created after its first failure that concluded "
                      f"success")
            value_fig = fig("dora_value", value, ci_source)
        else:
            source = forge("every restored streak's conclusion time is unreadable")
            value_fig = unmeasured("dora_value", ci_source, "the conclusion times of the runs "
                                                            "that went red and green are "
                                                            "unreadable")
        rows.append({"dora_key": fig("dora_key", "Time to restore", ci_source),
                     "dora_value": value_fig,
                     "dora_mapping": fig("dora_mapping", restore_map, ci_source),
                     "dora_band": fig("dora_band", "under an hour", ci_source),
                     "dora_source": fig("dora_source", source, ci_source)})
    elif restored:
        span, red, green = restored
        rows.append({"dora_key": fig("dora_key", "Time to restore", ci_source),
                     "dora_value": fig("dora_value", span, ci_source),
                     "dora_mapping": fig("dora_mapping", restore_map, ci_source),
                     "dora_band": fig("dora_band", "under an hour", ci_source),
                     "dora_source": fig("dora_source",
                                        f"forge runs {red.get('databaseId')}/"
                                        f"{green.get('databaseId')} - red then green on main",
                                        ci_source)})
    elif pushes and not failed:
        rows.append({"dora_key": fig("dora_key", "Time to restore", ci_source),
                     "dora_value": fig("dora_value", "no restore needed", ci_source),
                     "dora_mapping": fig("dora_mapping", restore_map, ci_source),
                     "dora_band": fig("dora_band", "under an hour", ci_source),
                     "dora_source": fig("dora_source", forge("no push-triggered run on main "
                                                            "concluded failure"), ci_source)})
    else:
        rows.append({"dora_key": fig("dora_key", "Time to restore", ci_source),
                     "dora_value": unmeasured("dora_value", ci_source, _NO_FORGE),
                     "dora_mapping": fig("dora_mapping", restore_map, ci_source),
                     "dora_band": fig("dora_band", "under an hour", ci_source),
                     "dora_source": fig("dora_source", "no push-triggered CI run is readable "
                                                       "for this run window", ci_source)})
    return rows


# --- building the report ----------------------------------------------------------------------
#
# ONE PAGE, THREE QUESTIONS. The front page is the goal, then how accurate the estimates were,
# whether the run delivered to plan and which known issues it hands over, then the sign line.
# Tokens by model, DORA, calibration, rulings and waivers are appendix. The run state carries
# the plan snapshot, the per-unit actuals, the close's own known-issue gaps and the rulings; each
# is read where it is present and reads NOT MEASURED where it is not, never 0.

#: The report schema. A page filed under another schema cannot be re-derived by this builder,
#: and `revalidate` says so rather than reporting every figure as moved.
SCHEMA = 2
#: The front page, in order, and the appendix beneath it.
FRONT_PAGE = ("goal", "estimates", "delivered", "known_issues", "signoff")
APPENDIX = ("goal_judgement", "cost", "dora", "release_cfr", "calibration", "solution_review",
            "review_yield", "reviewer_family", "rulings",
            "waivers", "lane_yield", "lessons")


def _num(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _later_review_bases(root: Path, state: dict) -> dict[str, int]:
    """Per unit, the fewest of its verdict rows any run LATER than `state` found when it first
    reviewed the unit: that run's `REVIEW_BASE`. Every row from there on is the later run's.

    A verdict row is dated to the day, so the window alone cannot part two runs on one day: a
    run ended at 13:30, the next opened at 15:32 and reviewed a unit the first had cut, and both
    runs' rows carry the same date. The later run's record says where its reviews of the unit
    began.

    The bound is only as good as this clone's run records, which are gitignored and unsigned,
    and a position cannot see a row deleted once a same-day later run re-reviewed the unit. So
    it is read only for a record that froze no `REVIEW_ROWS`: a run sealed before PREPARE froze
    them. Retire it once no such record remains."""
    start, rid = _at(state.get("started_at")), state.get("run_id")
    bases: dict[str, int] = {}
    for run in [*run_state.archived(root), run_state.read(root) or {}]:
        at = _at(run.get("started_at"))
        if run.get("run_id") == rid or at is None or start is None or at <= start:
            continue
        for uid, base in (run.get(run_state.REVIEW_BASE) or {}).items():
            if isinstance(base, int):
                uid = sdlc_md.norm_id(uid)
                bases[uid] = min(base, bases.get(uid, base))
    return bases


#: The run record's field holding, per unit the run lists, the identities
#: (`critic.row_identity`) of the verdict rows its rounds count, frozen at PREPARE. The rounds a
#: page states are then the frozen rows still in the ledger, whatever a later run records the
#: same day, and a supersession recorded after the signature leaves the row, and the figure, in
#: place. A list, not a set: the ledger holds exact duplicate rows.
REVIEW_ROWS = "review_rows"

#: The run record's field holding the carries PREPARE read as discharged inside the run
#: (`discharged_carries`), frozen beside `REVIEW_ROWS`. Read in place of the live reading
#: whenever present, so a filed page never reads a status that moves after it.
DISCHARGED = "report_discharged"

#: The run record's field holding, per unit the run lists, the identities (`_solution_identity`)
#: of its solution review rows dated inside the run's days, frozen beside `REVIEW_ROWS`. A page
#: then reads the frozen rows the ledger still holds, so a row recorded after the close moves no
#: figure. A record without it reads the ledger live by the date rule.
SOLUTION_ROWS = "solution_review_rows"


def _counted_rows(uid: str, rows: list[dict], state: dict, later_base: int | None,
                  window: tuple) -> list[dict]:
    """The verdict rows that are a unit's delivery review rounds IN THIS RUN, bounded by
    position and by date. PREPARE freezes their identities (`REVIEW_ROWS`); this rule is read
    again only for a record that froze none.

    The ledger is project-wide and append-only, so read whole it moves after every run: a unit
    the run cut or carried and the next run reviewed moved a signed page's rounds from 0 to 2
    (RPT0009). The rows counted run from this run's own review base to the first row a later
    run reviewed (`_later_review_bases`), and are dated inside the run's days by the rule that
    places the open findings (`_in_run`). A run that records review bases and fixed none for
    this unit never reviewed it: none, since the date alone would hand it an earlier same-day
    run's rows. A run from before review bases has only the date. A superseded row records an
    event ruled not to have happened, so it is no round."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    mine = [r for r in rows if sdlc_md.norm_id(r.get("unit", "")) == uid]
    own = (state.get(run_state.REVIEW_BASE) or {}).get(uid)
    if not isinstance(own, int) and run_state.REVIEW_BASE in state:
        return []
    mine = mine[own if isinstance(own, int) else 0:later_base]
    return [r for r in mine if not critic.is_superseded(r)
            and _in_run(str(r.get("date") or "").strip(), *window)]


def _frozen_rounds(ids: list, present: Counter) -> int:
    """How many of a unit's frozen row identities the ledger still holds, as a multiset."""
    return sum(min(n, present[i]) for i, n in Counter(ids).items())


def _unit_order(state: dict) -> tuple[dict, dict, list, list, list]:
    """`(snapshot, changes, planned, added, order)`: the units a run lists, plan order then
    added order, with the plan snapshot and the drop/add changes they were read from."""
    snap = {sdlc_md.norm_id(k): v
            for k, v in ((state.get("plan_snapshot") or {}).get("units") or {}).items()
            if isinstance(v, dict)}
    changes = {sdlc_md.norm_id(c.get("id") or ""): c for c in state.get("batch_changes") or []
               if isinstance(c, dict) and c.get("id") and not c.get("note")
               and c.get("action") in ("drop", "add")}
    planned = ([u for u, v in snap.items() if not v.get("added")] if snap
               else _planned_ids(state))
    added = [u for u, v in snap.items() if v.get("added")] + \
        [u for u, c in changes.items() if c.get("action") == "add"]
    order = list(dict.fromkeys(planned + added
                               + [sdlc_md.norm_id(u) for u in state.get("batch") or []]))
    return snap, changes, planned, added, order


def counted_review_rows(root: Path, state: dict, window: tuple) -> dict[str, list[str]]:
    """Per unit `state` lists, the identities of the verdict rows its rounds count by the
    positional rule (`_counted_rows`), which is right at close, when no later run exists."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    rows = critic.read_verdicts(root)
    later = _later_review_bases(root, state)
    return {uid: [critic.row_identity(r)
                  for r in _counted_rows(uid, rows, state, later.get(uid), window)]
            for uid in _unit_order(state)[-1]}


def _solution_identity(row: dict) -> str:
    """A solution review row's identity: a digest of its unit, round, verdict, note digest and
    date."""
    cells = [str(row.get(k, "")).strip() for k in ("unit", "round", "verdict", "digest", "date")]
    return hashlib.sha256("\x1f".join(cells).encode("utf-8")).hexdigest()[:16]


def _solution_rows_by_unit(root: Path, state: dict, window: tuple) -> dict[str, list[dict]]:
    """Per unit `state` lists, its solution review rows in this run, in ledger order: the rows
    PREPARE froze (`SOLUTION_ROWS`) that the ledger still holds, else
    those dated inside `window`, the run's `(start, end)`, by `_in_run`. The rule is the date's,
    so a row another run recorded for the unit on the same day before the freeze is counted."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    path = critic.solution_reviews_path(root)
    rows = critic.read_solution_reviews(root) if path.is_file() else []
    frozen = state.get(SOLUTION_ROWS)
    if isinstance(frozen, dict):
        frozen = {sdlc_md.norm_id(u): ids for u, ids in frozen.items()}
    out: dict[str, list[dict]] = {}
    for uid in _unit_order(state)[-1]:
        mine = [r for r in rows if sdlc_md.norm_id(r.get("unit", "")) == uid]
        if isinstance(frozen, dict):
            keep = set(frozen.get(uid) or [])
            out[uid] = [r for r in mine if _solution_identity(r) in keep]
        else:
            out[uid] = [r for r in mine if _in_run(str(r.get("date") or "").strip(), *window)]
    return out


def counted_solution_rows(root: Path, state: dict, window: tuple) -> dict[str, list[str]]:
    """Per unit `state` lists, the identities of its solution review rows dated inside `window`
    by `_in_run`, read from the ledger itself (never an earlier freeze), as PREPARE records them
    in `SOLUTION_ROWS`."""
    live = {k: v for k, v in state.items() if k != SOLUTION_ROWS}
    return {uid: [_solution_identity(r) for r in rows]
            for uid, rows in _solution_rows_by_unit(root, live, window).items()}


def freeze_review_rows(root: Path) -> dict:
    """PREPARE's reading of the verdict ledger, recorded on the live run as `REVIEW_ROWS`, over
    the window the page will state (`started_at` to now), and with it the carries those rows
    discharge (`DISCHARGED`), read once here like `report_gate_clear`: a discharged unit is
    dropped from the batch, so the seal never moves it, and a page reading its status live
    moved when it was moved by hand after filing. The solution review rows each unit holds
    inside the same window are frozen too (`SOLUTION_ROWS`), so a row recorded after this
    prepare is outside the page. Re-read on every prepare; the ledgers themselves are only read.
    Returns the rows recorded."""
    try:
        state = run_state.read(root) or {}
        window = (state.get("started_at"), sdlc_md.now_iso8601())
        frozen = counted_review_rows(root, state, window)
        discharged = discharged_carries(root, {**state, REVIEW_ROWS: frozen}, window)
        solution = counted_solution_rows(root, state, window)
        run_state.update(root, **{REVIEW_ROWS: frozen, DISCHARGED: discharged,
                                  SOLUTION_ROWS: solution})
    except (run_state.RunStateError, OSError) as exc:
        raise ReportError(outside_text.own(
                "the review rows could not be frozen on the run record: {exc}",
                exc=exc)
                          ) from exc
    return frozen


def _run_rows(uid: str, verdicts: list[dict], frozen, state: dict, later_base: int | None,
              window: tuple) -> list[dict]:
    """A unit's delivery verdict rows in this run, in ledger order: the rows PREPARE froze
    (`REVIEW_ROWS`) that the ledger still holds, else those `_counted_rows` places in it."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    if isinstance(frozen, dict):
        left = Counter(frozen.get(uid) or [])
        out = []
        for r in verdicts:
            ident = critic.row_identity(r)
            if left[ident] > 0:
                left[ident] -= 1
                out.append(r)
        return out
    return _counted_rows(uid, verdicts, state, later_base, window)


def _carry_bug_rows(root: Path, state: dict, verdicts: list[dict], window: tuple):
    """A function from a bug id to its delivery verdict rows in the run `state` records, read
    as the report reads every unit's rounds (`_run_rows`): the rows PREPARE froze, else those
    the run's review bases and dates place (`_counted_rows`). The closing-review row and the
    discharged carries both read the carrying bug through it, so they cannot disagree on a
    run whose bug an earlier same-day run approved."""
    frozen = state.get(REVIEW_ROWS)
    if isinstance(frozen, dict):
        frozen = {sdlc_md.norm_id(u): ids for u, ids in frozen.items()}
    later = {} if isinstance(frozen, dict) else _later_review_bases(root, state)

    def bug_rows(bug: str) -> list[dict]:
        return _run_rows(bug, [r for r in verdicts if sdlc_md.norm_id(r.get("unit", "")) == bug],
                         frozen, state, later.get(bug), window)

    return bug_rows


def _carry_bug_answered(root: Path, change: dict, batch, bug_rows) -> bool:
    """Was this unit's carry answered through the bug that carries its findings?

    The drop names the cap and a bug on disk (`critic.CARRIED_REASON: <bug>`); the bug is in
    `batch`, is terminal, and its last live delivery row in the run, which `bug_rows(bug)`
    returns, is an APPROVE from a reviewer who is not its author. A bug that is open, whose
    only APPROVE is its author's, or whose rows fall outside the run answers nothing."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    if change.get("action") != "drop":
        return False
    bug = critic._carry_bug(root, change.get("reason"))  # noqa: SLF001 - the one parser of it
    if not bug or bug not in {sdlc_md.norm_id(u) for u in batch or []}:
        return False
    if not _terminal(root, bug)[1]:
        return False
    live = [r for r in bug_rows(bug) if not critic.is_superseded(r)]
    return bool(live) and str(live[-1].get("verdict") or "").upper() == critic.APPROVE \
        and critic.is_independent(live[-1])


def _discharged_carry(root: Path, change: dict, rows: list[dict],
                      via_bug: bool = False) -> bool:
    """Was this dropped unit carried at the review cap and then discharged inside the run?

    Carried: the drop names the cap (`critic.CARRIED_REASON`). Discharged: the run's last row
    for the unit is an APPROVE from a reviewer whose REJECT it holds - the one verdict the cap
    admits on a carried unit, which answers the carrying REJECT - or `via_bug`, the carrying
    bug's own independent APPROVE (`_carry_bug_answered`). Delivered only once the unit
    is terminal too: an answered carry nobody moved is not delivered work."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    if change.get("action") != "drop" or not str(change.get("reason") or "").startswith(
            critic.CARRIED_REASON):
        return False
    if via_bug:
        return _terminal(root, sdlc_md.norm_id(change.get("id") or ""))[1]
    live = [r for r in rows if not critic.is_superseded(r)]
    if not live or str(live[-1].get("verdict") or "").upper() != critic.APPROVE:
        return False
    approver = live[-1].get("reviewer") or ""
    if not any(str(r.get("verdict") or "").upper() == critic.REJECT
               and critic.same_identity(r.get("reviewer") or "", approver) for r in live[:-1]):
        return False
    return _terminal(root, sdlc_md.norm_id(change.get("id") or ""))[1]


def discharged_carries(root, state: dict, window: tuple) -> list[str]:
    """The units `state` carried at the review cap and discharged inside `window`, the run's
    `(start, end)`: delivered work the batch no longer lists. The velocity row adds them to the
    retro's Batch, which the close fills from the batch after the carry dropped them."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    if isinstance(state.get(DISCHARGED), list):
        return [sdlc_md.norm_id(u) for u in state[DISCHARGED]]
    root = Path(root)
    _snap, changes, *_rest = _unit_order(state)
    drops = {u: c for u, c in changes.items() if c.get("action") == "drop"}
    if not drops or not critic.verdicts_path(root, "delivery").is_file():
        return []
    verdicts = critic.read_verdicts(root)
    bug_rows = _carry_bug_rows(root, state, verdicts, window)
    frozen = state.get(REVIEW_ROWS)
    if isinstance(frozen, dict):
        frozen = {sdlc_md.norm_id(u): ids for u, ids in frozen.items()}
    later = {} if isinstance(frozen, dict) else _later_review_bases(root, state)
    batch = state.get("batch") or []

    return [u for u, c in drops.items()
            if _discharged_carry(root, c, _run_rows(u, verdicts, frozen, state, later.get(u),
                                                    window),
                                 _carry_bug_answered(root, c, batch, bug_rows))]


def _record_harness(rec: dict) -> str | None:
    """The harness a delegated record was taken from: the harness it is tagged to, else the one
    a lane run's own agent name carries (`lane-run-<harness>`); None when it names neither."""
    tagged = rec.get(run_state.HARNESS)
    if isinstance(tagged, str) and tagged.strip():
        return tagged.strip()
    agent = rec.get("agent")
    if isinstance(agent, str) and agent.startswith(_LANE_RUN_AGENT):
        return agent[len(_LANE_RUN_AGENT):].strip() or None
    return None


#: The prefix of the agent name a `sprint lane run` return records its session under.
_LANE_RUN_AGENT = "lane-run-"


def _sole(harnesses) -> str | None:
    """The one harness every reading came from; None when they came from several or any is
    unnamed, so a split that mixes harnesses is priced by its price blocks, as it always was."""
    named = set(harnesses)
    return named.pop() if len(named) == 1 and None not in named else None


def _unit_harness(state: dict, uid: str) -> str | None:
    """The harness a unit's priced delegated records came from, if one (`_sole`)."""
    return _sole(_record_harness(r) for r in run_state.delegated_records(state)
                 if sdlc_md.norm_id(str(r.get("unit") or "")) == uid
                 and isinstance(r.get("priced"), int) and not isinstance(r.get("priced"), bool)
                 and r["priced"] >= 0)


def _run_harness(state: dict, run_tokens: dict) -> str | None:
    """The harness the run's dollars were read from, if one (`_sole`): the meters that read the
    main thread (Claude alone when none is named, `run_state.run_token_total`) and every
    delegated record."""
    meters = run_tokens.get("meters") or []
    seen = [m.get(run_state.HARNESS) for m in meters] or (
        [run_state.CLAUDE] if run_tokens.get(run_state.BY_MODEL) else [])
    return _sole([*seen, *(_record_harness(r) for r in run_state.delegated_records(state))])


def _unit_ledger(root: Path, state: dict, state_rel: str, filed_points: dict | None,
                 window: tuple, discharge_rule: bool = True,
                 agent_minutes_rule: bool = True, unit_id_rule: bool = True) -> list[dict]:
    """One entry per unit the run planned, added or dropped: plan order, then added order.

    Planned points come from the plan snapshot, never the unit file: a unit resized from 3 to 8
    after approval was planned at 3, and reading the file erases the very error this page shows.
    Delivered means the terminal gate PREPARE recorded, when it recorded one - the seal moves
    statuses, so reading a status would change the page the signature froze - else a terminal
    status on disk. A unit's Points are the filed page's reading when one is replayed
    (`_page_readings`), else the unit file's. Its review rounds are the rows PREPARE froze on
    the record that the ledger still holds (`REVIEW_ROWS`), else those counted inside `window`,
    the run's `(start, end)` (`_counted_rows`). A unit carried at the review cap and discharged
    inside the run (`_discharged_carry`) is delivered, not dropped, under `discharge_rule`.
    A unit's minutes are its agents' supplied minutes when any agent supplied them, under
    `agent_minutes_rule`, else only when every agent did; its span is the fallback. Its `shown`
    id is the file's spelling under `unit_id_rule`, else the comparison key a page filed before
    the rule printed.
    """
    filed_points = filed_points or {}
    snap, changes, planned, added, order = _unit_order(state)
    actuals = {sdlc_md.norm_id(k): v for k, v in (state.get("unit_actuals") or {}).items()
               if isinstance(v, dict)}
    agent_totals = run_state.unit_agent_totals(state)
    gate_clear = state.get("report_gate_clear")
    cleared = {sdlc_md.norm_id(u) for u in gate_clear or []}
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    ledger_path = critic.verdicts_path(root, "delivery")
    ledger_rel, ledger_found = _rel(root, ledger_path), ledger_path.is_file()
    verdicts = critic.read_verdicts(root) if ledger_found else []
    frozen = state.get(REVIEW_ROWS)
    if isinstance(frozen, dict):
        frozen = {sdlc_md.norm_id(u): ids for u, ids in frozen.items()}
        present = Counter(critic.row_identity(r) for r in verdicts)
    later = (_later_review_bases(root, state)
             if ledger_found and not isinstance(frozen, dict) else {})
    by_unit: dict[str, list[dict]] = {}
    for r in verdicts:
        by_unit.setdefault(sdlc_md.norm_id(r.get("unit", "")), []).append(r)
    frozen_discharged = state.get(DISCHARGED)
    if isinstance(frozen_discharged, list):
        frozen_discharged = {sdlc_md.norm_id(u) for u in frozen_discharged}
    out = []
    for uid in order:
        found = sdlc_md.find_by_id(root, uid)
        path = Path(found[0]) if found else None
        change = changes.get(uid) or {}
        # PREPARE's frozen reading when the record holds one, else the live reading.
        discharged = discharge_rule and (
            uid in frozen_discharged if isinstance(frozen_discharged, set) else
            ledger_found and _discharged_carry(
                root, change, _run_rows(uid, verdicts, frozen, state, later.get(uid), window),
                _carry_bug_answered(
                    root, change, state.get("batch"),
                    lambda b: _run_rows(b, by_unit.get(b, []), frozen, state, later.get(b),
                                        window))))
        dropped = change.get("action") == "drop" and not discharged
        delivered = (True if discharged else False if dropped else
                     uid in cleared if gate_clear is not None else _terminal(root, uid)[1])
        plan, act = snap.get(uid) or {}, actuals.get(uid) or {}
        # The unit's tagged agent totals, where recorded, over its span on the shared meter.
        agent = agent_totals.get(uid) or {}
        # The agents' supplied minutes win over the span whenever any agent supplied them, and
        # the page labels how many of the unit's agents they cover. A page filed before the rule
        # read them only when every tagged agent had.
        agent_minutes = bool(agent) and (agent["timed"] > 0 if agent_minutes_rule
                                         else agent["timed"] == agent["agents"])
        points = (filed_points[uid] if uid in filed_points else
                  sdlc_md.read_points(sdlc_md.read_text_safe(path)) if path else None)
        # A span still open has no end, so its running total (0.0 for a first span) is not the
        # unit's time: it reads NOT MEASURED. The close settles every open span it can measure
        # before deriving; one it leaves open is a lane briefed and never returned (US0979).
        still_open = bool(act.get("open"))
        # The rows `rounds` counts, read once for their verdicts and their Issues cells.
        run_rows = (_run_rows(uid, by_unit.get(uid, []), frozen, state, later.get(uid), window)
                    if ledger_found else None)
        out.append({
            "id": uid, "shown": sdlc_md.display_id(root, uid) if unit_id_rule else uid,
            "rel": _rel(root, path) if path else state_rel,
            "planned": uid in planned, "added": uid not in planned and uid in added,
            "dropped": dropped, "discharged": discharged,
            "reason": (change.get("reason") or "").strip(),
            "delivered": delivered, "carried": not dropped and not delivered,
            "points": points if _num(points) else None,
            "planned_points": plan.get("planned_points"),
            "forecast_minutes": plan.get("forecast_minutes"),
            "forecast_tokens": plan.get("forecast_tokens"),
            "forecast_priced": plan.get("forecast_priced"),
            "forecast_usd": plan.get("forecast_usd"),
            "forecast_span_minutes": plan.get("forecast_span_minutes"),
            "minutes": (agent["minutes"] if agent_minutes else
                        None if still_open else act.get("minutes")),
            "tokens": agent["tokens"] if agent else None if still_open else act.get("tokens"),
            "agent_minutes": agent_minutes, "agent_tokens": bool(agent), "spanned": bool(act),
            "open_since": act.get("started_at") if still_open else None,
            "agents": agent.get("agents", 0), "timed": agent.get("timed", 0),
            "timed_minutes": agent.get("minutes"),
            "priced": agent.get("priced"), "priced_agents": agent.get("priced_agents", 0),
            "apportioned": agent.get("apportioned", 0),
            "by_model": agent.get(run_state.BY_MODEL),
            "harness": _unit_harness(state, uid),
            "in_plan": bool(plan), "measured": bool(act) or bool(agent),
            "rounds": (None if not ledger_found else
                       _frozen_rounds(frozen.get(uid) or [], present)
                       if isinstance(frozen, dict) else
                       len(_counted_rows(uid, verdicts, state, later.get(uid), window))),
            # The verdict of each row `rounds` counts, read by the same rule.
            "verdicts": (None if run_rows is None else
                         [str(r.get("verdict") or "").strip().upper() for r in run_rows]),
            # Each of those rows' Issues cell, in the same order, for the Review yield.
            "issues": (None if run_rows is None else
                       [str(r.get("issues") or "") for r in run_rows]),
            # The rows themselves, for the reviewer-family section's Source and supersession.
            "run_rows": run_rows,
            # Each seat whose last of those rows is a REJECT, for the Delivered table's note.
            "standing_rejects": _standing_rejects(root, run_rows or []),
            "rounds_rel": ledger_rel})
    return out


#: The phrase the Delivered table's outcome carries for a delivered unit a seat's last verdict
#: in the run rejected; a re-derivation reads it to tell a page filed under the note.
MOVED_ON_REJECT = "moved on a REJECT"


def _standing_rejects(root: Path, rows: list[dict]) -> list[tuple[str, bool]]:
    """`(seat, all pre-existing)` for each seat whose last row of `rows`, a unit's verdict rows
    in the run in ledger order, is a REJECT, in the order the seats first reviewed. The second
    reads `critic.only_pre_existing`, the rule by which such a REJECT passes its seat."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    last: dict[str, dict] = {}
    for row in rows:
        last[critic.verdict_seat(root, str(row.get("reviewer") or ""))] = row
    return [(seat, critic.only_pre_existing(str(row.get("issues") or "")))
            for seat, row in last.items()
            if str(row.get("verdict") or "").strip().upper() == critic.REJECT]


def _reject_note(standing: list[tuple[str, bool]]) -> str:
    """The Delivered table's note on a delivered unit some seat's last verdict rejected, or "":
    each such seat named, and whether its findings were all `[pre-existing]`."""
    if not standing:
        return ""
    return f"; {MOVED_ON_REJECT} " + " and ".join(
        f"from the {seat} seat, its findings "
        + ("all [pre-existing]" if pre else "not all [pre-existing]")
        for seat, pre in standing)


def _paired(units: list[dict], fkey: str, akey: str) -> tuple:
    """`(forecast, actual, basis)` summed like for like: over the units carrying both halves,
    or - when none does - each half over the units carrying it, so one missing half still
    shows the other."""
    both = [u for u in units if _num(u[fkey]) and _num(u[akey])]
    if both:
        return (sum(u[fkey] for u in both), sum(u[akey] for u in both),
                f"{len(both)} of {len(units)} delivered unit(s)")
    fs = [u[fkey] for u in units if _num(u[fkey])]
    acts = [u[akey] for u in units if _num(u[akey])]
    return (sum(fs) if fs else None, sum(acts) if acts else None,
            f"{len(units)} delivered unit(s)")


def _estimate_row(measure: str, forecast, actual, basis: str, src: str,
                  why_forecast: str, why_actual: str, withheld: str | None = None) -> dict:
    if _num(forecast) and isinstance(forecast, float):
        forecast = round(forecast, 1)
    if _num(actual) and isinstance(actual, float):
        actual = round(actual, 1)
    ok = _num(forecast) and _num(actual) and forecast
    return {
        "est_measure": fig("est_measure", measure, src),
        "est_forecast": (fig("est_forecast", forecast, src) if _num(forecast)
                         else unmeasured("est_forecast", src, why_forecast)),
        "est_actual": (fig("est_actual", actual, src) if _num(actual)
                       else unmeasured("est_actual", src, why_actual)),
        "est_ratio": (unmeasured("est_ratio", src, withheld) if withheld else
                      fig("est_ratio", f"{round(actual / forecast, 2)}x", src) if ok
                      else unmeasured("est_ratio", src, "needs both a forecast and an actual")),
        "est_basis": fig("est_basis", basis, src)}


def _run_tokens_actual(state: dict, run_tokens: dict, delegated_rule: bool = True) -> tuple:
    """`(tokens, agents)`: the run's token actual and how many delegated agents it adds.

    The meter plus the delegated agents' reported totals, which are real spend the main-thread
    meter cannot see: a run that fans its work out would otherwise read a fraction of its cost.
    Under `delegated_rule` they count over a meter that read 0, which is a meter that saw none
    of the work, not a run that spent nothing; without it (a page filed before the rule) only
    beside a non-zero meter. One reader, so the Estimates row and the checklist's cost row
    state one figure.

    Never over a meter whose readings hold the subagent transcripts (`includes_subagents`):
    the builders and reviewers the totals were supplied for are already in it, and adding them
    counts each twice. A run whose stamps carry no such flag, as every run before the meter read
    subagents, adds them as it always did, so a page filed from it re-derives unchanged.

    A record tagged to a harness whose reading holds its agents' spend (`subagent_readers`) is
    not added either, in a run another harness's reading sits beside Claude's main thread: an
    untagged record still is. A lane run's record (`retro.is_lane_run`) is added over every
    meter: the session it records is no reading's, so no reading holds it."""
    tokens = run_tokens.get("tokens")
    added = _added_delegated(state, run_tokens)
    delegated = sum(r["tokens"] for r in added)
    if not delegated or tokens is None or not (tokens or delegated_rule):
        return tokens, 0
    if run_tokens.get("includes_subagents"):
        return tokens + delegated, len(added)
    readers = run_state.subagent_readers(run_tokens)
    agents = len([r for r in (state.get(run_state.DELEGATED) or [])
                  if isinstance(r, dict) and r.get(run_state.HARNESS) not in readers])
    return tokens + delegated, agents


def _added_delegated(state: dict, run_tokens: dict) -> list[dict]:
    """The delegated records the run's token actual adds to the meter's total: those no reading
    holds. Over a meter whose readings hold the subagent transcripts that is the lane runs alone
    (`retro.is_lane_run`); otherwise every record not tagged to a harness whose reading holds its
    agents (`subagent_readers`)."""
    kept = run_state.delegated_records(state, run_state.subagent_readers(run_tokens))
    return [r for r in kept if retro.is_lane_run(r)] if run_tokens.get("includes_subagents") \
        else kept


def _delegated_parts(state: dict, read_by=()) -> dict[str, dict]:
    """The per-model split `run_state.delegated_split` forms over `state`'s delegated records,
    kept apart by the harness each record was taken from (`_record_harness`), with
    "" for a record that names none: `{harness: split}`, as `_run_usd` prices them."""
    groups: dict[str, list[dict]] = {}
    for r in run_state.delegated_records(state, read_by):
        groups.setdefault(_record_harness(r) or "", []).append(r)
    return {h: run_state.delegated_split({run_state.DELEGATED: recs})[run_state.BY_MODEL]
            for h, recs in groups.items()}


def _priceable(records: list[dict], usd: dict, whole: bool) -> list[dict]:
    """`records` as the Dollar rows price them. Over a meter whose readings hold the subagents
    (`whole`) a lane run beside the main thread may come from another harness, and the split the
    rows price is one: a lane run of a harness the plan bills by request
    (`prices.bills_by_request`) keeps its token count but loses its split, so it is named
    unpriced beside the Premium requests row and never priced at a token rate. Any other meter
    prices the records as they are."""
    table = usd.get("table")
    if not whole or table is None:
        return records
    return [{k: v for k, v in r.items() if k not in (run_state.BY_MODEL, "components")}
            if prices.bills_by_request(_record_harness(r), table) else r for r in records]


def _meters_named(run_tokens: dict) -> str:
    """Which harness metered the run and what its reader counted, as one clause: each of the
    total's `meters` with its reader's own basis and whether delegated agents' spend is in it.
    "" over a run Claude alone metered, whose page reads as it was filed."""
    return "; ".join(
        f"metered by {m['harness']}, whose reader counted {m['basis']}, with delegated agents' "
        f"spend {'in' if m['includes_subagents'] else 'not in'} that reading"
        for m in run_tokens.get("meters") or [])


#: The key `_named_by_stamps` adds to a run's token total: the one non-Claude harness every
#: reading the run's meter holds names, "" otherwise.
STAMP_HARNESS = "stamp_harness"


def _stamp_harness(state: dict) -> str:
    """The one non-Claude harness every reading `state` holds names, "" otherwise. The readings
    are the stamps and the legacy baseline that carry a count. A run's opening stamp names its
    harness before any delta can be measured, which is when a total has no `meters` yet."""
    rows = [s for s in [*(state.get(run_state.TOKEN_STAMPS) or []),
                        state.get(run_state.TOKEN_BASELINE)]
            if isinstance(s, dict) and isinstance(s.get("tokens"), int)]
    named = list(dict.fromkeys(run_state.harness_of(s) for s in rows))
    return named[0] if len(named) == 1 and named[0] != run_state.CLAUDE else ""


def _named_by_stamps(state: dict, run_tokens: dict) -> dict:
    """`run_tokens` with the harness `state`'s own readings name (`STAMP_HARNESS`)."""
    return {**run_tokens, STAMP_HARNESS: _stamp_harness(state)}


def _unclaudelike(run_tokens: dict) -> str:
    """The harness that metered the run when none of its meters is Claude's, "" otherwise. Only
    a run Claude metered has a transcript store a lane's agent can be read from, so wording that
    names one is Claude's alone. A total with no `meters`, because no delta is measurable yet,
    is worded for the harness its readings name (`STAMP_HARNESS`)."""
    meters = (run_tokens or {}).get("meters") or []
    if meters and all(m.get("harness") != run_state.CLAUDE for m in meters):
        return ", ".join(dict.fromkeys(str(m["harness"]) for m in meters))
    if not meters:
        return str((run_tokens or {}).get(STAMP_HARNESS) or "")
    return ""


def unpriced_remedy(uid: str, other: str = "") -> str:
    """How an unpriced unit's cost is recorded, worded for the harness that metered the run
    (`other`, from `_unclaudelike`; "" for a run Claude metered). An agent's transcript can be
    priced only from the Claude store, so another harness's run is offered a supplied total,
    which the page counts but does not price, so the unit's cost stays NOT MEASURED. The words
    fit a close's known issue and a page's priced cell alike."""
    if other:
        return (f"record its agent's total with `sprint.py lane return --units {uid} --tokens "
                f"N` (supplied, not read: it does not price the unit, whose cost stays NOT "
                f"MEASURED)")
    return f"price one with `sprint.py lane return --units {uid} --agent A`"


def metered_by_other(root: Path | str, state: dict) -> str:
    """The harness that metered the run `state` records when none of its meters is Claude's, as
    the report words it (`_unclaudelike`), "" otherwise."""
    metered = _metered(state, None)
    return _unclaudelike(_named_by_stamps(
        metered, run_state.run_token_total(metered, None, None)))


def _tokens_ratio_withheld(state: dict, live: list[dict], meter: str = "main-thread meter"
                           ) -> str | None:
    """Why the Estimates tokens ratio is withheld, or None when it can be stated.

    The forecast sums every live unit (planned or added, not dropped), and the main-thread
    meter cannot see a delegated agent's spend, so the actual is whole only when every live unit
    that did work supplied its agents' totals: each one delivered or carrying a span, which a
    lane brief opens, so a unit briefed and returned blocked or never returned is one of them. A
    live unit nobody started spent nothing, so it owes none. Over a partial actual the ratio
    understates the run - RPT0014's 0.2x - and a ratio over the units that did supply would
    compare a part of the actual with all of the forecast. Neither is stated. `meter` names the
    meter that cannot see that spend: Claude's main thread unless another harness metered it."""
    howto = "each lane records its builder's total with `sprint lane return --tokens N`"
    if not run_state.delegated_total(state):
        return (f"withheld - no delegated spend was supplied, so the actual is the {meter} "
                f"alone, which cannot see a delegated agent's spend; {howto}")
    missing = [u["id"] for u in live
               if (u["delivered"] or u["spanned"]) and not u["agent_tokens"]]
    if missing:
        return (f"withheld - delegated spend not measured for every unit: "
                f"{', '.join(missing)} supplied no agent total, so the actual undercounts the "
                f"work the forecast covers; {howto}")
    return None


def _priced_row(run_tokens: dict, state_rel: str, supplied: int = 0,
                agents: int = 0, harness_rule: bool = True,
                comparison: bool = False) -> dict | None:
    """The Estimates row that heads the run's cost: its priced input-equivalent tokens, with the
    input + output + cache-write sum and each component beside it (D0390). None for a run whose
    stamps predate the priced meter, whose page then reads as it did. The `supplied` delegated
    total the Tokens row adds for `agents` agents is outside the priced figure, and its basis
    says so rather than calling the sum the Tokens row. Under `COST_LEAD_RULE` (`comparison`)
    the basis calls the figure a fixed-weight comparison unit, not the run's cost, which the
    Dollar cost row states."""
    what = run_state.PRICED_COMPARISON if comparison else "the run's headline cost"
    priced = run_tokens.get("priced")
    if priced is None and run_tokens.get("tokens") is not None:
        return None
    other = _unclaudelike(run_tokens) if harness_rule else ""
    reach = (f"the {other} reader's usage, once per message, with delegated agents' spend in "
             f"that reading" if other and run_tokens.get("includes_subagents") else
             f"the {other} reader's usage, once per message - a lower bound, since delegated "
             f"agents' spend is not in that reading" if other else
             "the main thread and every subagent transcript, once per message"
             if run_tokens.get("includes_subagents") else
             "the main thread only, once per message - a lower bound, since a subagent's "
             "transcript was not read")
    if run_tokens.get("floor"):
        reach = f"{reach}; {run_tokens['floor']}"
    return {
        "est_measure": fig("est_measure", "Priced cost", state_rel,
                           **({"shown": PRICED_SHOWN} if comparison else {})),
        "est_forecast": fig("est_forecast", "not forecast", state_rel),
        "est_actual": (fig("est_actual", priced, state_rel) if _num(priced) else
                       unmeasured("est_actual", state_rel, run_tokens.get("priced_reason")
                                  or run_tokens.get("reason") or "no priced reading")),
        "est_ratio": fig("est_ratio", "no ratio", state_rel),
        "est_basis": fig("est_basis",
                         (f"{run_state.PRICED_LABEL}, {what}, each component "
                          f"times its weight: {run_state.cost_components(run_tokens)}; "
                          + (f"the Tokens row adds the {supplied:,} supplied by {agents} "
                             f"delegated agent(s) to that sum, outside this priced figure"
                             if agents else "the sum is the Tokens row")
                          + f"; read from {reach}"
                          + (f"; {run_state.rebased_note(run_tokens)}"
                             if run_state.rebased_note(run_tokens) else ""))
                         if _num(priced) else
                         f"{run_state.PRICED_LABEL}, {what}", state_rel)}


def _priced_point_row(run_tokens: dict, delivered: list[dict], state_rel: str) -> dict:
    """The Estimates row beneath the Tokens row: the Priced cost row's figure over the points
    the run delivered, rounded to a whole token, so a run of any size reads on one scale. NOT
    MEASURED, with the reason, when the run has no priced cost or no delivered unit carries
    Points."""
    priced = run_tokens.get("priced")
    points = sum(u["points"] for u in delivered if _num(u["points"]))
    if not _num(priced):
        actual = unmeasured("est_actual", state_rel, run_tokens.get("priced_reason")
                            or run_tokens.get("reason") or "no priced reading")
    elif not points:
        actual = unmeasured("est_actual", state_rel, "no delivered unit carries Points")
    else:
        actual = fig("est_actual", round(priced / points), state_rel)
    return {
        "est_measure": fig("est_measure", "Priced per point", state_rel),
        "est_forecast": fig("est_forecast", "not forecast", state_rel),
        "est_actual": actual,
        "est_ratio": fig("est_ratio", "no ratio", state_rel),
        "est_basis": fig("est_basis",
                         f"the Priced cost row over the {points:g} point(s) of the "
                         f"{len(delivered)} delivered unit(s), in {run_state.PRICED_LABEL} per "
                         f"point", state_rel)}


def _usd_text(v: float) -> str:
    """Dollars as the page prints them: cents from a dollar up, four places below it, so a
    figure of a cent or less still shows its size."""
    return f"${v:,.2f}" if v >= 1 else f"${v:.4f}"


def _pct(share) -> str:
    return f"{100 * share:.1f}%" if isinstance(share, (int, float)) else "no share"


def _usd_reach(got: dict) -> str:
    """What a dollar figure covers and what it leaves out, as one clause, and why it is a lower
    bound when a model it prices from a total bills long prompts higher (`run_state.usd`)."""
    out = f"covers {_pct(got['covered'])} of the priced tokens"
    if got["unpriced"]:
        out += ("; not priced, and never counted as $0: " + "; ".join(
            f"{u['model']} ({_pct(u['share'])} of the priced tokens)" for u in got["unpriced"]))
    if got.get("lower_bound"):
        out += f"; {got['lower_bound']}"
    return out


def _table_note(got: dict) -> str:
    """The price table's date, marked stale when `prices.stale` says so on the run's end."""
    return (f"price table effective {got['effective'] or 'never'}"
            + (" (STALE: its newest price is older than pricing.stale_after_days)"
               if got["stale"] else ""))


def _run_usd(run_tokens: dict, usd: dict, delegated: dict | None = None) -> dict:
    """`run_state.usd` over the meter's per-model split, with the delegated totals read from an
    agent's transcript folded in when `delegated` (`run_state.delegated_split`) is given, which
    `_estimates_section` does under `PRICES_RULE` for the totals the Tokens row adds: every
    total over a meter that leaves them out, the lane runs alone over a meter whose readings
    hold the subagent transcripts. A meter with no split of its own is priced as it was, so the
    dollars never stand for the agents alone. The models either part read from a session total
    (`run_state.FROM_TOTAL`, else read off that part's own split) keep their lower-bound label
    in the sum, where a booked part names the long-context id beside them. Under
    `MIXED_DOLLARS_RULE` (`usd["mixed_dollars_rule"]`) a run whose sessions more than one
    harness read is priced part by part (`run_state.usd(by_harness=...)`), each harness's part
    at that harness's own prices, and the delegated totals folded in form one more part, priced
    by the table as it stands, as a run total no one harness read is priced. Where `delegated`
    carries its split kept apart by harness (`run_state.BY_HARNESS`, `_delegated_parts`), each
    harness's delegated totals join that harness's part, and only the totals that name no
    harness form the table-priced part; that split also counts toward the harnesses, so a
    session of one harness beside a lane run of another is priced part by part. A page filed
    before that mark prices the merged split as it was filed."""
    def totalled(part: dict) -> set[str]:
        kept = part.get(run_state.FROM_TOTAL)
        return set(kept) if isinstance(kept, list) else run_state.from_total(
            part.get(run_state.BY_MODEL))

    split, held_total = run_tokens.get(run_state.BY_MODEL), totalled(run_tokens)
    folds = bool(delegated and isinstance(split, dict) and split)
    if folds:
        merged = {m: dict(c) for m, c in split.items()}
        for m, comps in delegated[run_state.BY_MODEL].items():
            held = merged.setdefault(m, dict.fromkeys(run_state.TOKEN_COMPONENTS, 0))
            for c in run_state.TOKEN_COMPONENTS:
                held[c] = int(held.get(c) or 0) + int(comps.get(c) or 0)
        split, held_total = merged, held_total | totalled(delegated)
    table = usd["table"]
    parts = run_tokens.get(run_state.BY_HARNESS)
    lanes = delegated.get(run_state.BY_HARNESS) if folds else None
    lanes = {h: s for h, s in lanes.items() if s} if isinstance(lanes, dict) else None
    named = {*(parts or {}), *(lanes or {})} if isinstance(parts, dict) else set()

    def over_floor(got: dict) -> dict:
        """A run whose total is a floor (`run_state.floor_note`) has dollars that are one too."""
        if run_tokens.get("floor") and got["usd"] is not None:
            said = f"a lower bound, {run_tokens['floor']}".replace(";", ",")
            got["lower_bound"] = "; ".join(x for x in (said, got.get("lower_bound")) if x)
        return got

    if usd.get("mixed_dollars_rule") and isinstance(parts, dict) and parts and len(named) > 1:
        by_harness = {h: {m: dict(c) for m, c in part.items()} for h, part in parts.items()}
        # No harness is named "" (`harness_of`), and `usd` prices that part by the table.
        for h, split in (lanes if lanes is not None else
                         {"": delegated[run_state.BY_MODEL]} if folds else {}).items():
            held = by_harness.setdefault(h, {})
            for m, comps in split.items():
                got = held.setdefault(m, dict.fromkeys(run_state.TOKEN_COMPONENTS, 0))
                for c in run_state.TOKEN_COMPONENTS:
                    got[c] = int(got.get(c) or 0) + int((comps or {}).get(c) or 0)
        return over_floor(run_state.usd(None, table, usd["today"], held_total,
                                        by_harness=by_harness))
    return over_floor(run_state.usd(split, prices.for_harness(table, usd.get("harness"))
                                    if table is not None else table, usd["today"], held_total))


def _delegated_reach(delegated: dict, lane_rule: bool = True, measured: bool = True) -> str:
    """What the Dollar cost row adds of the delegated totals the Tokens row adds, and the
    supplied totals it leaves unpriced, each named with its token count, as one clause. Under
    `lane_rule` (`LANE_DOLLARS_RULE`) an unpriced total is one with no token price, a missing
    per-model split or a plan billed by request; a page filed before it says no split. A row
    that is not `measured` adds no dollars, so the clause names the unpriced totals alone."""
    out = []
    if delegated["read"] and measured:
        out.append(f"adds the totals of {delegated['read']} delegated agent(s) read from their "
                   f"own transcripts, each model at its own prices")
    gone = delegated["unpriced"]
    if gone:
        who = "; ".join(f"{' '.join(p for p in (r['unit'], r['agent']) if p) or 'untagged'}: "
                        f"{r['tokens']:,} tokens" for r in gone)
        out.append(f"not priced, and never counted as $0: {len(gone)} supplied delegated "
                   f"total(s) with "
                   + ("no token price (no per-model split, or a plan billed by request)"
                      if lane_rule else "no per-model split")
                   + f" ({who}), so the dollars leave "
                   f"{sum(r['tokens'] for r in gone):,} tokens unpriced")
    return "; ".join(out)


def _usd_rows(run_tokens: dict, delivered: list[dict], state_rel: str, usd: dict,
              delegated: dict | None = None) -> list[dict]:
    """`[Dollar cost, Dollars per point, Premium requests]` under `USD_RULE`: the Priced cost
    row's tokens in estimated US dollars, each model's own components priced from the table
    (`run_state.usd`), never the priced total at one rate; the same over the delivered points;
    and the premium requests the readings carry, in their own unit, only when they carry any.
    `delegated` adds the delegated totals the Tokens row adds (`_run_usd`), whether that is
    every supplied total or, over a meter whose readings hold the subagents, the lane runs
    alone, and names what it leaves unpriced (`_delegated_reach`), a row that is NOT MEASURED
    included under `UNMEASURED_REACH_RULE` (`usd["unmeasured_reach_rule"]`); a page filed before
    it names none there. The pricing lands on `usd["got"]`, which the page's price rows list
    (`_prices_section`)."""
    table, error = usd["table"], usd["error"]
    got = _run_usd(run_tokens, usd, delegated)
    points = sum(u["points"] for u in delivered if _num(u["points"]))
    why = (f"the price table cannot be read: {error}" if error else
           got["reason"] if got["usd"] is None else None)
    usd["got"], usd["why"] = got, why
    note = "" if error else f"; {_table_note(got)}"
    reach = (_delegated_reach(delegated, usd.get("lane_dollars_rule", True), why is None)
             if delegated and (why is None or usd.get("unmeasured_reach_rule", True)) else "")

    def row(measure: str, actual: dict, basis: str) -> dict:
        return {"est_measure": fig("est_measure", measure, state_rel),
                "est_forecast": fig("est_forecast", "not forecast", state_rel),
                "est_actual": actual, "est_ratio": fig("est_ratio", "no ratio", state_rel),
                "est_basis": fig("est_basis", basis, state_rel)}
    out = [row("Dollar cost",
               fig("est_actual", _usd_text(got["usd"]), state_rel) if why is None else
               unmeasured("est_actual", state_rel, why),
               "estimated US dollars: each model's own components in the Priced cost row "
               f"times that model's list prices{note}"
               + (f"; {_usd_reach(got)}" if why is None else "")
               + (f"; {reach}" if reach else ""))]
    if why is not None:
        per = unmeasured("est_actual", state_rel, why)
    elif not points:
        per = unmeasured("est_actual", state_rel, "no delivered unit carries Points")
    else:
        per = fig("est_actual", _usd_text(got["usd"] / points), state_rel)
    out.append(row("Dollars per point", per,
                   f"the Dollar cost row over the {points:g} point(s) of the {len(delivered)} "
                   f"delivered unit(s){note}"
                   + ("; a lower bound, as the Dollar cost row says"
                      if why is None and got.get("lower_bound") else "")))
    premium = run_tokens.get(run_state.PREMIUM_REQUESTS)
    if _num(premium):
        out.append(row("Premium requests", fig("est_actual", premium, state_rel),
                       _premium_basis(premium, usd) if usd.get("premium_rule") else
                       "premium requests the harness bills as their own unit, beside the "
                       "priced tokens and the dollars above, never converted into either"))
    return out


def _lead_with_dollars(rows: list[dict]) -> None:
    """Under `COST_LEAD_RULE`, move the Dollar cost and Dollars per point rows, in that order,
    to stand directly before the Priced cost row, in place. A page with no Priced cost row or
    no dollar row keeps the order it has."""
    measures = [(r.get("est_measure") or {}).get("value") for r in rows]
    if "Priced cost" not in measures or not any(m in measures for m in DOLLAR_ROWS):
        return
    moved = [rows[measures.index(m)] for m in DOLLAR_ROWS if m in measures]
    rest = [r for r in rows if not any(r is m for m in moved)]
    at = [(r.get("est_measure") or {}).get("value") for r in rest].index("Priced cost")
    rows[:] = rest[:at] + moved + rest[at:]


def _price_text(v: float) -> str:
    """A price in US dollars per million tokens: cents, or six significant figures for a price
    finer than a cent."""
    return f"${v:,.2f}" if round(v, 2) == v else f"${v:g}"


def _prices_section(record: dict | None, usd: dict | None, state_rel: str) -> dict:
    """US1000. Each model the Dollar cost row priced (`usd["got"]`, `_usd_rows`), with its five
    component prices in US dollars per million tokens, its entry's effective date and its
    source, read from `record`, the price table the page carries (`PRICE_TABLE`), never from
    today's config or the shipped table, beside that model's dollars. NOT MEASURED with the
    reason when the page states no Dollar cost or the row priced no model."""
    models = (record or {}).get("models") or {}
    got = (usd or {}).get("got") or {}
    priced = [m for m in got.get("models") or [] if m["model"] in models]
    if not priced:
        return _section("cost_prices", "Prices", not_measured=unmeasured(
            "cost_prices", PRICES_SOURCE, (usd or {}).get("why") or (
                "the Dollar cost row priced no model" if got else
                "the page states no Dollar cost row, which needs a priced reading")))
    rows = []
    for m in priced:
        entry = models[m["model"]]
        rows.append({"price_model": fig("price_model", m["model"], PRICES_SOURCE),
                     **{f"price_{c}": fig(f"price_{c}", _price_text(entry[c]), PRICES_SOURCE)
                        for c in run_state.TOKEN_COMPONENTS},
                     "price_effective": fig("price_effective", entry["effective"],
                                            PRICES_SOURCE),
                     "price_source": fig("price_source", entry["source"], PRICES_SOURCE),
                     "price_usd": fig("price_usd", _usd_text(m["usd"]),
                                      f"{state_rel}, {PRICES_SOURCE}")})
    return _section("cost_prices", "Prices", {}, rows)


def _table_record(table, premium_rule: bool, billing: str | None = None) -> dict:
    """The price table as the page carries it (`run_state.table_record`), with its request
    price under `PREMIUM_USD_RULE` (None when it has none), and the Copilot billing basis and
    the ids it leaves unpriced when the page bills on one (`BILLED_BY_REQUEST`), so a
    re-derivation replays them."""
    out = run_state.table_record(table)
    if premium_rule:
        price = table.premium_request
        out[prices.PREMIUM_REQUEST] = None if price is None else {
            "usd": price.usd, "effective": price.effective.isoformat(), "source": price.source}
        if billing is not None:
            out[prices.COPILOT_BILLING] = billing
            out[BILLED_BY_REQUEST] = list(table.billed_by_request)
    return out


def _premium_basis(count, usd: dict) -> str:
    """The Premium requests row's basis under `PREMIUM_USD_RULE`: the count's dollars at the
    table's per-request price and its date, never summed into the Dollar cost row; not priced,
    and never $0, when the table carries no request price or cannot be read. On token billing
    (`pricing.copilot_billing: tokens`, the default) the requests are counted, not priced: the
    Dollar cost row prices the Copilot tokens, and pricing both would bill the run twice."""
    tail = "; in their own unit, never summed into the Dollar cost row or the priced tokens"
    if usd["error"]:
        return f"not priced: the price table cannot be read: {usd['error']}{tail}"
    if usd.get("billing") == prices.TOKEN_BILLING:
        key = f"pricing.{prices.COPILOT_BILLING}"
        return (f"counted, not priced: the plan is on token billing in AI credits ({key}: "
                f"{prices.TOKEN_BILLING}, the default), so the Dollar cost row prices its "
                f"Copilot tokens; set {key}: {prices.REQUEST_BILLING} for a plan kept on "
                f"request-based billing{tail}")
    price = usd["table"].premium_request
    if price is None:
        return f"not priced: the price table carries no {prices.PREMIUM_REQUEST} price{tail}"
    return (f"estimated {_usd_text(count * price.usd)} at {_usd_text(price.usd)} per request, "
            f"the price table's {prices.PREMIUM_REQUEST} price effective "
            f"{price.effective.isoformat()}{tail}")


def unpriced_units(root: Path | str, state: dict) -> list[str]:
    """The units the per-unit table reads NOT MEASURED for want of a priced return, read as the
    page reads them (`_unit_ledger`): listed on it, not dropped, and no agent returned for it
    priced from its own transcript. The close names each one as a gap."""
    root = Path(root)
    ledger = _unit_ledger(root, state, run_state.REL.as_posix(), None,
                          (state.get("started_at"), state.get("ended_at")))
    return [sdlc_md.display_id(root, u["id"]) for u in ledger
            if not u["dropped"] and (u["in_plan"] or u["measured"]) and u["priced"] is None]


def _unit_usd(u: dict, usd: dict) -> dict:
    """A unit's estimated dollars: its priced agents' per-model split (`run_state.usd`), NOT
    MEASURED with the reason when none is priced."""
    if not u.get("by_model"):
        return unmeasured("eu_usd", u["rel"],
                          "no agent returned for it was priced from its own transcript")
    if usd["error"]:
        return unmeasured("eu_usd", u["rel"], f"the price table cannot be read: {usd['error']}")
    table = usd["table"]
    got = run_state.usd(u["by_model"], prices.for_harness(
        table, u.get("harness") if usd.get("harness_billing_rule", True) else None)
                        if table is not None else table, usd["today"])
    if got["usd"] is None:
        return unmeasured("eu_usd", u["rel"], got["reason"])
    return fig("eu_usd", _usd_text(got["usd"]), u["rel"],
               label="estimated" + ("" if not (got["unpriced"] or got.get("lower_bound")) else
                                    f", {_usd_reach(got)}"))


def _cost_forecasts(state: dict, live: list[dict]) -> dict:
    """The plan snapshot's forecast for each cost row, `{measure: (value, reason, basis)}`:
    a run figure is the sum over the live units, None when any lacks it, never a partial sum
    (`run_state.plan_totals`' rule); a per-point figure is the snapshot's rate. `reason` says
    why a value is None; `basis` is what the row's basis adds when the value is a number."""
    snap = state.get(run_state.PLAN_SNAPSHOT) or {}
    rates = snap.get("rates") or {}

    def rate(key: str, label: str) -> tuple:
        got = rates.get(key) if isinstance(rates.get(key), dict) else {}
        if not snap:
            return None, "no plan snapshot is recorded", got
        if not _num(got.get("value")):
            return None, got.get("source") or f"the plan recorded no {label} rate", got
        return got["value"], None, got

    def whole(key: str, rate_key: str, label: str) -> tuple:
        vals = [u.get(key) for u in live]
        if vals and all(_num(v) for v in vals):
            return sum(vals), None
        _v, why, _g = rate(rate_key, label)
        lack = sum(1 for v in vals if not _num(v))
        return None, why or (f"{lack} of {len(live)} unit(s) planned or added and not dropped "
                             f"carry no {label} forecast" if live else
                             "no unit is planned or added and not dropped")
    pp, pp_why, pp_rate = rate("priced_per_point", "priced per point")
    per_m, usd_why, usd_rate = rate("usd_per_million", "dollar")
    priced, priced_why = whole("forecast_priced", "priced_per_point", "priced per point")
    dollars, dollars_why = whole("forecast_usd", "usd_per_million", "dollar")
    span, span_why = whole("forecast_span_minutes", "points_per_elapsed_hour",
                           "points per elapsed hour")
    if priced is None:
        dollars_why = f"no priced forecast to price ({priced_why})"
    priced_note = ("forecast: the plan's points times its priced per point rate "
                   f"({pp_rate.get('source')})")
    usd_note = (f"forecast: the plan's priced forecast at {usd_rate.get('model')}'s input price "
                f"per million, price table effective {usd_rate.get('effective') or 'never'}")
    return {"Priced cost": (priced, priced_why, priced_note),
            "Priced per point": (pp, pp_why, priced_note),
            "Dollar cost": (dollars, dollars_why, usd_note),
            "Dollars per point": (pp * per_m / 1_000_000 if pp is not None and per_m is not None
                                  else None,
                                  usd_why if pp is not None else
                                  f"no priced forecast to price ({pp_why})", usd_note),
            "Wall-clock span": (span, span_why,
                                "forecast: the plan's points over points per elapsed hour "
                                f"({(rates.get('points_per_elapsed_hour') or {}).get('source')}), "
                                "never the active-minutes forecast, which the Minutes row "
                                "compares")}


def _state_cost_forecasts(rows: list[dict], forecasts: dict, actuals: dict, src: str) -> None:
    """Under `COST_FORECAST_RULE`, give each cost row its forecast and actual over forecast, or
    `not forecast: <reason>`, and the first such row `FORECAST_NOTE`. In place. `actuals` holds
    each row's actual as a number, since a Dollar row's cell is text."""
    noted = False
    for row in rows:
        measure = row["est_measure"]["value"]
        if measure not in forecasts:
            continue
        value, why, note = forecasts[measure]
        actual = actuals.get(measure)
        if measure == "Wall-clock span":
            row["est_basis"]["value"] = ("the run's minutes, start to end, so waiting counts; "
                                         "never compared with the Minutes row's active work")
        if not _num(value):
            row["est_forecast"] = fig("est_forecast", f"not forecast: {why}", src)
        else:
            usd = measure.startswith("Dollar")
            row["est_forecast"] = fig("est_forecast", _usd_text(value) if usd else
                                      round(value, 1) if isinstance(value, float) else value, src)
            row["est_ratio"] = (fig("est_ratio", f"{round(actual / value, 2)}x", src)
                                if _num(actual) and value else
                                unmeasured("est_ratio", src, "needs both a forecast and an actual"))
            row["est_basis"]["value"] += f"; {note}"
        if not noted:
            row["est_basis"]["value"] += f"; {FORECAST_NOTE}"
            noted = True


def _estimates_section(state: dict, state_rel: str, ledger: list[dict], run_tokens,
                       span_minutes, ratio_rule: bool = True, minutes_rule: bool = True,
                       delegated_rule: bool = True, priced_rule: bool = True,
                       priced_unit_rule: bool = True, usd: dict | None = None,
                       prices_rule: bool = True, cost_forecast_rule: bool = True,
                       harness_rule: bool = True, cost_lead_rule: bool = True) -> dict:
    """Forecast, actual and actual over forecast. Points over the units the run delivered;
    tokens over the WHOLE run - its meter - because units open at the same time share their
    tokens, so the per-unit figures beneath overlap and summing them over-counts the run.

    Minutes, under `minutes_rule`, compare like with like: the forecast is active work minutes,
    so the actual is the units' measured minutes (spans or agent minutes), both summed over the
    units carrying the two, and the run's wall-clock span, which counts waiting, stands on its
    own line with no ratio. Without the rule (a page filed before it) the actual is the
    span.

    Under `priced_unit_rule` (`PRICED_UNIT_RULE`) the Tokens row is followed by the run's
    priced cost per delivered point (`_priced_point_row`), and a unit whose agents' transcripts
    were priced carries their summed priced cost on its row, labelled priced.

    `usd` (`USD_RULE`, `{"table", "error", "today"}`) adds the run's estimated US dollars beside
    the Priced cost row, its dollars per point beside the Priced per point row, its premium
    requests when a reading carries them, and each unit's dollars on its row (`_usd_rows`)."""
    delivered = [u for u in ledger if u["delivered"]]
    no_plan = "no plan snapshot is recorded"
    f, a, basis = _paired(delivered, "planned_points", "points")
    rows = [_estimate_row(
        "Points", f, a, basis, state_rel,
        no_plan if not any(u["in_plan"] for u in ledger) else
        "no delivered unit" if not delivered else "no delivered unit is in the plan snapshot",
        "no delivered unit carries Points" if delivered else "no delivered unit")]
    live = [u for u in ledger if not u["dropped"]]

    def forecast(key):
        vals = [u[key] for u in live if _num(u[key])]
        return (sum(vals) if vals else None,
                f"the whole run: forecast over {len(vals)} of {len(live)} unit(s) planned or "
                f"added and not dropped")
    f, over = forecast("forecast_minutes")
    no_minutes = (no_plan if not any(u["in_plan"] for u in ledger) else
                  "the plan recorded no minute forecast for any unit")
    if not minutes_rule:
        rows.append(_estimate_row("Minutes", f, span_minutes,
                                  f"{over}; forecast is active work minutes per point, actual is "
                                  "the run's wall-clock span, start to end, so waiting counts",
                                  state_rel, no_minutes, "the run records no start time"))
    else:
        both = [u for u in live if _num(u["forecast_minutes"]) and _num(u["minutes"])]
        if both:
            f, basis = (sum(u["forecast_minutes"] for u in both),
                        f"measured active minutes (spans or agent minutes) against their "
                        f"forecast, over the {len(both)} of {len(live)} unit(s) planned or added "
                        f"and not dropped that carry both")
        else:
            basis = f"{over}; no unit carries both a forecast and a measured time"
        rows.append(_estimate_row(
            "Minutes", f, sum(u["minutes"] for u in both) if both else None, basis, state_rel,
            no_minutes,
            "no unit carries both a forecast and a measured time"
            if any(_num(u["minutes"]) for u in live) else
            "no unit carries a measured time (an In Progress span or agent minutes)"))
        rows.append({
            "est_measure": fig("est_measure", "Wall-clock span", state_rel),
            "est_forecast": fig("est_forecast", "not forecast", state_rel),
            "est_actual": (fig("est_actual", round(span_minutes, 1), state_rel)
                           if _num(span_minutes) else
                           unmeasured("est_actual", state_rel, "the run records no start time")),
            "est_ratio": fig("est_ratio", "no ratio", state_rel),
            "est_basis": fig("est_basis", "the run's minutes, start to end, so waiting counts; "
                             "the forecast is active work, so the two are not compared",
                             state_rel)})
    f, over = forecast("forecast_tokens")
    if f is None:
        legacy = state.get("token_forecast", state.get("forecast_tokens"))
        f = legacy if _num(legacy) else None
        if f is not None:
            over = "the whole run: the plan's run-level token forecast"
    tokens, agents = _run_tokens_actual(state, run_tokens, delegated_rule)
    basis = f"{over}; actual is the run meter, a lower bound"
    whole = bool(run_tokens.get("includes_subagents"))
    # Over a run another harness metered, its reader's own basis replaces the Claude meter's
    # reach, and "main thread" is said only where that basis says it; a Claude run reads as filed.
    named = _meters_named(run_tokens)
    meter = "run meter" if named else "main-thread meter"
    if whole:
        supplied = len(run_state.delegated_records(state)) - agents
        basis = (f"{over}; actual is the run meter, {named}"
                 + (f", so the {supplied} delegated total(s) supplied are not added"
                    if supplied else "") if named else
                 f"{over}; actual is the run meter, which reads the main thread and every "
                 f"subagent transcript, so the subagents are already in the reading"
                 + (f" and the {supplied} delegated total(s) supplied are not added"
                    if supplied else ""))
        if agents:
            basis += (f"; the {agents} lane run total(s) are added, since a lane run is a "
                      f"session of its own that no reading holds")
    elif agents and run_tokens.get("tokens") == 0:
        basis = (f"{over}; actual is {agents} delegated agent(s)' reported totals, split in the "
                 f"appendix - the {meter} read 0, taken as unread, not as no spend")
    elif agents:
        basis = (f"{over}; actual is the {meter} plus {agents} delegated agent(s)' "
                 f"reported totals, split in the appendix")
    if named and not whole:
        basis += f"; {named}"
    if rebased := run_state.rebased_note(run_tokens):
        basis += f"; {rebased}"
    head = (_priced_row(run_tokens, state_rel, (tokens or 0) - (run_tokens.get("tokens") or 0),
                        agents, harness_rule, comparison=cost_lead_rule)
            if priced_rule else None)
    if head:
        if reread := _reread_note(state):
            head["est_basis"]["value"] += f"; {reread}"
        rows.append(head)
    rows.append(_estimate_row(
        "Tokens", f, tokens or None, basis,
        state_rel, "no token forecast is recorded",
        run_tokens.get("reason") or ("the run meter read no spend between its readings"
                                     if tokens == 0 else "no token actual was recorded"),
        # A meter that reads the subagents holds the whole actual, so nothing is owed by them.
        withheld=_tokens_ratio_withheld(state, live, meter) if ratio_rule and not whole
        else None))
    # Beneath the Tokens row, so the Priced cost row still leads the token rows.
    if head and priced_unit_rule:
        rows.append(_priced_point_row(run_tokens, delivered, state_rel))
    # The dollars follow the token rows they price, so the Priced cost row still leads them.
    # Under `PRICES_RULE` the Dollar cost row prices the delegated totals the Tokens row adds
    # (`_added_delegated`). Over a meter that read the subagent transcripts those are the lane
    # runs alone (under `LANE_DOLLARS_RULE`; a page filed before it adds none there), so an
    # in-session subagent is never priced twice. A lane run's total with no per-model split, or
    # one of a harness the plan bills by request, which `_priceable` strips, is named unpriced
    # with its token count, never priced as $0.
    if head and usd is not None:
        lane_rule = usd.get("lane_dollars_rule", True)
        held = ({**state, run_state.DELEGATED: _priceable(
                    _added_delegated(state, run_tokens), usd, whole)}
                if lane_rule else state)
        readers = run_state.subagent_readers(run_tokens)
        rows += _usd_rows(
            run_tokens, delivered, state_rel, usd,
            {**run_state.delegated_split(held, readers),
             run_state.BY_HARNESS: _delegated_parts(held, readers)}
            if prices_rule and agents and (lane_rule or not whole) else None)
    # Under `COST_FORECAST_RULE` the cost rows state the plan's forecasts; a page filed before
    # it keeps each row's literal `not forecast` and `no ratio`.
    if cost_forecast_rule:
        dollars = (usd.get("got") or {}).get("usd") if usd and usd.get("why") is None else None
        points = sum(u["points"] for u in delivered if _num(u["points"]))
        actuals = {r["est_measure"]["value"]: r["est_actual"]["value"] for r in rows
                   if _num(r["est_actual"]["value"])}
        actuals.update({"Dollar cost": dollars,
                        "Dollars per point": dollars / points if _num(dollars) and points
                        else None})
        _state_cost_forecasts(rows, _cost_forecasts(state, live), actuals, state_rel)
    if cost_lead_rule:
        _lead_with_dollars(rows)
        for r in rows:   # no row on the page calls the weighted figure a cost
            r["est_basis"]["value"] = str(r["est_basis"]["value"]).replace(
                "Priced cost row", f"{PRICED_SHOWN} row")

    def cell(key, value, why, label=None):
        if _num(value):
            return fig(key, round(value, 1) if isinstance(value, float) else value, state_rel,
                       **({"label": label} if label else {}))
        return unmeasured(key, state_rel, why)

    def why(u):
        """Why a unit's minutes or tokens are missing, and how to record them."""
        if u["agent_tokens"]:
            some = (f" ({round(u['timed_minutes'], 1)} between them)" if u["timed"] else "")
            return (f"{u['timed']} of its {u['agents']} tagged agent(s) reported minutes{some}, "
                    f"so its minutes are unknown - an agent's minutes are recorded with its "
                    f"`--delegated-tokens` as `--delegated-minutes M` when it reports, and "
                    f"cannot be added afterwards")
        if u["open_since"]:
            return (f"its span opened at {u['open_since']} is still open (a lane briefed and "
                    f"never returned, or a unit not yet finished), so its time is unknown, not 0")
        if u["spanned"]:
            return "not recorded on its In Progress span"
        return (f"no In Progress span and no agent total tagged to it - record one with "
                f"`retro.py accuracy --delegated-tokens N --delegated-unit {u['shown']} "
                f"--delegated-minutes M`")

    def split(u):
        """The labels' word that the unit's agent totals hold its share of one lane total, split
        between the lane's units by their Points; "" when none does."""
        ap = u.get("apportioned") or 0
        return ("" if not ap else ", split by points" if ap == u["agents"] else
                f", {ap} of {u['agents']} agent totals split by points")
    unit_rows = [{"unit_id": fig("unit_id", u["shown"], u["rel"]),
                  "eu_forecast_minutes": cell("eu_forecast_minutes", u["forecast_minutes"],
                                              "not in the plan"),
                  "eu_minutes": cell("eu_minutes", u["minutes"], why(u),
                                     None if not u["agent_minutes"] else
                                     ("agent minutes" if u["timed"] == u["agents"] else
                                      f"agent minutes ({u['timed']} of {u['agents']} agents)")
                                     + split(u)),
                  "eu_forecast_tokens": cell("eu_forecast_tokens", u["forecast_tokens"],
                                             "not in the plan"),
                  "eu_tokens": cell("eu_tokens", u["tokens"], why(u),
                                    "agent tokens" + split(u) if u["agent_tokens"] else None),
                  # Only under the rule, so a page filed before it reads as filed; a unit no
                  # agent was priced for reads NOT MEASURED, as its neighbours do.
                  **({"eu_priced": cell(
                      "eu_priced", u["priced"],
                      "no agent returned for it was priced from its own transcript - "
                      + unpriced_remedy(u["shown"],
                                        _unclaudelike(run_tokens) if harness_rule else ""),
                      "priced" + split(u))} if priced_unit_rule else {}),
                  **({"eu_usd": _unit_usd(u, usd)} if usd is not None else {})}
                 for u in ledger if not u["dropped"] and (u["in_plan"] or u["measured"])]
    if not any(_num(u[k]) for u in ledger for k in ("forecast_minutes", "minutes",
                                                    "forecast_tokens", "tokens")):
        unit_rows = []   # nothing measured per unit: a row of NOT MEASURED each says nothing
    sec = _section("estimates", "Estimates", rows=rows)
    sec["unit_rows"] = unit_rows
    return sec


def _delivered_section(root: Path, state_rel: str, ledger: list[dict],
                       reject_rule: bool = True) -> dict:
    """What the plan committed to against what of it was delivered, at PLANNED size, with the
    units added mid-run counted beside the plan and never inside it: two of four planned units
    plus one added is not three delivered against four.

    Under `reject_rule` a delivered unit some seat's last verdict in the run rejected says so
    in its outcome (`MOVED_ON_REJECT`), naming the seat and whether every finding was
    `[pre-existing]`, the REJECT that passes a seat (`critic.seat_passed`); a discharged carry's
    outcome already names its cap. On an added row the note comes before the closing
    `; delivered`, the tail `evidence_pack._was_delivered` reads. A page filed before the rule
    re-derives without the note."""
    snapped = any(u["in_plan"] for u in ledger)

    def at_plan_size(key: str, units: list[dict]) -> dict:
        missing = [u["shown"] for u in units if not _num(u["planned_points"])]
        if not units:
            return fig(key, 0, state_rel)
        if not snapped:
            return unmeasured(key, state_rel, "no plan snapshot is recorded, so the planned "
                                              "size is unknown")
        if missing:
            return unmeasured(key, state_rel, f"not in the plan snapshot: {', '.join(missing)}")
        return fig(key, sum(u["planned_points"] for u in units), state_rel)
    planned = [u for u in ledger if u["planned"]]
    added = [u for u in ledger if u["added"]]
    groups = {"planned": planned, "plan_delivered": [u for u in planned if u["delivered"]],
              "added_delivered": [u for u in added if u["delivered"]],
              "dropped": [u for u in ledger if u["dropped"]],
              "carried": [u for u in ledger if u["carried"]]}
    figures = {}
    for name, units in groups.items():
        figures[f"{name}_units"] = fig(f"{name}_units", len(units), state_rel)
        pkey = "added_points" if name == "added_delivered" else f"{name}_points"
        figures[pkey] = at_plan_size(pkey, units)
    figures["added_units"] = fig("added_units", len(added), state_rel)
    delivered = [u for u in ledger if u["delivered"]]
    unsized = [u["shown"] for u in delivered if not _num(u["points"])]
    figures["points_delivered"] = (
        unmeasured("points_delivered", state_rel, "no unit was delivered") if not delivered else
        unmeasured("points_delivered", state_rel, f"{len(unsized)} delivered unit(s) carry no "
                                                  f"Points: {', '.join(unsized)}") if unsized
        else fig("points_delivered", sum(u["points"] for u in delivered),
                 ", ".join(u["rel"] for u in delivered)))
    rows = []
    for u in ledger:
        why = u["reason"] or "no reason recorded"
        done = "delivered" if u["delivered"] else "carried, not delivered"
        note = (_reject_note(u.get("standing_rejects") or [])
                if reject_rule and u["delivered"] and not u["discharged"] else "")
        outcome = (f"delivered - discharged after it was {why}" if u["discharged"] else
                   f"dropped - {why}" if u["dropped"] else
                   f"added - {why}{note}; {done}" if u["added"] else
                   f"carried - {why}" if u["carried"] else done + note)
        rows.append({
            "unit_id": fig("unit_id", u["shown"], u["rel"]),
            "unit_planned_points": (fig("unit_planned_points", u["planned_points"], state_rel)
                                    if _num(u["planned_points"]) else
                                    unmeasured("unit_planned_points", state_rel,
                                               "not in the plan snapshot" if any(
                                                   v["in_plan"] for v in ledger)
                                               else "no plan snapshot")),
            "unit_points": (fig("unit_points", u["points"], u["rel"]) if _num(u["points"])
                            else unmeasured("unit_points", u["rel"], "no Points on the unit")),
            "unit_outcome": fig("unit_outcome", outcome, state_rel),
            "unit_rounds": (fig("unit_rounds", u["rounds"], u["rounds_rel"])
                            if u["rounds"] is not None else
                            unmeasured("unit_rounds", u["rounds_rel"],
                                       f"no verdict ledger at {u['rounds_rel']}"))})
    return _section("delivered", "Delivered to plan", figures, rows)


def _priority_rank(priority: str) -> int:
    """Most severe first, in `critic`'s tiers, so a change request's P0-P4 ranks beside a bug's
    severity: P0 with Critical, P1 with High, P2 with Medium, P3 with Low. Anything else,
    P4 included, sorts after Low."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    word = critic._normalise_priority(priority)
    return next((rank for rank, tier in enumerate(critic.PRIORITY_TIERS) if word in tier),
                len(critic.PRIORITY_TIERS))


#: Where a Known issues row is handed over to, under `HANDOVER_RULE`: the next run takes every
#: row above Low (a close gap included, a carried unit by its own Priority), and a Low item waits
#: in the backlog for the next planned sweep, so a run's close does not hand its own tail to the
#: next run (`is_low`).
HANDOVER_NEXT_RUN = "next run"
HANDOVER_BACKLOG = "backlog, next planned sweep"


#: A priority ranked below P3 (`P4`, `sev5`): below Low, so it waits with the Low items.
_BELOW_P3 = re.compile(r"^(?:p|sev)-?[4-9]$")


def is_low(priority: str) -> bool:
    """Whether `priority` (a bug's Severity, or a record's Priority) reads at the Low tier or
    below it: Low and P3 as `_priority_rank` ranks them, and P4 or lower. A blank or unrecognised
    value is not Low: an item whose severity cannot be read is handed to the next run rather than
    left behind."""
    text = str(priority or "").strip()
    return bool(text) and (_priority_rank(text) == _priority_rank("Low")
                           or bool(_BELOW_P3.match(_normalised_priority(text))))


def _normalised_priority(priority: str) -> str:
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    return critic._normalise_priority(priority)


def own_priority(root: Path, uid: str) -> str:
    """`uid`'s own Severity field, its Priority where it has none, read from its artefact; ""
    when it has neither or no file. The one reading both the page's handover of a carried unit
    and the planner's Low filter take, so the two cannot rank an item differently."""
    found = sdlc_md.find_by_id(root, uid)
    text = (sdlc_md.read_text_safe(Path(found[0])) or "") if found else ""
    return (sdlc_md.extract_field(text, "Severity")
            or sdlc_md.extract_field(text, "Priority") or "").strip()


def _retro_rulings(root: Path, retro_id: str | None) -> dict:
    """`{finding id: (ruling, who ruled)}` from the run's retro's `## Known issues carried`
    table, through `retro.carried_issues` - the one reader, which resolves a lesson class to its
    graduation CR. Only well-formed rows rule; an unreadable retro rules nothing."""
    rows = _carried_issues(root, retro_id) if retro_id else None
    return {r["id"]: (r["ruling"], r["by"]) for r in rows or [] if r.get("ok") and r.get("id")}


def _finding_row(root: Path, uid: str,
                 ruling: tuple[str, str] | None = None) -> tuple[int, dict]:
    """One open finding as a Known issues row; with `ruling`, the detail ends with the retro's
    ruling and who made it, in the words the operator reads: `- not-stop-ship, ruled by Maya`."""
    found = sdlc_md.find_by_id(root, uid)
    path = Path(found[0]) if found else None
    text = sdlc_md.read_text_safe(path) if path else ""
    rel = _rel(root, path) if path else "sdlc-studio/bugs"
    priority = (sdlc_md.extract_field(text, "Severity")
                or sdlc_md.extract_field(text, "Priority") or "").strip()
    head = re.search(r"(?m)^#\s+[^:\n]+:\s*(.+)$", text)
    rank = _priority_rank(priority)
    shown = (sdlc_md.any_record_id(path.stem) or uid) if path else uid   # the file's spelling
    return rank, {"issue_id": fig("issue_id", shown, rel),
                  "issue_priority": (fig("issue_priority", priority, rel) if priority else
                                     unmeasured("issue_priority", rel, "no priority recorded")),
                  "issue_detail": fig("issue_detail",
                                      (head.group(1).strip() if head else uid)
                                      + (f" - {ruling[0]}, ruled by {ruling[1]}"
                                         if ruling else ""), rel)}


def _known_issues_section(root: Path, state: dict, state_rel: str, ledger: list[dict],
                          start: str | None, end: str | None,
                          on_page: dict | None = None, rulings: dict | None = None,
                          batch_rule: bool = True, handover_rule: bool = False,
                          carried_on_page: dict | None = None, origin_rule: bool = False,
                          origins_on_page: dict | None = None) -> dict:
    """STOP-SHIP rulings the close recorded, first and marked, so the signer cannot miss one;
    then open findings raised inside the run's window, most severe first, each naming the
    ruling the retro gave it and who ruled (`rulings`, `_retro_rulings`); then the other gaps
    the close recorded; then the units carried undelivered.

    Re-deriving a filed page, its own reading is replayed (`_page_readings`): the findings it
    lists that were raised in the window, each as the page read it - its ruling included - so
    closing, re-grading or reopening one later, or editing the retro, does not move the page,
    and a page filed before rulings were named keeps the rows it was signed with.

    Under `handover_rule` (`HANDOVER_RULE`) each row names where it is handed over to
    (`issue_handover`): every row above Low goes to the next run and is listed first, and each
    Low finding, then each carried unit whose own Priority is Low, follows, left in the backlog
    for the next planned sweep. The scan line counts
    both. A page filed before the rule keeps its rows and order as signed.

    Under `origin_rule` the section also carries `filed_by_origin`: every bug the run filed,
    open or closed and its delivered batch bugs included, counted by origin through
    `findings_by_origin` and worded by `origin_phrase`, as the operator summary counts them.
    Re-deriving a signed page replays its own figure (`origins_on_page`), so an Origin line
    corrected after the run does not move the page; a page filed without it re-derives
    without it."""
    raised, still_open = _open_findings(root, {"started_at": start, "ended_at": end,
                                               "run_id": state.get("run_id")},
                                        at_the_close=True)
    # A finding the run took into its batch and DELIVERED is on the page as a delivered unit,
    # so it is not listed again as an open finding. Listed, it read open at the close and the
    # sign's terminal move took it off the re-derived page: the signed page read INVALIDATED
    # (RUN-01M3VF2J's rehearsal, BG0876 and BG0877). A batch finding carried or dropped is
    # still open work and keeps its row, severity and ruling, as does a finding outside the
    # batch. The delivered set is the ledger's, so PREPARE's frozen terminal gate; the
    # checklist excludes the same units (`delivered_batch`). A page filed before this (no
    # `FINDINGS_RULE` mark) re-derives as signed.
    # Counted before the delivered batch units leave the list: a bug the run filed and fixed
    # is still a bug the run filed, and the operator summary counts it.
    origins = (None if not origin_rule else
               dict(origins_on_page) if origins_on_page is not None else
               unmeasured("filed_by_origin", state_rel,
                          "the run records no start time, so no bug can be placed in it")
               if raised is None else
               fig("filed_by_origin", origin_phrase(findings_by_origin(root, raised)),
                   state_rel))
    batch = {sdlc_md.norm_id(u) for u in state.get("batch") or []}
    delivered = ({u["id"] for u in ledger if u["delivered"] and u["id"] in batch}
                 if batch_rule else set())
    if raised is not None:
        raised = [u for u in raised if u not in delivered]
        still_open = [u for u in still_open or [] if u not in delivered]

    def replayed(uid: str) -> tuple[int, dict]:
        row = {k: dict(f) if isinstance(f, dict) else f for k, f in on_page[uid].items()}
        priority = (row.get("issue_priority") or {}).get("value")
        return _priority_rank("" if priority in (None, NOT_MEASURED) else str(priority)), row
    ranked = sorted([_finding_row(root, uid, (rulings or {}).get(uid))
                     for uid in still_open or []] if on_page is None
                    else [replayed(uid) for uid in raised or [] if uid in on_page],
                    key=lambda pair: (pair[0], pair[1]["issue_id"]["value"]))
    gaps = state.get("close_known_issues")
    gap_rows = [({"issue_id": fig("issue_id", str(gap.get("source") or "close"), state_rel),
                  "issue_priority": fig("issue_priority",
                                        "STOP-SHIP" if gap.get("stop_ship") else "close gap",
                                        state_rel),
                  "issue_detail": fig("issue_detail",
                                      str(gap.get("detail") or "no detail recorded"),
                                      state_rel)}, bool(gap.get("stop_ship")))
                for gap in gaps or [] if isinstance(gap, dict)]
    def low(row: dict) -> bool:
        return handover_rule and is_low(str((row.get("issue_priority") or {}).get("value") or ""))
    rows = ([row for row, stop in gap_rows if stop]
            + [row for _rank, row in ranked if not low(row)]
            + [row for row, stop in gap_rows if not stop])
    carried = [u for u in ledger if not u["dropped"] and not u["delivered"]]
    # A carried unit is ranked by its own Priority, as the planner reads it (`own_priority`),
    # so a Low carried unit waits in the backlog on the page and in the plan alike. Re-deriving a
    # filed page replays where it handed the unit (`carried_on_page`), as findings are replayed.
    carried_low = []

    def carried_is_low(uid: str) -> bool:
        filed = (carried_on_page or {}).get(sdlc_md.norm_id(uid))
        return (filed == HANDOVER_BACKLOG if filed is not None
                else is_low(own_priority(root, uid)))
    for u in carried:
        row = {"issue_id": fig("issue_id", sdlc_md.display_id(root, u["id"]), u["rel"]),
               "issue_priority": fig("issue_priority", "carried unit", state_rel),
               "issue_detail": fig("issue_detail",
                                   f"{'added' if u['added'] else 'planned'} and not "
                                   f"delivered by this run", state_rel)}
        (carried_low if handover_rule and carried_is_low(u["id"]) else rows).append(row)
    backlog = [row for _rank, row in ranked if low(row)] + carried_low
    if handover_rule:
        for row in rows:
            row["issue_handover"] = fig("issue_handover", HANDOVER_NEXT_RUN, state_rel)
        for row in backlog:
            row["issue_handover"] = fig("issue_handover", HANDOVER_BACKLOG, state_rel)
    split = (f"; {len(rows)} handed to the next run, {len(backlog)} Low left in the backlog "
             f"for the next planned sweep" if handover_rule else "")
    rows += backlog
    scan = (unmeasured("findings_scan", state_rel,
                       "the run records no start time, so no finding can be placed in it")
            if still_open is None else
            fig("findings_scan", f"{len(ranked)} open finding(s) raised in the run, "
                                 + (f"{len(gaps)} close gap(s)" if isinstance(gaps, list)
                                    else "close gaps not recorded")
                                 + f", {len(carried)} carried unit(s)" + split, state_rel))
    return _section("known_issues", "Known issues handed over",
                    {"findings_scan": scan, **({"filed_by_origin": origins} if origins else {})},
                    rows)


def _model_of(stamps: list[dict]) -> str:
    models = sorted({str(s["model"]) for s in stamps if s.get("model")})
    return (models[0] if len(models) == 1 else
            run_state.SESSION_MODEL_MIXED if models else retro.MODEL_UNRECORDED)


#: The plan `sprint plan --write` writes and the run record names by its digest.
EFFORT_PLAN_REL = "sdlc-studio/.local/sprint-plan.json"
#: Each role a plan row's `effort` names, with the cost figure its effort is stated under.
EFFORT_FIGURES = (("builder", "effort_builder"), ("reviewer", "effort_reviewer"))


def _effort_counts(rows: list[dict], role: str) -> str:
    """`role`'s effort over the plan's rows: each value with the count of units that carried
    it, lowest effort first and a row with no stamp for the role last."""
    import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    unstamped = "not stamped"
    counts = Counter(str(r["effort"].get(role) or unstamped)
                     if isinstance(r.get("effort"), dict) else unstamped for r in rows)
    rank = {v: i for i, v in enumerate(sprint.EFFORT_VALUES)}
    order = sorted(counts, key=lambda v: (v == unstamped, rank.get(v, len(rank)), v))
    return ", ".join(f"{v} ({counts[v]} unit{'' if counts[v] == 1 else 's'})" for v in order)


def _builder_effort(rows: list[dict], headless: dict[str, list[str]], role: str = "builder",
                    how: str = "built headless by `sprint lane run`") -> str:
    """The `role`'s effort over the plan's rows (`_effort_counts`), with each unit a headless
    lane built, or `sprint drive` reviewed, under a command that carried no effort flag
    (`lanes.effort_not_applied`, `lanes.review_effort_not_applied`; `how` says which) counted
    apart as configured and not applied, after the rest, each stamp with its count, lowest
    effort first as `_effort_counts` orders them, and why, naming the harnesses: it ran at its
    harness's own default, so the plan's stamp is never reported as the effort it was
    dispatched at. A unit stamped `inherit`, or not stamped, asked for nothing to apply and is
    counted as it was stamped."""
    import sprint  # noqa: PLC0415 - deferred sibling, as in `_effort_counts`

    def stamp(r: dict) -> str | None:
        effort = r.get("effort")
        return effort.get(role) if isinstance(effort, dict) else None

    apart = [r for r in rows if sdlc_md.norm_id(str(r.get("id") or "")) in headless
             and stamp(r) and stamp(r) != "inherit"]
    if not apart:
        return _effort_counts(rows, role)
    ran = sorted({h for r in apart for h in headless[sdlc_md.norm_id(str(r.get("id")))]})
    kept = [r for r in rows if r not in apart]
    by_stamp = Counter(str(stamp(r)) for r in apart)
    rank = {v: i for i, v in enumerate(sprint.EFFORT_VALUES)}
    parts = ([_effort_counts(kept, role)] if kept else []) + [
        f"{v} configured and not applied ({by_stamp[v]} unit{'' if by_stamp[v] == 1 else 's'})"
        for v in sorted(by_stamp, key=lambda v: (rank.get(v, len(rank)), v))]
    return (", ".join(parts) + f": {how} ({', '.join(ran)}), whose "
            f"command carries no effort flag, so each ran at its harness's own default")


def _dispatch_effort(root: Path, state: dict, state_rel: str, replay: dict | None) -> dict:
    """The effort each unit's builder and reviewer were dispatched at, one cost figure per role,
    from the plan the run record names by its digest (`run_state.PLAN_DIGEST`), never from
    `routing.effort` at report time: the setting can change after the plan. A unit a headless
    lane built, or `sprint drive` reviewed headless in this run, under a stamp other than
    `inherit` is stated as configured and not applied for that role where its command carried
    no effort flag (`_builder_effort`, from the lane records for the builder and this run's own
    review records for the reviewer). Cited to the run record alone, since
    the plan sits under `.local/`, which no other clone holds. NOT MEASURED when the record
    names no plan, the plan on disk is not the one it names, or no row carries a stamp. A filed
    page's figures are replayed (`_page_readings`, and `revalidate` for an unsigned page): the
    next run's plan overwrites the file this one read."""
    if replay:
        return replay
    source, named = state_rel, state.get(run_state.PLAN_DIGEST)
    path, rows, reason = Path(root) / EFFORT_PLAN_REL, [], None
    if not named:
        reason = "the run record names no plan, so no effort stamp can be read for this run"
    elif not path.is_file():
        reason = f"the run record names the plan {named}, and no plan is on disk to read"
    elif run_state.content_digest(path) != named:
        reason = f"the plan on disk is not the plan the run record names ({named})"
    else:
        rows = [r for r in (sdlc_md.read_json(path, {}) or {}).get("batch") or []
                if isinstance(r, dict)]
        if not any(isinstance(r.get("effort"), dict) for r in rows):
            reason = ("the plan this run was opened from stamped no effort on its units: it was "
                      "planned before the effort setting existed")
    if reason:
        return {key: unmeasured(key, source, reason) for _role, key in EFFORT_FIGURES}
    from lib import lanes  # noqa: PLC0415 - only the effort figure reads the lane records
    headless = lanes.effort_not_applied(root, state.get("run_id"))
    reviewed = lanes.review_effort_not_applied(root, state.get("run_id"))
    return {key: fig(key, _builder_effort(rows, headless) if role == "builder" else
                     _builder_effort(rows, reviewed, role, "reviewed headless by `sprint drive`"),
                     source) for role, key in EFFORT_FIGURES}


#: What the `harnesses` figure and the evidence page's Harness cell read when no meter read.
NOT_RECORDED = "not recorded"


def _harnesses_read(total: dict) -> str:
    """The harnesses the run's meter read, comma separated in the order the meter names them:
    each of the total's `meters`, or Claude alone where the total has none (a run Claude alone
    metered). `not recorded` where the meter read nothing, never a harness guessed from the
    environment."""
    if total.get("tokens") is None:
        return NOT_RECORDED
    named = [str(m[run_state.HARNESS]) for m in total.get("meters") or []
             if m.get(run_state.HARNESS)]
    return ", ".join(dict.fromkeys(named or [run_state.CLAUDE]))


def _cost_section(state: dict, state_rel: str, total: dict, effort: dict | None = None,
                  harnesses: bool = True, shares: bool = True) -> dict:
    """Tokens by model, from the meter stamps, and the delegated spend beside them; under
    `EFFORT_RULE`, `effort` (`_dispatch_effort`) is stated whether or not the meter read.
    Under `SESSION_SHARES_RULE` (`shares`) the coverage line of a run whose stamps name more
    than one session names each and its share of the metered tokens."""
    delegated = run_state.delegated_total(state)
    figures = {"tokens_delegated": (
        fig("tokens_delegated", delegated, state_rel) if delegated else
        unmeasured("tokens_delegated", state_rel,
                   "no delegated agent supplied a total, which is not the same fact as no "
                   "work having been delegated")), **(effort or {}),
        **({"harnesses": fig("harnesses", _harnesses_read(total), state_rel,
                             total.get("reason") if total.get("tokens") is None else None)}
           if harnesses else {})}
    if total.get("tokens") is None:
        return _section("cost", "Tokens by model", figures, not_measured=unmeasured(
            "cost", state_rel, total.get("reason") or "the session meter could not be read"))
    stamps = [s for s in (state.get(run_state.TOKEN_STAMPS) or []) if isinstance(s, dict)]
    sessions: dict[str, list[dict]] = {}
    for s in stamps:
        sessions.setdefault(run_state.session_key(s.get("source"), run_state.harness_of(s)),
                            []).append(s)
    by_model: dict[str, list[dict]] = {}
    for rows in sessions.values():
        by_model.setdefault(_model_of(rows), []).extend(rows)
    rows = []
    for model, model_stamps in sorted(by_model.items()):
        # Each model's total goes through the same summing rule as the run's own total, so the
        # rows add up to it.
        sub = run_state.run_token_total({**state, run_state.TOKEN_STAMPS: model_stamps})
        if sub.get("tokens"):
            rows.append({"model_name": fig("model_name", model, state_rel),
                         "model_tokens": fig("model_tokens", sub["tokens"], state_rel)})
    if not rows:
        rows = [{"model_name": fig("model_name", total.get("model") or retro.MODEL_UNRECORDED,
                                   state_rel),
                 "model_tokens": fig("model_tokens", total["tokens"], state_rel)}]
    uncovered = total.get("uncovered") or []
    coverage = f"{total['session_count']} session(s)" + (
        (": " + ", ".join(
            f"{g['session']} {g['tokens']:,} tokens "
            f"({_pct(g['tokens'] / total['tokens']) if total['tokens'] else 'no share'})"
            for g in total["shares"]))
        if shares and len(sessions) > 1 and total.get("shares") else "") + (
        f"; {total['floor']}" if total.get("floor") else "") + (
        f"; {len(uncovered)} session(s) wrote to the run with no closing stamp and are NOT in "
        f"this total: {', '.join(uncovered)}" if uncovered else "")
    figures.update({
        # The supplied totals are not added over a meter that already read the subagents.
        "tokens_total": fig("tokens_total", total["tokens"] + sum(
            r["tokens"] for r in _added_delegated(state, total)), state_rel),
        "token_coverage": fig("token_coverage", coverage, state_rel),
        # A run another harness metered names it and its reader's basis here, in the figure the
        # page renders as the cost section's reading; a Claude run's figure reads as filed.
        "token_shape": fig("token_shape", f"read from {total['shape']}" + (
            f"; {run_state.rebased_note(total)}" if run_state.rebased_note(total) else "") + (
            f"; {_meters_named(total)}" if _meters_named(total) else ""), state_rel)})
    return _section("cost", "Tokens by model", figures, rows)


#: The anatomy's columns, in the order `sprint cost --anatomy` prints them, with the figure
#: key each carries on the page and the cell kind its printer formats it as.
ROLE_COLUMNS = (("role_agents", "agents", "int"), ("role_calls", "calls", "int"),
                ("role_priced", "priced", "int"), ("role_share", "share", "pct"),
                ("role_cache_read", "cache_read", "pct"),
                ("role_cache_write", "cache_write", "pct"), ("role_output", "output", "pct"),
                ("role_first_context", "first_context", "int"),
                ("role_avg_context", "avg_context", "int"))


def _closing_roles(state: dict) -> dict | None:
    """The spend by role the newest reading in `state` recorded (`run_state.COST_ROLES`), or
    None when no reading recorded one."""
    return next((s.get(run_state.COST_ROLES) for s in reversed(
        state.get(run_state.TOKEN_STAMPS) or [])
        if isinstance(s, dict) and isinstance(s.get(run_state.COST_ROLES), dict)), None)


def _cost_roles_section(state: dict, state_rel: str, replay: dict | None,
                        models_rule: bool = True, run_tokens: dict | None = None) -> dict:
    """The session's spend by role, each cell the one `sprint cost --anatomy` prints for it
    (its printer's own cell format), from the anatomy the run's closing reading recorded
    (`run_state.COST_ROLES`, which the close records on its reading with `stamp_cost_roles`),
    sourced to
    the run record `state_rel` that holds it. Never from the live transcript: it grows after
    the close, so a table read from it moved the page between the close and the sign. `state` is the window's record (`_metered`), so the newest
    reading in the window that recorded one is the table; a signed page's is replayed
    (`_page_readings`). NOT MEASURED when no reading in the window recorded one, or when the
    anatomy could not be had or read a session other than the meter's. `models_rule` False
    leaves out the `roles_models` figure, as a page filed before US1371 added it carries none.
    `run_tokens` is the run's token total: over a run no Claude meter read, a reading that
    could not be had says the other harness's reader does not split by role, and names no Claude
    transcript."""
    if replay is not None:
        return replay
    from lib import cost_anatomy  # noqa: PLC0415 - only this section needs it
    got = _closing_roles(state)
    if got is None or got.get("reason"):
        other = _unclaudelike(run_tokens)
        return _section("cost_roles", "Cost by role", {}, not_measured=unmeasured(
            "cost_roles", state_rel,
            f"the {other} reader does not split the spend by role" if other and got else
            got["reason"] if got else "no closing reading in the run's window recorded the "
                                      "spend by role"))
    cell = cost_anatomy._cell  # noqa: SLF001 - the command's own cell format, not a copy
    rows = []
    for r in got.get("roles") or []:
        split = r.get("split") or {}
        vals = {**r, **{k: split.get(k) for k in ("cache_read", "cache_write", "output")}}
        rows.append({"role_name": fig("role_name", r.get("role"), state_rel),
                     **{key: fig(key, cell(vals.get(name), kind), state_rel)
                        for key, name, kind in ROLE_COLUMNS}})
    t = got.get("total") or {}
    total = (f"agents {cell(t.get('agents'))}, calls {cell(t.get('calls'))}, "
             f"priced {cell(t.get('priced'))}")
    if "model_total" in got:  # a reading taken before the model split states none
        mt = got["model_total"] or {}
        total += (f"; {cost_anatomy._usd(mt.get('usd'))} in dollars, "  # noqa: SLF001
                  + (mt["excludes"] if mt.get("excludes") else
                     "no unpriced model's tokens excluded"))
    others, recorded = got.get("other_sessions"), got.get("recorded_sessions") or []
    gone = [x for x in got.get("missing_sessions") or [] if x not in recorded]
    figures = {"roles_session": fig("roles_session", f"{got.get('source')}, "
                                    f"{got.get('subagent_files')} subagent transcript(s)"
                                    + (f"; also the run's sessions {', '.join(others)}"
                                       if others else "")
                                    + (f"; gone, counted as their stamps recorded: "
                                       f"{', '.join(recorded)}" if recorded else "")
                                    + (f"; gone and left out: {', '.join(gone)}" if gone else ""),
                                    state_rel),
               "roles_total": fig("roles_total", total, state_rel)}
    if not models_rule:  # a page filed without the figure re-derives without it
        pass
    elif "model_total" not in got:  # a reading taken before the model split
        figures["roles_models"] = fig(
            "roles_models", "not available - the closing reading predates the split by model",
            state_rel)
    else:
        figures["roles_models"] = fig("roles_models", "; ".join(
            f"{r.get('role')} on {m.get('model')}: {m.get('tokens'):,} tokens, "
            + (cost_anatomy._usd(m["usd"]) if m.get("usd") is not None  # noqa: SLF001
               else f"unpriced ({m.get('unpriced')})")
            for r in got.get("roles") or [] for m in r.get("models") or []) or "none", state_rel)
    return _section("cost_roles", "Cost by role", figures, rows)


#: How many earlier signed pages a role's cache-read mean is taken over.
CACHE_TREND_RUNS = 5
_NO_EARLIER = "not available - no earlier signed page states this role's cache-read share"
_NO_SHARE = "not available - this run's closing reading states no cache-read share for this role"


def _cell_pct(cell) -> float | None:
    """The percentage a Cost by role cell states (`62.9%`), or None for a cell that states
    none, such as `not available` or NOT MEASURED."""
    text = str(cell or "").strip()
    try:
        return float(text[:-1]) if text.endswith("%") else None
    except ValueError:
        return None


def cache_read_baseline(root, run_id: str | None, before: str) -> dict:
    """Each role's mean cache-read share over the `CACHE_TREND_RUNS` most recent pages signed
    before `before` whose Cost by role table states a figure for it, as `{role: {"mean",
    "reports"}}`: the mean to one decimal place, as the page states it, and the report ids it
    averaged, oldest signature first. A page of the run `run_id` is left out, and so is one
    signed at or after `before`, so a page re-derived at its sign reads the baseline it was
    filed with. A role no such page states a figure for is absent, never 0."""
    bound = _at(before)
    if bound is None:
        raise ReportError(outside_text.own(
                "the cache-read baseline needs a moment to look back from, and {before} is not "
                "one",
                before=repr(before)))
    got: dict[str, list] = {}
    for rep in reversed(_signed_reports(root)):
        if rep.get("run_id") == run_id or _at(rep["signature"]["signed_at"]) >= bound:
            continue
        for row in _section_of(rep, "cost_roles").get("rows") or []:
            role = (row.get("role_name") or {}).get("value")
            share = _cell_pct((row.get("role_cache_read") or {}).get("value"))
            if role and share is not None and len(got.setdefault(role, [])) < CACHE_TREND_RUNS:
                got[role].append((str(rep.get("report_id")), share))
    return {role: {"mean": round(sum(s for _r, s in seen) / len(seen), 1),
                   "reports": [r for r, _s in reversed(seen)]} for role, seen in got.items()}


def _cache_read_trend_section(root: Path, run_id: str | None, before: str, roles: dict,
                              state_rel: str) -> dict:
    """Each role's cache-read share in this run beside its mean over earlier signed runs
    (`cache_read_baseline`, looking back from the page's generation time), the change in
    points and the pages averaged. The share is the cell the Cost by role section `roles`
    states, so a replayed table gives the replayed share; when that section is NOT MEASURED,
    so is this, with its reason. A mean or change with nothing to read says why."""
    title = "Cache-read trend"
    if roles.get("not_measured") is not None:
        nm = roles["not_measured"]
        return _section("cache_read_trend", title, not_measured=unmeasured(
            "cache_read_trend", nm["source"],
            f"the Cost by role table is not measured: {nm.get('reason')}"))
    base = cache_read_baseline(root, run_id, before)
    rows = []
    for r in roles["rows"]:
        role, cell = r["role_name"]["value"], r["role_cache_read"]
        share, got = _cell_pct(cell["value"]), base.get(role)
        pages = ", ".join(f"{REPORTS_REL}/{rid}.json" for rid in got["reports"]) if got \
            else REPORTS_REL
        if share is None:
            change = _NO_SHARE
        elif got is None:
            change = _NO_EARLIER
        else:
            d = round(share - got["mean"], 1)
            change = f"{d:+.1f} points" if d else "0.0 points"
        rows.append({
            "trend_role": fig("trend_role", role, state_rel),
            "trend_share": fig("trend_share", cell["value"], cell["source"]),
            "trend_mean": fig("trend_mean", f"{got['mean']:.1f}%" if got else _NO_EARLIER,
                              pages),
            "trend_change": fig("trend_change", change, pages),
            "trend_runs": fig("trend_runs", len(got["reports"]) if got else 0, pages),
            "trend_pages": fig("trend_pages", ", ".join(got["reports"]) if got else "none",
                               pages)})
    return _section("cache_read_trend", title, {"trend_basis": fig(
        "trend_basis", f"the {CACHE_TREND_RUNS} most recent pages signed before this page was "
                       f"generated that state the role's share, the run's own pages left out",
        REPORTS_REL)}, rows)


_NO_CACHE = "not available - this role wrote no cache"
_NO_SPLIT = "the run's closing reading recorded no cache-write split by role"
#: The cache-write section's count columns: the figure key each carries and its split key.
CACHE_WRITE_COLUMNS = (("writes_growth", "growth"), ("writes_rewrite_5m", "rewrite_5m"),
                       ("writes_rewrite_1h", "rewrite_1h"))


def _cost_cache_writes_section(state: dict, state_rel: str, roles: dict,
                               replay: dict | None) -> dict:
    """Each role's cache writes split into growth and re-writes after expiry, as `sprint cost
    --anatomy` splits them, with the re-write share of the role's cache writes, from the same
    closing reading the Cost by role section `roles` states (`_closing_roles`); a signed page's
    is replayed (`_page_readings`). NOT MEASURED with that section's reason when it is, and
    when the reading holds no roles or any role lacks the `cache_writes` key, as a reading
    taken before the split does. A role whose split is None reads not available in every
    cell, and the share of a role that wrote no cache reads not available, never 0."""
    if replay is not None:
        return replay
    title = "Cache writes by role"
    if roles.get("not_measured") is not None:
        nm = roles["not_measured"]
        return _section("cost_cache_writes", title, not_measured=unmeasured(
            "cost_cache_writes", nm["source"],
            f"the Cost by role table is not measured: {nm.get('reason')}"))
    got = (_closing_roles(state) or {}).get("roles") or []
    if not got or any("cache_writes" not in r for r in got):
        return _section("cost_cache_writes", title, not_measured=unmeasured(
            "cost_cache_writes", state_rel, _NO_SPLIT))
    from lib import cost_anatomy  # noqa: PLC0415 - only the cost sections need it
    cell = cost_anatomy._cell  # noqa: SLF001 - the command's own cell format, not a copy
    rows = []
    for r in got:
        w = r["cache_writes"]
        if w is None:
            share = cell(None)
        else:
            whole = sum(w[k] for _f, k in CACHE_WRITE_COLUMNS)
            share = cell((whole - w["growth"]) / whole, "pct") if whole else _NO_CACHE
        rows.append({"writes_role": fig("writes_role", r.get("role"), state_rel),
                     **{key: fig(key, cell(None if w is None else w[name]), state_rel)
                        for key, name in CACHE_WRITE_COLUMNS},
                     "writes_rewrite_share": fig("writes_rewrite_share", share, state_rel)})
    lives = ", ".join(f"{life:,} seconds for {kind}"
                      for kind, (life, _key) in cost_anatomy.CACHE_LIFETIMES.items())
    return _section("cost_cache_writes", title, {"writes_basis": fig(
        "writes_basis", f"growth is a call's cache write within its kind's lifetime of the call "
                        f"before it in its transcript ({lives}), and a re-write follows a longer "
                        f"gap and counts the call's whole write, so it overstates by one turn",
        state_rel)}, rows)


def _agent_starts_section(root: Path, run_id: str | None) -> dict | None:
    """How often the run's lanes resumed an agent and how often they started a fresh one past
    its prompt cache's lifetime, as two counts (`lanes.agent_counts`) from this clone's agent
    log (`lanes.AGENTS_LOG`), for the run's own events. None when the run logged neither, so a
    run before the choice existed, or in a clone with no log, shows no section. Outside the
    digest (SECTIONS_OUTSIDE_THE_DIGEST): the log is per clone."""
    from lib import lanes  # noqa: PLC0415 - only this section reads the agent log
    if not run_id:
        return None
    counts = lanes.agent_counts(root, run_id)
    if not (counts["resumed"] or counts["fresh"]):
        return None
    src = lanes.AGENTS_LOG.as_posix()
    return _section("agent_starts", "Agent starts", {
        "agent_resumes": fig("agent_resumes", counts["resumed"], src),
        "agent_fresh_starts": fig("agent_fresh_starts", counts["fresh"], src),
        "agent_starts_basis": fig(
            "agent_starts_basis", "a resume is an agent resumed within its role's cache "
            "lifetime, or one whose finish time was not recorded; a fresh start is an agent "
            "briefed from a handover past it", src)})


SR_TOOK, SR_NONE, SR_NOT_TAKEN = "took a solution review", "took none", "not taken"
_SR_EMPTY = "no unit in this group was judged by the delivery review in the run"


def whole_percent(n: int, d: int) -> str:
    """`n` of `d` as a whole percent, rounded half up in integers: 1 of 8 reads 13%."""
    return f"{(200 * n + d) // (2 * d)}%"


def _solution_rounds(rows: list[dict]) -> int:
    """A unit's solution review rounds in the run: the most of `rows`, its rows in the run, that
    any one seat recorded, each row counted once by its identity (`_solution_identity`). A seat
    is the role the Reviewer cell names (`critic.recorded_seat`), else the reviewer named. The
    writer numbers every row the unit's next round, a second seat's verdict too, so the Round
    cell would count a panel agreeing at once as two rounds, and a carried unit's earlier runs
    as this run's."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    seats: dict[str, set[str]] = {}
    for r in rows:
        seat = critic.recorded_seat(r["reviewer"]) or r["reviewer"]
        seats.setdefault(seat, set()).add(_solution_identity(r))
    return max(len(ids) for ids in seats.values())


def _solution_review_section(root: Path, state: dict, state_rel: str, ledger: list[dict],
                             window: tuple) -> dict:
    """First-round approval and rounds per unit for the units that took a solution review
    beside those that took none. A unit counts once the delivery review judged it in the run
    (one or more of its verdict rows counted), a dropped or carried unit too; it took the step
    when it holds a solution review row in the run (`_solution_rows_by_unit`), and it was
    approved at its first round when none of its counted verdict rows is a REJECT. Delivery
    rounds are the Delivered table's, verdict rows, so two seats approving count two; a unit's
    solution review rounds are the most of its rows in the run any one seat recorded
    (`_solution_rounds`), so a panel whose seats each give one verdict counts one. Priced
    tokens per unit is the mean of the priced tokens of the agents recorded against each unit,
    NOT MEASURED naming any unit with none. The section is NOT MEASURED when no unit the run
    lists took the step, or when there is no delivery ledger."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    title = "Solution review"
    sol_rel = _rel(root, critic.solution_reviews_path(root))
    vpath = critic.verdicts_path(root, "delivery")
    vrel = _rel(root, vpath)
    taken = _solution_rows_by_unit(root, state, window)
    if not any(taken.values()):
        return _section("solution_review", title, not_measured=unmeasured(
            "solution_review", sol_rel, "no unit in the run took a solution review"))
    if not vpath.is_file():
        return _section("solution_review", title, not_measured=unmeasured(
            "solution_review", vrel,
            f"no verdict ledger at {vrel}, so no unit's delivery rounds are known"))
    rows = []
    for label, took in ((SR_TOOK, True), (SR_NONE, False)):
        units = [u for u in ledger if u["rounds"] and bool(taken.get(u["id"])) is took]
        n = len(units)
        first = sum(1 for u in units if critic.REJECT not in (u["verdicts"] or []))
        unpriced = [u["id"] for u in units if not _num(u["priced"])]

        def measured(key: str, value, src: str) -> dict:
            return fig(key, value, src) if n else unmeasured(key, src, _SR_EMPTY)
        rows.append({
            "sr_group": fig("sr_group", label, sol_rel),
            "sr_units": fig("sr_units", n, f"{vrel}, {sol_rel}"),
            "sr_first_round": measured("sr_first_round", first, vrel),
            "sr_rate": measured("sr_rate", n and whole_percent(first, n), vrel),
            "sr_delivery_rounds": measured(
                "sr_delivery_rounds", n and round(sum(u["rounds"] for u in units) / n, 1), vrel),
            "sr_solution_rounds": (measured("sr_solution_rounds", n and round(
                sum(_solution_rounds(taken[u["id"]]) for u in units) / n, 1), sol_rel)
                if took
                else fig("sr_solution_rounds", SR_NOT_TAKEN, sol_rel)),
            "sr_priced": (unmeasured("sr_priced", state_rel, _SR_EMPTY) if not n else
                          unmeasured("sr_priced", state_rel, f"no agent recorded against "
                                     f"{', '.join(unpriced)} carries a priced figure")
                          if unpriced
                          else fig("sr_priced", round(sum(u["priced"] for u in units) / n),
                                   state_rel))})
    return _section("solution_review", title, rows=rows)


#: The families the reviewer-family section lists, in order: each named family, then `unknown`.
FAMILY_ORDER = (*model_family.FAMILIES, model_family.UNKNOWN)
_RF_NO_ROWS = "no delivery verdict row was recorded in the run"


def _high_risk_reviews(root: Path, ledger: list[dict]) -> dict[str, list[str]]:
    """The run's high-risk units by how the family of the reviewer of each one's latest
    delivery verdict among the run's frozen rows compares with its author's: `different`, `same` or `unknown`, each a list of
    the units' shown ids. A side whose family reads unknown makes the unit `unknown`; the family
    is read by `critic.row_models`, so through `lib/model_family.py` and never a second table."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    from lib import risk_class  # noqa: PLC0415 - only this reading needs the component map
    rmap = risk_class.load_map(root)
    out: dict[str, list[str]] = {"different": [], "same": [], "unknown": []}
    for u in ledger:
        live = list(u.get("run_rows") or [])  # the rows frozen at PREPARE, as they were live
        found = sdlc_md.find_by_id(root, u["id"])
        if not live or not found or critic.unit_risk_class(
                root, sdlc_md.read_text_safe(found[0]), rmap) != "high":
            continue
        got = critic.row_models(live[-1])
        pair = (got["reviewer_family"], got["author_family"])
        out["unknown" if model_family.UNKNOWN in pair else
            "same" if pair[0] == pair[1] else "different"].append(u["shown"])
    return out


def _family_escapes(root: Path, retro_id: str, vrel: str) -> tuple[Counter, str | None, str]:
    """`(escapes per family, why none could be read, where it was read from)`. The escapes are
    the later bugs `retro.seat_misses` charges to an approval as missed, each placed in the
    family of the reviewer-model its approving row records (`critic.row_models`)."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    path = retro.find_retro(root, retro_id)
    if path is None:
        return Counter(), f"no retro file for {retro_id}", f"{vrel}, sdlc-studio/bugs"
    # Never the retro's own path: its prose is no figure's source (the retro only dates the window).
    src = f"{vrel}, sdlc-studio/bugs"
    misses = retro.seat_misses(root, path)
    if misses["window"]["until"] is None:
        return Counter(), (f"{retro_id} carries no Date, so no later bug is charged to an "
                           f"approval"), src
    live: dict[str, list[dict]] = {}
    for row in critic.read_verdicts(root):
        if not critic.is_superseded(row):
            live.setdefault(sdlc_md.norm_id(row.get("unit", "")), []).append(row)
    counted: Counter = Counter()
    for seat in misses["seats"].values():
        for miss in seat["missed"]:
            row = next((r for r in reversed(live.get(sdlc_md.norm_id(miss["unit"]), []))
                        if r.get("reviewer") == miss["reviewer"]
                        and str(r.get("verdict") or "").strip().upper() == critic.APPROVE
                        and retro._day(r.get("date")) == miss["approved"]), None)
            counted[critic.row_models(row)["reviewer_family"] if row
                    else model_family.UNKNOWN] += 1
    return counted, None, src


def _reviewer_family_section(root: Path, state_rel: str, ledger: list[dict],
                             retro_id: str, replay: dict | None = None) -> dict:
    """The run's delivery reviews by the model family of the reviewer: one row per family with
    the reviews done (a verdict row of the run), the rejections upheld (a REJECT no supersession
    retires as recorded in error) and the escapes traced to the family's approvals
    (`_family_escapes`), then how many of the run's high-risk units a different family reviewed
    (`_high_risk_reviews`). A row whose `Source` names no model, or one the table does not list,
    is `unknown`, never a guessed family, and the families' reviews sum to the run's rows. With
    no high-risk unit the three high-risk figures read NOT MEASURED, never `0 of 0`; with no
    retro, or none dated, the escapes read NOT MEASURED."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    title = "Reviews by model family"
    vrel = _rel(root, critic.verdicts_path(root, "delivery"))
    if all(u["rounds"] is None for u in ledger):
        return _section("reviewer_family", title, not_measured=unmeasured(
            "reviewer_family", vrel, f"no verdict ledger at {vrel}"))
    reviews: Counter = Counter()
    upheld: Counter = Counter()
    for u in ledger:
        for row in u.get("run_rows") or []:
            fam = critic.row_models(row)["reviewer_family"]
            reviews[fam] += 1
            # The rows are the run's own, frozen when live (`_run_rows`): a supersession
            # recorded after the signature moves none.
            if str(row.get("verdict") or "").strip().upper() == critic.REJECT:
                upheld[fam] += 1
    total = sum(reviews.values())
    if not total:
        return _section("reviewer_family", title, not_measured=unmeasured(
            "reviewer_family", vrel, _RF_NO_ROWS))
    # A signed page replays the two readings that move after the run (`replay`): the escapes,
    # read from later bugs, and the high-risk units, read from Risk-class tags and the map.
    held = (replay or {}).get("figures") or {}
    held_rows = {r["rf_family"]["value"]: r["rf_escapes"] for r in (replay or {}).get("rows") or []
                 if isinstance(r.get("rf_family"), dict) and isinstance(r.get("rf_escapes"), dict)}
    if replay is not None and not replay.get("not_measured"):
        escapes, why, esrc = Counter(), None, f"{vrel}, sdlc-studio/bugs"
        risk = None
    else:
        escapes, why, esrc = _family_escapes(root, retro_id, vrel)
        risk = _high_risk_reviews(root, ledger)
    judged = sum(len(v) for v in risk.values()) if risk is not None else 0
    nameless = reviews[model_family.UNKNOWN]
    figures = {
        "rf_rows": fig("rf_rows", total, vrel),
        "rf_unknown": fig("rf_unknown", (
            f"{nameless} of {total} verdict row(s) name no model the family table lists and are "
            f"counted as unknown; no family is guessed" if nameless else
            f"every one of {total} verdict row(s) names a model the family table lists"), vrel)}
    if risk is None:
        figures.update({k: dict(held[k]) for k in
                        ("rf_high_risk", "rf_high_risk_same", "rf_high_risk_unknown") if k in held})
    elif judged:
        join = lambda ids: ", ".join(ids) or "none"  # noqa: E731
        figures.update({
            "rf_high_risk": fig("rf_high_risk", f"{len(risk['different'])} of {judged}", vrel),
            "rf_high_risk_same": fig("rf_high_risk_same", join(risk["same"]), vrel),
            "rf_high_risk_unknown": fig("rf_high_risk_unknown", join(risk["unknown"]), vrel)})
    else:
        gone = "the run's judged units hold no high-risk unit"
        figures.update({k: unmeasured(k, vrel, gone) for k in
                        ("rf_high_risk", "rf_high_risk_same", "rf_high_risk_unknown")})
    rows = [{"rf_family": fig("rf_family", fam, vrel),
             "rf_reviews": fig("rf_reviews", reviews[fam], vrel),
             "rf_upheld": fig("rf_upheld", upheld[fam], vrel),
             "rf_escapes": (dict(held_rows.get(fam) or fig("rf_escapes", 0, esrc))
                            if risk is None else
                            fig("rf_escapes", escapes[fam], esrc) if why is None
                            else unmeasured("rf_escapes", esrc, why))}
            for fam in FAMILY_ORDER
            if reviews[fam] or escapes[fam]
            or (risk is None and held_rows.get(fam, {}).get("value") not in (None, 0))]
    return _section("reviewer_family", title, figures, rows)


#: The earlier signed runs the Review yield sets this run's dollars per point beside.
YIELD_COST_RUNS = 5
_YIELD_NO_ROWS = "no delivery verdict row was recorded in the run"
#: The yield figures a run with no verdict row to read states as NOT MEASURED, never 0.
YIELD_FIGURES = ("yield_units", "yield_rounds_per_unit", "yield_rejections",
                 "yield_rejections_regression", "yield_rejections_new", "yield_rejections_gap",
                 "yield_regressions_caught", "yield_regressions_per_hundred")
#: The `BLOCKING:` label `critic.py record` puts on a finding the reviewer's BLOCKING section
#: named, matched as `critic._mark_blocking` matches it.
_BLOCKING_LABEL = re.compile(r"^\s*BLOCKING\s*:", re.IGNORECASE)
#: The clauses of a Dollars per point basis that qualify its figure: the price table it was
#: priced from, with any STALE mark, and a lower bound. Anchored at the clause's start, so the
#: forecast clause, which names a price table later in its text, is not one.
_QUALIFIER = re.compile(r"(?:price table effective|a lower bound)\b")
YIELD_REGRESSION, YIELD_NEW, YIELD_GAP = "regression", "new", "gap"
#: US1464. The envelope mark of a page whose Review yield states the bugs the run filed per
#: judged unit and the gaps its verdict rows left recorded. A page filed before it carries none
#: of the three figures and is re-derived without them.
YIELD_BUGS_RULE = "review_yield_bugs"
YIELD_BUGS_STATED = "bugs-filed-per-judged-unit-and-gaps-recorded"
#: The figures that mark adds, each NOT MEASURED (never 0) where the run has no judged unit.
YIELD_BUGS_FIGURES = ("yield_bugs_filed", "yield_bugs_per_unit", "yield_gaps_recorded")


def _yield_kinds(issues: str) -> set[str]:
    """The kinds of finding one REJECT row's Issues cell names, the cell read once by
    `critic.parse_findings`: `regression` for a `[regression]`, labelled or not; `gap` for a
    `[gap]`; `new` for a `[new]` that is no gap and carries the `BLOCKING:` label, or, in a cell
    carrying no label at all, as rows written before the label do, any such `[new]`. A finding's
    label is read from its own item, the cell walked as `parse_findings` walks it (unescaped,
    split, the rulings item left out), which yields one item per finding in the same order; an
    item is never parsed a second time, so a tag a finding quotes behind an escaped `\\;` stays
    inside that finding. `critic.blocking_findings` is not used for `new`, because it returns
    every `[new]`, marked or not."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    findings = critic.parse_findings(issues)
    items = [i for i in critic.split_items(critic._unescape_outside_spans((issues or "").strip()))
             if not critic._RULINGS_ITEM.match(i)]
    labelled = any(_BLOCKING_LABEL.match(i) for i in items)
    kinds = set()
    for item, f in zip(items, findings):
        if f.get("kind") == critic.KIND_GAP:
            kinds.add(YIELD_GAP)
        elif f["origin"] == critic.ORIGIN_REGRESSION:
            kinds.add(YIELD_REGRESSION)
        elif f["origin"] == critic.ORIGIN_NEW and (_BLOCKING_LABEL.match(item) or not labelled):
            kinds.add(YIELD_NEW)
    return kinds


def page_estimate_row(rep: dict, measure: str) -> tuple[dict, dict] | None:
    """A filed page's Estimates row named `measure` as `(est_actual, est_basis)`, the first
    such row whose actual is a figure, or None when the page has none."""
    for row in _section_of(rep, "estimates").get("rows") or []:
        if ((row.get("est_measure") or {}).get("value") == measure
                and isinstance(row.get("est_actual"), dict)):
            basis = row.get("est_basis")
            return row["est_actual"], basis if isinstance(basis, dict) else {}
    return None


def page_dollars_per_point(rep: dict) -> tuple[dict, dict] | None:
    """A filed page's Estimates Dollars per point row as `(est_actual, est_basis)`, the first
    such row whose actual is a figure, or None when the page has none. The evidence index, the
    Review yield and the Goal section's cost line all read it here, so they cannot read two
    different rows."""
    return page_estimate_row(rep, "Dollars per point")


def _dollar_qualifiers(basis) -> str:
    """The clauses of a Dollars per point basis that begin `price table effective` (with any
    STALE mark the clause carries) or `a lower bound`, in the order filed, else `none stated`."""
    got = [c.strip() for c in str(basis or "").split(";") if _QUALIFIER.match(c.strip())]
    return "; ".join(got) or "none stated"


def _states_dollars(got: tuple[dict, dict] | None) -> bool:
    """Does a page's Dollars per point row state a figure, rather than none or NOT MEASURED?"""
    value = got[0].get("value") if got else None
    return bool(value) and value not in (NOT_MEASURED, UNMEASURED)


def _baseline_pages(root, run_id: str | None, before: str) -> list[dict]:
    """The pages `dollars_per_point_baseline` counts, oldest signature first: the
    `YIELD_COST_RUNS` most recent earlier runs' latest signed page that states a dollars per
    point. Only pages signed before `before`, and none of the run `run_id`; each run counts once
    by its latest page left, and a run whose latest page states none, or NOT MEASURED,
    contributes nothing, even where an older page of it states one."""
    bound = _at(before)
    if bound is None:
        raise ReportError(outside_text.own(
                "the dollars per point look-back needs a moment to look back from, and {before} "
                "is not one",
                before=repr(before)))
    latest: dict[str, dict] = {}
    for rep in _signed_reports(root):
        if rep.get("run_id") == run_id or _at(rep["signature"]["signed_at"]) >= bound:
            continue
        latest[str(rep.get("run_id"))] = rep
    return [rep for rep in sorted(latest.values(), key=_signed_key)
            if _states_dollars(page_dollars_per_point(rep))][-YIELD_COST_RUNS:]


def dollars_per_point_baseline(root, run_id: str | None, before: str) -> list[dict]:
    """The `YIELD_COST_RUNS` most recent earlier runs' dollars per point, oldest signature
    first, each `{report_id, run_id, signed_at, figure, qualifiers, marks, partial}`, `partial`
    by `_dollars_partial` over the page's Estimates rows. Only pages signed before
    `before`, and none of the run `run_id`, count: the bound and the exclusion
    `cache_read_baseline` uses. Then, a rule of this function's own, each run counts once, by
    its latest page left, and a run whose latest page states no dollars per point, or states
    NOT MEASURED, contributes nothing, even where an older page of it states one."""
    kept = _baseline_pages(root, run_id, before)
    out = []
    for rep in kept:
        actual, basis = page_dollars_per_point(rep)
        out.append({"report_id": str(rep.get("report_id")), "run_id": str(rep.get("run_id")),
                    "signed_at": str(rep["signature"]["signed_at"]), "figure": actual,
                    "qualifiers": _dollar_qualifiers(basis.get("value")),
                    "marks": page_cost_marks(rep),
                    "partial": _dollars_partial(_section_of(rep, "estimates").get("rows") or [])})
    return out


#: US1397. The earlier signed runs the dollars baseline needs before it forms a median.
DOLLAR_BASELINE_MIN_RUNS = 3
_DOLLAR_FIGURE = re.compile(r"\$([\d,]+(?:\.\d+)?)")


def dollar_cost_baseline(root, run_id: str | None, before: str) -> dict:
    """US1397. THE dollars baseline the close's cost check and the plan's cost budget both read:
    the median of the dollars per point of the earlier signed runs `dollars_per_point_baseline`
    counts (at most `YIELD_COST_RUNS`, each run by its latest page, none of `run_id`, none signed
    at or after `before`), as the pages state it, never a weighted token figure.

    `{per_point, kind, runs, basis}`. With `DOLLAR_BASELINE_MIN_RUNS` or more runs, `per_point`
    their median in dollars, `kind` "median", and `runs` their run ids oldest first. With fewer,
    `per_point` None, `kind` "unmeasured" and `basis` saying how many there are and how many are
    needed: no configured figure stands in, since the configured baseline is in weighted tokens.

    Only pages filed under the current cost basis (`CURRENT_COST_MARKS`, every mark of
    `COST_BASIS_MARKS`) count, so a median never mixes figures priced by different rules; a page
    on another basis is left out and named in `left_out` and in `basis`. `basis` also says
    whether every counted figure is complete or some page states partial dollars
    (`partial`, those runs' ids)."""
    runs, left_out, partial = [], [], []
    for e in dollars_per_point_baseline(root, run_id, before):
        m = _DOLLAR_FIGURE.fullmatch(str(e["figure"].get("value") or "").strip())
        if not m:
            continue
        if set(e["marks"]) != set(CURRENT_COST_MARKS):
            left_out.append(e["run_id"])
            continue
        runs.append({"run_id": e["run_id"], "per_point": float(m.group(1).replace(",", ""))})
        if e["partial"]:
            partial.append(e["run_id"])
    ids = [r["run_id"] for r in runs]
    left = (f"; {len(left_out)} earlier run(s) filed on another cost basis left out "
            f"({', '.join(left_out)})" if left_out else "")
    out = {"runs": ids, "left_out": left_out, "partial": partial}
    if len(runs) >= DOLLAR_BASELINE_MIN_RUNS:
        whole = (f"partial: {len(partial)} of those pages state partial dollars, a lower bound "
                 f"({', '.join(partial)}), so the median may fall short" if partial else
                 "complete: no counted page states partial dollars")
        return {**out, "per_point": statistics.median(r["per_point"] for r in runs),
                "kind": "median",
                "basis": f"the median of the price-table dollars per point of the {len(runs)} "
                         f"most recent earlier signed run(s) whose pages state one on the "
                         f"current cost basis ({', '.join(ids)}); {whole}{left}"}
    return {**out, "per_point": None, "kind": "unmeasured",
            "basis": f"{len(runs)} earlier signed run(s) state a Dollars per point on the "
                     f"current cost basis, and {DOLLAR_BASELINE_MIN_RUNS} are needed for a "
                     f"median{left}"}


def run_dollars(root, state: dict, run_tokens: dict, today=None) -> dict:
    """US1397. The run's estimated US dollars as its page's Dollar cost row prices them: the
    meter's per-model split priced component by component from the price table, with the lane
    runs' delegated totals folded in by the page's own rule (`_run_usd`, `_added_delegated`).
    `{usd, reason, basis}`, `usd` None with the reason when the table cannot be read or no model
    prices; the figure the close checks, so it and the filed page state one figure. `basis`
    says the figure is price-table dollars and whether it is complete or a lower bound."""
    table, error = run_state.price_table(root)
    if error:
        return {"usd": None, "reason": f"the price table cannot be read: {error}", "basis": None}
    usd = {"table": table, "error": error, "today": today or datetime.now(timezone.utc).date(),
           "lane_dollars_rule": True, "unmeasured_reach_rule": True, "mixed_dollars_rule": True,
           "harness": _run_harness(state, run_tokens)}
    _tokens, agents = _run_tokens_actual(state, run_tokens, True)
    delegated = None
    if agents:
        readers = run_state.subagent_readers(run_tokens)
        held = {**state, run_state.DELEGATED: _priceable(
            _added_delegated(state, run_tokens), usd, bool(run_tokens.get("includes_subagents")))}
        delegated = {**run_state.delegated_split(held, readers),
                     run_state.BY_HARNESS: _delegated_parts(held, readers)}
    got = _run_usd(run_tokens, usd, delegated)
    gone = got.get("unpriced") or (delegated or {}).get("unpriced")
    whole = ("partial, a lower bound: a model or total is left unpriced or under-priced"
             if gone or (got.get("lower_bound") and not run_tokens.get("floor")) else
             f"partial, a lower bound: {run_tokens['floor']}".replace(";", ",")
             if got.get("lower_bound") else "complete")
    return {"usd": got["usd"], "reason": got["reason"], "basis": f"price-table dollars, {whole}"}


def _dollars_over_points(rows: list[dict]) -> tuple[str, str] | None:
    """`(dollars, dollars per point)` as the Estimates `rows` state them, or None when either row
    is missing or not a figure. Reads the rows a page holds, so a page and the cost line under
    its verdict cannot state two figures."""
    got = {}
    for measure in DOLLAR_ROWS:
        row = next((r for r in rows if (r.get("est_measure") or {}).get("value") == measure),
                   None)
        value = ((row or {}).get("est_actual") or {}).get("value")
        if not value or value in (NOT_MEASURED, UNMEASURED):
            return None
        got[measure] = str(value)
    return got["Dollar cost"], got["Dollars per point"]


def _dollars_partial(rows: list[dict]) -> bool:
    """Are a page's dollars partial? True where its Estimates `rows`' Dollar cost or Dollars per
    point basis names a lower bound or a total left unpriced. The one rule the cost line and
    the dollars baseline both read."""
    said = " ".join(str(((r.get("est_basis") or {}).get("value")) or "") for r in rows
                    if (r.get("est_measure") or {}).get("value") in DOLLAR_ROWS)
    return "a lower bound" in said or "not priced" in said


def _dollars_basis(rows: list[dict]) -> str:
    """On what basis a page's Estimates `rows` price their dollars and whether those are
    complete (`_dollars_partial`)."""
    whole = ("partial, a lower bound: a model or total is left unpriced or under-priced"
             if _dollars_partial(rows) else "complete")
    return f"price-table dollars, {whole}"


def _cost_line(root, run_id: str | None, before: str, estimates: dict, state_rel: str,
               basis_rule: bool = False) -> dict:
    """US1396. The one-line Cost figure under the Goal's verdict: this run's dollars and dollars
    per point as its Estimates state them, beside the latest earlier signed run's, read from
    that page's own Dollar cost and Dollars per point rows (`_baseline_pages`, the look-back the
    Review yield uses, bounded by `before`). NOT MEASURED, with the reason, where the Estimates
    state no dollars; the earlier run is named as absent where no signed page states them.
    Under `basis_rule` (`DOLLAR_BASIS_RULE`) each run's figures carry `_dollars_basis`, and the
    earlier run's say when its page was filed on another cost basis than the current one."""
    own = _dollars_over_points(estimates.get("rows") or [])
    if own is None:
        return unmeasured("cost_line", state_rel,
                          "this page's Estimates state no Dollar cost and Dollars per point")
    head = f"{own[0]}, {own[1]} per point"
    if basis_rule:
        head += f" ({_dollars_basis(estimates.get('rows') or [])})"
    earlier = _baseline_pages(root, run_id, before)
    prev = _dollars_over_points([
        {"est_measure": {"value": m}, "est_actual": (page_estimate_row(earlier[-1], m) or ({},))[0]}
        for m in DOLLAR_ROWS]) if earlier else None
    if earlier and prev:
        last = earlier[-1]
        text = f"{head}; previous signed run {last.get('run_id')}: {prev[0]}, {prev[1]} per point"
        if basis_rule:
            rows = _section_of(last, "estimates").get("rows") or []
            other = set(page_cost_marks(last)) != set(CURRENT_COST_MARKS)
            text += (f" ({_dollars_basis(rows)}"
                     + ("; filed on another cost basis than this page's" if other else "") + ")")
        source = f"{REPORTS_REL}/{last.get('report_id')}.json"
    else:
        text, source = f"{head}; no earlier signed run states its dollars", state_rel
    return fig("cost_line", text, source)


def _yield_bug_counts(judged: list[dict], filed: list[str] | None, vrel: str,
                      state_rel: str) -> dict:
    """The three `YIELD_BUGS_FIGURES` over `judged`. The bugs are the `BG` ids among `filed`,
    the findings the run raised (`_open_findings`), counted whatever their status, so a bug
    fixed in the run still counts and a change request never does; per unit, to two places. The
    gaps are the `[gap]` findings in every counted verdict row of a judged unit, APPROVE or
    REJECT, each finding once (`critic.parse_findings`). With no judged unit each reads NOT
    MEASURED, as does the bug pair where the run records no start time."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    if not judged:
        why = "no unit was judged by the delivery review in the run"
        return {k: unmeasured(k, vrel, why) for k in YIELD_BUGS_FIGURES}
    gaps = sum(1 for u in judged for issues in u["issues"] or []
               for f in critic.parse_findings(issues) if f.get("kind") == critic.KIND_GAP)
    out = {"yield_gaps_recorded": fig("yield_gaps_recorded", gaps, vrel)}
    if filed is None:
        why = "the run records no start time, so no bug can be placed in it"
        out.update({k: unmeasured(k, state_rel, why)
                    for k in ("yield_bugs_filed", "yield_bugs_per_unit")})
        return out
    bugs = sum(1 for uid in filed if sdlc_md.norm_id(uid).startswith("BG"))
    out["yield_bugs_filed"] = fig("yield_bugs_filed", bugs, state_rel)
    out["yield_bugs_per_unit"] = fig("yield_bugs_per_unit", f"{bugs / len(judged):.2f}",
                                     state_rel)
    return out


def _yield_counts(judged: list[dict], vrel: str) -> dict:
    """The yield figures over `judged`, the units with one or more counted verdict rows."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    n = len(judged)
    rejects = [(u["id"], _yield_kinds(issues)) for u in judged
               for verdict, issues in zip(u["verdicts"] or [], u["issues"] or [])
               if verdict == critic.REJECT]
    caught = {uid for uid, kinds in rejects if YIELD_REGRESSION in kinds}
    got = {"yield_units": n,
           "yield_rounds_per_unit": f"{sum(u['rounds'] for u in judged) / n:.2f}",
           "yield_rejections": len(rejects),
           **{f"yield_rejections_{kind}": sum(1 for _u, k in rejects if kind in k)
              for kind in (YIELD_REGRESSION, YIELD_NEW, YIELD_GAP)},
           "yield_regressions_caught": len(caught),
           "yield_regressions_per_hundred": f"{100 * len(caught) / n:.1f}"}
    return {k: fig(k, v, vrel) for k, v in got.items()}


def page_cost_marks(rep: dict) -> tuple[str, ...]:
    """The cost rule marks a filed page carries at their stated values (`COST_BASIS_MARKS`), in
    that order; empty for a page filed before any of them."""
    return tuple(k for k, stated in COST_BASIS_MARKS if rep.get(k) == stated)


def basis_mark(marks: tuple[str, ...], above: tuple[str, ...] | None) -> str:
    """The Review yield Basis cell (US1399). A page with no cost rule mark is `UNRECORDED_BASIS`,
    never assumed to match its neighbour; a row whose marks differ from the row above (`above`,
    None for the first row) names the marks added and dropped; a row on the same basis, or with
    no row above it, carries `NO_BASIS_CHANGE`."""
    if not marks:
        return UNRECORDED_BASIS
    if above is None or set(above) == set(marks):
        return NO_BASIS_CHANGE
    added = [m for m in marks if m not in above]
    dropped = [m for m in above if m not in marks]
    parts = ([f"added {', '.join(added)}"] if added else []) + (
        [f"dropped {', '.join(dropped)}"] if dropped else [])
    return ("basis changed" + ("" if above else " from an unrecorded basis") + ": "
            + "; ".join(parts))


def _yield_cost_row(run: str, report: str, signed: str, figure: dict, qualifiers: str,
                    named: str, basis: str | None = None) -> dict:
    """One dollars row. `named` is the Source cell: a filed page's path, or for this run a fixed
    phrase, since the run record's path moves when the run is archived and the cell is in the
    digest. `basis` is the `yield_basis` cell, left out of a row on a page without
    `TREND_BASIS_RULE`."""
    source = figure["source"]
    return {"yield_run": fig("yield_run", run, source),
            "yield_report": fig("yield_report", report, source),
            "yield_signed": fig("yield_signed", signed, source),
            **({"yield_basis": fig("yield_basis", basis, source)} if basis is not None else {}),
            "yield_usd_per_point": figure,
            "yield_qualifiers": fig("yield_qualifiers", qualifiers, source),
            "yield_source": fig("yield_source", named, source)}


def _review_yield_section(root: Path, run_id: str | None, state_rel: str, ledger: list[dict],
                          estimates: dict, before: str, basis_rule: bool = False,
                          own_marks: tuple[str, ...] = (),
                          bugs_window: tuple | None = None) -> dict:
    """What the run's review spend bought. Over the units the delivery review judged in the run
    (a unit with one or more verdict rows counted, as the Delivered table counts them): verdict
    rows per unit, one per seat per round, to two places; the REJECT rows, and those naming each
    kind `_yield_kinds` reads, a row naming two counted under both; the units with a REJECT
    naming a regression, each once, and that over the judged units times one hundred, to one
    place. With no row counted, or no ledger, each of those reads NOT MEASURED, never 0. Beside
    them, the earlier runs' dollars per point from `dollars_per_point_baseline` and this run's
    as its Estimates state it, each with the qualifiers its page filed with the figure. Under
    `basis_rule` (`TREND_BASIS_RULE`) each row also carries `basis_mark`: this page's cost rule
    marks are `own_marks`, an earlier page's are its own (`page_cost_marks`). Under
    `bugs_window`, `(state, start, end)` (`YIELD_BUGS_RULE`), the section also states the bugs
    the run filed per judged unit and the gaps recorded (`_yield_bug_counts`)."""
    import critic  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    vrel = _rel(root, critic.verdicts_path(root, "delivery"))
    judged = [u for u in ledger if u["rounds"]]
    figures = {"yield_ledger": fig("yield_ledger", vrel, vrel)}
    if judged:
        figures.update(_yield_counts(judged, vrel))
    else:
        why = (_YIELD_NO_ROWS if any(u["rounds"] is not None for u in ledger)
               else f"no verdict ledger at {vrel}")
        figures.update({k: unmeasured(k, vrel, why) for k in YIELD_FIGURES})
    if bugs_window is not None:
        bstate, bstart, bend = bugs_window
        filed = _open_findings(root, {"started_at": bstart, "ended_at": bend,
                                      "run_id": bstate.get("run_id")}, at_the_close=True)[0]
        figures.update(_yield_bug_counts(judged, filed, vrel, state_rel))
    earlier = dollars_per_point_baseline(root, run_id, before)
    found = ("" if len(earlier) == YIELD_COST_RUNS else
             "; none was found" if not earlier else
             f"; only {len(earlier)} {'was' if len(earlier) == 1 else 'were'} found")
    figures["yield_cost_basis"] = fig(
        "yield_cost_basis", f"the {YIELD_COST_RUNS} most recent runs signed before this page "
                            f"was generated whose latest such page states a dollars per point, "
                            f"the run's own pages left out{found}", REPORTS_REL)
    marks = [e["marks"] for e in earlier]
    rows = [_yield_cost_row(e["run_id"], e["report_id"], e["signed_at"][:10],
                            {**e["figure"], "key": "yield_usd_per_point",
                             "source": f"{REPORTS_REL}/{e['report_id']}.json"},
                            e["qualifiers"], f"{REPORTS_REL}/{e['report_id']}.json",
                            basis_mark(m, marks[i - 1] if i else None) if basis_rule else None)
            for i, (e, m) in enumerate(zip(earlier, marks))]
    own = next(((r["est_actual"], r.get("est_basis") or {}) for r in estimates.get("rows") or []
                if (r.get("est_measure") or {}).get("value") == "Dollars per point"), None)
    figure = (dict(own[0]) if own else unmeasured(
        "yield_usd_per_point", state_rel, "this page's Estimates state no Dollars per point"))
    figure["key"] = "yield_usd_per_point"
    rows.append(_yield_cost_row("this run", "this page", "not signed", figure,
                                _dollar_qualifiers((own[1] if own else {}).get("value")),
                                "this page's Estimates",
                                basis_mark(own_marks, marks[-1] if marks else None)
                                if basis_rule else None))
    return _section("review_yield", "Review yield", figures, rows)


def release_rate(root, until: str | None) -> dict:
    """The release change failure rate over the 90 days ending on `until` (`YYYY-MM-DD`, today
    when None) with the 14-day settling period, as `escape.failure_rate` derives it, the one
    calculation `escape.py failure-rate` prints, with `source` naming the release record file.
    A record file the function refuses is not raised: the rate reads not measured, the refusal,
    which names the line, as its reason."""
    import escape  # noqa: PLC0415 - deferred sibling: the one calculation of the rate
    import release_cut  # noqa: PLC0415 - deferred sibling: the writer of the record file
    try:
        got = escape.failure_rate(root, until=until)
    except escape.RateRefused as exc:
        got = {"rate_percent": None,
               "not_measured": f"{exc}; nothing is counted until the record file is corrected, "
                               f"and a close files its page regardless"}
    return {**got, "source": release_cut.RELEASES_REL}


def _cfr_window(got: dict) -> str:
    return (f"{got['since']} to {got['until']} (both days included), {got['settle_days']}-day "
            f"settling period")


def _cfr_rate(got: dict) -> str:
    """The measured rate with its basis, as `25% (1 of 4 releases) over <window>, pending:
    none`."""
    return (f"{got['rate_percent']}% ({len(got['failed'])} of {len(got['counted'])} releases) "
            f"over {_cfr_window(got)}, pending: {', '.join(got['pending']) or 'none'}")


def _cfr_reason(got: dict) -> str:
    """Why the rate is not measured: the command's reason and the window it read, or a refusal
    alone, which read no window."""
    return (f"{got['not_measured']}; window {_cfr_window(got)}" if "since" in got
            else got["not_measured"])


def _cfr_release(got: dict, version: str) -> str:
    """A counted release with the incident issues and escaped bugs that failed it, in the
    words `escape.py failure-rate` prints a failed release in."""
    import escape  # noqa: PLC0415 - deferred sibling: the command's own phrasing
    hit = next((f for f in got["failed"] if f["release"] == version), None)
    if hit is None:
        return version
    plural = escape._plural  # noqa: SLF001 - the command's own phrasing, not a copy
    return f"{version} ({plural('incident', hit['incidents'])}; {plural('bug', hit['bugs'])})"


def release_rate_words(got: dict) -> str:
    """`release_rate`'s figure as one clause: the rate with its basis and the releases counted,
    or why it is not measured. `retro.py seats` states it."""
    if got["rate_percent"] is None:
        return f"not measured: {_cfr_reason(got)}"
    counted = ", ".join(_cfr_release(got, v) for v in got["counted"])
    return f"{_cfr_rate(got)}; counted: {counted}"


def _release_cfr_section(root: Path, end, replay: dict | None) -> dict:
    """The release change failure rate over the 90 days ending on the page's window end
    (`release_rate`): the rate with its window, settling period and pending releases, and a row
    per release counted naming the incident issues and escaped bugs that failed it, each figure
    citing the release record file. NOT MEASURED with the command's reason and the window when
    nothing is measured, or with the refusal when the record file cannot be read, never 0%. The
    records and the incident issues move after the run, so a re-derivation hands in the section
    the page was filed with (`replay`), returned as filed and never re-read."""
    if replay is not None:
        return replay
    got = release_rate(root, end.date().isoformat())
    src, title = got["source"], "Release change failure rate"
    if got["rate_percent"] is None:
        return _section("release_cfr", title, not_measured=unmeasured(
            "release_cfr", src, _cfr_reason(got)))
    return _section("release_cfr", title, {"cfr_rate": fig("cfr_rate", _cfr_rate(got), src)},
                    [{"cfr_release": fig("cfr_release", _cfr_release(got, v), src)}
                     for v in got["counted"]])


def _calibration_section(state: dict, state_rel: str) -> dict:
    """The rates the plan was estimated from, and where each came from."""
    rates = (state.get("plan_snapshot") or {}).get("rates") or {}
    figures = {}
    for key, name in (("tokens_per_point", "cal_tokens"), ("minutes_per_point", "cal_minutes")):
        rate = rates.get(key) if isinstance(rates.get(key), dict) else {}
        figures[f"{name}_per_point"] = (
            fig(f"{name}_per_point", rate["value"], state_rel) if _num(rate.get("value")) else
            unmeasured(f"{name}_per_point", state_rel, "the plan snapshot records no rate"))
        figures[f"{name}_source"] = fig(f"{name}_source",
                                        str(rate.get("source") or "none recorded"), state_rel)
    return _section("calibration", "Calibration", figures)


def _rulings_section(state: dict, state_rel: str) -> dict:
    """How many questions a persona seat settled, and how many reached the operator."""
    recs = state.get("rulings")
    if not isinstance(recs, list):
        return _section("rulings", "Rulings", not_measured=unmeasured(
            "rulings", state_rel, "the run records no rulings"))
    recs = [r for r in recs if isinstance(r, dict)]
    return _section("rulings", "Rulings", {
        "persona_rulings": fig("persona_rulings",
                               sum(1 for r in recs if r.get("by") == "persona"), state_rel),
        "cited_rulings": fig("cited_rulings",
                             sum(1 for r in recs if r.get("kind") == "cited"), state_rel),
        "operator_rulings": fig("operator_rulings",
                                sum(1 for r in recs if r.get("by") == "operator"), state_rel)})


def _dora_section(root: Path, start, end, runs: list[dict], ci_source: str,
                  restore_rule: bool = True, cancelled_rule: bool = True) -> dict:
    rows = _dora_rows(root, start, end, runs, ci_source, restore_rule, cancelled_rule)
    if all(r["dora_value"]["value"] == NOT_MEASURED for r in rows):
        return _section("dora", "DORA", not_measured=unmeasured(
            "dora", ci_source,
            f"{_NO_FORGE} and no commit on main inside the run window"))
    return _section("dora", "DORA", rows=rows)


def _iso(moment) -> str | None:
    return moment.isoformat().replace("+00:00", "Z") if moment else None


#: The envelope mark of a page derived from its run record through `run_state.portable`, the
#: projection the tracked record is filed through, so the page names a session outside the
#: repository (an uncovered one, in the cost section) exactly as the tracked record does. A page
#: filed before records were tracked carries no mark and is re-derived from the record as it
#: stands, so every figure reads as it was signed. An envelope field, never a figure.
PORTABLE_PATHS = "record_paths"

#: The evidence annex version a page is filed under, as `reference-evidence-schema.md`'s masthead
#: states it, stamped on the envelope as `run_state.EVIDENCE_SCHEMA`. A page filed before the
#: stamp carries none and is re-derived without one. An envelope field, never a figure.
EVIDENCE_SCHEMA_VERSION = "1.15"

#: The envelope mark of a page whose tokens ratio is withheld unless every delivered unit's
#: delegated spend was supplied (`_tokens_ratio_withheld`). A page filed before the rule carries
#: no mark and re-derives its ratio as it was signed. An envelope field, never a figure.
TOKEN_RATIO_RULE = "token_ratio"
TOKEN_RATIO_EVERY_UNIT = "every-delivered-unit-delegated"

#: The envelope mark of a page whose time to restore pairs a failure with the next success in
#: creation order (`_restore_incidents`). A page filed before it re-derives as signed.
RESTORE_RULE = "restore_pairing"
RESTORE_NEXT_SUCCESS = "next-success-after-failure"

#: The envelope mark of a page that reads a carry discharged inside the run as delivered
#: (`_discharged_carry`, BG0890). A page filed before it re-derives as signed.
DISCHARGE_RULE = "discharged_carry"
DISCHARGE_DELIVERED = "delivered"

#: The envelope mark of a page whose open findings leave out the batch units it states as
#: delivered (`_known_issues_section`, `delivered_batch`). A page filed before it re-derives as
#: signed.
FINDINGS_RULE = "findings_scan"
FINDINGS_BATCH_EXCLUDED = "delivered-batch-units-excluded"

#: The envelope mark of a page whose Known issues rows name where each is handed over to, the
#: next run or the backlog for a Low finding, and list the Low ones last (`_known_issues_section`).
#: A page filed before it re-derives as signed.
HANDOVER_RULE = "handover_split"
HANDOVER_LOW_TO_BACKLOG = "low-to-backlog"

#: The envelope mark of a page whose Minutes ratio compares the units' measured minutes with
#: their forecast and states the wall-clock span on its own line (`_estimates_section`).
#: A page filed before it re-derives as signed.
MINUTES_RULE = "minutes_ratio"
MINUTES_MEASURED = "measured-unit-minutes"

#: The envelope mark of a page whose token actual counts the delegated totals over a meter that
#: read 0 (`_run_tokens_actual`). A page filed before it re-derives as signed.
DELEGATED_RULE = "delegated_tokens"
DELEGATED_OVER_ZERO_METER = "counted-over-a-zero-meter"

#: The envelope mark of a page whose Estimates lead the token rows with the run's priced cost
#: (`_priced_row`, D0390). A page filed before it re-derives as signed.
PRICED_RULE = "token_headline"
PRICED_HEADLINE = "priced-input-equivalent"

#: The envelope mark of a page whose Estimates state the run's priced cost per delivered point
#: and whose unit rows carry their agents' priced cost (`_estimates_section`). A page filed
#: before it re-derives as signed.
PRICED_UNIT_RULE = "priced_units"
PRICED_PER_POINT = "unit-priced-and-per-point"

#: The envelope mark of a page whose Estimates state the run's estimated US dollars, its
#: dollars per point and its premium requests, whose unit rows carry their dollars, and whose
#: cost carries the spend by role (`_usd_rows`, `_cost_roles_section`). The page carries the
#: price table it was priced with (`PRICE_TABLE`), so a signed page's re-derivation prices with
#: it (`_page_readings`). A page filed before the rule re-derives as signed.
USD_RULE = "usd_cost"
USD_PER_MODEL = "per-model-dollars-and-roles"
PRICE_TABLE = "price_table"

#: The envelope mark of a page whose price table is in its digest (`digest_entries`) and is
#: replayed on every re-derivation, unsigned as well as signed (`revalidate`), so a revision of
#: the table between the close and the signature re-prices nothing and an edit to the table on
#: disk is named. A page filed before it re-derives as signed: an unsigned one at the table in
#: force.
TABLE_RULE = "price_table_rule"
TABLE_REPLAYED = "replayed-and-digested"

#: The envelope mark of a page whose Premium requests row states their estimated dollars at the
#: price table's per-request price (`_premium_basis`), whose price table carries that price
#: (`_table_record`) so a re-derivation replays it, and which never sums them into the Dollar
#: cost row. A page filed before it re-derives with the count alone.
PREMIUM_USD_RULE = "premium_usd"
PREMIUM_PRICED = "per-request-dollars"

#: US1000. The envelope mark of a page whose cost section lists each model its Dollar cost row
#: priced, with that model's five prices, effective date and source read from the page's own
#: price table (`_prices_section`), and whose Dollar cost row adds the delegated totals read
#: from an agent's transcript where the Tokens row adds them, naming a supplied total it cannot
#: price (`_run_usd`, `_delegated_reach`). A page filed before it re-derives as it was filed.
#: Over a meter whose readings hold the subagents that row prices the lane runs alone, under
#: `LANE_DOLLARS_RULE` below; a lane total with no split, and a lane run of a request-billed
#: harness that `_priceable` strips, are named unpriced with their token count.
PRICES_RULE = "usd_prices"
PRICES_STATED = "per-model-prices-and-delegated-dollars"
#: The envelope mark of a page whose Dollar cost row, over a meter whose readings hold the
#: subagents, also prices the lane runs the Tokens row adds (a request-billed lane run, which
#: `_priceable` strips, is named unpriced), and whose reach clause words an unpriced total as
#: one with no token price (`_delegated_reach`). A page filed before it re-derives with the
#: lane runs left out of the dollars and the reach worded as it was.
LANE_DOLLARS_RULE = "lane_run_dollars"
LANE_DOLLARS_STATED = "lane-runs-priced-or-named"
#: The envelope mark of a page whose Dollar cost row prices a run that more than one harness
#: read part by part, each harness's part at that harness's own prices (`_run_usd`,
#: `run_state.usd(by_harness=...)`). A page filed before it re-derives pricing the run's merged
#: split as it was filed.
MIXED_DOLLARS_RULE = "mixed_harness_dollars"
MIXED_DOLLARS_STATED = "each-harness-at-its-own-prices"
#: The envelope mark of a page whose Dollar cost row, when it is NOT MEASURED, still names the
#: supplied delegated totals it leaves unpriced with their token count (`_delegated_reach`), so
#: a lane run of a request-billed harness is named beside a row that prices nothing. A page
#: filed before it re-derives with no reach clause on a row that is NOT MEASURED.
UNMEASURED_REACH_RULE = "unmeasured_dollar_reach"
UNMEASURED_REACH_STATED = "unpriced-delegated-named-when-not-measured"
#: Where a price row's figures come from: the shipped table with the project's `pricing` block
#: laid over it, as the page's own `PRICE_TABLE` carries them from the close.
PRICES_SOURCE = ("sdlc-studio/.config.yaml, "
                 ".claude/skills/sdlc-studio/templates/model-prices.json")
#: US1145. Under `PREMIUM_USD_RULE` the page's price table also carries the project's Copilot
#: billing basis (`prices.COPILOT_BILLING`) and, under this key, the ids that basis leaves
#: unpriced, so a re-derivation bills the run on the basis it was filed on. A table filed
#: without the basis replays as it was filed: every model it lists priced, and the premium
#: requests priced at the request price.
BILLED_BY_REQUEST = "billed_by_request"

#: The envelope mark of a page whose dollars price a Copilot reading by the harness that read
#: it (`prices.for_harness`), so a request-billed plan's Copilot reading prices no model's
#: tokens whichever block holds its id. A page filed before it re-derives pricing each model by
#: the block that holds its id.
HARNESS_BILLING_RULE = "harness_billing"
HARNESS_BILLED = "priced-by-reading-harness"

#: The envelope mark of a page whose Priced cost, Priced per point, Dollar cost, Dollars per
#: point and Wall-clock span rows state the plan snapshot's forecast and actual over forecast,
#: or `not forecast: <reason>`, with `FORECAST_NOTE` beside them (`_state_cost_forecasts`). A
#: page filed before it re-derives with each row's literal `not forecast` and `no ratio`.
COST_FORECAST_RULE = "cost_forecast"
COST_FORECAST_STATED = "forecast-actual-ratio"
FORECAST_NOTE = ("forecasts are descriptive: each is the plan's points times a rate measured "
                 "from earlier runs, and no ratio refuses or warns")

#: US1396. The envelope mark of a page whose Estimates put the Dollar cost and Dollars per point
#: rows before the Priced cost row, call the weighted figure a fixed-weight comparison unit and
#: no longer the run's cost, and whose Goal section carries the run's `cost_line` under the
#: verdict (`_cost_line`, only where `USD_RULE` states dollars). A page filed before it re-derives with the rows in their order and
#: the Priced cost row's basis as it was signed, and no cost line.
COST_LEAD_RULE = "dollar_cost_lead"
COST_LEAD_STATED = "dollars-lead-weighted-is-comparison"
#: US1399. The envelope mark of a page whose Review yield rows carry a Basis cell: the cost rule
#: marks of an earlier page that differ from the row above, or that its page never carried.
TREND_BASIS_RULE = "trend_basis"
TREND_BASIS_STATED = "marks-where-the-cost-basis-changed"
#: The cost rule marks, at the values a page states them, a row's basis is read from.
COST_BASIS_MARKS = ((USD_RULE, USD_PER_MODEL),
                    (LANE_DOLLARS_RULE, LANE_DOLLARS_STATED),
                    (MIXED_DOLLARS_RULE, MIXED_DOLLARS_STATED),
                    (COST_LEAD_RULE, COST_LEAD_STATED))
#: The marks a page filed under the current cost basis carries: the dollars baseline counts
#: only such pages (`dollar_cost_baseline`).
CURRENT_COST_MARKS = tuple(k for k, _stated in COST_BASIS_MARKS)
#: The envelope mark of a page whose cost line under the verdict says, for each run's dollars,
#: that they are price-table dollars and whether they are complete (`_dollars_basis`). A page
#: filed before it re-derives its cost line as it was signed. Not a cost basis mark: it changes
#: how a figure is described, not how it is priced.
DOLLAR_BASIS_RULE = "dollar_basis"
DOLLAR_BASIS_STATED = "every-dollar-figure-names-its-basis"
NO_BASIS_CHANGE = "-"
UNRECORDED_BASIS = "unrecorded basis: filed before any cost rule mark, figure as filed"
#: The Estimates measures the cost line and the lead rule move or read.
DOLLAR_ROWS = ("Dollar cost", "Dollars per point")
#: What a page under `COST_LEAD_RULE` shows for the Priced cost row's measure, which keeps its
#: value `Priced cost` as the key other tools look the row up by (`_cell` shows this instead).
PRICED_SHOWN = "Priced (comparison unit)"

#: The envelope mark of a page whose cost section states the effort each unit's builder and
#: reviewer were dispatched at (`_dispatch_effort`), read from the plan the run record names. A
#: page filed before it re-derives without those figures.
EFFORT_RULE = "dispatch_effort"
EFFORT_STATED = "per-role-from-plan"

#: The envelope mark of a page whose unit minutes are its agents' supplied minutes when any
#: agent supplied them, not only when every agent did (`_unit_ledger`). A page filed before it
#: re-derives as signed.
AGENT_MINUTES_RULE = "agent_minutes"
AGENT_MINUTES_ANY = "any-agent-supplied"

#: The envelope mark of a page whose unit rows print each id as its file spells it
#: (`_unit_ledger`). A page filed before it re-derives with the comparison key, which has no
#: dash for a schema v3 id, so its fingerprint still matches.
UNIT_ID_RULE = "unit_id_spelling"
UNIT_ID_AS_FILED = "as-the-file-spells-it"

#: The envelope mark of a page whose priced note, unpriced-unit remedy and Cost by role reason
#: are worded for the harness that metered the run (`_unclaudelike`). A page filed before it
#: re-derives with the Claude wording, as it was filed.
HARNESS_RULE = "harness_wording"
HARNESS_WORDED = "per-metering-harness"

#: The envelope mark of a page whose Cost section states `harnesses`, the harnesses the run's
#: meter read (`_harnesses_read`). A page filed before it re-derives without the figure.
HARNESSES_RULE = "harnesses_read"
HARNESSES_STATED = "meter-harnesses-recorded"

#: The envelope mark of a page whose DORA figures count only a run that concluded failure or
#: timed out as a failed deployment (`_dora_rows`). A page filed before it re-derives as signed.
CANCELLED_RULE = "dora_failures"
CANCELLED_NOT_FAILED = "failure-or-timed-out-only"

#: The envelope mark of a page whose token coverage line names each session and its share when
#: the run's stamps name more than one (`_cost_section`). A page filed before it re-derives
#: without them.
SESSION_SHARES_RULE = "session_shares"
SESSION_SHARES_STATED = "each-session-and-its-share"

#: The envelope bound of a re-closed page's open findings, waivers and DORA, carried only when it
#: differs from `window_end`: a re-close keeps the first close's window for the cost figures, but
#: a finding filed since is still open and the close's checklist still asks for its ruling.
FINDINGS_END = "findings_window_end"


def build_report(root, retro_id: str, as_of: str | None = None,
                 window_end: str | None = None, run_id: str | None = None,
                 filed: dict | None = None, portable: bool = True,
                 record: dict | None = None, ratio_rule: bool = True,
                 restore_rule: bool = True, discharge_rule: bool = True,
                 findings_rule: bool = True, minutes_rule: bool = True,
                 handover_rule: bool = True,
                 delegated_rule: bool = True, agent_minutes_rule: bool = True,
                 cancelled_rule: bool = True, findings_end: str | None = None,
                 priced_rule: bool = True, priced_unit_rule: bool = True,
                 usd_rule: bool = True, table_rule: bool = True,
                 filed_prices: dict | None = None, premium_usd_rule: bool = True,
                 harness_billing_rule: bool = True, lane_dollars_rule: bool = True,
                 mixed_dollars_rule: bool = True, unmeasured_reach_rule: bool = True,
                 prices_rule: bool = True, stamp_rule: bool = True,
                 evidence_schema: str | None = None,
                 cost_forecast_rule: bool = True, effort_rule: bool = True,
                 filed_effort: dict | None = None, cache_trend_rule: bool = True,
                 cache_writes_rule: bool = True, solution_review_rule: bool = True,
                 reviewer_family_rule: bool = True,
                 release_cfr_rule: bool = True, filed_release_cfr: dict | None = None,
                 filed_reviewer_family: dict | None = None,
                 review_yield_rule: bool = True, roles_models_rule: bool = True,
                 unit_id_rule: bool = True, harness_rule: bool = True,
                 origin_rule: bool = True, reject_rule: bool = True,
                 built_checklist: dict | None = None, cost_lead_rule: bool = True,
                 trend_basis_rule: bool = True, yield_bugs_rule: bool = True,
                 dollar_basis_rule: bool = True, harnesses_rule: bool = True,
                 session_shares_rule: bool = True) -> dict:
    """The report of record for `retro_id`'s run: every figure derived, every figure sourced.

    Read-only. Raises `ReportError` when the run cannot be reported honestly - no sprint goal
    recorded, no run record, a figure whose deriver produced no source. `run_id` names an
    archived run to re-derive; unset, the live run is reported.

    THE WINDOW IS CLOSED AND CARRIED. `ended_at` is None until the seal and written by it, so
    an open run is bounded at the page's generation time, and the resolved end is recorded on
    the report and replayed on every re-derivation - otherwise signing would widen the window,
    move the figures and invalidate the page it had just signed. `filed` is the signed page as
    its signing commit holds it: its readings of sources that move after the run are replayed,
    never re-read (`_page_readings`). `portable` reads the run record through
    `run_state.portable` and marks the page so (`PORTABLE_PATHS`); a re-derivation passes what
    the page it re-derives carries. `record` is `_run_state_for`'s. `ratio_rule` withholds the
    tokens ratio over a partial delegated actual and marks the page so (`TOKEN_RATIO_RULE`), and
    `restore_rule` pairs time to restore in time order (`RESTORE_RULE`), and `discharge_rule`
    reads a discharged carry as delivered (`DISCHARGE_RULE`), and `findings_rule` leaves the
    batch's own units out of the open findings (`FINDINGS_RULE`), and `minutes_rule` compares
    measured minutes with the forecast (`MINUTES_RULE`), and `delegated_rule` counts the
    delegated totals over a meter that read 0 (`DELEGATED_RULE`), and `agent_minutes_rule` reads
    a unit's supplied agent minutes when any agent supplied them (`AGENT_MINUTES_RULE`), and
    `cancelled_rule` reads a cancelled or skipped CI run as no failed deployment
    (`CANCELLED_RULE`), and `priced_rule` leads the token rows with the priced cost
    (`PRICED_RULE`), and `priced_unit_rule` adds the priced cost per delivered point and each
    unit's agents' priced cost (`PRICED_UNIT_RULE`), and `usd_rule` states the dollars, the
    premium requests and the spend by role (`USD_RULE`), priced from the table a signed page
    carries (`PRICE_TABLE`) and stale-checked on the window's end, and `prices_rule` lists each
    priced model's prices from that table and prices the delegated totals the Tokens row adds
    (`PRICES_RULE`); a re-derivation passes what the page carries. `findings_end` bounds the
    open findings, waivers and DORA when a re-close moves them past `window_end` (`FINDINGS_END`).
    `stamp_rule` stamps the evidence annex version, `evidence_schema` where a re-derivation
    replays the page's own and `EVIDENCE_SCHEMA_VERSION` otherwise. `effort_rule` states the
    effort each role was dispatched at in the cost section (`EFFORT_RULE`), replaying a signed
    page's figures, else `filed_effort`, an unsigned page's own handed in by `revalidate`.
    `origin_rule` counts the run's filed bugs by origin in the Known issues section
    (`filed_by_origin`), replaying a signed page's own count; a re-derivation passes it only for
    a page that carries the figure. `reject_rule` notes in the Delivered table each delivered
    unit a seat's last verdict rejected (`MOVED_ON_REJECT`); a re-derivation passes it only for a
    page whose table carries the note.
    `cache_trend_rule` sets each role's cache-read share against earlier signed runs in its
    own section after Cost by role; a re-derivation passes whether the page carries it.
    `cache_writes_rule` states each role's cache-write split in its own section after those
    two. It is True for a first derivation, and a re-derivation passes whether the filed page
    carries the section, so a page filed before it re-derives without it. `release_cfr_rule`
    states the release change failure rate after DORA, and a re-derivation passes whether the
    page carries it: a signed page's section is replayed, else `filed_release_cfr`, an unsigned
    page's own handed in by `revalidate`, and neither is read afresh.
    `roles_models_rule` states the `roles_models` figure in Cost by role, and a re-derivation
    passes whether the filed page's `cost_roles` section carries it.
    `reviewer_family_rule` adds the Reviews by model family section after the Review yield
    (`_reviewer_family_section`); a re-derivation passes whether the page carries it, and a
    signed page's escapes and high-risk figures are replayed, else `filed_reviewer_family`.
    `solution_review_rule` sets the units that took a solution review beside those that took
    none, after Calibration; a re-derivation passes whether the page carries it too.
    `yield_bugs_rule` adds the bugs filed per judged unit and the gaps recorded to the Review
    yield (`YIELD_BUGS_RULE`); a re-derivation passes whether the page carries the mark.
    `trend_basis_rule` marks the Review yield rows whose cost rule marks changed
    (`TREND_BASIS_RULE`). `cost_lead_rule` leads the Estimates with the dollars and puts the cost line under the
    verdict (`COST_LEAD_RULE`); a re-derivation passes whether the page carries the mark.
    `review_yield_rule` states what the run's review bought, after Solution review
    (`_review_yield_section`); a re-derivation passes whether the page carries it, so a page
    filed before it re-derives without it. `built_checklist` is a checklist the caller already
    derived for this run: the waivers section reads the waivers behind its WAIVED rows from it
    rather than making a second live pass, and a filed page's re-derivation never reads one.
    """
    root = Path(root)
    state, read_rel = _run_state_for(root, run_id, record)
    # Figures cite `_cited_record`'s path: the tracked record, not the live `.local` one read.
    state_rel = _cited_record(root, state, read_rel)
    if portable:
        state = run_state.portable(run_state.one_source_per_session(state), root)
    generated_at = as_of or sdlc_md.now_iso8601()
    start = _at(state.get("started_at"))
    end = (_at(window_end) if window_end else
           (_at(state.get("ended_at")) or _at(generated_at)))
    f_end = _at(findings_end) if findings_end else end
    goal = state.get("sprint_goal") or state.get("goal")
    if not goal or not str(goal).strip():
        raise ReportError(
            outside_text.own(
                    "{value} records no sprint goal in {read_rel}, and a report cannot invent "
                    "what the run aimed at - nothing was written",
                    value=state.get('run_id'),
                    read_rel=read_rel))

    verdict = state.get("sprint_goal_verdict") or {}
    if isinstance(verdict, str):
        verdict = {"verdict": verdict, "note": ""}
    duration = round((end - start).total_seconds() / 3600, 1) if start and end else None
    goal_figs = {
        "sprint_goal": fig("sprint_goal", goal, state_rel),
        # Never defaulted to `achieved`: the run would then judge itself.
        "goal_verdict": (fig("goal_verdict", f"Judged {verdict['verdict']}", state_rel)
                         if verdict.get("verdict") else
                         unmeasured("goal_verdict", state_rel,
                                    "no goal verdict recorded on this run")),
        "goal_verdict_note": fig("goal_verdict_note",
                                 (verdict.get("note") or "no note recorded")
                                 if verdict.get("verdict") else "", state_rel),
        "run_id": fig("run_id", state.get("run_id"), state_rel),
        "started_at": fig("started_at", state.get("started_at"), state_rel),
        # The end of the window the page measured to, never the run's open state: the close
        # derives the page before the seal writes `ended_at`, so reading the record printed
        # `to open` on every closed page while its duration already ran to this end.
        "ended_at": fig("ended_at", _iso(end) or "open", state_rel),
        # The unit travels with the figure, so an unmeasured duration is never mis-suffixed.
        "duration_hours": (fig("duration_hours", f"{duration}h", state_rel) if duration else
                           unmeasured("duration_hours", state_rel,
                                      "the run record carries no end time")),
        # The commit the close's gate ran against, which the close stamps (a close that could
        # not read HEAD stamps the key as null). Never the base ref for a new page: that is the
        # commit the run was PLANNED from, and a page naming it as the commit it was verified on
        # misstates where its evidence came from. A record with NO key predates the stamp, and
        # its signed page named the base ref under the old rule; re-deriving that page reads the
        # base ref from the record again, so the figure is still judged against the record and
        # a rewritten base ref, or a stamp deleted from a newer record, still moves it.
        "verified_sha": fig("verified_sha", state.get("verified_sha")
                            or (state.get("base_ref")
                                if filed is not None and "verified_sha" not in state else None)
                            or "not recorded", state_rel),
    }

    current, current_path = None, None
    if not (state.get(run_state.TOKEN_STAMPS) or []) and state.get(run_state.TOKEN_BASELINE):
        # The LEGACY single baseline needs a closing reading of the same meter, so the
        # transcript is read here and nowhere else. An opening reading on an earlier basis is
        # re-derived from the file that reading came from: the record's source, made portable,
        # names none.
        current = run_state.session_tokens(root)
        current_path = current.get("source")
        if portable:
            base = str(state[run_state.TOKEN_BASELINE].get("source"))
            current = run_state.portable(current, root)
            if current_path and run_state.portable(
                    str(Path(current_path).resolve()), root) == current.get("source") and \
                    run_state.session_key(current_path) == run_state.session_key(base):
                current = {**current, "source": base}
    metered = _metered(state, end)
    tokens = _named_by_stamps(metered, run_state.run_token_total(metered, current, current_path))
    readings = _page_readings(filed)
    usd = None
    if usd_rule:
        # A signed page's table is its anchor's; an unsigned page's is the one it was filed
        # with (`filed_prices`, handed in by `revalidate` under `TABLE_RULE`); none, the live one.
        record = readings["price_table"] if filed is not None else filed_prices
        table, error = run_state.price_table(root, record)
        billing = table.copilot_billing if table is not None else None
        if table is not None and isinstance(record, dict) and isinstance(
                record.get("models"), dict):
            # A filed table's request price and billing basis are the page's own
            # (`_table_record`), none if absent (`BILLED_BY_REQUEST`).
            billing = record.get(prices.COPILOT_BILLING)
            try:
                table = dataclasses.replace(table, premium_request=None if record.get(
                    prices.PREMIUM_REQUEST) is None else prices.request_price(
                        record[prices.PREMIUM_REQUEST],
                        f"the page's price table, {prices.PREMIUM_REQUEST}"),
                    billed_by_request=tuple(record.get(BILLED_BY_REQUEST) or ()),
                    copilot_billing=billing if billing in prices.BILLING_BASES
                    else prices.TOKEN_BILLING)
            except prices.PriceTableError as exc:
                table, error = None, str(exc)
        if not premium_usd_rule and table is not None:
            # A page filed before the premium rule predates the basis: every model is priced.
            billing, table = None, dataclasses.replace(
                table, billed_by_request=(), copilot_billing=prices.TOKEN_BILLING)
        usd = {"table": table, "error": error, "today": end.date() if end else None,
               "premium_rule": premium_usd_rule, "billing": billing,
               "harness_billing_rule": harness_billing_rule,
               "lane_dollars_rule": lane_dollars_rule,
               "unmeasured_reach_rule": unmeasured_reach_rule,
               "mixed_dollars_rule": mixed_dollars_rule and harness_billing_rule,
               "harness": _run_harness(state, tokens) if harness_billing_rule else None}
    ledger = _unit_ledger(root, state, state_rel, readings["points"],
                          (state.get("started_at"), _iso(end)), discharge_rule,
                          agent_minutes_rule, unit_id_rule)
    # The table as the page carries it: the envelope's `PRICE_TABLE` and the price rows read it.
    table_rec = (_table_record(usd["table"], premium_usd_rule, usd["billing"])
                 if usd and usd["table"] is not None else None)
    estimates = _estimates_section(state, state_rel, ledger, tokens,
                                   round((end - start).total_seconds() / 60, 1) if start and end
                                   else None, ratio_rule=ratio_rule, minutes_rule=minutes_rule,
                                   delegated_rule=delegated_rule, priced_rule=priced_rule,
                                   priced_unit_rule=priced_unit_rule, usd=usd,
                                   prices_rule=prices_rule,
                                   cost_forecast_rule=cost_forecast_rule,
                                   harness_rule=harness_rule, cost_lead_rule=cost_lead_rule)
    if cost_lead_rule and usd_rule:
        goal_figs["cost_line"] = _cost_line(root, state.get("run_id"), generated_at, estimates,
                                            state_rel, dollar_basis_rule)
    sections = [
        _section("goal", "Goal", goal_figs),
        estimates,
        _delivered_section(root, state_rel, ledger, reject_rule),
        _known_issues_section(root, state, state_rel, ledger,
                              state.get("started_at"), _iso(f_end), readings["findings"],
                              rulings=_retro_rulings(root, retro_id), batch_rule=findings_rule,
                              carried_on_page=readings["carried"],
                              handover_rule=handover_rule, origin_rule=origin_rule,
                              origins_on_page=readings["origins"]),
        _signoff_section(state_rel),
        _goal_judgement_section(root, state, state_rel),
        _cost_section(metered, state_rel, tokens,
                      _dispatch_effort(root, state, state_rel, readings["effort"]
                                       if filed is not None else filed_effort)
                      if effort_rule else None, harnesses_rule, session_shares_rule),
        _prices_section(table_rec, usd, state_rel) if usd_rule and prices_rule else None,
        roles := (_cost_roles_section(metered, state_rel, readings["roles"], roles_models_rule,
                                         tokens if harness_rule else None)
                  if usd_rule else None),
        _cache_read_trend_section(root, state.get("run_id"), generated_at, roles, state_rel)
        if roles is not None and cache_trend_rule else None,
        _cost_cache_writes_section(metered, state_rel, roles, readings["cache_writes"])
        if roles is not None and cache_writes_rule else None,
        _agent_starts_section(root, state.get("run_id")),
        _dora_section(root, start, f_end, *_ci_runs(root, state, state_rel, run_id),
                      restore_rule=restore_rule, cancelled_rule=cancelled_rule),
        _release_cfr_section(root, end, readings["release_cfr"] if filed is not None
                             else filed_release_cfr) if release_cfr_rule else None,
        _calibration_section(state, state_rel),
        _solution_review_section(root, state, state_rel, ledger,
                                 (state.get("started_at"), _iso(end)))
        if solution_review_rule else None,
        _review_yield_section(
            root, state.get("run_id"), state_rel, ledger, estimates, generated_at,
            trend_basis_rule,
            tuple(k for k, on in (
                (USD_RULE, usd_rule),
                (LANE_DOLLARS_RULE, lane_dollars_rule and prices_rule and usd_rule),
                (MIXED_DOLLARS_RULE, mixed_dollars_rule and harness_billing_rule and usd_rule),
                (COST_LEAD_RULE, cost_lead_rule)) if on),
            (state, state.get("started_at"), _iso(f_end)) if yield_bugs_rule else None)
        if review_yield_rule else None,
        _reviewer_family_section(root, state_rel, ledger, retro_id,
                                 readings["reviewer_family"] if filed is not None
                                 else filed_reviewer_family)
        if reviewer_family_rule else None,
        _rulings_section(state, state_rel),
        # Bounded by the run's own window, like DORA: a decision taken after it cannot move a
        # signed page, and one taken before it is listed only if it answered a checklist row or
        # the filed page listed it.
        _waivers_section(root, _iso(f_end), _iso(start), readings["waivers"],
                         units=_units_ever_in_batch(state), retro_id=retro_id,
                         built_checklist=built_checklist),
        _lane_yield_section(root, state, state_rel, start, end),
        _lessons_section(root, state.get("run_id")),
        _unmeasured_section(state, state_rel),
    ]
    # Absent, not NOT MEASURED, where no refusal log exists: its only writer is this repository's
    # own commit hooks, so in a consuming project the section could never fill.
    sections = [s for s in sections if s is not None]
    report = {"schema": SCHEMA,
              **({run_state.EVIDENCE_SCHEMA: evidence_schema or EVIDENCE_SCHEMA_VERSION}
                 if stamp_rule else {}),
              "report_id": None, "run_id": state.get("run_id"),
              "retro_id": sdlc_md.norm_id(retro_id), "generated_at": generated_at,
              # An envelope field, never a figure: in the digest, recording the bound would
              # change the fingerprint it protects.
              "window_end": _iso(end), "signature": None, "sections": sections,
              **({FINDINGS_END: _iso(f_end)} if _iso(f_end) != _iso(end) else {}),
              **({PORTABLE_PATHS: "portable"} if portable else {}),
              **({TOKEN_RATIO_RULE: TOKEN_RATIO_EVERY_UNIT} if ratio_rule else {}),
              **({RESTORE_RULE: RESTORE_NEXT_SUCCESS} if restore_rule else {}),
              **({DISCHARGE_RULE: DISCHARGE_DELIVERED} if discharge_rule else {}),
              **({FINDINGS_RULE: FINDINGS_BATCH_EXCLUDED} if findings_rule else {}),
              **({HANDOVER_RULE: HANDOVER_LOW_TO_BACKLOG} if handover_rule else {}),
              **({MINUTES_RULE: MINUTES_MEASURED} if minutes_rule else {}),
              **({DELEGATED_RULE: DELEGATED_OVER_ZERO_METER} if delegated_rule else {}),
              **({AGENT_MINUTES_RULE: AGENT_MINUTES_ANY} if agent_minutes_rule else {}),
              **({UNIT_ID_RULE: UNIT_ID_AS_FILED} if unit_id_rule else {}),
              **({HARNESS_RULE: HARNESS_WORDED} if harness_rule else {}),
              **({HARNESSES_RULE: HARNESSES_STATED} if harnesses_rule else {}),
              **({SESSION_SHARES_RULE: SESSION_SHARES_STATED} if session_shares_rule else {}),
              **({CANCELLED_RULE: CANCELLED_NOT_FAILED} if cancelled_rule else {}),
              **({PRICED_RULE: PRICED_HEADLINE} if priced_rule else {}),
              **({PRICED_UNIT_RULE: PRICED_PER_POINT} if priced_unit_rule else {}),
              **({USD_RULE: USD_PER_MODEL} if usd_rule else {}),
              **({PRICE_TABLE: table_rec} if table_rec is not None else {}),
              **({TABLE_RULE: TABLE_REPLAYED}
                 if table_rule and usd and usd["table"] is not None else {}),
              **({PREMIUM_USD_RULE: PREMIUM_PRICED} if premium_usd_rule and usd_rule else {}),
              **({HARNESS_BILLING_RULE: HARNESS_BILLED}
                 if harness_billing_rule and usd_rule else {}),
              **({PRICES_RULE: PRICES_STATED} if prices_rule and usd_rule else {}),
              **({LANE_DOLLARS_RULE: LANE_DOLLARS_STATED}
                 if lane_dollars_rule and prices_rule and usd_rule else {}),
              **({MIXED_DOLLARS_RULE: MIXED_DOLLARS_STATED}
                 if mixed_dollars_rule and harness_billing_rule and usd_rule else {}),
              **({UNMEASURED_REACH_RULE: UNMEASURED_REACH_STATED}
                 if unmeasured_reach_rule and prices_rule and usd_rule else {}),
              **({COST_FORECAST_RULE: COST_FORECAST_STATED} if cost_forecast_rule else {}),
              **({EFFORT_RULE: EFFORT_STATED} if effort_rule else {}),
              **({COST_LEAD_RULE: COST_LEAD_STATED} if cost_lead_rule else {}),
              **({TREND_BASIS_RULE: TREND_BASIS_STATED} if trend_basis_rule else {}),
              **({YIELD_BUGS_RULE: YIELD_BUGS_STATED}
                 if yield_bugs_rule and review_yield_rule else {}),
              **({DOLLAR_BASIS_RULE: DOLLAR_BASIS_STATED}
                 if dollar_basis_rule and cost_lead_rule and usd_rule else {})}
    _refuse_sourceless(report, root)
    report["fingerprint"] = fingerprint(report)
    return report


#: Sources that are NOT paths and cannot be resolved as one - a command whose output was read,
#: or a forge query. Declared, so "it resolves" has one meaning and a deriver cannot invent a
#: third kind of source that quietly satisfies the check by being neither.
#: Where a workspace path starts. A source under one of these names a place in the tree,
#: whether or not the file has been written yet.
WORKSPACE_PREFIXES = ("sdlc-studio/", ".claude/", "tools/", "docs/", "changelog.d/")

NON_PATH_SOURCES = ("gh run list", "git log", "git history", "the session transcript",
                    "forge run", "forge runs", "the harness meter", "no forge",
                    # `lessons.SEED_LABEL`'s lead: a project with no class store reads the seed
                    # the skill ships, which lives in the install, not the workspace.
                    "the skill's bundled seed")


def _source_resolves(root: Path, src: str) -> bool:
    """Does this source name somewhere a reader can actually go?

    A non-empty string was the whole test, so a deriver could answer `derived` for every figure
    and the Provenance section would read as satisfied while being true of nothing - the exact
    mutant AC1 names, and it survived.

    The rule is DELIBERATELY not "the file exists". A ledger a run has not written to yet is
    the honest source of a figure derived from its absence - `rework_rate` reads the critic
    verdict ledger, and a run with no rejections has no such file - so requiring existence
    would refuse a report over the very absence it is reporting. What is required is that the
    source names a place: a path inside the workspace, or one of the declared non-path sources.
    `derived` is neither, and that is what this catches.
    """
    for part in str(src).split(", "):
        part = part.strip()
        if not part:
            continue
        if any(part.startswith(n) for n in NON_PATH_SOURCES):
            continue
        if (root / part).exists():
            continue
        if any(part.startswith(pre) for pre in WORKSPACE_PREFIXES):
            continue                 # a place in the workspace, written to or not yet
        if part.endswith(".jsonl"):
            # A SESSION TRANSCRIPT. It is a real place and the only place a meter reading can
            # come from, but it lives outside the workspace (the harness owns it) and a run
            # closed from another machine cannot expect to find it. Naming it is honest; going
            # to it is the reader's problem, not this report's.
            continue
        return False
    return True


def _refuse_sourceless(report: dict, root: Path | None = None) -> None:
    """A figure whose deriver produced no source REFUSES the whole build.

    Defaulting the missing source to a word like `derived` would let every figure carry one and
    none of them be re-derivable, so the Provenance section's whole claim would read as
    satisfied while being false. The refusal names the figure's key and its section, because
    the reader's next move is to go and fix that deriver.
    """
    for section, key, f in leaf_figures(report):
        if not isinstance(f, dict) or "value" not in f:
            raise ReportError(outside_text.own(
                    "{section}.{key} is not a figure: it carries no value",
                    section=section,
                    key=key))
        src = f.get("source")
        if not isinstance(src, str) or not src.strip():
            raise ReportError(
                outside_text.own(
                        "the figure {key} in the {section} section carries no source, so it "
                        "cannot be re-derived - a figure with no source is a defect in this "
                        "report, not a fact, and nothing was written",
                        key=repr(key),
                        section=repr(section)))
        if root is not None and not _source_resolves(root, src):
            raise ReportError(
                outside_text.own(
                        "the figure {key} in the {section} section names the source {src}, which "
                        "resolves to nothing under {root} - a source a reader cannot go to is "
                        "not a source, and nothing was written",
                        key=repr(key),
                        section=repr(section),
                        src=repr(src),
                        root=root))


def _waivers_in_force(root: Path | str, window_end: str | None,
                      window_start: str | None = None,
                      on_page: dict | None = None,
                      answered: frozenset[str] | set[str] = frozenset()
                      ) -> tuple[list[dict], list[str]]:
    """The ACCEPTED waivers dated at or before `window_end`, as report rows.

    RPT0002 was SIGNED with two waivers in force - one standing `review.line_coverage` down from
    block to report for that seal, one waiving a checklist row - and named neither, so the
    operator signed without being told which gate was not holding.

    A waiver is an ordinary decision row whose decision cell is the canonical token
    `waiver: <subject>`, which is why it can be recognised at all; a row that merely MENTIONS a
    waiver is prose and is not one. Only `accepted` rows count: a superseded waiver did not hold,
    and reporting it would tell the signer a gate stood down that did not.

    Bounded by the run's own window, the same bounds the DORA figures use, with one exception at
    the lower end (below). The upper bound stops a decision taken after the page was derived
    from moving it - BG0718 is the scar, where signing widened a window and invalidated the
    page one second later. The lower bound is
    what makes the section a disclosure rather than an archive: without it this repository returns
    67 rows, almost all one-shot per-story waivers discharged months ago, and the one that matters
    lands around row 60. A section that buries what it exists to surface has disclosed nothing.

    A waiver that ANSWERED a checklist row (`answered`, the ids of the WAIVED rows) is listed
    whatever its date before the window: a standing waiver from an earlier month still turned
    that row WAIVED, so the section cannot say no gate stood down. The upper bound still holds,
    so a waiver dated after the window is not listed even when it answered a row, and the
    section can then read no gate stood down beside a WAIVED row. A filed page's own rows are
    replayed past the lower bound, because the page lists them.

    A missing bound is FAIL-CLOSED. An unbounded read would return every waiver ever recorded and
    call them all in force, which is the direction a signer must never be shown.

    A waiver that records its MOMENT is placed by instant, in the half-open `[start, end)` the
    DORA figures use. By date alone, one recorded later on the page's own day entered
    the re-derivation and not the page, so `check` read INVALID; and the cell held the local date
    while the window is stored in UTC, so near midnight a waiver inside the window fell a day
    outside it. A date-only row keeps the date rule, so a page already signed re-derives as filed.

    Re-deriving a filed page, its own reading is replayed (`_page_readings`): the waivers it
    lists, each with the page's subject and rationale, so amending one in place or superseding it
    later does not move the page. Each one's id and date are still read from the log and placed
    in the window.
    """
    try:
        import decisions as dec  # noqa: PLC0415 - deferred, like the chain's sibling imports
    except Exception as exc:  # noqa: BLE001 - a report must not die on a log read
        sdlc_md.debug("sprint_report._waivers_in_force", exc)
        return [], []   # the shape the caller unpacks - a bare [] made this guard the death
    hi, lo = (window_end or "")[:10], (window_start or "")[:10]
    start, end = _at(window_start), _at(window_end)
    rel = "sdlc-studio/decisions.md"
    out, undated = [], []
    for rec in dec.list_decisions(Path(root)):
        decision = (rec["decision"] or "").strip()
        filed = (on_page or {}).get(rec["id"])
        if filed is None and (rec["status"] != "accepted"
                              or not decision.lower().startswith(dec.WAIVER_PREFIX)):
            continue
        cell = (rec["date"] or "").strip()
        when = cell[:10]
        if not hi or not lo:
            continue      # fail-closed: an unbounded read would call every waiver ever in force
        if not when:
            # A waiver whose Date cell is blank or unreadable cannot be placed in any window.
            # Dropping it silently is the defect BG0715 built `_undatable_findings` to avoid.
            undated.append(rec["id"])
            continue
        moment = _at(cell)       # a date-only cell parses naive: the legacy date rule
        if moment is not None and moment.tzinfo is not None:
            when = cell
            # A waiver that answered a row, or a filed page's own, is past only the upper bound.
            lower = (datetime.min.replace(tzinfo=timezone.utc)
                     if filed is not None or rec["id"] in answered else start)
            if not _in_window(cell, lower, end):
                continue
        elif when > hi or (when < lo and filed is None and rec["id"] not in answered):
            continue
        if on_page is not None and filed is None:
            continue      # the filed page's reading decides which waivers it lists
        # `fig()` rows, not raw strings. Every consumer of a section's rows - `leaf_figures`,
        # `fingerprint`, `render_context` - reads `{"value","source"}`, so
        # raw strings made `build` exit 1 with an AttributeError on any tree holding a waiver.
        out.append({"waiver_id": fig("waiver_id", rec["id"], rel),
                    "waiver_subject": (dict(filed["waiver_subject"])
                                       if isinstance((filed or {}).get("waiver_subject"), dict)
                                       else
                                       fig("waiver_subject",
                                           decision[len(dec.WAIVER_PREFIX):].strip(), rel)),
                    "waiver_reason": (dict(filed["waiver_reason"])
                                      if isinstance((filed or {}).get("waiver_reason"), dict)
                                      else
                                      fig("waiver_reason", (rec["rationale"] or "").strip(),
                                          rel)),
                    "waiver_date": fig("waiver_date", when, rel)})
    return out, undated


#: The artefact field `transition.py set --force` stamps: `<date>: --force waived N gate(s) on
#: <status> - <the refusals it waived>`.
FORCED_OVERRIDE_FIELD = "Forced-override"
_FORCED_OVERRIDE_RE = re.compile(r"^\s*(\d{4}-\d{2}-\d{2})\s*:\s*(.+?)\s*$", re.DOTALL)
#: How much of a waived gate's refusal a row quotes; the artefact holds the rest.
_OVERRIDE_REASON_CHARS = 240


def _units_ever_in_batch(state: dict) -> list[str]:
    """Every unit the run's batch held at any point: the batch as it stands, then each unit a
    batch change named - a unit dropped (carried at the cap, say) was still the run's work."""
    out: list[str] = []
    for uid in [*(state.get("batch") or []),
                *(c.get("id") for c in state.get("batch_changes") or [] if isinstance(c, dict))]:
        nid = sdlc_md.norm_id(str(uid or ""))
        if nid and nid not in out:
            out.append(nid)
    return out


def _forced_overrides_in_window(root: Path | str, units: list[str], window_end: str,
                                window_start: str, on_page: dict | None) -> list[dict]:
    """A gate stood down by `transition.py set --force` on a unit the run's batch held, as a
    waiver row: each unit whose `Forced-override` field is dated inside the run's window.

    The field carries a date only, so it is placed by the date rule `_waivers_in_force` keeps
    for a date-only waiver. And the field MOVES: a later `--force` on the same day, after the
    seal, writes a date the window still contains. So a filed page's reading is replayed whole
    (`_page_readings`): re-deriving it lists exactly the overrides it listed, as it read them,
    and a page filed before this section listed overrides lists none."""
    hi, lo = window_end[:10], window_start[:10]
    out = []
    for uid in units:
        if on_page is not None:
            filed = on_page.get(uid)
            if isinstance(filed, dict) and all(isinstance(filed.get(k), dict) for k in (
                    "waiver_id", "waiver_subject", "waiver_reason", "waiver_date")):
                out.append({k: dict(filed[k]) for k in (
                    "waiver_id", "waiver_subject", "waiver_reason", "waiver_date")})
            continue
        hit = sdlc_md.find_by_id(Path(root), uid)
        if not hit:
            continue
        m = _FORCED_OVERRIDE_RE.match(
            sdlc_md.extract_field(sdlc_md.read_text_safe(hit[0]), FORCED_OVERRIDE_FIELD) or "")
        if not m or not lo <= m.group(1) <= hi:
            continue
        what, _sep, why = m.group(2).partition(" - ")
        why = why.strip() or "no refusal recorded"
        if len(why) > _OVERRIDE_REASON_CHARS:
            why = why[:_OVERRIDE_REASON_CHARS].rstrip() + " ..."
        rel = _rel(Path(root), hit[0])
        out.append({"waiver_id": fig("waiver_id", uid, rel),
                    "waiver_subject": fig("waiver_subject",
                                          f"{FORCED_OVERRIDE_FIELD}: {what.strip()}", rel),
                    "waiver_reason": fig("waiver_reason", why, rel),
                    "waiver_date": fig("waiver_date", m.group(1), rel)})
    return out


def composed_checklist(root: Path | str, retro_id: str) -> dict | None:
    """The run's checklist as `report` composes it, one pass, for a caller to hand
    `build_report` as `built_checklist`. A bare `checklist` call composes `report` too, which
    builds the checklist inside it, so it is two passes. None when it cannot be composed: the
    waivers section then makes its own pass and falls back to its window, as before."""
    try:
        return report(root, retro_id)["checklist"]
    except Exception as exc:  # noqa: BLE001 - a build must not die on a checklist it cannot read
        sdlc_md.debug("sprint_report.composed_checklist", exc)
        return None


def _waivers_answering_rows(root: Path | str, retro_id: str | None,
                            built: dict | None = None) -> frozenset[str]:
    """The ids of the waivers behind the run's WAIVED checklist rows, so the section lists each
    one whatever its date. A checklist that cannot be read names none: the section then falls
    back to its window, as it did before the rows were consulted. `built` is a checklist the
    caller already derived: its rows are read and no second pass is made."""
    if built is None and not retro_id:
        return frozenset()
    try:
        items = (built if built is not None else checklist(root, retro_id))["items"]
    except Exception as exc:  # noqa: BLE001 - a report must not die on a row it cannot read
        sdlc_md.debug("sprint_report._waivers_answering_rows", exc)
        return frozenset()
    return frozenset(r["waiver"] for r in items if r.get("state") == WAIVED and r.get("waiver"))


def _waivers_section(root: Path | str, window_end: str | None,
                     window_start: str | None = None, on_page: dict | None = None,
                     units: list[str] | None = None, retro_id: str | None = None,
                     built_checklist: dict | None = None) -> dict:
    """The waivers section, ALWAYS present. An absent section reads as "not checked", and the
    whole point is that the signer can tell that apart from "nothing stood down".

    Two sources, each a gate that did not hold: an accepted waiver in the decision log
    (`_waivers_in_force`), and a `--force` override on a unit the batch held
    (`_forced_overrides_in_window`)."""
    rel = "sdlc-studio/decisions.md"
    if not window_end or not window_start:
        # A read that could not be BOUNDED is not a clean sheet. Emitting the affirmative note
        # here made a refused read indistinguishable from a log that was read and found nothing -
        # on a page carrying a signature, which is this bug's own failure mode one layer over.
        return _section("waivers", "Waivers in force",
                        not_measured=unmeasured(
                            "waivers", rel,
                            "the run record carries no usable window, so the waivers in force "
                            "could not be bounded - which is NOT the same as none standing down"))
    rows, undated = _waivers_in_force(root, window_end, window_start, on_page,
                                      _waivers_answering_rows(root, retro_id, built_checklist)
                                      if on_page is None else frozenset())
    rows += _forced_overrides_in_window(root, units or [], window_end, window_start, on_page)
    # The note's wording is unchanged: it is in the digest, and a page signed before overrides
    # were listed must re-derive to the words it was signed with.
    note = ("no gate stood down for this seal - the log was read and carries no accepted waiver "
            "dated inside this report's window" if not rows else
            f"{len(rows)} gate(s) were not holding when this page was derived")
    if undated:
        # Named rather than dropped, the standard BG0715 set in this same run: an item the window
        # cannot judge is disclosed, never silently excluded.
        note += (f" - and {len(undated)} accepted waiver(s) carry no readable date, so whether "
                 f"they were in force is UNKNOWN: {', '.join(undated)}")
    # The note is a FIGURE, not a loose key. A key no consumer reads reaches no template and no
    # digest, so "the log was read and found nothing" existed only inside the in-memory object -
    # which is the same defect as not deriving it at all.
    return _section("waivers", "Waivers in force",
                    figures={"waivers_note": fig("waivers_note", note, "sdlc-studio/decisions.md"),
                             "waivers_count": fig("waivers_count", len(rows),
                                                  "sdlc-studio/decisions.md")},
                    rows=rows)


def _lessons_section(root: Path, run_id: str | None) -> dict:
    """Each live lesson class, with its hits this run and in total, from the class store. Kept
    out of the digest (SECTIONS_OUTSIDE_THE_DIGEST): later closes move the store."""
    import lessons  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    rel = lessons.store_source(root)
    try:
        live = [r for r in lessons.load_store(root) if r.get("state") in lessons.LIVE_STATES]
    except (OSError, ValueError) as exc:
        return _section("lessons", "Lessons", not_measured=unmeasured(
            "lessons", rel, f"the lesson store could not be read: {exc}"))
    rows = [{"lesson_id": fig("lesson_id", r["id"], rel),
             "lesson_class": fig("lesson_class", r.get("class") or "", rel),
             "lesson_state": fig("lesson_state", r["state"] + (f" ({r['cr']})" if r.get("cr")
                                                               else ""), rel),
             "lesson_hits_run": fig("lesson_hits_run", sum(
                 1 for h in r.get("hits") or () if h.get("run") == run_id), rel),
             "lesson_hits_total": fig("lesson_hits_total", len(r.get("hits") or ()), rel)}
            for r in live]
    note = (f"{len(rows)} lesson class(es) in force at this close." if rows else
            f"No lesson class is in force: {rel} holds no active or graduating class.")
    return _section("lessons", "Lessons", {"lessons_note": fig("lessons_note", note, rel)}, rows)


#: One line per refusing commit lane, appended by the commit hooks:
#: `{lane, ts, staged, blobs}`, `blobs` mapping each staged path to its blob.
REFUSALS_REL = "sdlc-studio/.local/refusals.jsonl"
#: Runs a lane is judged over before it is listed for deletion: this one and the two before it.
YIELD_RUNS = 3


def is_paperwork(path: str) -> bool:
    """An artefact, baseline, index, changelog fragment or doc: a change that fixes no code."""
    name = path.rsplit("/", 1)[-1]
    return (path.startswith(("sdlc-studio/", "changelog.d/", "docs/"))
            or name.endswith(".md") or "baseline" in name)


def _aware(value) -> "datetime | None":
    """A stamp with its zone, or None. A stamp with no zone cannot be placed against a run
    window - comparing it raises - so it is read as unparseable."""
    at = _at(value)
    return at if at is not None and at.tzinfo is not None else None


def _commits_after(root: Path, since) -> "list[tuple[datetime, dict[str, str]]] | str":
    """`(committed at, {path: new blob})` for every commit with a path, committed at or after
    `since`, oldest first, from one `git log`; or the reason git could not be read. `git log`
    itself is newest first, so two commits stamped in the same whole second arrive with the
    later one first: reversed before the (stable) sort, so a same-second tie keeps the OLDER
    commit first, matching classify_refusals's `>=` join to the earliest same-second retry."""
    try:
        proc = subprocess.run(
            ["git", "log", f"--since={since.isoformat()}", "--format=%x01%cI", "--raw",
             "--no-abbrev", "--no-renames"],
            capture_output=True, text=True, cwd=str(root), timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        return f"git log could not run: {exc}"
    if proc.returncode != 0:
        return f"git log failed: {(proc.stderr or '').strip()[:200] or proc.returncode}"
    out = []
    for block in (proc.stdout or "").split("\x01")[1:]:
        stamp, *lines = [ln for ln in block.splitlines() if ln.strip()]
        # `:<old mode> <new mode> <old blob> <new blob> <status>\t<path>`
        blobs = {ln.split("\t", 1)[1]: ln.split()[3] for ln in lines
                 if ln.startswith(":") and "\t" in ln}
        if blobs and _aware(stamp):
            out.append((_aware(stamp), blobs))
    return sorted(reversed(out), key=lambda c: c[0])


def classify_refusals(root: Path, refusals: list[dict]) -> "list[str] | str":
    """Each refusal's class, by the first commit after it: `catch` when that commit changes a
    path that is not paperwork to content other than the refused commit staged (its `blobs`),
    `paperwork` when it does not - a retry carrying the refused code unchanged caught nothing -
    and `pending` when no commit has followed yet. Or the reason the history could not be read.
    Every refusal's `ts` must carry a zone.

    "After" includes the refusal's own second: git stamps a commit when it starts, before its
    hooks run, so a retry landing in that second carries it. Known limit: both stamps are whole
    seconds, so a commit that landed in that second but before the refusal is read as its
    retry."""
    stamps = [_aware(r["ts"]) for r in refusals]
    if not stamps:
        return []
    commits = _commits_after(root, min(stamps))
    if isinstance(commits, str):
        return commits
    out = []
    for rec, at in zip(refusals, stamps):
        nxt = next((blobs for when, blobs in commits if when >= at), None)
        refused = rec.get("blobs") if isinstance(rec.get("blobs"), dict) else {}
        out.append("pending" if nxt is None else
                   "catch" if any(not is_paperwork(p) and blob != refused.get(p)
                                  for p, blob in nxt.items()) else "paperwork")
    return out


def _yield_windows(root: Path, state: dict, start, end) -> list[tuple]:
    """`(start, end)` for this run and up to the two archived runs before it, newest first. An
    archived run with no end is bounded by the start of the run after it."""
    windows = [(start, end)]
    prior = sorted(((_aware(r.get("started_at")), _aware(r.get("ended_at")))
                    for r in run_state.archived(root)
                    if r.get("run_id") != state.get("run_id") and _aware(r.get("started_at"))
                    and _aware(r.get("started_at")) < start), key=lambda w: w[0])
    for s, e in reversed(prior):
        if len(windows) == YIELD_RUNS:
            break
        windows.append((s, e or windows[-1][0]))
    return windows


#: The run-state key PREPARE records the lane-yield tally under (`freeze_lane_yield`): the rows
#: this clone's refusal log and run archive gave the close, or null when it held no log.
LANE_YIELD = "lane_yield"


def _lane_yield_tally(root: Path, state: dict, start, end) -> dict | None:
    """Per commit lane: this run's refusals, candidate catches and paperwork, and whether the
    lane refused across the last three runs without one candidate catch, as plain values:
    `{rows: [{lane, refusals, catches, paperwork, verdict}], in_run, skipped}`, or `{reason}`
    when the log or the history cannot be read. A MEASURE, never a gate: no fault in the log or
    the history raises out of it. None when there is no log."""
    path = root / REFUSALS_REL
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        # The reason, never the path: a page states no file under `.local/`.
        return {"reason": f"the refusal log could not be read: "
                          f"{exc.strerror or type(exc).__name__}"}
    if start is None or start.tzinfo is None:
        return {"reason": "the run records no start time with a zone, so no refusal can be "
                          "placed in it"}
    end = end if end is not None and end.tzinfo is not None else None
    logged, bad = [], 0
    for line in filter(str.strip, text.splitlines()):
        try:
            rec = json.loads(line)
        except ValueError:
            rec = None
        if isinstance(rec, dict) and rec.get("lane") and _aware(rec.get("ts")):
            logged.append(rec)
        else:
            bad += 1
    windows = _yield_windows(root, state, start, end)
    logged = [r for r in logged if any(_in_window(r["ts"], s, e) for s, e in windows)]
    classes = classify_refusals(root, logged)
    if isinstance(classes, str):
        return {"reason": f"the refusals could not be joined to the commits after them: "
                          f"{classes}"}
    tally: dict[str, dict] = {}
    for rec, cls in zip(logged, classes):
        t = tally.setdefault(str(rec["lane"]), {"run": [], "all": []})
        t["all"].append(cls)
        if _in_window(rec["ts"], *windows[0]):
            t["run"].append(cls)
    rows = []
    for lane, t in sorted(tally.items()):
        caught, paper = t["all"].count("catch"), t["all"].count("paperwork")
        verdict = (f"too few runs: {len(windows)} of {YIELD_RUNS} recorded"
                   if len(windows) < YIELD_RUNS else
                   f"delete candidate: {len(t['all'])} refusal(s) over {YIELD_RUNS} runs and no "
                   f"candidate catch" if paper and not caught else
                   f"{caught} candidate catch(es) over {YIELD_RUNS} runs")
        rows.append({"lane": lane, "refusals": len(t["run"]), "catches": t["run"].count("catch"),
                     "paperwork": t["run"].count("paperwork"), "verdict": verdict})
    return {"rows": rows, "in_run": sum(len(t["run"]) for t in tally.values()), "skipped": bad}


def freeze_lane_yield(root: Path, window_end: str | None = None) -> dict | None:
    """PREPARE's reading of this clone's refusal log and run archive, recorded on the live run
    as `LANE_YIELD`: the tally `_lane_yield_section` shows, over the window the page will state
    (`window_end`, the first page's end on a re-close, else the run's end or now). Re-read on
    every prepare, as the CI runs are; null when the clone holds no log, so a re-derivation in a
    clone that has one shows no section either. Writes no file of its own and prints nothing.
    Returns what was recorded."""
    root = Path(root)
    try:
        state = run_state.read(root) or {}
        end = _at(window_end) if window_end else (
            _at(state.get("ended_at")) or _at(sdlc_md.now_iso8601()))
        frozen = _lane_yield_tally(root, state, _at(state.get("started_at")), end)
        run_state.update(root, **{LANE_YIELD: frozen})
    except (run_state.RunStateError, OSError) as exc:
        raise ReportError(outside_text.own(
                "the lane yield could not be frozen on the run record: {exc}",
                exc=exc)
                          ) from exc
    return frozen


def _lane_yield_section(root: Path, state: dict, state_rel: str, start, end) -> dict | None:
    """The lane-yield appendix: per commit lane, this run's refusals, candidate catches and
    paperwork, and the three-run verdict (`_lane_yield_tally`). A lane is listed for deletion
    here and nothing refuses, files or exits on it; a fault reads NOT MEASURED.

    From the record whenever the close froze it (`LANE_YIELD`), cited to the record first and
    then `git log`, which classed each refusal, so the page reads the same in every clone and
    says the tally is the closing clone's log; none when the close found no log. Read live from
    this clone's log only for a record that froze nothing - an open run before its close, or a
    run sealed before the freeze - and None when there is no log, so a clone without the hooks
    shows no section. Outside the digest (SECTIONS_OUTSIDE_THE_DIGEST): the log is per clone and
    each prepare refreshes the tally."""
    if LANE_YIELD in state:
        tally, src, cited = state[LANE_YIELD], f"{state_rel}, git log", state_rel
        held = " The tally is the closing clone's refusal log as the close read it."
    else:
        tally, src, cited = (_lane_yield_tally(root, state, start, end),
                             f"{REFUSALS_REL}, git log", REFUSALS_REL)
        held = ""
    if not isinstance(tally, dict):
        return None
    if tally.get("reason"):
        return _section("lane_yield", "Lane yield",
                        not_measured=unmeasured("lane_yield", cited, str(tally["reason"])))
    rows = [{"yield_lane": fig("yield_lane", r.get("lane"), src),
             "yield_refusals": fig("yield_refusals", r.get("refusals"), src),
             "yield_catches": fig("yield_catches", r.get("catches"), src),
             "yield_paperwork": fig("yield_paperwork", r.get("paperwork"), src),
             "yield_verdict": fig("yield_verdict", r.get("verdict"), src)}
            for r in tally.get("rows") or [] if isinstance(r, dict)]
    bad = tally.get("skipped") or 0
    note = (f"{tally.get('in_run') or 0} refusal(s) in this run. A refusal is a candidate "
            f"catch when the next commit changed code or a test from what was refused, "
            f"paperwork when it changed only artefacts, baselines, indexes or docs, and pending "
            f"until a commit follows it."
            + (f" {bad} unparseable line(s) in the log were skipped." if bad else "") + held)
    return _section("lane_yield", "Lane yield", {"lane_yield_note": fig("lane_yield_note",
                                                                        note, src)}, rows)


#: The run-state key the close records its unmeasurable checklist rows under, for the appendix.
CLOSE_NOT_MEASURED = "close_not_measured"
#: The run-state key the close records its `readiness(ck)` verdict under, so the pages it
#: files read the checklist the close judged, not a second one.
CLOSE_READINESS = "close_readiness"
#: The key the filed report carries that verdict under, outside the figure set (so outside the
#: fingerprint). A report filed before it carries none and its pages say nothing either way.
READINESS = "readiness"

#: The run-state key the close records its goal judgement under (`sprint.close_goal_judgement`),
#: so the page carries what the terminal said and a re-derivation reads the record, not today.
CLOSE_GOAL_JUDGEMENT = "close_goal_judgement"
#: Each blocking defect's row is labelled by its basis (`critic.judge_defects_against_goal`).
BASIS_LABELS = {"clause": "blocks the goal claim", "priority": "would block a release"}
GOAL_PANEL, DEFECTS_VS_GOAL, CALLER_CHECK = "goal panel", "defects vs goal", "caller-check"


def _goal_judgement_section(root: Path, state: dict, state_rel: str) -> dict | None:
    """The goal judgement the close recorded, one row each: the goal panel's verdict, each open
    defect ruled blocking (labelled by its basis) with its reason, the count of blocking and
    leavable defects, and the caller-check. An item the close could not judge says why.

    Absent for a run whose close recorded no judgement, so a page filed before this section
    existed re-derives unchanged."""
    judged = state.get(CLOSE_GOAL_JUDGEMENT)
    if not isinstance(judged, dict):
        return None

    def row(item: str, ruling: str, detail) -> dict:
        return {"judged_item": fig("judged_item", item, state_rel),
                "judged_ruling": fig("judged_ruling", ruling, state_rel),
                "judged_detail": fig("judged_detail", str(detail or "not recorded"), state_rel)}

    blocking = [d for d in judged.get("blocking") or [] if isinstance(d, dict)]
    return _section("goal_judgement", "Goal judgement", rows=[
        row("sprint goal", GOAL_PANEL, judged.get("panel")),
        *(row(sdlc_md.display_id(root, str(d.get("id") or "")) or "(no id)",
              BASIS_LABELS.get(str(d.get("basis")), "blocking"), d.get("why"))
          for d in blocking),
        row("open defects", DEFECTS_VS_GOAL, judged.get("defects")),
        row("batch", CALLER_CHECK, judged.get("caller_check"))])


def _unmeasured_section(state: dict, state_rel: str) -> dict | None:
    """The checklist rows the close could not measure, each `not measured` with its reason.

    In the appendix, never under known issues: nothing is known to be wrong. Absent when the
    close recorded none, so a page filed before this section existed re-derives unchanged."""
    recorded = [r for r in state.get(CLOSE_NOT_MEASURED) or [] if isinstance(r, dict)]
    if not recorded:
        return None
    return _section("unmeasured", "Not measured", rows=[
        {"unmeasured_item": fig("unmeasured_item", f"{r.get('id')}: {r.get('title')}",
                                state_rel),
         "unmeasured_state": fig("unmeasured_state", "not measured", state_rel),
         "unmeasured_reason": fig("unmeasured_reason",
                                  str(r.get("detail") or "no reason recorded"), state_rel)}
        for r in recorded])


def _signoff_section(state_rel: str) -> dict:
    """The block a signature LANDS in. Unsigned it says so; it is never blanked, because an
    empty cell reads as a signature nobody can find rather than one nobody has given."""
    return _section("signoff", "Sign-off", {
        "principal": fig("principal", "not yet signed", state_rel),
        "signed_at": fig("signed_at", "not yet signed", state_rel),
        # The fingerprint is what makes a signature point at ONE version of one page, so it is
        # part of the block that records the signature rather than a footnote under it. Its
        # value is filled from `report["signature"]` at render time, never from the figure set:
        # a figure holding the digest OF the figure set could not be computed before itself.
        "signed_fingerprint": fig("signed_fingerprint", "not yet signed", state_rel),
    })


def delegation(signature: dict | None) -> str | None:
    """The decision behind a signature entered under delegation: a delegated block holds
    `delegated` true and the authorising decision's id in `decision`. Returns that id, "" for a
    delegated block that names none, and None for a signature the principal entered."""
    sig = signature if isinstance(signature, dict) else {}
    if sig.get("delegated") is not True:
        return None
    return str(sig.get("decision") or "").strip()


def authorising_decision(root, named: str | None) -> tuple[str | None, str]:
    """`(decision, refusal)`: the id of the accepted decision `named` names, as the decisions log
    spells it, and why it cannot authorise a delegated signature, or "". The check is the one
    `sprint sign --delegated` applies (`sprint._delegation`), shared by `disclose` and the
    evidence pack: an id the log under `root` does not hold, one not accepted and a value that
    is no id are each refused."""
    import sprint  # noqa: PLC0415 - deferred sibling, as elsewhere in this module
    return sprint._delegation(  # noqa: SLF001 - the seal's own check, shared rather than copied
        root, argparse.Namespace(delegated=True, decision=named))


def disclose(root, report_id: str, decision: str | None) -> tuple[bool, str]:
    """`(changed, decision)`: add a delegation statement to a signed report's signature.

    The signature gains `delegated: true` and the accepted decision's id, as the decisions log
    spells it, so the report's Signed by cell says it was entered under delegation, and the twin
    is re-rendered with it. Only the report and its twin are written: the tracked run record,
    the fingerprint and the reports index stay as they were, so a report that read VALID still
    does. Nothing is checked or repaired beyond that. Refused (ReportError) for a report that
    is missing or unsigned, a decision that is not accepted (`authorising_decision`), and a
    signature already recording a delegation under another decision or none; one already
    recording this decision is not written, and `changed` is False."""
    root = Path(root)
    stored = read_report(root, report_id)
    rid = sdlc_md.norm_id(report_id)
    sig = stored.get("signature") if isinstance(stored.get("signature"), dict) else {}
    if not str(sig.get("principal") or "").strip():
        raise ReportError(outside_text.own(
                "{rid} is not signed, so it has no signature to disclose a delegation on",
                rid=rid))
    did, why = authorising_decision(root, decision)
    if why:
        raise ReportError(f"{rid}: {why}")
    held = delegation(sig)
    if held == did:
        return False, did
    if held is not None:
        raise ReportError(outside_text.own(
                "{rid}'s signature already records a delegation under {value}; a disclosure "
                "never replaces what a signature records",
                rid=rid,
                value=outside_text.own("decision {held}", held=held) if held else outside_text.own("no recorded decision")))
    write_report(root, {**stored, "signature": {**sig, "delegated": True, "decision": did}},
                 index=False)
    return True, did


def signed_by(signature: dict) -> str:
    """The signature block's Signed by cell: the principal, followed for a delegated signature by
    the statement that it was entered under delegation and the decision that authorised it. The
    signature is outside the fingerprint, so the statement never moves a figure."""
    principal = str(signature.get("principal") or "")
    decision = delegation(signature)
    if decision is None:
        return principal
    return (f"{principal} (entered under delegation, authorised by "
            f"{f'decision {decision}' if decision else 'no recorded decision'})")


# --- the template engine ------------------------------------------------------------------
#
# The LAYOUT comes from the shipped template, never from format strings in this module. Build
# the Markdown here and the template becomes documentation, and the two drift on the first
# change to either.

_TOKEN = re.compile(r"\{\{([a-z0-9_]+)\}\}")
_BLOCK = re.compile(r"[ \t]*<!--\s*(repeat|when|unless):\s*([a-z0-9_]+)\s*-->[ \t]*\n?"
                    r"|[ \t]*<!--\s*end\s*-->[ \t]*\n?")


def _parse_blocks(template: str) -> list:
    """`[str | (kind, name, [children])]` - the template as a tree of literals and blocks."""
    stack: list[list] = [[]]
    kinds: list[tuple[str, str]] = []
    pos = 0
    for m in _BLOCK.finditer(template):
        if m.start() > pos:
            stack[-1].append(template[pos:m.start()])
        pos = m.end()
        if m.group(1):
            kinds.append((m.group(1), m.group(2)))
            stack.append([])
        else:
            if not kinds:
                raise ReportError(outside_text.own("the template closes a block that was never opened"))
            kind, name = kinds.pop()
            children = stack.pop()
            stack[-1].append((kind, name, children))
    if kinds:
        raise ReportError(outside_text.own(
                "the template leaves the block {value} unclosed",
                value=repr(kinds[-1][1])))
    if pos < len(template):
        stack[-1].append(template[pos:])
    return stack[0]


def _fill(text: str, scope: dict, seen: set) -> str:
    def sub(m):
        name = m.group(1)
        if name not in scope:
            seen.add(name)
            return m.group(0)
        value = scope[name]
        return "" if value is None else str(value)
    return _TOKEN.sub(sub, text)


def _emit(nodes: list, scope: dict, rows: dict, flags: dict, seen: set) -> str:
    out = []
    for node in nodes:
        if isinstance(node, str):
            out.append(_fill(node, scope, seen))
            continue
        kind, name, children = node
        if kind == "when" and not flags.get(name):
            continue
        if kind == "unless" and flags.get(name):
            continue
        if kind in ("when", "unless"):
            out.append(_emit(children, scope, rows, flags, seen))
            continue
        for row in rows.get(name) or []:
            out.append(_emit(children, {**scope, **row}, rows, flags, seen))
    return "".join(out)


def _cell(f: dict):
    """How one figure reads on the page: NOT MEASURED carries its reason, a large count carries
    thousands separators, and a labelled figure says what it counts (`agent tokens`)."""
    value = f.get("value")
    if value == NOT_MEASURED and f.get("reason"):
        return f"{NOT_MEASURED} - {f['reason']}"
    if f.get("shown"):
        return f["shown"]   # the page's wording for a row other tools look up by its value
    shown = f"{value:,}" if isinstance(value, int) and abs(value) >= 10000 else value
    return f"{shown} {f['label']}" if f.get("label") else shown


def render_context(report: dict, revalidation: dict | None = None,
                   ready: dict | None = None) -> tuple[dict, dict, dict]:
    """`(scalars, row lists, flags)` - what the templates are filled from.

    Tokens are FLAT across sections on purpose: the report's sections group figures by their
    provenance, and the page groups them by what a reader wants next to what. Tying the two
    together would make a layout change a schema change.
    """
    scope: dict = {}
    rows: dict = {}
    flags: dict = {}
    for sec in report.get("sections") or []:
        nm = sec.get("not_measured")
        # A section a page was filed without renders nothing, so a later section is additive.
        flags[f"{sec['key']}_present"] = True
        flags[f"{sec['key']}_measured"] = nm is None
        if isinstance(nm, dict):
            scope[f"{sec['key']}_reason"] = f"{nm.get('reason')} (consulted {nm.get('source')})"
        elif nm is not None:
            # A hand-edited or older report can hold the marker as a bare string: its reason.
            scope[f"{sec['key']}_reason"] = str(nm)
        for key, f in (sec.get("figures") or {}).items():
            scope[key] = _cell(f)
        flags[f"{sec['key']}_rows"] = bool(sec.get("rows"))
        # A closing reading taken before the model split carries no role-by-model figure.
        if sec["key"] == "cost_roles":
            flags["roles_models_present"] = "roles_models" in (sec.get("figures") or {})
        flags[f"{sec['key']}_units"] = bool(sec.get("unit_rows"))
        for field, name in (("rows", _ROW_LISTS.get(sec["key"], sec["key"])),
                            ("unit_rows", f"{sec['key']}_units")):
            rows[name] = [{k: _cell(f) for k, f in row.items()} for row in sec.get(field) or []]
        if sec["key"] == "known_issues" and "filed_by_origin" in (sec.get("figures") or {}):
            # The origin count reads on the page under the scan line's own placeholder, so the
            # page and its twin print it without a template change; a page filed without the
            # figure renders the scan line as it was signed.
            scope["findings_scan"] = (f"{scope['findings_scan']}. {FILED_BY_ORIGIN_LEAD}: "
                                      f"{scope['filed_by_origin']}.")
        if sec["key"] == "known_issues":
            # The two handovers apart, for a page that draws each under its own heading: a row
            # filed before `HANDOVER_RULE` names none and is the next run's, as it was planned.
            for name, where in (("issues_next_run", False), ("issues_backlog", True)):
                rows[name] = [r for r in rows["issues"]
                              if (r.get("issue_handover") == HANDOVER_BACKLOG) is where]
                flags[f"known_issues_{name.removeprefix('issues_')}_rows"] = bool(rows[name])
    # The Estimates prose follows the page's own minutes rule: a page filed before it keeps the
    # span wording it was signed with, a page under it says the actual sums the units' minutes.
    flags["minutes_measured_rule"] = report.get(MINUTES_RULE) == MINUTES_MEASURED
    # The Known issues table splits into the next run's and the Low backlog's under the page's
    # own mark: a page filed before it keeps the one table it was signed with.
    flags["handover_rule"] = report.get(HANDOVER_RULE) == HANDOVER_LOW_TO_BACKLOG
    # The unit table's Priced column follows the page's own mark: a page filed before it keeps
    # the five columns it was signed with.
    flags["priced_unit_rule"] = report.get(PRICED_UNIT_RULE) == PRICED_PER_POINT
    # The Dollars column follows the same rule: a page filed before it keeps its columns.
    flags["usd_rule"] = report.get(USD_RULE) == USD_PER_MODEL
    # The effort line follows the page's own mark: a page filed before it carries no effort.
    flags["effort_rule"] = report.get(EFFORT_RULE) == EFFORT_STATED
    # The cost line under the verdict follows the page's own mark.
    flags["cost_lead_rule"] = (report.get(COST_LEAD_RULE) == COST_LEAD_STATED
                               and report.get(USD_RULE) == USD_PER_MODEL)
    # The Review yield Basis column follows the page's own mark: a page filed before it keeps
    # the six columns it was signed with.
    flags["trend_basis_rule"] = report.get(TREND_BASIS_RULE) == TREND_BASIS_STATED
    # The yield's bugs and gaps line follows the page's own mark.
    flags["yield_bugs_rule"] = report.get(YIELD_BUGS_RULE) == YIELD_BUGS_STATED
    # The harnesses line under the tokens table follows the page's own mark.
    flags["harnesses_rule"] = (report.get(HARNESSES_RULE) == HARNESSES_STATED
                               and "harnesses" in (_section_of(report, "cost").get("figures") or {}))
    scope["report_fingerprint"] = report.get("fingerprint") or "unsigned"
    sig = report.get("signature") or {}
    if sig.get("principal"):
        scope["principal"] = signed_by(sig)
        scope["signed_at"] = sig.get("signed_at") or "not recorded"
        scope["signed_fingerprint"] = sig.get("fingerprint") or "not recorded"
    # The DRAFT banner follows `readiness`'s verdict when the caller holds one: absent, the page
    # says nothing either way (a filed page is never re-judged by today's live checklist).
    scope["page_title"] = (f"DRAFT - not ready to sign - {report.get('run_id')}"
                           if ready is not None and not ready["ready"]
                           else f"Sprint Report {report.get('run_id')}")
    rows["draft"] = []
    if ready is not None and not ready["ready"]:
        rows["draft"] = [{"readiness_line": ready["line"],
                          "draft_items": ", ".join(f"{i['id']} ({i['state']})"
                                                   for i in ready["items"]),
                          "waiver_command": waiver_command()}]
    rows["invalidation"] = []
    if (revalidation is not None and not revalidation.get("valid")
            and not revalidation.get("predates")):
        rows["invalidation"] = [{
            "signed_fingerprint": revalidation.get("signed_fingerprint"),
            "current_fingerprint": revalidation.get("fingerprint"),
            "moved_figures": ", ".join(dict.fromkeys(
                (revalidation.get("moved") or [])
                + [e["figure"] for e in revalidation.get("edited") or []]))
            or "an unnamed figure"}]
    return scope, rows, flags


#: Section key -> the row-list name the templates repeat over. Named here rather than in the
#: templates so a section can be renamed without editing two files.
_ROW_LISTS = {"estimates": "estimates", "delivered": "plan_units", "known_issues": "issues",
              "cost": "models", "dora": "dora", "waivers": "waivers", "lessons": "lessons",
              "lane_yield": "lane_yield", "unmeasured": "unmeasured",
              "goal_judgement": "goal_judgement"}


#: The row cells whose text may carry a web address. The Markdown twin prints each address in
#: one as an autolink, because a bare one fails markdownlint's MD034 and the twin is committed;
#: the figure keeps the text as filed, so the fingerprint and the HTML page read as before.
_MD_LINKED_CELLS = frozenset({"price_source"})
#: A web address not already inside an autolink, ending before trailing punctuation, so the
#: `)` closing a note or the comma after an address is not read as part of it.
_BARE_URL = re.compile(r"(?<!<)https?://[^\s<>]*[^\s<>.,;:!?'\")\]]")


#: A double-underscore name (`__main__`, `__init__.py`) outside a code span. markdownlint reads a
#: bare pair as strong emphasis, and the committed twin cannot be corrected by hand.
_BARE_DUNDER = re.compile(r"(?<![\w`])__\w+__(?:\.\w+)*(?![\w`])")
#: What `_md_dunders` leaves as it is: a code span, and an autolink of any URI scheme (a scheme
#: of 2 to 32 characters, as CommonMark reads one), whose target a backtick inside the angle
#: brackets would break.
_CODE_SPAN = re.compile(r"(`+)(.+?)\1|<[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*>")


def _md_dunders(text: str) -> str:
    """`text` with each double-underscore name outside a code span or autolink put in a span."""
    out, pos = [], 0
    for m in _CODE_SPAN.finditer(text):
        out.append(_BARE_DUNDER.sub(r"`\g<0>`", text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(_BARE_DUNDER.sub(r"`\g<0>`", text[pos:]))
    return "".join(out)


def _md_links(rows: dict) -> dict:
    """`rows` with each web address in a `_MD_LINKED_CELLS` cell as `<address>`, and each
    double-underscore name in any cell in a code span (`_md_dunders`)."""
    return {name: [{k: _md_dunders(_BARE_URL.sub(r"<\g<0>>", v)
                                   if k in _MD_LINKED_CELLS else v)
                    if isinstance(v, str) else v
                    for k, v in row.items()} for row in listed]
            for name, listed in rows.items()}


def _render(report: dict, template: str, revalidation: dict | None,
            markdown: bool = False, ready: dict | None = None) -> str:
    scope, rows, flags = render_context(report, revalidation, ready)
    if markdown:
        rows = _md_links(rows)
    seen: set = set()
    out = _emit(_parse_blocks(template), scope, rows, flags, seen)
    if seen:
        # A token no figure answers REFUSES rather than being left in the page or silently
        # emptied: a page carrying `{{unit_count}}` is a defect a reader sees, and a page
        # carrying a blank where a figure should be is one nobody sees.
        raise ReportError(
            outside_text.own(
                    "the template names {count} placeholder(s) this report has no figure for: "
                    "{value} - nothing was rendered",
                    count=len(seen),
                    value=', '.join(sorted(seen))))
    return out


def template_path(name: str) -> Path:
    return Path(__file__).resolve().parent.parent / "templates" / name


#: The Markdown twin's template, under `templates/`.
MD_TEMPLATE = "core/sprint-report.md"


def _lead_with_readiness(page: str, got) -> str:
    """The Markdown page with the verdict the close recorded (`READINESS`) as the first line
    after the title; a page filed with none is returned as it is."""
    if not isinstance(got, dict) or "line" not in got or "ready" not in got:
        return page
    head, sep, rest = page.partition("\n")
    return head + sep + "\n" + "\n".join(verdict_lines(got)) + rest


def render_markdown(report: dict, template: str | None = None,
                    revalidation: dict | None = None) -> str:
    """The committed twin, from `templates/core/sprint-report.md`."""
    if template is None:
        template = template_path(MD_TEMPLATE).read_text(encoding="utf-8")
    out = _render(report, template, revalidation, markdown=True)
    out = _lead_with_readiness(out, report.get(READINESS))
    # A repeat block that emits NOTHING - the invalidation banner on a valid report is the
    # ordinary case - leaves its surrounding blank line behind, and two blank lines in a row
    # fail this project's own markdownlint (MD012). The twin is COMMITTED, so a page the repo
    # refuses to accept is a page the close cannot land. Normalised here rather than by
    # tightening every block's whitespace in the template, where the next block added would
    # have to remember the rule.
    # One blank line at most anywhere, and exactly one newline at the end: an empty repeat block
    # at the foot of the page otherwise leaves a trailing blank markdownlint refuses (MD012).
    return re.sub(r"\n{3,}", "\n\n", out).rstrip("\n") + "\n"


def render_html(report: dict, template: str | None = None,
                revalidation: dict | None = None, ready: dict | None = None) -> str:
    """The page, from `templates/reports/sprint-report.html`. Generated on demand and never
    written into the tree (D2a). `ready` is `readiness(ck)`: a not-ready verdict puts DRAFT in
    the title and the template's `draft` banner before the goal; a ready one, or none, neither.
    Passed none, the verdict is the one the report was filed with (`READINESS`), else one
    derived from `report["checklist"]` when it carries one; never today's live checklist."""
    if template is None:
        template = template_path("reports/sprint-report.html").read_text(encoding="utf-8")
    if ready is None and isinstance(report.get(READINESS), dict):
        ready = report[READINESS]
    if ready is None and report.get("checklist"):
        ready = readiness(report["checklist"])
    return _render(report, template, revalidation, ready=ready)


# --- filing, reading and re-deriving -----------------------------------------------------------

def report_dir(root) -> Path:
    return Path(root) / REPORTS_REL


def _unsigned_report_for(root: Path, run_id: str | None) -> str | None:
    """The id of the unsigned report already filed for `run_id`, or None."""
    if not run_id:
        return None
    for p in sorted(report_dir(root).glob("RPT*.json"), reverse=True):
        try:
            stored = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if stored.get("run_id") == run_id and not (stored.get("signature") or {}).get("principal"):
            return p.stem
    return None


def file_report(root, report: dict) -> str:
    """Write the JSON of record and the Markdown twin. Returns the report id.

    ONE REPORT PER RUN. Re-filing a run whose unsigned report is already filed rewrites that
    report in place under its own id; re-running a close used to mint a new id every time. A
    signed report is a record and is never overwritten, so only a run with no unsigned report
    is allocated an id, through the shared allocator. No HTML is written.
    """
    root = Path(root)
    rid = _unsigned_report_for(root, report.get("run_id"))
    if rid is None:
        import next_id  # noqa: PLC0415 - sibling script, imported where it is used
        rid = f"RPT{next_id.allocate_number('report', root, remote=False):04d}"
    report = {**report, "report_id": rid}
    report["fingerprint"] = report.get("fingerprint") or fingerprint(report)
    write_report(root, report)
    return rid


def write_report(root, report: dict, *, index: bool = True) -> Path:
    """Write a report's JSON of record and re-render its Markdown twin. Returns the JSON path.

    Both, always. The twin is a RENDERING of the JSON, so writing one without the other is how
    a page and the record it claims to show come to disagree - which is the failure the whole
    fingerprint exists to detect, and it should not be this module that causes it. Both are
    rendered before either is written, and `_write_together` stages both before it replaces
    either, so a write interrupted while either is rendered or staged leaves the report and its
    twin as they were. The two renames that follow are not one step: a failure between them
    leaves the JSON new and the twin the previous rendering, each whole, until the next write.
    Used by `file_report` when the page is first derived, and by the seal when a signature lands
    on it. Each of those re-writes the report's row at the end of the reports index; `index=False`
    leaves the index as it stands, for a write that changes no field the row shows (`disclose`).
    """
    root = Path(root)
    rid = sdlc_md.norm_id(report.get("report_id") or "")
    if not rid:
        raise ReportError(outside_text.own("a report cannot be written without its id"))
    d = report_dir(root)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{rid}.json"
    md = _twin_path(root, {**report, "report_id": rid})
    _write_together([(path, json.dumps(report, indent=2, ensure_ascii=False) + "\n"),
                     (md, render_markdown(report))])
    if index:
        _sync_report_index(root, d, rid, md, report)
    return path


def _write_together(pairs: list[tuple[Path, str]]) -> None:
    """Write each `(path, text)` in `pairs`, replacing none until every text is written whole.
    Each is first written to a staged file beside its path through `sdlc_md.atomic_write`,
    carrying the mode of the file it will replace; only once all are staged is each renamed
    into place. A write that fails or is interrupted while any text is being staged leaves
    every path as it was, and the staged files are removed; a rename never leaves a path
    half-written."""
    staged: list[tuple[Path, Path]] = []
    try:
        for path, text in pairs:
            tmp = path.with_name(f".{path.name}.{os.getpid()}.staged")
            sdlc_md.atomic_write(tmp, text)
            staged.append((tmp, path))
            if path.exists():
                shutil.copymode(path, tmp)
        for tmp, path in staged:
            tmp.replace(path)
    finally:
        for tmp, _path in staged:
            tmp.unlink(missing_ok=True)


def _twin_path(root, report: dict) -> Path:
    """Where a report's Markdown twin is filed: one name, for the writer and the check."""
    stem = sdlc_md.slug(f"sprint report {report.get('run_id') or ''}")[:60].strip("-")
    return report_dir(root) / f"{report['report_id']}-{stem or 'sprint-report'}.md"


#: The index a filed report has to leave behind. `report` is a registered artefact type, so
#: `reconcile detect` requires this file the moment the first RPT exists - and reports it as
#: drift `apply` cannot clear, because there is nothing to sync rows INTO. Writing the JSON and
#: the twin and stopping therefore ended the first close of every project in a pre-commit gate
#: refusing the very commit the close had just told the operator to make.
_REPORT_INDEX_HEAD = """# Report Index

**Last Updated:** {updated}

Sprint reports of record, one per run that reached a close. Each is a JSON record derived from
the run's own artefacts with a Markdown twin rendered from it, and a fingerprint over the
ordered figure set - so a reader can tell whether a signed page still describes the tree.
Filed by `sprint close` and sealed by `sprint sign`; never hand-authored, and re-derived rather
than edited when a figure moves.

| ID | Run | Generated | Fingerprint | Signed |
| --- | --- | --- | --- | --- |
"""


_STAMP_LINE = re.compile(r"^(\*\*Last Updated:\*\*\s*)(\d{4}-\d{2}-\d{2})\s*$")


_INDEX_ROW_ID = re.compile(r"^\| \[([^\]]+)\]")


def _report_id_key(rid: str) -> tuple:
    """Order report ids by prefix, then by number, so RPT0100 follows RPT0099."""
    m = re.fullmatch(r"([A-Za-z]*)(\d+)", rid)
    return (m.group(1), int(m.group(2)), rid) if m else (rid, -1, rid)


def _place_report_row(lines: list, rid: str, row: str) -> list:
    """Put `row` among the index's report rows in report-id order.

    `lines` already has this report's old row removed. The row goes before the first report
    row whose id sorts after `rid`, or straight after the last report row, so a re-close of an
    older report keeps its place above a newer one instead of dropping to the bottom. An index
    with no report rows yet takes the row at its end, as it always did.
    """
    key = _report_id_key(rid)
    last = None
    for i, ln in enumerate(lines):
        m = _INDEX_ROW_ID.match(ln)
        if not m:
            continue
        if _report_id_key(m.group(1)) > key:
            return lines[:i] + [row] + lines[i:]
        last = i
    if last is None:
        return [*lines, row]
    return lines[:last + 1] + [row] + lines[last + 1:]


def _sync_report_index(root: Path, d: Path, rid: str, md: Path, report: dict) -> None:
    """Add or replace this report's row, keeping every other row already there.

    Re-filing a report REPLACES its own row rather than appending a second: PREPARE is
    rerunnable by contract, so a run that prepares three times must leave one row, not three.
    The row is placed in report-id order, so the index reads in id order however late a
    report is re-filed.
    """
    idx = d / "_index.md"
    head = report.get("header") or {}

    def val(key):
        f = head.get(key) if isinstance(head, dict) else None
        v = f.get("value") if isinstance(f, dict) else None
        return str(v) if v not in (None, "") else "-"

    sig = report.get("signature") or {}
    row = (f"| [{rid}]({md.name}) | {report.get('run_id') or val('run_id')} | "
           f"{report.get('generated_at') or '-'} | {report.get('fingerprint') or '-'} | "
           f"{(sig.get('principal') if isinstance(sig, dict) else None) or 'unsigned'} |")
    if idx.is_file():
        kept = [ln for ln in idx.read_text(encoding="utf-8").splitlines()
                if not (ln.startswith("| [") and f"[{rid}]" in ln)]
        # The header's freshness claim follows the rows: restamp to this report's date, never
        # backwards (re-sealing an old report must not walk the stamp behind a newer row).
        day = str(report.get("generated_at") or "")[:10]
        for i, ln in enumerate(kept):
            m = _STAMP_LINE.match(ln)
            if m:
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) and day > m.group(2):
                    kept[i] = f"{m.group(1)}{day}"
                break
        text = "\n".join(_place_report_row(kept, rid, row)).rstrip("\n") + "\n"
    else:
        text = _REPORT_INDEX_HEAD.format(updated=str(report.get("generated_at") or "")[:10]
                                         or "-") + row + "\n"
    # Atomically, like every other index write in this skill: a reader must never see a
    # half-written index, and `test_concurrency` refuses any `_index.md` write that bypasses it.
    sdlc_md.atomic_write(idx, text)


def read_report(root, report_id: str) -> dict:
    p = report_dir(root) / f"{sdlc_md.norm_id(report_id)}.json"
    if not p.is_file():
        raise ReportError(outside_text.own("no report of record at {value}", value=_rel(Path(root), p)))
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ReportError(outside_text.own(
                "{value} could not be read: {exc}",
                value=_rel(Path(root), p),
                exc=exc)) from exc


def _legacy_window_end(root, stored: dict, record: dict | None = None) -> str | None:
    """The bound a stored page was DERIVED under, for a page that records none.

    Pages filed before the bound was carried have to have it inferred, and the two cases are
    not the same: a page derived while its run was still open was bounded at its own generation
    time, and one derived after the run ended was bounded at `ended_at`. Falling back to the
    generation time for both leaves the second re-deriving over a WIDER window than it was
    written under, so a commit landing between the run's end and the page enters only the
    re-derivation and an untouched page reads INVALID - which is the defect this whole repair
    is about, surviving in exactly the pages the fallback exists to protect. An independent
    plan review found it there.

    Which case a page belongs to is readable from the two timestamps: a run that ended BEFORE
    the page was generated had already ended when it was derived. A run that ended after - the
    ordinary shape, because the seal comes after the page - was open at the time, whatever
    `ended_at` says now. So the earlier of the two is the bound, and a page that records its
    own `window_end` never reaches here at all.
    """
    gen = stored.get("generated_at")
    if stored.get("window_end"):
        return stored["window_end"]
    state, _rel = _run_state_for(Path(root), stored.get("run_id"), record)
    ended, g = _at(state.get("ended_at")), _at(gen)
    if ended and g and ended < g:
        return state["ended_at"]
    return gen


def _git_path(root, path: Path) -> str | None:
    """`path` relative to the repository's top level, as `git show <sha>:<path>` takes it."""
    top = (_git(root, "rev-parse", "--show-toplevel") or "").strip()
    try:
        return Path(path).resolve().relative_to(Path(top).resolve()).as_posix() if top else None
    except ValueError:
        return None


def _committed_versions(root, path: Path) -> list[tuple[str, dict]]:
    """`(sha, parsed JSON)` for every committed version of `path`, oldest first, read with
    `--full-history` so a merged side branch is seen. A version that does not parse is
    skipped. Resolved first: git runs from `root`, so a path relative to a relative root would
    be resolved against the root a second time and find no history."""
    path = Path(path).resolve()
    rel = _git_path(root, path)
    shas = (_git(root, "log", "--full-history", "--date-order", "--reverse", "--format=%H",
                 "--", str(path)) or "").split() if rel else []
    out = []
    for sha in shas:
        try:
            data = json.loads(_git(root, "show", f"{sha}:{rel}") or "")
        except ValueError:
            continue
        if isinstance(data, dict):
            out.append((sha, data))
    return out


def _run_signature(root, run_id: str | None, state: dict) -> tuple[dict, list]:
    """`(signature, problems)`: the run's signature, read from the tracked record's committed
    history whenever a tracked record exists, and from the run record otherwise (a run signed
    before records were tracked).

    The signature is the one first committed with the record. A later COMMITTED version whose
    signature differs is accepted only when it carries a fingerprint and records a reopen the
    accepted version did not: a reopened run is signed again. Every other change - a stripped
    signature, a re-pointed one with no reopen, or any signature change in the working copy - is
    named against the version that carried the accepted signature. `.local` is never read here
    and the working copy never changes a committed signature. A tracked record no commit holds
    yet (signed, not yet committed) is read as it stands."""
    path = run_state.tracked_path(root, run_id) if run_id else None
    versions = [(sha[:10], rec) for sha, rec in _committed_versions(root, path)] if path else []
    committed = len(versions)
    if path is not None and path.is_file():
        try:
            rec = run_state.read_tracked(root, run_id)
        except run_state.RunStateError as exc:
            raise ReportError(str(exc)) from exc
        if not versions or rec != versions[-1][1]:
            versions.append(("the working copy", rec))
    if not versions:
        sig = state.get("signature")
        return (sig if isinstance(sig, dict) else {}), []
    accepted: tuple[str, dict, dict] | None = None
    problems = []
    for n, (where, rec) in enumerate(versions):
        sig = rec.get("signature") if isinstance(rec.get("signature"), dict) else {}
        if accepted is None:
            if sig.get("fingerprint"):
                accepted = (where, rec, sig)
            continue
        first, held, want = accepted
        if sig == want:
            continue
        reopens = rec.get("reopened") if isinstance(rec.get("reopened"), list) else []
        if (n < committed and sig.get("fingerprint")
                and len(reopens) > len(held.get("reopened") or [])):
            accepted = (where, rec, sig)
            continue
        claims = (f"signs {sig.get('report') or 'no report'} at {sig['fingerprint']}"
                  if sig.get("fingerprint") else "carries no signature")
        why = ("a signature changes only in a commit, after a reopen" if n >= committed else
               "no reopen is recorded between them" if sig.get("fingerprint") else
               "a signature is never removed")
        problems.append({"page": "history", "figure": "the run's signature",
                         "detail": f"the tracked run record in {where} {claims}, but the "
                                   f"version committed with the signature in {first} signs "
                                   f"{want.get('report')} at {want.get('fingerprint')}, and "
                                   f"{why}"})
    return (accepted[2] if accepted else {}), problems


def _signed_page(root, stored: dict, report_id: str,
                 record: dict | None = None) -> tuple[dict | None, str | None, list]:
    """`(page, commit, problems)`: the signed page as its signing commit holds it, or
    `(None, None, problems)` when there is nothing to anchor to.

    The page's readings of sources that move after the run are replayed from here and never
    from the file on disk, which anyone can edit, re-digest and re-render. What was signed is
    the fingerprint the RUN RECORD holds (`signature.fingerprint`, written at the signature), so
    the page is judged against that and never against whichever version was committed first:
    - only the page the run record's signature names is anchored; another page claiming the
      principal is named as a problem and re-derived from the tree;
    - the anchor is the earliest committed version, at any schema and read with
      `--full-history` so a merged side branch is seen, that carries that fingerprint; every
      other signed version is named, and so is a fingerprint no committed version carries;
    - a page signed under an older schema cannot be re-derived, so a page of this schema
      claiming its signature is named;
    - a signed page no commit holds yet has no anchor: it must itself carry the fingerprint,
      and every source is read from the tree, as before signing.
    A page with no signature, or a run record that holds no signature fingerprint (a run signed
    before the record carried one), anchors nothing and every source is read from the tree. A
    missing run record never reaches here: the re-derivation needs it, so `check` refuses first.
    The signature is `_run_signature`'s, so its own problems are named here too.
    """
    if not (stored.get("signature") or {}).get("principal"):
        return None, None, []
    rid = sdlc_md.norm_id(report_id)     # the file asked about, whatever id its body claims
    state, _state_rel = _run_state_for(Path(root), stored.get("run_id"), record)
    sig, sig_problems = _run_signature(root, stored.get("run_id"), state)
    want = sig.get("fingerprint")
    if not sig.get("report") or not want:
        return None, None, sig_problems
    if sdlc_md.norm_id(str(sig["report"])) != rid:
        return None, None, sig_problems + [
            {"page": "json", "figure": "signature",
             "detail": f"{state.get('run_id')} was signed on "
                       f"{sdlc_md.norm_id(str(sig['report']))}, not {rid}, so this page's "
                       f"signature is not the run's"}]
    signed = [(sha, page)
              for sha, page in _committed_versions(root, report_dir(root) / f"{rid}.json")
              if (page.get("signature") or {}).get("principal")]

    def digest(page: dict):
        # A page of this schema is re-digested, so a recorded fingerprint copied onto other
        # figures does not pass; an older one can only be read as it records itself.
        return fingerprint(page) if page.get("schema") == SCHEMA else page.get("fingerprint")

    def carries(page: dict) -> bool:
        return page.get("fingerprint") == want and digest(page) == want
    held = next(((sha, page) for sha, page in signed if carries(page)), None)
    run = state.get("run_id")
    problems = sig_problems + [{"page": "history", "figure": "the signed page",
                 "detail": f"the signed version committed in {sha[:10]} digests to "
                           f"{digest(page)}, not the {want} {run} was signed at"}
                for sha, page in signed if not carries(page)]
    if held is None:
        if signed:
            problems.append({"page": "history", "figure": "the signed page",
                             "detail": f"no committed version of {rid} carries the {want} "
                                       f"{run} was signed at"})
        elif fingerprint(stored) != want or stored.get("fingerprint") != want:
            problems.append({"page": "json", "figure": "the signed page",
                             "detail": f"the page digests to {fingerprint(stored)}, not the "
                                       f"{want} {run} was signed at"})
        return None, None, problems
    sha, page = held
    if page.get("schema") != SCHEMA:
        problems.append({"page": "json", "figure": "schema",
                         "detail": f"{rid} was signed in {sha[:10]} under report schema "
                                   f"{page.get('schema')}, so a page of schema {SCHEMA} is not "
                                   f"the page that was signed"})
        return None, None, problems
    return page, sha, problems


def _moved_only_by_projection(root, signed, current) -> bool:
    """Is `current` the signed figure with its paths made portable, and nothing else changed?

    Each whitespace-separated word of the signed figure that `run_state.portable` changes (an
    absolute path, less a trailing `,` or `;`) is a path; every other word and every run of
    whitespace must read the same, in order, and so must each path's trailing punctuation. The
    paths are compared as a multiset of their projections: the record sorts the digests it
    holds, not the paths they stand for. A figure with no such path never qualifies."""
    if not isinstance(signed, str) or not isinstance(current, str):
        return False
    was, now = re.split(r"(\s+)", signed), re.split(r"(\s+)", current)
    if len(was) != len(now):
        return False
    projected, found = [], []
    for old, new in zip(was, now):
        path, tail = old.rstrip(",;"), old[len(old.rstrip(",;")):]
        digest = run_state.portable(path, root) if path else path
        if digest == path:
            if old != new:
                return False
            continue
        if new[len(new.rstrip(",;")):] != tail:
            return False
        projected.append(digest)
        found.append(new.rstrip(",;"))
    return bool(projected) and sorted(projected) == sorted(found)


def revalidate(root, report_id: str, record: dict | None = None) -> dict:
    """Is this report still true of the tree? Decided by RE-DERIVING it, never by counting
    writes since the signature.

    A tracked write newer than the signature marks every sealed report stale on the next
    unrelated commit, so the marker stops carrying information within a day; a write to a batch
    unit's declared files invalidates on a changelog fragment that moves no figure. Re-derivation
    is the only reading that is itself re-derivable, which is the property the whole report
    rests on. READ-ONLY: nothing on disk is touched. `record` is `_run_state_for`'s: `migrate`
    judges a record before it files it.

    A page derived before run records were tracked (no `PORTABLE_PATHS` mark) names a path
    outside the repository as it stood; the tracked record holds it only as a digest. When that
    is ALL that moved, the page cannot be judged from the tracked record: the state carries
    `predates`, saying so, and `valid` is False without the page reading INVALIDATED. Anything
    else moved, or a page edited, still reads INVALIDATED or INVALID.
    """
    stored = read_report(root, report_id)
    if stored.get("schema") != SCHEMA:
        # A page of another shape re-derives to different sections, so every figure would read
        # as moved. Said as what it is instead; the page and its signature stand as filed.
        raise ReportError(outside_text.own(
                "{value} was filed under report schema {value2} and this builder derives schema "
                "{schema}, so it cannot be re-derived - the page stands as filed",
                value=stored.get('report_id') or report_id,
                value2=stored.get('schema'),
                schema=outside_text.trusted(SCHEMA, "word")))
    # A DEPTH-LIMITED CLONE CANNOT JUDGE. The run's window and the signing commit are history
    # it does not hold, so re-deriving there reads figures as moved that never moved.
    if (_git(root, "rev-parse", "--is-shallow-repository") or "").strip() == "true":
        raise ReportError(outside_text.own(
                "{value} cannot be judged in this clone: its history is shallow, so the run's "
                "commits and the signing commit are not here to re-derive from - fetch the full "
                "history (`git fetch --unshallow`) and check again",
                value=stored.get('report_id') or report_id))
    # THE SIGNED PAGE COMES FROM HISTORY, NOT FROM THE FILE. Its readings of moving sources are
    # replayed, so taking them from the file would let an edited page, fingerprint recomputed
    # and twin re-rendered, certify itself.
    anchor, signed_in, anchor_problems = _signed_page(root, stored, report_id, record)
    basis = anchor or stored
    _state, state_rel = _run_state_for(Path(root), basis.get("run_id"), record)
    # RE-DERIVED OVER THE SAME WINDOW AND THE SAME RUN. Passing the stored generation time is
    # what makes this a comparison of the tree against the page, rather than of one window
    # against a wider one: without it every commit made after the report - including the commit
    # that files it - entered the fresh figures and nothing else had to change for INVALIDATED
    # to appear. The run is the page's own, archived once the next run opens.
    bound = _legacy_window_end(root, basis, record)
    replays = basis.get(TABLE_RULE) == TABLE_REPLAYED
    fresh = build_report(root, basis.get("retro_id"), as_of=basis.get("generated_at"),
                         window_end=bound, findings_end=basis.get(FINDINGS_END) or bound,
                         run_id=basis.get("run_id"), filed=anchor,
                         portable=basis.get(PORTABLE_PATHS) == "portable", record=record,
                         ratio_rule=basis.get(TOKEN_RATIO_RULE) == TOKEN_RATIO_EVERY_UNIT,
                         restore_rule=basis.get(RESTORE_RULE) == RESTORE_NEXT_SUCCESS,
                         discharge_rule=basis.get(DISCHARGE_RULE) == DISCHARGE_DELIVERED,
                         findings_rule=basis.get(FINDINGS_RULE) == FINDINGS_BATCH_EXCLUDED,
                         handover_rule=basis.get(HANDOVER_RULE) == HANDOVER_LOW_TO_BACKLOG,
                         minutes_rule=basis.get(MINUTES_RULE) == MINUTES_MEASURED,
                         delegated_rule=basis.get(DELEGATED_RULE) == DELEGATED_OVER_ZERO_METER,
                         agent_minutes_rule=basis.get(AGENT_MINUTES_RULE) == AGENT_MINUTES_ANY,
                         unit_id_rule=basis.get(UNIT_ID_RULE) == UNIT_ID_AS_FILED,
                         harness_rule=basis.get(HARNESS_RULE) == HARNESS_WORDED,
                         cancelled_rule=basis.get(CANCELLED_RULE) == CANCELLED_NOT_FAILED,
                         priced_rule=basis.get(PRICED_RULE) == PRICED_HEADLINE,
                         priced_unit_rule=basis.get(PRICED_UNIT_RULE) == PRICED_PER_POINT,
                         usd_rule=basis.get(USD_RULE) == USD_PER_MODEL,
                         table_rule=replays,
                         premium_usd_rule=basis.get(PREMIUM_USD_RULE) == PREMIUM_PRICED,
                         harness_billing_rule=basis.get(HARNESS_BILLING_RULE) == HARNESS_BILLED,
                         prices_rule=basis.get(PRICES_RULE) == PRICES_STATED,
                         lane_dollars_rule=basis.get(LANE_DOLLARS_RULE) == LANE_DOLLARS_STATED,
                         mixed_dollars_rule=basis.get(MIXED_DOLLARS_RULE)
                         == MIXED_DOLLARS_STATED,
                         unmeasured_reach_rule=basis.get(UNMEASURED_REACH_RULE)
                         == UNMEASURED_REACH_STATED,
                         stamp_rule=bool(basis.get(run_state.EVIDENCE_SCHEMA)),
                         evidence_schema=basis.get(run_state.EVIDENCE_SCHEMA),
                         cost_forecast_rule=basis.get(COST_FORECAST_RULE)
                         == COST_FORECAST_STATED,
                         effort_rule=basis.get(EFFORT_RULE) == EFFORT_STATED,
                         cost_lead_rule=basis.get(COST_LEAD_RULE) == COST_LEAD_STATED,
                         trend_basis_rule=basis.get(TREND_BASIS_RULE) == TREND_BASIS_STATED,
                         yield_bugs_rule=basis.get(YIELD_BUGS_RULE) == YIELD_BUGS_STATED,
                         dollar_basis_rule=basis.get(DOLLAR_BASIS_RULE) == DOLLAR_BASIS_STATED,
                         harnesses_rule=basis.get(HARNESSES_RULE) == HARNESSES_STATED,
                         session_shares_rule=basis.get(SESSION_SHARES_RULE)
                         == SESSION_SHARES_STATED,
                         cache_trend_rule=bool(_section_of(basis, "cache_read_trend")),
                         roles_models_rule="roles_models" in (
                             _section_of(basis, "cost_roles").get("figures") or {}
                         ) or not _section_of(basis, "cost_roles"),
                         cache_writes_rule=bool(_section_of(basis, "cost_cache_writes")),
                         # A page filed before the origin count carries no such figure.
                         origin_rule="filed_by_origin" in (
                             _section_of(basis, "known_issues").get("figures") or {}),
                         # A page filed before the note, or with no unit to note, has none.
                         reject_rule=any(
                             MOVED_ON_REJECT in str((r.get("unit_outcome") or {}).get("value"))
                             for r in _section_of(basis, "delivered").get("rows") or []),
                         solution_review_rule=bool(_section_of(basis, "solution_review")),
                         review_yield_rule=bool(_section_of(basis, "review_yield")),
                         reviewer_family_rule=bool(_section_of(basis, "reviewer_family")),
                         release_cfr_rule=bool(_section_of(basis, "release_cfr")),
                         # The page's own section, used only where no signed page is replayed.
                         filed_release_cfr=_page_readings(stored)["release_cfr"],
                         filed_reviewer_family=_page_readings(stored)["reviewer_family"],
                         # Unsigned, the page's own effort: a clone without its plan reads it.
                         filed_effort=_page_readings(stored)["effort"] if anchor is None
                         else None,
                         # Unsigned, the page's own table is the one its digest covers.
                         filed_prices=stored.get(PRICE_TABLE)
                         if replays and anchor is None else None)
    was = {f"{s}.{k}": v for s, k, v in digest_entries(basis)}
    now = {f"{s}.{k}": v for s, k, v in digest_entries(fresh)}
    changes = []
    for name in sorted(set(was) | set(now)):
        if was.get(name) != now.get(name):
            changes.append({"figure": name, "key": name.split(".", 1)[1],
                            "signed": was.get(name), "current": now.get(name)})
    signed = basis.get("fingerprint")
    current = fresh["fingerprint"]
    # THE FILED PAGE IS CHECKED AGAINST ITSELF TOO. Re-deriving the tree says nothing about a
    # page edited by hand while the tree still re-derives the original, so the filed figures
    # are digested the way the fingerprint was, and the twin is compared with its own rendering.
    # A signed page is compared with the page its signing commit holds, figure by figure.
    digest = fingerprint(stored)
    edited = []
    if anchor is not None and (digest != fingerprint(anchor)
                               or stored.get("fingerprint") != signed):
        held = {f"{s}.{k}": v for s, k, v in digest_entries(anchor)}
        filed = {f"{s}.{k}": v for s, k, v in digest_entries(stored)}
        edited = [{"page": "json", "figure": name,
                   "detail": f"filed {filed.get(name)!r}, the page signed in {signed_in[:10]} "
                             f"reads {held.get(name)!r}"}
                  for name in sorted(set(held) | set(filed)) if held.get(name) != filed.get(name)
                  ] or [{"page": "json", "figure": "fingerprint",
                         "detail": f"filed {stored.get('fingerprint')!r}, the page signed in "
                                   f"{signed_in[:10]} records {signed!r}"}]
    elif digest != signed:
        edited = [{"page": "json", "figure": c["figure"],
                   "detail": f"filed {c['signed']!r}, the tree re-derives {c['current']!r}"}
                  for c in changes] or [
            # Every figure re-derives as filed at the page's own table, so under the rule what
            # moved is that table, or the fingerprint recorded beside it.
            {"page": "json", "figure": f"envelope.{PRICE_TABLE}",
             "detail": f"every figure re-derives as filed at the page's own price table, yet "
                       f"they and the table digest to {digest}, not the {signed} recorded: the "
                       f"table or the recorded fingerprint was edited after the page was filed"}
            if replays else
            {"page": "json", "figure": "an unnamed figure",
             "detail": f"the filed figures digest to {digest}, not the {signed} recorded"}]
    edited += anchor_problems + _lifecycle_edits(root, stored, fresh, record)
    twin_edits, twin_note = _twin_check(root, {**stored, "report_id": sdlc_md.norm_id(
        stored.get("report_id") or report_id)})
    edited += twin_edits
    tracked = basis.get("run_id") and state_rel == _rel(
        root, run_state.tracked_path(root, basis["run_id"]))
    predates = None
    if (signed != current and not edited and tracked
            and basis.get(PORTABLE_PATHS) != "portable" and changes
            and all(_moved_only_by_projection(root, c["signed"], c["current"])
                    for c in changes)):
        predates = (f"{stored.get('report_id') or report_id} predates tracked records: it names "
                    f"{', '.join(c['key'] for c in changes)} by a path outside the repository, "
                    f"which its tracked run record {state_rel} holds only as a digest, so it "
                    f"cannot be re-derived from that record - the page stands as filed")
    return {"valid": signed == current and not edited, "predates": predates,
            "report_id": stored.get("report_id") or report_id,
            "signed_fingerprint": signed, "fingerprint": current, "page_fingerprint": digest,
            "moved": [c["key"] for c in changes], "changes": changes, "edited": edited,
            "twin_note": twin_note, "signature": stored.get("signature"),
            "archived": state_rel != _rel(root, run_state.path(root))}


def _lifecycle_edits(root, stored: dict, fresh: dict, record: dict | None = None) -> list[dict]:
    """The figures OUTSIDE_THE_DIGEST, checked against the run record instead of signed.

    The seal writes the run's end after the page, so neither figure is in the digest, but each
    was still fixed when the page was generated. The end is the end of the window the page
    carries, which the re-derivation replays, and so is the duration's; a page filed before
    the window end was named read `open` when the run had not ended by its generation time,
    and still may.

    ONLY those two. The sections outside the digest read stores that move after the run - the
    lesson store, the per-clone refusal log - so comparing them here reported every later close
    as a hand edit, which is what excluding them from the digest was meant to prevent.
    """
    state, _state_rel = _run_state_for(Path(root), stored.get("run_id"), record)
    ended, generated = _at(state.get("ended_at")), _at(stored.get("generated_at"))

    def lifecycle(report: dict) -> dict:
        return {f"{s}.{k}": f.get("value") for s, k, f in leaf_figures(report)
                if (s, k.split("[", 1)[0]) in OUTSIDE_THE_DIGEST}
    derived, filed = lifecycle(fresh), lifecycle(stored)
    edits = []
    for name in sorted(set(derived) | set(filed)):
        allowed = {derived.get(name)}
        if name == "goal.ended_at" and (ended is None or generated is None or ended >= generated):
            allowed.add("open")
        if filed.get(name) not in allowed:
            edits.append({"page": "json", "figure": name,
                          "detail": f"filed {filed.get(name)!r}, the run record gives "
                                    f"{' or '.join(sorted(repr(a) for a in allowed))}"})
    return edits


#: What a figure reads while it is probed for the Markdown lines it fills.
_PROBE = "\ufffcprobe\ufffc"


#: What a twin difference inside no figure's text is named: the template owns that wording.
_NO_FIGURE = "wording no figure fills"


def _lines(text: str) -> list[str]:
    """A page's lines, trailing blank lines dropped: an editor's extra newline is not an edit."""
    lines = text.splitlines()
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _twin_check(root, stored: dict) -> tuple[list[dict], str | None]:
    """Where the filed Markdown twin is not what its JSON renders to, and a note when the twin
    could not be compared.

    A twin rendered under an earlier template differs from today's rendering in wording no
    figure fills, and that is not an edit. So a twin that differs is also rendered under each
    template the repository held at the commits that wrote the page, and a match under any of
    them is a match; a mismatch is named against the closest. Without that history, a
    difference only in wording no figure fills is noted as not comparable. A differing figure
    is an edit either way.
    """
    twin = _twin_path(root, stored)
    if not twin.is_file():
        return [{"page": "markdown", "figure": "the Markdown twin",
                 "detail": f"no twin is filed at {_rel(Path(root), twin)}"}], None
    have = _lines(twin.read_text(encoding="utf-8"))
    current = template_path(MD_TEMPLATE).read_text(encoding="utf-8")
    edits = _twin_edits(stored, have, current)
    if not edits:
        return [], None
    history = [tpl for tpl in _filed_templates(Path(root), [
        twin, report_dir(root) / f"{stored['report_id']}.json"]) if tpl != current]
    for tpl in history:
        found = _twin_edits(stored, have, tpl)
        if not found:
            return [], None
        if len(found) <= len(edits):
            edits = found
    if not history and all(e["figure"] == _NO_FIGURE for e in edits):
        return [], ("the twin differs from today's template only in wording no figure fills, "
                    "and no commit holds the template it was rendered with - not comparable")
    return edits, None


def _git(root, *args: str) -> str | None:
    """A read-only git command's output, run from `root`; None when git or the command fails."""
    try:
        proc = subprocess.run(["git", *args], cwd=str(root), capture_output=True,
                              text=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _filed_templates(root: Path, page: list[Path]) -> list[str]:
    """The twin's template as each commit that wrote the page held it, newest first; empty
    when git, those commits or the template at them cannot be read."""
    def git(*args: str) -> str | None:
        return _git(root, *args)

    top = (git("rev-parse", "--show-toplevel") or "").strip()
    if not top:
        return []
    try:
        rel = template_path(MD_TEMPLATE).resolve().relative_to(Path(top).resolve())
    except ValueError:
        return []
    shas = (git("log", "--format=%H", "--", *map(str, page)) or "").split()
    texts = (git("show", f"{sha}:{rel.as_posix()}") for sha in shas)
    return list(dict.fromkeys(text for text in texts if text is not None))


def _differing(a: list[str], b: list[str]):
    """`(i1, i2, j1, j2)` for every block where the line lists `a` and `b` differ."""
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            yield i1, i2, j1, j2


def _spans(line: str, probed: str) -> list[tuple[int, int]]:
    """Where in `line` a figure renders, from the same line rendered with the figure probed.

    Only the figure differs between the two, so each marker stands where the figure's text
    does and the text is as much longer or shorter than the marker as the lines differ. When
    that cannot be read off - the probe moved more than the one line - the whole line is the
    figure's.
    """
    hits = probed.count(_PROBE)
    width, spare = divmod(len(line) - len(probed), hits) if hits else (0, 1)
    width += len(_PROBE)
    if spare or width < 0:
        return [(0, len(line))]
    spans, at = [], probed.find(_PROBE)
    for n in range(hits):
        start = at - n * (len(_PROBE) - width)
        spans.append((start, start + width))
        at = probed.find(_PROBE, at + len(_PROBE))
    return spans


def _twin_edits(stored: dict, have: list[str], template: str) -> list[dict]:
    """The twin's lines that differ from `template`'s rendering of the FILED JSON, by figure.

    The whole twin is compared, so the signature row `sprint sign` writes through the same
    renderer is on both sides and never reads as an edit. A difference is attributed by
    probing: each figure in turn renders as a marker, which places its text on a line of the
    rendering, and a figure is named when the twin's characters differ inside its text. A
    difference inside no figure's text is the template's own wording.
    """
    want = _lines(render_markdown(stored, template))
    blocks = list(_differing(want, have))
    if not blocks:
        return []
    sig = stored.get("signature") if isinstance(stored.get("signature"), dict) else {}
    # A marker held as a bare string has no field to probe, so its section holds it instead.
    sections = {sec.get("key"): sec for sec in stored.get("sections") or []}
    probes = ([(f"{s}.{k}", f, "value") if isinstance(f, dict)
               else (f"{s}.{k}", sections[s], k) for s, k, f in leaf_figures(stored)]
              + [("fingerprint", stored, "fingerprint")]
              + [(f"signature.{k}", sig, k) for k in ("principal", "signed_at", "fingerprint")
                 if k in sig])
    filled: dict[int, list[tuple[str, int, int]]] = {}
    for name, holder, field in probes:
        old = holder.get(field)
        holder[field] = _PROBE
        try:
            probe = _lines(render_markdown(stored, template))
        finally:
            holder[field] = old
        for i1, i2, j1, j2 in _differing(want, probe):
            paired = i2 - i1 == j2 - j1
            for n, i in enumerate(range(i1, min(max(i2, i1 + 1), len(want)))):
                for a, b in (_spans(want[i], probe[j1 + n]) if paired
                             else [(0, len(want[i]))]):
                    filled.setdefault(i, []).append((name, a, b))
    edits = []
    for i1, i2, j1, j2 in blocks:
        was, now = "\n".join(want[i1:i2]), "\n".join(have[j1:j2])
        changed = [(c1, c2) for tag, c1, c2, _d1, _d2 in difflib.SequenceMatcher(
            None, was, now, autojunk=False).get_opcodes() if tag != "equal"]
        names, offset = [], 0
        for i in range(i1, i2):
            for name, a, b in filled.get(i, []):
                s, e = offset + a, offset + b
                if any(s <= c1 <= e if c1 == c2 else (c1 < e and c2 > s) or s == e == c1
                       for c1, c2 in changed):
                    names.append(name)
            offset += len(want[i]) + 1
        shown = (" / ".join(have[j1:j2]) or "nothing", " / ".join(want[i1:i2]) or "nothing")
        edits += [{"page": "markdown", "figure": name,
                   "detail": f"the twin reads {shown[0]!r} where its JSON renders {shown[1]!r}"}
                  for name in list(dict.fromkeys(names)) or [_NO_FIGURE]]
    return edits


def report_status(root) -> dict | None:
    """The newest report of record and whether it is still valid, or None when there is none.

    Lives here rather than in the renderer so `status` can say it too: an operator who reads
    `status` and never opens the report would otherwise be told nothing, which is the state
    this check exists to end. Never raises and never writes.
    """
    d = report_dir(root)
    if not d.is_dir():
        return None
    files = sorted(d.glob("RPT*.json"))
    if not files:
        return None
    rid = files[-1].stem
    try:
        state = revalidate(root, rid)
    except (ReportError, OSError, ValueError) as exc:
        return {"report_id": rid, "valid": None, "reason": f"{type(exc).__name__}: {exc}"}
    return state


def status_line(state: dict | None) -> str | None:
    """The one line `status` prints about the report of record."""
    if not state:
        return None
    rid = state.get("report_id")
    if state.get("valid") is None:
        return f"Report:       {rid} could not be re-derived ({state.get('reason')})"
    sig = state.get("signature") or {}
    if state.get("predates"):
        return (f"Report:       {rid} signed by {sig.get('principal') or 'nobody'}; not judged "
                f"here - {state['predates']}")
    if state.get("valid"):
        if sig.get("principal"):
            return (f"Report:       {rid} signed by {sig['principal']} on "
                    f"{sig.get('signed_at')}")
        return f"Report:       {rid} built and not yet signed"
    if state.get("edited"):
        named = ", ".join(dict.fromkeys(e["figure"] for e in state["edited"]))
        return (f"Report:       {rid} INVALID - the filed page was edited ({named}); restore it "
                f"from version control, or `sprint_report.py check --report {rid}` for detail")
    moved = ", ".join(state.get("moved") or []) or "an unnamed figure"
    return (f"Report:       {rid} INVALIDATED - re-deriving it now moves {moved}; "
            f"{_refile_remedy(state)}")


# --- the verbs ---------------------------------------------------------------------------------

def _filed_by_close_only(state: dict, retro_id: str, archived: bool = False) -> str:
    """Why `build --write` files nothing: a report of record is filed ONLY by `sprint close`.

    The close takes the closing token stamp and records each unit's gate verdict before it
    derives the page, and holds the page behind its checks; a report filed here skipped all
    three and read Tokens 0. An open run is re-filed by re-running the close. A sealed run's
    report is the close's record, so it too is refused: a new page needs the run reopened, and
    an archived run cannot be reopened at all.
    """
    run_id, outcome = state.get("run_id"), state.get("outcome")
    close = f"`sprint.py close --retro {retro_id}`"
    if outcome == run_state.RUNNING:
        return (f"refused: {run_id} is open, and a report of record is filed only by the close, "
                f"which stamps the tokens and records the gate verdicts first - run {close}. "
                f"Without --write, build previews the page and files nothing")
    record = ("a signed record" if (state.get("signature") or {}).get("principal")
              else "the close's record")
    return (f"refused: {run_id} is sealed ({outcome}) and its report is {record} - "
            + (_LIVE_ONLY if archived else
               f"`sprint.py reopen --reason ...` then {close} to file a new one"))


#: An archived run is no longer the live one, so neither `reopen` nor the close can reach it.
_LIVE_ONLY = "a page re-files only while its run is live, and this run is archived"


def _refile_remedy(state: dict) -> str:
    """The route that re-files an invalidated report: the close, after a reopen once signed,
    and none once its run is archived."""
    if state.get("archived"):
        return _LIVE_ONLY
    if (state.get("signature") or {}).get("principal"):
        return "reopen the run with `sprint.py reopen --reason ...`, then re-run `sprint.py close`"
    return "re-run `sprint.py close`, which re-files it under the same id"


def cmd_build(args: argparse.Namespace) -> int:
    root = Path(args.root)
    try:
        state, state_rel = _run_state_for(root, getattr(args, "run", None))
        archived = state_rel != _rel(root, run_state.path(root))
        if args.write:
            outside_text.tell(
                "error: {value}",
                value=_filed_by_close_only(state, args.id or 'RETROxxxx', archived),
                to=sys.stderr)
            return 2
        # A run other than the live one is built from the record `_run_state_for` resolved for
        # it: unnamed, `build_report` reads the live run, which in a clean clone does not exist.
        # The live run, named or not, is built unnamed, so `_ci_runs` still reads the forge for
        # it until the close freezes its CI runs.
        retro_id = args.id or _retro_for_run(root, state)
        report = build_report(root, retro_id,
                              run_id=getattr(args, "run", None) if archived else None,
                              built_checklist=composed_checklist(root, retro_id))
    except ReportError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(render_markdown(report))
    return 0


def _filed_twin(root: Path, report: dict, asked: str, to: str) -> str:
    """A page filed under another report schema, as it was filed: its Markdown twin under a
    one-line note. This builder cannot re-derive it, so it has no HTML render."""
    rid = sdlc_md.norm_id(report.get("report_id") or asked)
    why = (f"{rid} was filed under report schema {report.get('schema')} and cannot be "
           f"re-derived by this builder (schema {SCHEMA})")
    twins = sorted(report_dir(root).glob(f"{rid}-*.md"))
    if to == "html":
        raise ReportError(outside_text.own(
                "{why}, so it has no HTML render - `render --report {rid}` prints its filed "
                "Markdown",
                why=why,
                rid=rid))
    if not twins:
        raise ReportError(outside_text.own("{why}, and no filed Markdown twin was found beside it", why=why))
    return (f"> {why}; this is the page as it was filed.\n\n"
            + twins[0].read_text(encoding="utf-8"))


def cmd_render(args: argparse.Namespace) -> int:
    root = Path(args.root)
    try:
        report = read_report(root, args.report)
        if args.out:
            out = Path(args.out).resolve()
            if report_dir(root).resolve() in out.parents or out.parent == report_dir(root).resolve():
                outside_text.tell(
                    "error: {out} is inside {reports_rel}/, and {d2a}",
                    out=out,
                    reports_rel=outside_text.trusted(REPORTS_REL, "word"),
                    d2a=outside_text.trusted(D2A, "word"),
                    to=sys.stderr)
                return 2
        if report.get("schema") != SCHEMA:
            page = _filed_twin(root, report, args.report, args.to)
        else:
            state = revalidate(root, args.report)
            if state.get("predates"):
                outside_text.tell("note: {predates}", predates=state['predates'], to=sys.stderr)
            # The readiness is what the close filed with the report: read from it, never
            # re-judged against today's live checklist (minutes of work, and a signed page
            # would read DRAFT).
            page = (render_html(report, revalidation=state) if args.to == "html"
                    else render_markdown(report, revalidation=state))
    except ReportError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    if args.out:
        sdlc_md.atomic_write(Path(args.out), page)
        return 0
    print(page)
    return 0


def cmd_disclose(args: argparse.Namespace) -> int:
    try:
        changed, did = disclose(Path(args.root), args.report, args.decision)
    except ReportError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    rid = sdlc_md.norm_id(args.report)
    if not changed:
        outside_text.tell(
            "disclose: {rid} already records a delegation under decision {did}; nothing changed",
            rid=rid,
            did=did)
        return 0
    outside_text.tell(
        "disclose: {rid}'s signature now says it was entered under delegation, authorised by "
        "decision {did}; the twin is re-rendered, and the fingerprint, the run record and the "
        "reports index are unchanged",
        rid=rid,
        did=did)
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    try:
        state = revalidate(Path(args.root), args.report)
    except ReportError as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    rid = state["report_id"]
    if state.get("predates"):
        outside_text.tell("NOT JUDGED: {predates}", predates=state['predates'])
        return 2
    if state["valid"]:
        outside_text.tell("VALID: {rid} re-derives to the fingerprint it records ({digest})",
                          rid=rid, digest=state["fingerprint"])
        if state.get("twin_note"):
            outside_text.tell("  note: {twin_note}", twin_note=state['twin_note'])
        return 0
    if state["edited"]:
        outside_text.tell("INVALID: {rid} as filed is not the page that was written - edited:",
                          rid=rid)
        for e in state["edited"]:
            print(f"  {e['page']} {e['figure']}: {e['detail']}")
        outside_text.tell(
            "restore the filed page from version control - a report is re-derived, never edited")
        if state["signed_fingerprint"] == state["fingerprint"]:
            return 1
    outside_text.tell(
        "INVALIDATED: {rid} records fingerprint {signed_fingerprint}; re-deriving it from the "
        "tree now yields {fingerprint}",
        rid=rid,
        signed_fingerprint=state['signed_fingerprint'],
        fingerprint=state['fingerprint'])
    for change in state["changes"]:
        outside_text.tell(
            "  {key}: signed {signed}, now {current}",
            key=change['key'],
            signed=repr(change['signed']),
            current=repr(change['current']))
    outside_text.tell("to re-file it, {value}", value=_refile_remedy(state))
    return 1


# ------------------------------------------------------------------- evidence page
# One row per signed run, every cell READ from the run's latest signed report of record, the
# hours being only the gap between two of its timestamps: a change board is shown what the run
# recorded, never a cost or a verdict worked out again here. The signoff section is not read:
# the report is built before the sign, so it reads not yet signed there, and the top-level
# `signature` block is the record.

#: Each column, and the report field the legend above the table names as its source.
EVIDENCE_COLUMNS = (
    ("Run", "`run_id`"),
    ("Report", "`report_id`"),
    ("Goal verdict", "`goal_verdict` in the `goal` section"),
    ("Verdict note", "`goal_verdict_note` in the `goal` section, shown when the verdict is not "
                     "Judged achieved and `-` when it is, or not recorded where the report holds "
                     "no note"),
    ("Dollars per point", "`est_actual` of the `estimates` row whose `est_measure` is Dollars "
                          "per point, or not recorded where the report holds no such row"),
    ("Model", "`price_model` of each `cost_prices` row, or, where the report priced no model, "
              "`model_name` of each `cost` row that names one rather than mixed or unrecorded, "
              "or, where it has neither, the `model` figure of the `cost` section when that "
              "names one, or not recorded where none of these names a model"),
    ("Harness", "`harnesses` of the `cost` section, the harnesses the run's meter read, or not "
                "recorded where the report holds no such figure"),
    ("Hours to signature", "the hours from `generated_at` to `signature.signed_at`"),
    ("Signed by", "`signature.principal`, followed where `signature.delegated` is true by the "
                  "statement that the signature was entered under delegation and the decision "
                  "in `signature.decision` that authorised it, as the report's Signed by cell "
                  "gives it; a signature holding neither key shows the principal alone, which "
                  "says only that the report records no delegation"),
)
_ACHIEVED = "Judged achieved"
#: The values that name no model: mixed and unrecorded, the tokens-by-model names for tokens
#: from more than one model and for a run recorded before the model was captured; UNMEASURED,
#: which the older Cost section's `model` figure reads where the stamps recorded none; and
#: NOT MEASURED, the word any other unmeasured figure reads.
_NO_MODEL = (retro.MODEL_MIXED, retro.MODEL_UNRECORDED, UNMEASURED, NOT_MEASURED)


def _signed_reports(root) -> list[dict]:
    """Every report of record carrying a signature, oldest signature first."""
    out = []
    for p in sorted(report_dir(root).glob("RPT*.json")):
        try:
            rep = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ReportError(outside_text.own(
                    "{value} could not be read: {exc}",
                    value=_rel(Path(root), p),
                    exc=exc)) from exc
        sig = rep.get("signature") or {}
        if sig.get("principal") and _at(sig.get("signed_at")):
            out.append(rep)
    return sorted(out, key=_signed_key)


def _signed_key(rep: dict) -> tuple:
    """Signing time, then report id: the order "latest signed" means."""
    return _at(rep["signature"]["signed_at"]), str(rep.get("report_id"))


def _section_of(rep: dict, key: str) -> dict:
    return next((s for s in rep.get("sections") or [] if s.get("key") == key), {})


def _evidence_cell(value) -> str:
    """One table cell. Never empty: an empty cell breaks the compact table style, and a blank
    cannot be told apart from a value left out on purpose, so a missing value reads not
    recorded."""
    text = " ".join(str(value).split()).replace("|", r"\|")
    return text or "not recorded"


def _evidence_models(rep: dict) -> str:
    """The models `rep` priced, in the order it holds them: its `cost_prices` rows, else its
    tokens-by-model rows that name a model, else the `model` figure of its Cost section, which
    the oldest reports (RPT0002 to RPT0005) carry in place of those rows. The
    `price_table` it carries is the catalogue it priced from, not a model it priced, so it is
    never read. Empty when none names one, which the cell reads as not recorded."""
    def names(key: str, field: str) -> list[str]:
        return [str(v) for row in _section_of(rep, key).get("rows") or []
                if (v := (row.get(field) or {}).get("value")) and v not in _NO_MODEL]
    figure = (((_section_of(rep, "cost").get("figures") or {}).get("model") or {})
              .get("value"))
    older = [str(figure)] if figure and figure not in _NO_MODEL else []
    return ", ".join(names("cost_prices", "price_model") or names("cost", "model_name") or older)


def _evidence_harness(rep: dict) -> str:
    """The `harnesses` figure of `rep`'s Cost section as filed; empty for a report filed before
    the figure existed, which the cell reads as not recorded."""
    return str((((_section_of(rep, "cost").get("figures") or {}).get("harnesses") or {})
                .get("value")) or "")


def _evidence_row(rep: dict) -> tuple[str, str]:
    """`(run, table line)` for one report, each cell read from the field its column names."""
    goal = _section_of(rep, "goal")
    verdict = ((goal.get("figures") or {}).get("goal_verdict")
               or goal.get("not_measured") or {}).get("value", "not recorded")
    note = ((goal.get("figures") or {}).get("goal_verdict_note") or {}).get("value", "")
    got = page_dollars_per_point(rep)
    dollars = got[0].get("value") if got else "not recorded"
    built, signed = _at(rep.get("generated_at")), _at(rep["signature"]["signed_at"])
    hours = f"{(signed - built).total_seconds() / 3600:.1f}" if built else "not recorded"
    cells = (rep.get("run_id"), rep.get("report_id"), verdict,
             "-" if verdict == _ACHIEVED else note, dollars, _evidence_models(rep),
             _evidence_harness(rep), hours,
             signed_by(rep["signature"]))
    return str(rep.get("run_id")), "| " + " | ".join(_evidence_cell(c) for c in cells) + " |"


def render_evidence(reports: list[dict]) -> str:
    """The generated region: the newest report covered, the table and its legend."""
    latest: dict[str, dict] = {}
    for rep in reports:                          # oldest signature first, so the last one wins
        latest[str(rep.get("run_id"))] = rep
    if not latest:
        return "No report of record has been signed yet.\n"
    newest = reports[-1]
    rows = sorted(latest.values(), key=lambda r: _at(r["signature"]["signed_at"]), reverse=True)
    lines = [f"The newest report this page covers is {newest.get('report_id')}, signed at "
             f"{newest['signature']['signed_at']}.", "",
             "Each column reads one field of the report its row names:", ""]
    lines += [f"- {column}: {field}." for column, field in EVIDENCE_COLUMNS]
    # The table ends the region, as on the generated surface page, so the END marker follows
    # a table rather than a list.
    lines += ["", "| " + " | ".join(c for c, _ in EVIDENCE_COLUMNS) + " |",
              "|" + " --- |" * len(EVIDENCE_COLUMNS)]
    lines += [_evidence_row(rep)[1] for rep in rows]
    return "\n".join(lines) + "\n"


def _page_rows(region: str) -> dict[str, str]:
    """`{run: table line}` for each row of the page's generated table."""
    out = {}
    for line in region.splitlines():
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if line.startswith("|") and cells and cells[0] not in ("Run", "---"):
            out[cells[0]] = line.strip()
    return out


def cmd_evidence(args: argparse.Namespace) -> int:
    """Write the evidence table between the page's markers, or `--check` it against the reports.

    A report signed after the newest one the page names, or any signed report when the page
    names none, is not yet on the page: `--check` prints that and does not fail on it, so a
    sprint close never turns the check red. A cell that differs from the reports the page
    names is drift, and exits 1 naming its run.
    """
    import docgen  # noqa: PLC0415 - the one marker parser, loaded only by this verb
    root = Path(args.root)
    page = Path(args.out) if Path(args.out).is_absolute() else root / args.out
    if not page.is_file():
        outside_text.tell(
            "error: no page at {out} - create it with {begin} and {end} around the table first",
            out=args.out,
            begin=outside_text.trusted(docgen.BEGIN, "word"),
            end=outside_text.trusted(docgen.END, "word"),
            to=sys.stderr)
        return 2
    text = page.read_text(encoding="utf-8")
    try:
        reports = _signed_reports(root)
        start, end = docgen.find_region(text, args.out)
    except (ReportError, docgen.MarkerError) as exc:
        outside_text.tell("error: {exc}", exc=exc, to=sys.stderr)
        return 2
    if not args.check:
        new = docgen.splice(text, render_evidence(reports), args.out)
        if new != text:
            sdlc_md.atomic_write(page, new)
        outside_text.tell(
            "evidence: {value} {out}",
            value=outside_text.own("wrote") if new != text else outside_text.own("no change to"),
            out=args.out)
        return 0
    region = text[start:end]
    named = {line.split("|")[2].strip() for line in _page_rows(region).values()}
    on_page = [_signed_key(r) for r in reports if r.get("report_id") in named]
    cut = max(on_page) if on_page else None
    # A page naming no report was built before any was signed: every signed report is newer.
    covered = [r for r in reports if cut is not None and _signed_key(r) <= cut]
    newer = [r for r in reports if r not in covered]
    want = render_evidence(covered)
    drift = want.strip() != region.strip()
    if drift:
        have, need = _page_rows(region), dict(_evidence_row(r) for r in covered)
        runs = sorted(run for run in set(have) | set(need) if have.get(run) != need.get(run))
        for run in runs:
            outside_text.tell(
                "evidence: {out} differs from the reports for {run}",
                out=args.out,
                run=run)
        if not runs:
            rows_moved = [ln.strip() for ln in region.splitlines() if ln.startswith("|")] != \
                [ln for ln in want.splitlines() if ln.startswith("|")]
            where = "in the order or number of its table rows" if rows_moved else \
                "outside the table rows"
            outside_text.tell(
                "evidence: {out} differs from the reports {where}",
                out=args.out,
                where=where)
    for rep in newer:
        outside_text.tell(
            "evidence: {value} ({value2}, signed {signed_at}) is not yet on the page; regenerate "
            "with `sprint_report.py evidence --out {out}`",
            value=rep.get('run_id'),
            value2=rep.get('report_id'),
            signed_at=rep['signature']['signed_at'],
            out=args.out)
    if not drift:
        outside_text.tell("evidence: {out} matches the signed reports it names", out=args.out)
    return 1 if drift else 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="The end-of-sprint report: delivered, cost, velocity.")
    p.add_argument("--root", default=".")
    sub = p.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("operator-summary",
                       help="The decision-grade page an operator leads from: what shipped, "
                            "what was rejected, what is carried and where it is filed, what it "
                            "cost, and what to overturn. Derived from the record - no party to "
                            "the decision writes a word of it.")
    o.add_argument("--id", required=True, metavar="RETROxxxx")
    o.add_argument("--format", choices=["text", "json"], default="text")
    o.set_defaults(func=cmd_operator_summary)
    c = sub.add_parser("checklist",
                       help="The compulsory sprint checklist: one row per stage of the cycle "
                            "plus the figures a close re-derives. Non-zero while any item is "
                            "outstanding.")
    c.add_argument("--id", required=True, metavar="RETROxxxx")
    c.add_argument("--format", choices=["text", "json"], default="text")
    c.set_defaults(func=cmd_checklist)
    s = sub.add_parser("show", help="Compose and print the sprint report for a retro.")
    s.add_argument("--id", required=True, metavar="RETROxxxx")
    s.add_argument("--tokens", type=int, default=None, help="sprint actual token total (interactive)")
    s.add_argument("--elapsed-hours", dest="elapsed_hours", type=float, default=None,
                   help="sprint elapsed hours for the primary velocity (interactive)")
    s.add_argument("--format", choices=["text", "json"], default="text")
    s.set_defaults(func=cmd_show)
    b = sub.add_parser("build", help="Build the REPORT OF RECORD for a run: every figure "
                                     "derived from the run's own artefacts and carrying its "
                                     "source. Exits 2 on a figure with no source.")
    b.add_argument("--run", default=None, metavar="RUN-...", help="the run to report on")
    b.add_argument("--id", default=None, metavar="RETROxxxx", help="the run's retro")
    # `text` and `json`, defaulting to `text`, like every other `--format` in the family.
    # `text` here IS the Markdown rendering - it is what a reader reads.
    b.add_argument("--format", choices=["text", "json"], default="text")
    b.add_argument("--write", action="store_true",
                   help="refused: a report of record is filed only by `sprint.py close`, "
                        "which names the command to run")
    b.set_defaults(func=cmd_build)
    r = sub.add_parser("render", help="Render a filed report. The HTML is generated on demand "
                                      "and never written into the tree (D2a).")
    r.add_argument("--report", required=True, metavar="RPTxxxx")
    # NOT `--format`: this chooses which RENDERING to produce, and `--format` is spelled one
    # way family-wide (`text`/`json`, defaulting to `text`). Borrowing the name for a
    # different question is what makes an agent probe --help for a switch it already knows.
    r.add_argument("--to", choices=["markdown", "html"], default="markdown",
                   help="which rendering to produce")
    r.add_argument("--out", default=None, help="write to this path instead of stdout")
    r.set_defaults(func=cmd_render)
    k = sub.add_parser("check", help="Is a filed report still true of the tree? Re-derives it "
                                     "and names every figure that moved. Non-zero when it has.")
    k.add_argument("--report", required=True, metavar="RPTxxxx")
    k.set_defaults(func=cmd_check)
    e = sub.add_parser("evidence", help="Write the signed reports of record as one evidence "
                                        "table between a page's generation markers: one row per "
                                        "run from its latest signed report.")
    e.add_argument("--out", required=True, metavar="PAGE",
                   help="the page to write, relative to the root; it must carry the markers")
    e.add_argument("--check", action="store_true",
                   help="write nothing; exit 1 naming each run whose row differs from the "
                        "reports the page names, and note a report signed after them")
    e.set_defaults(func=cmd_evidence)
    d = sub.add_parser("disclose", help="Add a delegation statement to a signed report: its "
                                        "signature gains `delegated` and the accepted decision, "
                                        "and its twin is re-rendered. The run record, the "
                                        "fingerprint and the reports index are not written.")
    d.add_argument("--report", required=True, metavar="RPTxxxx")
    d.add_argument("--decision", required=True, metavar="Dnnnn",
                   help="the accepted decision in sdlc-studio/decisions.md that authorised the "
                        "signature")
    d.set_defaults(func=cmd_disclose)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


# EVERY ROSTER ENTRY RESOLVES, CHECKED AT IMPORT. Placed at the END of the module rather
# than beside the roster, because the resolvers are defined below it - run there, this check
# refuses the module's own first entry. An entry naming a resolver this module does
# not define fails only when the close reaches that item - minutes into a close, on the one run
# that needed it - and an entry naming an attribute that exists but is not CALLABLE fails the
# same way, one line later. Both are typos, both are cheap to find here, and neither is
# something a reader of the roster can see by looking at it.
for _item in CHECKLIST:
    _name = _item.get("resolver") or ""
    _fn = globals().get(_name)
    if _fn is None:
        raise RuntimeError(
            outside_text.own(
                    "checklist item {value} names resolver {_name}, which this module does not "
                    "define - the close would fail on that item and nowhere earlier",
                    value=repr(_item.get('id')),
                    _name=repr(_name)))
    if not callable(_fn):
        raise RuntimeError(
            outside_text.own(
                    "checklist item {value} names resolver {_name}, which exists but is not "
                    "callable - an attribute that merely EXISTS satisfies a presence test and "
                    "still cannot resolve the item",
                    value=repr(_item.get('id')),
                    _name=repr(_name)))
del _item, _name, _fn

if __name__ == "__main__":
    raise SystemExit(outside_text.run(main, catch=False))
