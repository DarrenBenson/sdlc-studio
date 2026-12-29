#!/usr/bin/env python3
"""SDLC Studio pipeline status.

Deterministic census of the four pillars (Requirements, Code, Tests, Reviews)
and the next-step hint. `dashboard` prints the finished Visual Dashboard, so the
agent relays it as it stands; the JSON forms stay for tools. Live metrics that need to run the project's
own toolchain (lint, type-check, coverage) are deliberately left out - the
script reports artifact-derived state; Claude runs the live checks.

Subcommands:
  pillars  Census of artifacts and reviews as JSON/text (default).
  dashboard  The Visual Dashboard, rendered from the same census (`render_dashboard`).
  hint     The single next action from the mechanical priority ladder.
  start    One session-start digest of what is owed (`cmd_start`).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import outside_text, sdlc_md  # noqa: E402
import digest  # noqa: E402


def _print_update_notice(root: str) -> None:
    """Surface a one-line skill-update notice on status/hint - the skill's
    'on first use' check. Fully guarded: a disabled config / offline / any error is
    silent and never affects the status output."""
    try:
        import version_check as vc  # sibling; lazy so status never hard-depends on it
        enabled = bool(sdlc_md.project_override(root, "version_check.enabled", True))
        ttl = sdlc_md.project_override(root, "version_check.ttl_hours", vc.DEFAULT_TTL_HOURS)
        try:
            ttl = float(ttl)
        except (TypeError, ValueError):
            ttl = vc.DEFAULT_TTL_HOURS
        line = vc.notice(vc.check(ttl_hours=ttl, enabled=enabled))
        if line:
            print(line)
    except Exception:  # noqa: BLE001 - the version check must never break status/hint
        pass


def workspace_advisory(repo_root: Path | str) -> str | None:
    """One-line advisory when the sdlc-studio/ workspace carries uncommitted or
    untracked artifact changes - another session may be mid-flight. Informational
    only: names the artifact ids (or files), guesses no authorship, never blocks,
    and degrades silently when git (or a repo) is absent."""
    import subprocess
    root = Path(repo_root)
    try:
        proc = subprocess.run(["git", "status", "--porcelain", "--", "sdlc-studio/"],
                              cwd=root, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None  # not a git repo - nothing to say
    names: list[str] = []
    for line in proc.stdout.splitlines():
        # a rename line reads 'R  old -> new': name BOTH ids (the vanished old
        # one is exactly what another session would go looking for)
        for path in line[3:].split(" -> "):
            path = path.strip().strip('"')
            rec = sdlc_md.extract_record_id(Path(path).stem)
            label = sdlc_md.norm_id(rec) if rec else Path(path).name
            if label and label not in names:
                names.append(label)
    if not names:
        return None
    shown = ", ".join(names[:6]) + (f" (+{len(names) - 6} more)" if len(names) > 6 else "")
    return (f"workspace has uncommitted artifact changes: {shown} - "
            f"another session may be mid-flight; check before filing or planning")


def _config_summary(repo_root: Path) -> dict | None:
    """Representative defaults read from config-defaults.yaml.

    Reads the single source via config.py. Lazy + graceful: if PyYAML is absent
    the census still works (the stdlib core has no hard YAML dependency).
    """
    try:
        import config  # sibling script; scripts dir is on sys.path
        return {
            "schema_version": config.get(repo_root, "schema_version"),
            "coverage": config.get(repo_root, "coverage"),
        }
    except Exception:  # pragma: no cover - PyYAML missing or unreadable config
        return None


def count_by_status(type_: str, repo_root: Path) -> dict:
    """Tally a type's files by canonical Status, plus a total.

    Decorated statuses (`Done (v2.66.0)`) collapse to their vocabulary token
    (`Done`) so the tally and done-percentages are correct; consultations files
    are excluded by `artifact_files`.
    """
    vocab = sdlc_md.status_vocab(type_, repo_root)
    # Context tiering: when digests are enabled, a closed artefact's status comes from the
    # digest keyed by filename, so its original is never read - the enumeration skips the
    # is-artifact read for those trusted names. Dormant (empty map) below the threshold, so a
    # small repo reads every original exactly as before.
    dfiles = digest.status_by_file(repo_root)
    counts: dict[str, int] = {}
    total = 0
    for path, text in sdlc_md.iter_artifact_files(type_, repo_root, trust_names=set(dfiles)):
        total += 1
        if text is None and path.name in dfiles:
            raw = dfiles[path.name] or "Unknown"          # from the digest: no read
        else:
            raw = sdlc_md.extract_field(text or "", "Status") or "Unknown"
        status = sdlc_md.canonical_status(raw, vocab) or "Unknown"
        counts[status] = counts.get(status, 0) + 1
    return {"total": total, "by_status": counts}


#: The persona registry's own index files - an index is not a persona.
PERSONA_INDEX_NAMES = frozenset({"index.md", "_index.md"})


def personas_present(repo_root: Path | str) -> bool:
    """Whether the project declares any persona, wherever it keeps them: the registry
    (`personas/index.md`) naming at least one, a persona card under `personas/`, or the legacy
    flat `personas.md`. A seeded registry with no entries declares nobody - that is the honest
    "no personas yet". Reading `personas.md` alone sent every project whose registry init's
    guided flow seeds back to the persona rung for ever. A card whose `# ` title is still the
    template's `{{...}}` slot names nobody either, so a copy of the template is not a persona.
    `validate.py personas` warns on a card's title through the same reader and the same test
    (`read_card`, `persona_card_names_nobody`), so on a card both read the two cannot disagree
    on whether its title is still the slot."""
    base = Path(repo_root) / "sdlc-studio"
    if (base / "personas.md").exists():
        return True
    pdir = base / "personas"
    if pdir.is_dir() and any(p.name not in PERSONA_INDEX_NAMES and _names_a_persona(p)
                             for p in pdir.glob("*.md")):
        return True
    return bool(sdlc_md.persona_registry(repo_root).entries)


def _names_a_persona(card: Path) -> bool:
    """False only for a card whose title is still an unfilled template slot. The card is read as
    `validate.py personas` reads it, a byte that is not UTF-8 replaced; a card that cannot be
    read at all still counts, as every card did before."""
    import validate  # noqa: PLC0415 - deferred: only a project with cards pays for the import
    try:
        text, _ = validate.read_card(card, "warning")
    except OSError:
        return True
    return not validate.persona_card_names_nobody(text)


BACKLOG_TYPES: tuple[str, ...] = ("cr", "story", "epic", "bug", "rfc", "issue")


def backlog(repo_root: Path, types: tuple[str, ...] | None = None) -> dict:
    """Per-type census of the NON-terminal (open) artefacts, grouped by status, from a file
    census. Terminal detection uses the shared vocab's full terminal set via
    `sdlc_md.is_terminal_status`, not a hardcoded Done/Closed subset here, so every terminal
    status is excluded. Returns {type: {count, by_status: {status: [ids]}}}."""
    root = Path(repo_root)
    types = types or BACKLOG_TYPES
    result: dict = {}
    for t in types:
        vocab = sdlc_md.status_vocab(t, root)
        by_status: dict[str, list[str]] = {}
        count = 0
        for path in sdlc_md.artifact_files(t, root):
            raw = sdlc_md.extract_field(sdlc_md.read_text_safe(path), "Status") or "Unknown"
            st = sdlc_md.canonical_status(raw, vocab) or raw
            if sdlc_md.is_terminal_status(t, st):
                continue
            by_status.setdefault(st, []).append(sdlc_md.extract_record_id(path.stem) or path.stem)
            count += 1
        for ids in by_status.values():
            ids.sort(key=sdlc_md.norm_id)
        result[t] = {"count": count, "by_status": by_status}
    return result


def _two_backlog_summary(data: dict) -> dict:
    """Partition the per-type backlog into the two backlogs (G4): the DISCOVERY backlog (the
    options funnel - RFCs, CRs and Issues, discovery items not yet committed as work) and the
    DELIVERY backlog (epics, stories, bugs - sized work ready to deliver). This is dual-track
    agile / upstream Kanban: discovery feeds delivery. Driven by the shared `sdlc_md.is_discovery`,
    so status and the planner agree on which side of the line a type is on. Additive: the per-type
    keys are unchanged; this is a summary beside them."""
    def group(is_disc: bool) -> dict:
        present = {t: v for t, v in data.items()
                   if sdlc_md.is_discovery(t) == is_disc and v.get("count")}
        return {"count": sum(v["count"] for v in present.values()), "types": sorted(present)}
    return {"discovery": group(True), "delivery": group(False)}


# Statuses a Discovery item can sit in without awaiting refinement: parked on purpose (Deferred /
# Blocked on an external dependency / Paused). A Blocked item cannot be refined until unblocked and
# a Deferred one was parked deliberately, so nudging either is a false prompt. NOT terminal (those
# are excluded separately) and NOT the intake states (a Proposed CR / Draft RFC / Open Issue DOES
# await refinement - that is the whole point).
_PARKED_STATUSES = frozenset({"Blocked", "Deferred", "Paused"})


def discovery_awaiting(repo_root: Path | str) -> dict:
    """The Discovery-backlog items still awaiting decomposition: a live, non-parked RFC/CR/Issue
    with NO children yet. This is the depth of the options funnel that is not yet deliverable work
    - a request awaiting `refine`, an Issue awaiting `triage`. Surfaced at the hint so the
    dual-track is visible from the first command an operator reaches for, not only in
    `status backlog`. Returns `{count, ids}` (ids sorted). Excluded: an item already decomposed (In
    Progress, delivered via its children), a terminal item, and a deliberately PARKED item
    (Deferred/Blocked/Paused) - nudging the parked ones is a false prompt."""
    root = Path(repo_root)
    ids: list[str] = []
    for type_ in sdlc_md.DISCOVERY_TYPES:
        vocab = sdlc_md.status_vocab(type_, root)
        for p in sdlc_md.artifact_files(type_, root):
            text = sdlc_md.read_text_safe(p)  # a corrupt artefact must not abort the sweep
            status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
            if (not status or sdlc_md.is_terminal_status(type_, status)
                    or status in _PARKED_STATUSES):
                continue
            rid = sdlc_md.extract_record_id(p.stem) or p.stem
            if not sdlc_md.children_of(root, rid):
                ids.append(rid)
    return {"count": len(ids), "ids": sorted(ids)}


def cmd_backlog(args: argparse.Namespace) -> int:
    """List the non-terminal artefacts, split into the request backlog (intake) and the product
    backlog (deliverable), each grouped by type and status (the deterministic backlog answer)."""
    root = Path(args.root)
    types = (args.type,) if args.type else BACKLOG_TYPES
    data = backlog(root, types)
    if args.format == "json":
        out = dict(data)
        out["backlogs"] = _two_backlog_summary(data)  # additive; per-type keys unchanged
        print(json.dumps(out, indent=2))
        return 0
    total = sum(v["count"] for v in data.values())
    if total == 0:
        outside_text.tell("backlog: empty - no non-terminal artefacts.")
        return 0
    outside_text.tell("Backlog: {total} non-terminal artefact(s)", total=total)
    # Two backlogs (dual-track): the DISCOVERY backlog is the options funnel - a request is not
    # committed work until it is decomposed; counting it as backlog overstates what is ready to
    # deliver. The DELIVERY backlog is the sized work. Split so the two are never conflated.
    # A discovery item WITH children is delivered through them, not awaiting refinement - the
    # child test `discovery_awaiting` applies. It is listed apart, with its children, so the
    # refine heading counts only what still needs refining and no open request drops out.
    delivering: list[tuple[str, str, list[str]]] = []
    with sdlc_md.corpus_cache():
        for t in types:
            if not sdlc_md.is_discovery(t) or not (data.get(t) or {}).get("count"):
                continue
            v = data[t]
            for st in list(v["by_status"]):
                keep = []
                for rid in v["by_status"][st]:
                    kids = [cid for cid, _ in sdlc_md.children_of(root, rid)]
                    if kids:
                        delivering.append((rid, st, kids))
                    else:
                        keep.append(rid)
                v["count"] -= len(v["by_status"][st]) - len(keep)
                if keep:
                    v["by_status"][st] = keep
                else:
                    del v["by_status"][st]
    for label, hint, is_disc in (
            ("Discovery backlog", "options - refine requests / triage issues before it is work", True),
            ("Delivery backlog", "sized work, ready to deliver", False)):
        present = [t for t in types
                   if sdlc_md.is_discovery(t) == is_disc and (data.get(t) or {}).get("count")]
        if not present and not (is_disc and delivering):
            continue
        subtotal = sum(data[t]["count"] for t in present)
        print(f"\n{label} ({hint}): {subtotal}")
        for t in present:
            v = data[t]
            print(f"  {t}: {v['count']}")
            for st, ids in sorted(v["by_status"].items()):
                print(f"    {st}: {', '.join(ids)}")
        if is_disc and delivering:
            outside_text.tell(
                "  in delivery via their children (decomposed, nothing to refine): {count}",
                count=len(delivering))
            for rid, st, kids in sorted(delivering, key=lambda d: sdlc_md.norm_id(d[0])):
                print(f"    {rid} ({st}) -> {', '.join(kids)}")
    return 0


def _pct_done(census: dict, done_states: tuple[str, ...]) -> int:
    """Percentage of a census in any of the done_states (0 if empty)."""
    total = census["total"]
    if not total:
        return 0
    done = sum(census["by_status"].get(s, 0) for s in done_states)
    return round(100 * done / total)


def _verify_lane(repo_root: Path) -> dict:
    """The AC-verification lane: from `verify-report.json`, surface stories with
    unverified ACs (`no`/`stale` failures) and the manual-AC count as their own line - so
    env-bound / manual ACs read as 'deferred', not as silent gaps. Empty when no report."""
    report = sdlc_md.read_json(repo_root / "sdlc-studio" / ".local" / "verify-report.json", {})
    stories = report.get("stories", {})
    entries = stories.values() if isinstance(stories, dict) else stories
    unverified = sum(1 for s in entries if s.get("failed", 0) or s.get("stale", 0))
    manual = sum(s.get("manual", 0) for s in entries)
    return {"has_report": bool(stories), "stories_with_unverified_acs": unverified,
            "manual_acs": manual}



def open_run(repo_root: Path | str) -> dict | None:
    """The open run, as the dashboard reports it - or None when none is open.

    AGENTS.md makes `/sdlc-studio status` step two of every session, including after a context
    reset, and it answered nothing about the run the reader was standing in: no id, no rung, no
    Sprint Goal, no batch, no remaining count.

    THREE STATES, not two. `None` means no run is open; a dict with `unreadable` set means a
    run-state file exists and does not parse. Reporting the second as the first orphans the very
    run it failed to read, so they are kept apart all the way to the renderer.

    Nothing here defines what `remaining` means. `handoff._classify` owns that predicate -
    terminal via `sdlc_md.terminal_statuses`, with terminal-but-not-delivered counted as dropped
    rather than remaining - and this asks it through `handoff.remaining_count`, the entry point
    that reads the predicate without `build`'s conformance and readiness passes, so the
    dashboard and the handoff cannot answer the same question differently. The
    rung/Sprint-Goal labelling is `sprint.run_opened_line`'s
    convention, which exists precisely because a bare `goal=` read as either.
    """
    from lib import run_state   # THE shared reader; this must not be a second one

    root = Path(repo_root)
    try:
        raw = run_state.read(root)
    except run_state.RunStateError as exc:
        return {"unreadable": True, "path": str(root / run_state.REL), "error": str(exc)}
    if not raw:
        return None
    # STRUCTURALLY malformed is a FOURTH state, and it used to escape. `read` guarantees the
    # file parsed and is an object; it guarantees nothing about the shape of what is inside.
    # A `batch` that is not a list, or an `outcome` that is not a string, raised straight out
    # of here into `gather` and took the whole four-pillar dashboard - and `hint` - down with
    # it. The command AGENTS.md makes step two of every session must not die on a half-written
    # record; it must NAME it. Every field read below is therefore total.
    if str(raw.get("outcome") or "").strip().lower() != "running":
        return None
    batch = raw.get("batch")
    out = {
        "unreadable": False,
        "run_id": raw.get("run_id"),
        "rung": raw.get("goal") or "unset",
        "sprint_goal": str(raw.get("sprint_goal") or "").strip() or None,
        "batch": len(batch) if isinstance(batch, (list, tuple)) else None,
        "remaining": None,
    }
    try:
        import handoff   # local: the dashboard borrows the handoff's predicate, not its weight
        # the predicate, without `build`'s conformance and readiness passes - 62 s on
        # this corpus for a number the run line prints as one integer.
        out["remaining"] = handoff.remaining_count(root)
    except Exception:  # noqa: BLE001 - an unreportable remaining count is not a missing run
        out["remaining"] = None
    return out


def render_run_line(run: dict | None) -> str:
    """One line naming the run, or stating plainly that there is none.

    An absence is an ANSWER here, not a silence: a dashboard that simply omits the run line
    leaves a reader unable to tell "no run" from "this build does not report runs".
    """
    if run is None:
        return outside_text.own("Run:          no run open")
    if run.get("unreadable"):
        return (f"Run:          UNREADABLE run state at {run['path']} - {run['error']}. "
                f"A run may be open; this is not the same as none.")
    goal = f'sprint-goal="{sdlc_md.one_line(run["sprint_goal"])}"' if run["sprint_goal"] else "sprint-goal=unset"
    remaining = "unknown" if run["remaining"] is None else run["remaining"]
    batch = "unknown" if run["batch"] is None else run["batch"]
    return (f"Run:          {run['run_id']} (rung={run['rung']}, {goal}, "
            f"batch={batch}, remaining={remaining})")

def awaiting_signature_lines(repo_root: Path | str) -> list[str]:
    """One line per run closed and awaiting its signature, from the tracked run records every
    clone holds (`run_state.awaiting_signature`), each with its run and report and the command
    that signs it; [] when none waits. A run held open and not yet closed files no record, so it
    is never counted. A record that cannot be read is named, never read as none."""
    from lib import run_state   # THE shared reader; this must not be a second one

    try:
        waiting = run_state.awaiting_signature(Path(repo_root))
    except run_state.RunStateError as exc:
        return [f"Awaiting signature: UNREADABLE - {exc}. A run may be waiting; this is not "
                f"the same as none."]
    return [outside_text.said("Awaiting signature: {run} on {report} - {step}",
                              run=r.get("run_id"), report=r.get("report"),
                              step=_sign_step(r, len(waiting) > 1)) for r in waiting]


def _sign_step(record: dict, many: bool) -> str:
    """The signing command for one awaiting run: the skill form first, the script form after
    it on the same line (US1450). `--report` rides on both when more than one run waits."""
    who = "<the operator who signs>"
    rep = f" --report {record.get('report')}" if many else ""
    who = outside_text.trusted(who, "text")
    rep = (outside_text.said(" --report {report}", report=record.get("report")) if many else
           outside_text.trusted("", "text"))
    return outside_text.said('/sdlc-studio sprint sign "{who}"{rep} '
                             '(without the skill command: sprint.py sign "{who}"{rep})',
                             who=who, rep=rep)


def signing_steps(repo_root: Path | str) -> list[str]:
    """The NEXT STEPS signing lines for the dashboard: one `_sign_step` per run awaiting its
    signature, the unreadable-record line when a record cannot be read; [] when none waits."""
    from lib import run_state

    try:
        waiting = run_state.awaiting_signature(Path(repo_root))
    except run_state.RunStateError:
        return awaiting_signature_lines(repo_root)
    return [_sign_step(r, len(waiting) > 1) for r in waiting]


def blocked_lines(repo_root: Path | str, run: dict | None) -> list[str]:
    """One line per unit the open run holds blocked by `sprint decision defer --block`, read from
    the run state's `blocked_units` with the unit's own status beside it: a bug has no Blocked
    status, so without this line it reads as an ordinary open unit. [] with no open run, an
    unreadable one (the run line already names it), or none held."""
    if not run or run.get("unreadable"):
        return []
    from lib import run_state   # THE shared reader; this must not be a second one

    root = Path(repo_root)
    try:
        held = (run_state.read(root) or {}).get("blocked_units") or []
    except run_state.RunStateError:
        return []
    lines, seen = [], set()
    for uid in (held if isinstance(held, list) else []):
        norm = sdlc_md.norm_id(str(uid))
        if norm in seen:
            continue
        seen.add(norm)
        hit = sdlc_md.find_by_id(root, norm)
        raw = (sdlc_md.extract_field(sdlc_md.read_text_safe(hit[0]) or "", "Status") or ""
               if hit else "")
        shown = ((sdlc_md.canonical_status(raw, sdlc_md.status_vocab(hit[1], root))
                  or raw.strip()) if hit else "") or "no artefact on disk"
        # in its file's spelling, never the norm_id key; as stored when no file has it
        if not hit or shown in sdlc_md.status_vocab(hit[1], root):
            shown = outside_text.trusted(shown, "word")
        lines.append(outside_text.said(
            "Blocked:      {unit} ({shown}) - held by `sprint decision defer --block` on the "
            "run state until `sprint decision resolve` answers it",
            unit=sdlc_md.display_id(root, str(uid)), shown=shown))
    return lines


_UNSET = object()


def gather(repo_root: Path, *, run=_UNSET) -> dict:
    """Compute all four pillars from the artifact files and review state. A caller that has
    already read the open run (the text dashboard prints it before the census) passes it as
    `run`, so the batch is classified once per invocation rather than twice."""
    base = repo_root / "sdlc-studio"
    epics = count_by_status("epic", repo_root)
    stories = count_by_status("story", repo_root)
    test_specs = count_by_status("test-spec", repo_root)
    bugs = count_by_status("bug", repo_root)
    workflows = count_by_status("workflow", repo_root)

    review_state = sdlc_md.read_json(base / ".local" / "review-state.json", {})
    review_files = sdlc_md.walk_glob(base / "reviews", "RV*.md")

    return {
        "generated_at": sdlc_md.now_iso8601(),
        "config": _config_summary(repo_root),
        # Explicitly null rather than omitted when no run is open, so a consumer can tell an
        # absent run from an older schema that never carried the key.
        "run": open_run(repo_root) if run is _UNSET else run,
        "requirements": {
            "prd": (base / "prd.md").exists(),
            "personas": personas_present(repo_root),
            "epics": epics,
            "stories": stories,
            "epics_ready_pct": _pct_done(epics, ("Ready", "Approved", "Done")),
            "stories_done_pct": _pct_done(stories, ("Done",)),
        },
        "code": {
            "trd": (base / "trd.md").exists(),
            "note": "run project lint/type-check/coverage live; not derivable from files",
        },
        "tests": {
            "tsd": (base / "tsd.md").exists(),
            "test_specs": test_specs,
            "verification": _verify_lane(repo_root),
        },
        "bugs": bugs,
        "workflows": workflows,
        "reviews": {
            "has_review_state": bool(review_state),
            "review_files": len(review_files),
            "latest": (base / "reviews" / "LATEST.md").exists(),
        },
        # The two-backlog split (dual-track), surfaced on the main dashboard - not only in
        # `status backlog` - so the Discovery vs Delivery divide is visible from the first command
        # an operator reaches for. `awaiting` is the Discovery depth not yet decomposed.
        "backlogs": {**_two_backlog_summary(backlog(repo_root)),
                     "awaiting": discovery_awaiting(repo_root)},
    }


def brief_line(data: dict, hint: dict) -> str:
    """The one-line summary `status --brief` prints, from the census and the hint."""
    req = data["requirements"]
    return outside_text.said(
        "SDLC: epics {epics} ({ready}% ready+), stories {stories} ({done}% done) | TRD {trd} "
        "| TSD {tsd} | reviews {reviews} | next /sdlc-studio {command}",
        epics=req["epics"]["total"], ready=req["epics_ready_pct"],
        stories=req["stories"]["total"], done=req["stories_done_pct"],
        trd=_yn(data["code"]["trd"]), tsd=_yn(data["tests"]["tsd"]),
        reviews=data["reviews"]["review_files"],
        command=outside_text.trusted(hint["next_command"], "word"))


# The pointer a JSON form that a template renders carries as its LAST key, so an agent that
# reads the JSON learns which template and which command lay it out (US1451).
RENDERED_BY = {
    "template": "help/status.md#visual-dashboard",
    "command": "/sdlc-studio status",
    "script": "status.py dashboard",
}


def _with_pointer(obj: dict) -> dict:
    """`obj` plus the `rendered_by` pointer as its last key; every earlier key is untouched."""
    return {**obj, "rendered_by": dict(RENDERED_BY)}


def cmd_pillars(args: argparse.Namespace) -> int:
    """Print the four-pillar census."""
    root = Path(args.root).resolve()
    if getattr(args, "brief", False):
        # Exactly one line: no run line, advisories or update notice, which would break the
        # contract that a caller can embed the output in a prompt or a status bar.
        with sdlc_md.corpus_cache():
            data = gather(root)
            print(render_dashboard(data, compute_hint(data, root), brief=True))
        return 0
    if args.format == "json":
        with sdlc_md.corpus_cache():
            print(json.dumps(_with_pointer(gather(root)), indent=2))
        return 0
    # FIRST, above the census, and BEFORE it: the reader arriving after a context reset needs
    # to know which run they are standing in before the corpus is walked, and a piped consumer
    # (an agent harness under a tool timeout) sees nothing until the line is flushed. The run
    # line is read from the run record and the batch's statuses, never from the census.
    run = open_run(root)
    print(render_run_line(run))
    sys.stdout.flush()
    # Every run closed and awaiting its signature, apart from the run above: a later run can
    # open while an earlier one waits, and each still needs the operator. After the flush, so
    # the run line reaches a pipe first.
    for line in awaiting_signature_lines(root):
        print(line)
    # Each unit the open run holds blocked on its own state, which a bug's Status cannot show.
    for line in blocked_lines(root, run):
        print(line)
    sys.stdout.flush()
    # ONE sweep over the corpus for the census and every advisory beneath it: `children_of`
    # walked and read all 2,340 files on each of its 45 gather calls and 189 advisory calls,
    # 53 to 115 seconds where the fixture now takes seconds.
    with sdlc_md.corpus_cache():
        data = gather(root, run=run)
        req = data["requirements"]
        outside_text.tell(
            "Requirements: PRD={value} personas={value2} epics={total} ({epics_ready_pct}% "
            "ready+) stories={total2} ({stories_done_pct}% done)",
            value=outside_text.own("yes") if req['prd'] else outside_text.own("no"),
            value2=outside_text.own("yes") if req['personas'] else outside_text.own("no"),
            total=req['epics']['total'],
            epics_ready_pct=req['epics_ready_pct'],
            total2=req['stories']['total'],
            stories_done_pct=req['stories_done_pct'])
        outside_text.tell(
            "Code:         TRD={value}",
            value=outside_text.own("yes") if data['code']['trd'] else outside_text.own("no"))
        outside_text.tell(
            "Tests:        TSD={value} test-specs={total}",
            value=outside_text.own("yes") if data['tests']['tsd'] else outside_text.own("no"),
            total=data['tests']['test_specs']['total'])
        outside_text.tell(
            "Bugs:         open={value} fixed={value2} total={total}",
            value=data['bugs']['by_status'].get('Open', 0),
            value2=data['bugs']['by_status'].get('Fixed', 0),
            total=data['bugs']['total'])
        outside_text.tell("Workflows:    total={total}", total=data['workflows']['total'])
        outside_text.tell(
            "Reviews:      files={review_files} latest={value}",
            review_files=data['reviews']['review_files'],
            value=outside_text.own("yes") if data['reviews']['latest'] else outside_text.own("no"))
        # THE REPORT OF RECORD, and whether it is still true of the tree. Computed HERE and not
        # only inside the renderer: an operator who reads `status` and never opens the report
        # would otherwise be told nothing, which is the state the stakeholder consult found.
        # Read-only, like everything else on this line.
        report = report_of_record_line(Path(args.root))
        if report:
            print(report)
        bl = data["backlogs"]
        disc, deliv = bl["discovery"], bl["delivery"]
        awaiting = bl["awaiting"]["count"]
        disc_types = f" ({', '.join(disc['types'])})" if disc["types"] else ""
        deliv_types = f" ({', '.join(deliv['types'])})" if deliv["types"] else ""
        outside_text.tell(
            "Backlogs:     Discovery={count}{disc_types}{value} · Delivery={count2}{deliv_types}",
            count=disc['count'],
            disc_types=disc_types,
            value=outside_text.own(", {awaiting} awaiting refine/triage", awaiting=awaiting) if awaiting else "",
            count2=deliv['count'],
            deliv_types=deliv_types)
        adv = workspace_advisory(Path(args.root))
        if adv:
            outside_text.tell("advisory: {adv}", adv=adv)
        import persona_gen  # lazy sibling: a provisional label nobody surfaces is never cleared
        prov = persona_gen.provisional_seats(Path(args.root))
        if prov:
            outside_text.tell(
                "advisory: {count} generated persona card(s) still provisional-unverified "
                "({value}{value2}) - review and accept them: persona_gen.py accept (or `persona "
                "review`)",
                count=len(prov),
                value=', '.join(prov[:3]),
                value2=outside_text.own("...") if len(prov) > 3 else "")
        offer = team_offer_advisory(Path(args.root))
        if offer:
            outside_text.tell("advisory: {offer}", offer=offer)
        import gate  # lazy sibling: one shared hook-gap message, so the two surfaces cannot drift
        gap = gate.hook_enablement_gap(args.root)
        if gap:
            outside_text.tell("advisory: {gap}", gap=gap)
        owed = close_owed_advisory(Path(args.root))
        if owed:
            outside_text.tell("advisory: {owed}", owed=owed)
        tri = backlog_triage_advisory(Path(args.root))
        if tri:
            outside_text.tell("advisory: {tri}", tri=tri)
        drift = installed_copy_drift_advisory(sdlc_md.resolve_root(args))
        if drift:
            outside_text.tell("advisory: {drift}", drift=drift)
        age = ageing_advisory(Path(args.root))
        if age:
            outside_text.tell("advisory: {age}", age=age)
        _print_update_notice(args.root)
        return 0


def ageing_advisory(repo_root: Path | str, *, today=None) -> str | None:
    """One line naming aged In Progress and stuck Blocked units - only when the
    project opted in via `flow.ageing_days` (absent = silent, the feature is off)."""
    import flow  # lazy sibling: the measurement lives in flow, status only surfaces it
    rep = flow.ageing_report(repo_root, today=today)
    if not rep or not (rep["flagged"] or rep["blocked"]):
        return None
    bits = []
    if rep["flagged"]:
        bits.append("in progress > " + f"{rep['days']}d: "
                    + ", ".join(f"{rid} ({age}d)" for rid, _s, age in rep["flagged"][:5])
                    + (f" +{len(rep['flagged']) - 5} more" if len(rep["flagged"]) > 5 else ""))
    if rep["blocked"]:
        bits.append("blocked: " + ", ".join(
            f"{rid} ({bd}d stuck)" if bd is not None else f"{rid} (blocked-age unresolvable)"
            for rid, bd, _a in rep["blocked"][:5]))
    return "work-item ageing - " + "; ".join(bits) + " (flow.py compute for the full read)"


def team_offer_advisory(repo_root: Path | str) -> str | None:
    """One-line meet-your-team offer: a PRD exists but no working-team seat card does.
    An offer, never a hint-ladder rung - the operator may happily stay on the shipped
    defaults, so this informs on status/hint and never blocks or nags a step."""
    root = Path(repo_root)
    if not (root / "sdlc-studio" / "prd.md").is_file():
        return None
    seats = root / "sdlc-studio" / "personas" / "seats"
    if seats.is_dir() and any(seats.glob("*.md")):
        return None
    return ("meet your team - `persona generate --team` grows named working seats from "
            "this project's PRD and stack (offer; the shipped defaults keep working)")


def compute_hint(data: dict, repo_root: Path) -> dict:
    """Mechanical next-step ladder. Judgment branches are left to Claude. The result also carries a
    `discovery` summary (how many Discovery items await refinement/triage) - additive, so the
    dual-track shows up at the hint without changing which rung the ladder picks. It REUSES the
    value `gather` already computed (a full-repo scan): `cmd_hint` runs both, so recomputing here
    would double the cost of the most-run command."""
    awaiting = (data.get("backlogs") or {}).get("awaiting")
    return {**_compute_hint_rung(data, repo_root),
            "discovery": awaiting if awaiting is not None else discovery_awaiting(repo_root)}


SDLC_DIR = "sdlc-studio"


def _onboarding_hint(repo_root: Path) -> dict | None:
    """If guided onboarding is under way, resuming it IS the next step - `init guided` walks the
    operator through the remaining docs to a first plan, so it takes precedence over the pipeline
    ladder below. A complete or absent onboarding returns None and the ordinary hint is used."""
    import init  # noqa: PLC0415 - deferred sibling; keeps the import graph lazy for the hot path
    state = init.read_onboarding(repo_root)
    if not state:
        return None
    # ASKED OF THE TREE, not only of the marker. A marker records what somebody last clicked;
    # passing the root lets a stage whose output already exists stop holding the hint, which is
    # what makes this answer falsifiable at all.
    stage = init.first_incomplete(state, repo_root)
    if not stage:
        # ADDITIVE, never a return. A fully superseded marker must not displace the pipeline
        # ladder - AC1 says the ordinary ladder answers - and returning a dict with no `reason`
        # gave `cmd_hint` a KeyError, turning the orientation command into a traceback. The
        # advisory is attached by the caller instead, beside the real answer.
        return None
    superseded = init.superseded_stages(repo_root, state)
    reason = (f"guided onboarding in progress - next stage: {stage}"
              + (f" (superseded and skipped: {', '.join(superseded)})" if superseded else ""))
    # a stage name comes from the marker file: the tool's word only when the code lists it
    if {stage, *superseded} <= set(init.ONBOARDING_STAGES):
        reason = outside_text.trusted(reason, "text")
    return {"next_command": "init guided", "reason": reason}


def superseded_marker_advisory(repo_root: Path) -> str | None:
    """One line when an onboarding marker is on disk and every stage it lists is already done.

    Named rather than silently skipped: a stale marker nobody is told about is one nobody ever
    removes, and this one sat for twelve days across a dozen closes. An ADVISORY rather than a
    hint, because the operator's next step is whatever the pipeline ladder says - the marker is
    just litter that used to outrank it.
    """
    import init  # noqa: PLC0415 - deferred sibling, as above
    state = init.read_onboarding(repo_root)
    if not state or init.first_incomplete(state, repo_root):
        return None
    superseded = init.superseded_stages(repo_root, state)
    if not superseded:
        return None
    return (f"a guided-onboarding marker is on disk and every stage it lists is already done in "
            f"this project ({', '.join(superseded)}) - it is SUPERSEDED and safe to remove: "
            f"`rm {SDLC_DIR}/.local/onboarding.json`")


def _compute_hint_rung(data: dict, repo_root: Path) -> dict:
    onboarding = _onboarding_hint(repo_root)
    if onboarding:
        return onboarding
    hint = _ladder(data, repo_root)     # every reason in it is a constant
    return {**hint, "reason": outside_text.trusted(hint["reason"], "text")}


def _ladder(data: dict, repo_root: Path) -> dict:
    """The next step by the pipeline's rungs, once no onboarding is under way."""
    req = data["requirements"]
    base = repo_root / "sdlc-studio"
    has_code = any((repo_root / d).exists() for d in ("src", "lib", "app", "cmd"))
    if not req["prd"]:
        return {"next_command": "prd generate" if has_code else "prd create",
                "reason": "no PRD yet"}
    # Lite profile collapses the pipeline to PRD -> story -> implement: the TRD/TSD/
    # persona/epic rungs are skipped, and their absence is never nagged.
    if sdlc_md.profile(repo_root) != "lite":
        if not data["code"]["trd"]:
            return {"next_command": "trd generate" if has_code else "trd create",
                    "reason": "no TRD yet"}
        if not data["tests"]["tsd"]:
            return {"next_command": "tsd", "reason": "no TSD yet"}
        if not req["personas"]:
            return {"next_command": "persona", "reason": "no personas yet"}
        if req["epics"]["total"] == 0:
            return {"next_command": "epic", "reason": "no epics yet"}
    if req["stories"]["total"] == 0:
        return {"next_command": "story", "reason": "no stories yet"}
    if (base / ".local" / "workflow-state.json").exists():
        return {"next_command": "resume workflow",
                "reason": "a workflow-state.json is present (judgment: confirm with the operator)"}
    return {"next_command": "story plan / story implement",
            "reason": "pipeline seeded; pick the next Ready story (judgment)"}


def _yn(flag: bool) -> str:
    return "yes" if flag else "no"


START_RECORD = "sdlc-studio/.local/start-last-run.json"
START_WINDOW = timedelta(hours=12)


def _session_id() -> str:
    """`SDLC_STUDIO_SESSION_ID`, else `CLAUDE_CODE_SESSION_ID`, else empty (no session known)."""
    return (os.environ.get("SDLC_STUDIO_SESSION_ID")
            or os.environ.get("CLAUDE_CODE_SESSION_ID") or "")


def write_start_record(root: Path) -> None:
    """Record this start run in `sdlc-studio/.local/start-last-run.json` (session id, UTC time).

    The one file `start` writes. Skipped when the root has no `sdlc-studio` directory."""
    if not (root / "sdlc-studio").is_dir():
        return
    record = {"session_id": _session_id() or None,
              "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    sdlc_md.atomic_write(root / START_RECORD, json.dumps(record, indent=2) + "\n")


def start_not_run_note(root: Path) -> str | None:
    """The NEXT STEPS line naming `start` as not run this session, or None when it has run.

    With a session id the record must hold that id; without one a record under 12 hours old
    counts. A record that cannot be read reads as not run, and the line says so."""
    cmd = "/sdlc-studio start (script form: status.py start)"
    path = root / START_RECORD
    if not path.is_file():
        return outside_text.own("{cmd} - not run this session", cmd=outside_text.trusted(cmd, "command"))
    try:
        record = json.loads(path.read_text(encoding="utf-8"))  # bare-read-ok: one known record, guarded below
        started = datetime.strptime(record["started_at"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=timezone.utc)
        recorded = record.get("session_id")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return outside_text.own("{cmd} - not run this session (the last-run record could not be read)",
                                cmd=outside_text.trusted(cmd, "command"))
    sid = _session_id()
    if sid:
        ran = recorded == sid
    else:
        ran = timedelta(0) <= datetime.now(timezone.utc) - started < START_WINDOW
    return None if ran else outside_text.own("{cmd} - not run this session",
                                            cmd=outside_text.trusted(cmd, "command"))


def render_dashboard(data: dict, hint: dict, run: dict | None = None,
                     signing: list[str] | None = None, brief: bool = False,
                     start_note: str | None = None) -> str:
    """The Visual Dashboard as text, from a `gather` census and a `compute_hint` answer.

    A pure function of its two arguments (and the run, when one is given), so a caller that
    wants the page for another surface renders it without a tree. Every figure comes from a
    key `gather` holds; lint, TODO and coverage are not computed, so the CODE section says
    they are run live (the `code.note` text) and prints no verdict for them. `signing` lists the
    signing steps of runs awaiting a signature (`signing_steps`), each printed in NEXT STEPS
    ahead of the ladder's step; SUGGESTED names the skill command only, since no ladder rung
    has a script form. `brief` returns the one-line summary instead (`brief_line`), the one
    formatter behind `--brief`, `pillars --brief` and `dashboard --brief`. `start_note`, when
    given (`start_not_run_note`), is printed in NEXT STEPS after the ladder's step.
    """
    if brief:
        return brief_line(data, hint)
    return "\n".join(_dashboard_lines(data, hint, run, signing, start_note))


def _dashboard_lines(data: dict, hint: dict, run: dict | None, signing: list[str] | None,
                     start_note: str | None) -> list[str]:
    """`render_dashboard` line by line, each that is the tool's own made with `own`, so that
    `_emit` can tell it from a line holding the project's words."""
    own = outside_text.own
    req, code, tests = data["requirements"], data["code"], data["tests"]
    bugs, reviews, bl = data["bugs"], data["reviews"], data["backlogs"]
    ver = tests["verification"]
    by = bugs["by_status"]
    disc, deliv = bl["discovery"], bl["delivery"]
    rule = own("=" * 58)
    command = outside_text.trusted(hint["next_command"], "word")
    return [
        render_run_line(run if run is not None else data.get("run")),
        rule, own("SDLC STATUS".center(58)), rule, "",
        own("REQUIREMENTS"),
        own("   PRD: {prd}", prd=_yn(req['prd'])),
        own("   Personas: {personas}", personas=_yn(req['personas'])),
        own("   Epics: {total} ({ready}% ready+)", total=req['epics']['total'],
            ready=req['epics_ready_pct']),
        own("   Stories: {total} ({done}% done)", total=req['stories']['total'],
            done=req['stories_done_pct']),
        "",
        own("CODE"),
        own("   TRD: {trd}", trd=_yn(code['trd'])),
        own("   Lint, type-check, coverage: {note}",
            note=outside_text.trusted(code['note'], "text")),
        "",
        own("TESTS"),
        own("   TSD: {tsd}", tsd=_yn(tests['tsd'])),
        own("   Test specs: {total}", total=tests['test_specs']['total']),
        own("   Stories with unverified ACs: {count}", count=ver['stories_with_unverified_acs']),
        "",
        own("REVIEWS"),
        own("   Review files: {count}", count=reviews['review_files']),
        own("   Latest: {latest}", latest=_yn(reviews['latest'])),
        "",
        own("BUGS / BACKLOG"),
        own("   Bugs: open={open} fixed={fixed} total={total}", open=by.get('Open', 0),
            fixed=by.get('Fixed', 0), total=bugs['total']),
        own("   Discovery backlog: {count}", count=disc['count']),
        own("   Delivery backlog: {count}", count=deliv['count']),
        "",
        own("-" * 58),
        own("NEXT STEPS"),
        *[own("   {step}", step=step) for step in signing or []],
        own("   {command} - {reason}", command=command, reason=hint['reason']),
        *([own("   {note}", note=start_note)] if start_note else []),
        "",
        own("SUGGESTED: /sdlc-studio {command}", command=command),
        rule,
    ]


def _emit(lines: list[str]) -> None:
    """Print `lines`, each that is the tool's own outside a fence and every other within one."""
    for line in lines:
        if line.strip():
            outside_text.tell("{line}", line=line)
        else:
            print(line)


def cmd_dashboard(args: argparse.Namespace) -> int:
    """Print the Visual Dashboard (run line first, then the rendered page)."""
    root = Path(args.root).resolve()
    if getattr(args, "brief", False):
        with sdlc_md.corpus_cache():
            data = gather(root)
            print(render_dashboard(data, compute_hint(data, root), brief=True))
        return 0
    run = open_run(root)
    with sdlc_md.corpus_cache():
        data = gather(root, run=run)
        hint = compute_hint(data, root)
        _emit(_dashboard_lines(data, hint, run, signing_steps(root), start_not_run_note(root)))
    return 0


# --- start: the session-start digest (US1453) -------------------------------------------
# Each section below is one function over one source, so a change to a source's reader lands
# in one place and `start` never grows a second reading of any of them.

_START_LATEST = "sdlc-studio/reviews/LATEST.md"
_START_LESSONS = 5


def _start_owed(root: Path) -> list[str]:
    """The lines of LATEST.md's `## What is owed` section as written, or one absence line."""
    latest = root / _START_LATEST
    if not latest.is_file():
        return [outside_text.own("no review digest at {path}",
                                 path=outside_text.trusted(_START_LATEST, "word"))]
    try:
        text = latest.read_text(encoding="utf-8")  # bare-read-ok: one known digest file, guarded below
    except (OSError, UnicodeDecodeError):
        return [outside_text.own("review digest at {path} is unreadable",
                                 path=outside_text.trusted(_START_LATEST, "word"))]
    body: list[str] = []
    inside = False
    for line in text.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = line[3:].strip().lower() == "what is owed"
            continue
        if inside:
            body.append(line)
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return body or [outside_text.own("no 'What is owed' section in {path}",
                                     path=outside_text.trusted(_START_LATEST, "word"))]


def _start_dashboard(root: Path) -> list[str]:
    """The text `status.py dashboard` prints, or a line naming why it could not be read.

    Called only from `start`, which is running now, so the page carries no not-run line
    whether or not the record could be written."""
    try:
        run = open_run(root)
        with sdlc_md.corpus_cache():
            data = gather(root, run=run)
            return _dashboard_lines(data, compute_hint(data, root), run, signing_steps(root),
                                    start_note=None)
    except Exception as exc:  # noqa: BLE001 - one unreadable source must not end the digest
        return [outside_text.own("dashboard unreadable: {exc}", exc=exc)]


def _start_hint(root: Path) -> str:
    """The line `status.py hint` prints first, or a line naming why it could not be read."""
    try:
        with sdlc_md.corpus_cache():
            hint = compute_hint(gather(root), root)
        return _hint_line(hint)
    except Exception as exc:  # noqa: BLE001
        return outside_text.own("hint unreadable: {exc}", exc=exc)


def _hint_line(hint: dict) -> str:
    """The suggested command and its reason. A reason read from the project goes on a line of its
    own, so that the command stays outside its fence."""
    mine = isinstance(outside_text.own("{reason}", reason=hint["reason"]), outside_text.Released)
    return outside_text.own(
        "/sdlc-studio {command}  ({reason})" if mine else "/sdlc-studio {command}\n  ({reason})",
        command=outside_text.trusted(hint["next_command"], "word"), reason=hint["reason"])


def _start_lessons(root: Path) -> list[str]:
    """The top live lessons in `lessons.py rank` order; read-only (rank writes nothing)."""
    try:
        import lessons  # local: the digest borrows the ranking, not the module's weight
        live = [i for i in lessons.rank_lessons(root) if not i["guarded"]][:_START_LESSONS]
    except Exception as exc:  # noqa: BLE001
        return [outside_text.own("lessons unreadable: {exc}", exc=exc)]
    if not live:
        return [outside_text.own("no lessons found to rank")]
    out = []
    for it in live:
        cited = f"cited x{it['recurrence']}" if it["recurrence"] else "not yet cited"
        out.append(f"{it['id']}  [{cited}]  {it['title']}")
    return out


def _start_doctrine(root: Path) -> str:
    """The one-line pointer to the skill's doctrine page, relative to the root when inside it."""
    page = Path(__file__).resolve().parent.parent / "reference-doctrine.md"
    try:
        page = page.relative_to(root)
    except ValueError:
        pass
    return outside_text.own("Operating doctrine: {page}",
                            page=outside_text.trusted(page, "place"))


def _start_drift(root: Path) -> str:
    """The drift count `reconcile.py detect` reports; a failed detect is never 0."""
    if not (root / "sdlc-studio").is_dir():
        return outside_text.own("no sdlc-studio directory: drift not checked")
    try:
        import reconcile  # local: heavy, and only start reads it
        _per_type, drift = reconcile.detect_all(root, None)
    except Exception as exc:  # noqa: BLE001
        return outside_text.own("drift unreadable: reconcile detect failed ({exc})", exc=exc)
    return outside_text.own("drift items: {count}", count=len(drift))


def render_start(root: Path) -> str:
    """The digest as text: each source under its own heading, in the order they are owed."""
    return "\n".join(_start_lines(root))


def _start_lines(root: Path) -> list[str]:
    """`render_start` line by line, as `_emit` prints it."""
    sections = [
        ("Owed", _start_owed(root)),
        ("Dashboard", _start_dashboard(root)),
        ("Hint", [_start_hint(root)]),
        ("Recalled lessons", _start_lessons(root)),
        ("Doctrine", [_start_doctrine(root)]),
        ("Drift", [_start_drift(root)]),
    ]
    out: list[str] = []
    for name, body in sections:
        heading = outside_text.own("## {name}", name=outside_text.trusted(name, "word"))
        out += [*([""] if out else []), heading, *body]
    return out


def cmd_start(args: argparse.Namespace) -> int:
    """Print the session-start digest; always exits 0, and rerunning prints the same text.

    Writes only the last-run record, and and its own dashboard is drawn without the not-run
    line, so the digest never carries it, written record or not."""
    root = Path(args.root).resolve()
    try:
        write_start_record(root)
    except OSError as exc:
        outside_text.tell("start record not written: {exc}", exc=exc, to=sys.stderr)
    _emit(_start_lines(root))
    return 0


def cmd_hint(args: argparse.Namespace) -> int:
    """Print the single next recommended action."""
    # ONE corpus sweep for the census and every advisory, as the dashboard takes: entered
    # outside any sweep, the close-owed advisory alone re-walked all 2,340 artefacts per
    # `children_of` call - 56 s on this corpus after the dashboard had come down to a second.
    with sdlc_md.corpus_cache():
        return _hint_inside_sweep(args)


def _hint_inside_sweep(args: argparse.Namespace) -> int:
    repo_root = Path(args.root).resolve()
    data = gather(repo_root)
    hint = compute_hint(data, repo_root)
    if args.format == "json":
        print(json.dumps(_with_pointer(hint), indent=2))
    else:
        # the reason arrives marked when the code wrote all of it (`_compute_hint_rung`)
        _emit([_hint_line(hint)])
        disc = hint.get("discovery") or {}
        if disc.get("count"):
            shown = outside_text.own("{ids}{more}", ids=", ".join(disc["ids"][:5]),
                                     more=outside_text.own("...") if disc["count"] > 5 else "")
            outside_text.tell(
                "discovery: {count} item(s) await refinement/triage ({shown}) - `refine` a "
                "request into stories, `triage` an Issue into bugs", count=disc["count"],
                shown=shown)
        _print_update_notice(args.root)
    adv = workspace_advisory(Path(args.root))
    if adv and args.format != "json":
        outside_text.tell("advisory: {adv}", adv=adv)
    if args.format != "json":
        offer = team_offer_advisory(Path(args.root))
        if offer:
            outside_text.tell("advisory: {offer}", offer=offer)
        owed = close_owed_advisory(Path(args.root))
        if owed:
            outside_text.tell("advisory: {owed}", owed=owed)
        tri = backlog_triage_advisory(Path(args.root))
        if tri:
            outside_text.tell("advisory: {tri}", tri=tri)
        drift = installed_copy_drift_advisory(sdlc_md.resolve_root(args))
        if drift:
            outside_text.tell("advisory: {drift}", drift=drift)
        stale = superseded_marker_advisory(Path(args.root))
        if stale:
            outside_text.tell("advisory: {stale}", stale=stale)
        for line in index_bloat_advisories(Path(args.root)):
            outside_text.tell("advisory: {line}", line=line)
    return 0


def report_of_record_line(repo_root: Path | str) -> str | None:
    """The one line about the sprint report of record, or None when a run has filed none.

    The INVALIDATED judgement is `sprint_report.revalidate`'s - re-deriving the report from the
    tree now and comparing the facts - so `status` and the rendered page can never disagree
    about whether a report still holds. Read-only, and it never raises: a status dashboard must
    not fail because one artefact is unreadable.
    """
    try:
        import sprint_report  # noqa: PLC0415 - lazy sibling, like every other advisory here
        return sprint_report.status_line(sprint_report.report_status(Path(repo_root)))
    except Exception:  # noqa: BLE001 - the whole family: a dashboard never fails on a garnish
        return None


def close_owed_advisory(repo_root: Path | str) -> str | None:
    """One line when a sprint close is owed: delivery units reached terminal since the baseline
    with no retro accounting for them. Surfaced on hint and status so a skipped close-down is
    SEEN where operators look, not discovered sprints later when the lessons stopped compounding.
    An unbaselined project (no cutoff stamped) is silent here - it is a soft state, not a nag."""
    try:
        import close_owed  # lazy sibling: no cost when the surface is unused
        report = close_owed.owed(Path(repo_root))
    except Exception:  # noqa: BLE001 - an advisory must never break the hint
        return None
    if report.get("corrupt"):
        # A corrupt baseline silently disarms the close-down: surface it loudly and direct a repair,
        # never the `baseline` re-stamp, which would forgive the units that owe a close.
        return (f"close-owed baseline is CORRUPT ({report.get('error', 'unreadable')}): it silently "
                f"disarms the close-down - repair .close-owed-baseline.json (restore from git); do "
                f"NOT run `close_owed.py baseline`, which would forgive the owed units")
    if not report["baselined"]:
        # The prerequisite is itself skippable and, unnudged, invisible: a project with closed work
        # but no baseline enforces nothing. Nudge it ONCE it has terminal units to judge, so the
        # "un-skippable" close-down does not hinge on an un-surfaced setup step.
        if report["owed"]:
            return (f"close-owed tracking is not initialised: {len(report['owed'])} terminal "
                    f"delivery unit(s) exist with no baseline - run `close_owed.py baseline` once "
                    f"to grandfather them, then a later skipped close is caught")
        return None
    # THE ACCOUNTED-FOR SET, not the raw one. This advisory read `report["owed"]` while the
    # renderer and the exit code both read `blocking(report)`, so `status` announced a close was
    # owed for units the command itself had already accounted for - a run-attributed unit, a
    # close-time repair, an overridden one. Two surfaces answering one question differently is
    # worse than either answer: the operator is sent to write a retro the tool would refuse.
    block = close_owed.blocking(report)
    ids = [cid for cid, _ in block["units"]]
    # The VELOCITY limb too. `is_owed` is true on it alone, so an advisory narrowed to the units
    # limb goes silent on exactly the fixture where the command exits 1.
    vel = list(block.get("velocity") or [])
    if not ids and not vel:
        return None
    if not ids:
        return (f"a sprint close is owed: {len(vel)} retro(s) closed with no velocity row - "
                f"record it with `retro.py accuracy --id RETROxxxx --write`")
    # EVERY id, not the first five. This advisory and `close_owed.py detect` are the two
    # surfaces this unit exists to make agree, and `detect` names the whole blocking set - so a
    # five-id truncation here made them disagree on the SET the moment a sixth unit blocked,
    # while both still agreed a close was owed. The count leads the line, so a reader who wants
    # the number has it without reading the list; a reader who acts on the list needs all of it.
    shown = ", ".join(ids)
    tail = (f", and {len(vel)} retro(s) with no velocity row" if vel else "")
    return (f"a sprint close is owed: {len(ids)} delivery unit(s) reached terminal with no retro "
            f"({shown}){tail} - run the retro, then `gate --require-retro RETROxxxx`")


def backlog_triage_advisory(repo_root: Path | str) -> str | None:
    """One line when the backlog carries triage findings (duplicates, oversized, stale, orphaned
    dependencies) - so a dirty backlog is seen on status, not discovered only when `plan` reads it.
    Names the counts by lens; the detail lives in `backlog_triage.py check` and in the plan."""
    try:
        import backlog_triage  # lazy sibling: no cost when unused
        report = backlog_triage.triage(Path(repo_root))
    except Exception:  # noqa: BLE001 - an advisory must never break the hint
        return None
    findings = report.get("findings") or []
    skipped = report.get("skipped", 0)
    if not findings:
        # Do not imply a clean backlog if some artefacts could not be read - name the gap.
        if skipped:
            return (f"backlog triage: {skipped} artefact(s) unreadable - could not be checked "
                    f"(`backlog_triage.py check`)")
        return None
    by_lens: dict[str, int] = {}
    for f in findings:
        by_lens[f["lens"]] = by_lens.get(f["lens"], 0) + 1
    parts = ", ".join(f"{n} {lens}" for lens, n in sorted(by_lens.items()))
    tail = " (blocks planning)" if report.get("blocked") else ""
    unread = f", {skipped} unreadable" if skipped else ""
    return (f"backlog triage: {len(findings)} item(s) - {parts}{tail}{unread} - "
            f"`backlog_triage.py check` for detail, resolve before planning")


#: The repository's own installed-copy drift check, relative to the project root. Its PRESENCE
#: is what arms this surface: a project that ships no such check - which is every consuming
#: project - is silent here, and no verdict is invented on its behalf.
DRIFT_CHECK = ("tools", "forward-port.sh")
#: The one command that clears the drift, quoted as the remedy on both surfaces.
DRIFT_REMEDY = "bash tools/forward-port.sh --yes"


def installed_copy_drift(repo_root: Path | str, *, timeout: float = 30.0) -> dict | None:
    """`{"count": n, "remedy": ...}` when the installed copy of the skill has drifted from
    this repository's source, else None.

    An installed copy is what every other project on the machine loads, so the window between
    a fix landing in a repo and the mirror running is a window in which a fix believed shipped
    is in force nowhere. The verdict is not computed here: it is delegated wholly to the
    project's own drift check, which already knows what to exclude and which states (no copy,
    a deliberately pinned one) are reported rather than failed. This reads its exit status and
    its count.

    Never raises and never guesses: no check, no shell, a timeout, or an answer carrying no
    count all degrade to None, exactly as every other advisory here does.
    """
    import subprocess
    root = Path(repo_root)
    check = root.joinpath(*DRIFT_CHECK)
    if not check.is_file():
        return None
    try:
        proc = subprocess.run(["bash", str(check), "--check"], cwd=root,
                              capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode == 0:
        return None
    import re
    m = re.search(r"(\d+) file\(s\) differ", proc.stdout)
    if not m:
        # Non-zero for a reason that is not a drift verdict (a refused argument, an
        # unresolvable target). Reporting a drift of unknown size would be a false alarm.
        sdlc_md.debug("status.installed_copy_drift", f"no count in: {proc.stdout.strip()[:200]}")
        return None
    return {"count": int(m.group(1)), "remedy": DRIFT_REMEDY}


def installed_copy_drift_advisory(repo_root: Path | str) -> str | None:
    """One line naming how many files differ and the command that mirrors them."""
    drift = installed_copy_drift(repo_root)
    if not drift:
        return None
    return (f"the installed copy has drifted: {drift['count']} file(s) differ from this "
            f"repository's skill source - every other project on this machine loads that copy, "
            f"so a fix landed here is in force nowhere until it is mirrored: {drift['remedy']}")


def index_bloat_advisories(repo_root: Path) -> list[str]:
    """The per-type archive recommendations (reconcile's index-bloat rule),
    surfaced at the hint so a bloating index is seen where operators look."""
    try:
        import reconcile
    except ImportError:  # pragma: no cover - sibling script always ships
        return []
    out: list[str] = []
    for type_ in sdlc_md.ARTIFACT_TYPES:
        try:
            a = reconcile.index_bloat_advisory(type_, repo_root)
        except Exception:  # noqa: BLE001 - an advisory must never break the hint
            continue
        if a:
            out.append(a)
    return out


def tranche_members(repo_root: Path | str, tranche: str) -> list[dict]:
    """Every artefact carrying `> **Tranche:** <tranche>`, across all types - the answer to
    "what shipped in tranche X" read from the records alone (no scheduler). Record-only: the
    reference is set by an external orchestrator, never allocated by sdlc-studio."""
    root = Path(repo_root)
    want = (tranche or "").strip()
    out: list[dict] = []
    for type_ in sdlc_md.ARTIFACT_TYPES:
        for p in sdlc_md.artifact_files(type_, root):
            text = sdlc_md.read_text_safe(p)  # a corrupt artefact must not abort the sweep
            value = sdlc_md.tranche_ref(text)  # newline-safe: an empty field is not a member
            if value and value == want:
                out.append({"id": sdlc_md.extract_record_id(p.stem) or p.stem, "type": type_,
                            "title": sdlc_md.extract_h1_title(text) or "",
                            "status": sdlc_md.extract_field(text, "Status") or ""})
    return sorted(out, key=lambda r: r["id"])


def cmd_tranche(args: argparse.Namespace) -> int:
    """List every artefact carrying a given tranche reference."""
    members = tranche_members(args.root, args.value)
    if args.format == "json":
        print(json.dumps(members, indent=2))
        return 0
    if not members:
        outside_text.tell("tranche {value}: no artefacts",
                          value=outside_text.trusted(repr(args.value), "given"))
        return 0
    outside_text.tell(
        "tranche {value}: {count} artefact(s)",
        value=repr(args.value),
        count=len(members))
    for m in members:
        print(f"  {m['id']} ({m['type']}) [{m['status']}] {m['title']}")
    return 0


def cmd_triage_metrics(args: argparse.Namespace) -> int:
    """Print triage-quality metrics (schema v3): false-positive rate + severity inflation."""
    import triage_sampling  # sibling; imported lazily so `status` has no cost when unused
    m = triage_sampling.metrics(args.root)
    if args.format == "json":
        print(json.dumps(m, indent=2))
        return 0
    outside_text.tell(
        "triage quality: {triaged} triaged ({terminal} terminal)",
        triaged=m['triaged'],
        terminal=m['terminal'])
    outside_text.tell(
        "  false-positive rate: {false_positive_rate:.0%} ({invalid_closed} triaged-then-invalid)",
        false_positive_rate=m['false_positive_rate'],
        invalid_closed=m['invalid_closed'])
    si = m["severity_inflation"]
    outside_text.tell(
        "  severity inflation: {inflated} up, {deflated} down (triager vs raiser)",
        inflated=si['inflated'],
        deflated=si['deflated'])
    pending = m["sampled_pending_audit"]
    if pending:
        outside_text.tell(
            "  sampled, pending audit ({count}): {value}",
            count=len(pending),
            value=', '.join(pending))
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for pillars and hint."""
    p = argparse.ArgumentParser(
        prog="status.py",
        description="Deterministic sdlc-studio pipeline status and hint.",
    )
    sub = p.add_subparsers(dest="cmd")

    pi = sub.add_parser("pillars", help="Census of the four pillars.")
    pi.add_argument("--root", default=".", help="Repo root (default: .)")
    pi.add_argument("--format", choices=("text", "json"), default="text")
    # SUPPRESS: a subparser default would overwrite a `--brief` given before the verb.
    pi.add_argument("--brief", action="store_true", default=argparse.SUPPRESS,
                    help="Print the one-line summary instead of the dashboard.")
    pi.set_defaults(func=cmd_pillars)

    da = sub.add_parser("dashboard", help="The Visual Dashboard, rendered as text.")
    da.add_argument("--root", default=".", help="Repo root (default: .)")
    da.add_argument("--brief", action="store_true", default=argparse.SUPPRESS,
                    help="Print the one-line summary instead of the dashboard.")
    da.set_defaults(func=cmd_dashboard)

    st = sub.add_parser("start", help="One digest of what is owed at session start.")
    st.add_argument("--root", default=".", help="Repo root (default: .)")
    st.set_defaults(func=cmd_start)

    pt = sub.add_parser("points", help="Points remaining, by type and by status.")
    pt.add_argument("--root", default=".")
    pt.add_argument("--format", choices=("text", "json"), default="text")
    pt.set_defaults(func=cmd_points)

    hi = sub.add_parser("hint", help="The next recommended action.")
    hi.add_argument("--root", default=".", help="Repo root (default: .)")
    hi.add_argument("--format", choices=("text", "json"), default="text")
    hi.set_defaults(func=cmd_hint)

    bl = sub.add_parser("backlog", help="Non-terminal artefacts per type and status (the backlog).")
    bl.add_argument("--type", choices=sorted(BACKLOG_TYPES), help="Restrict to one type")
    bl.add_argument("--root", default=".", help="Repo root (default: .)")
    bl.add_argument("--format", choices=("text", "json"), default="text")
    bl.set_defaults(func=cmd_backlog)

    tr = sub.add_parser("tranche", help="List artefacts carrying a given tranche reference.")
    tr.add_argument("--value", required=True, help="The tranche reference to list members of")
    tr.add_argument("--root", default=".", help="Repo root (default: .)")
    tr.add_argument("--format", choices=("text", "json"), default="text")
    tr.set_defaults(func=cmd_tranche)

    tm = sub.add_parser("triage-metrics",
                        help="Triage-quality metrics (v3): false-positive rate + inflation.")
    tm.add_argument("--root", default=".", help="Repo root (default: .)")
    tm.add_argument("--format", choices=("text", "json"), default="text")
    tm.set_defaults(func=cmd_triage_metrics)

    sdlc_md.add_global_root(p)
    p.add_argument("--brief", action="store_true",
                   help="Print the one-line summary instead of the dashboard.")
    # A bare `status.py` mirrors `/sdlc-studio status`, and every other read of this surface
    # starts from the pillars dashboard, so the call has one obvious meaning. It answers it
    # instead of exiting 2 on a usage error. An unknown VERB is still a usage error: the
    # subparser choices are unchanged, so defaulting cannot swallow a typo.
    #
    # `format` is defaulted here rather than declared as a top-level `--format`: the flag is
    # per-subcommand family-wide (`add_format_arg`, pinned by the CLI-grammar conformance
    # test), and a top-level copy would be overwritten by the subparser's own default on
    # `status.py --format json pillars` - a silently wrong answer. The cost is that the bare
    # call cannot ask for json; `status.py pillars --format json` does.
    p.set_defaults(func=cmd_pillars, format="text")
    return p


#: Which types carry a sprint POINTS estimate. An epic is sized in T-shirts and a request is
#: not delivery work until it is decomposed, so counting either would double-count the stories
#: that deliver them.
_POINTED_TYPES = ("story", "bug")


def points_census(root) -> dict:
    """How much delivery work is left, in POINTS, by type and by status.

    The routine question - "how many points are in the backlog" - had no home. `status` reported
    counts, `sprint breakdown` reported grooming state with no points anywhere, and only
    `sprint plan` summed them, which is a batch planner rather than a backlog query. So the
    question got answered by a script written on the spot, and being hand-written the first one
    silently counted a `Won't Implement` story.

    Terminal units are excluded, from the ONE shared authority (`sdlc_md.is_terminal_status`),
    so this cannot disagree with what the rest of the tooling calls finished.
    """
    root = Path(root)
    out: dict = {"by_type": {}, "by_status": {}, "total": 0, "units": 0}
    for type_ in _POINTED_TYPES:
        folder = {"story": "stories", "bug": "bugs"}[type_]
        for path in sorted((root / "sdlc-studio" / folder).glob("*.md")):
            if path.name == "_index.md":
                continue
            text = sdlc_md.read_text_safe(path)
            if not text:
                continue
            status = (sdlc_md.extract_field(text, "Status") or "").strip()
            if not status or sdlc_md.is_terminal_status(type_, status):
                continue
            raw = (sdlc_md.extract_field(text, "Points") or "").strip()
            try:
                points = int(raw)
            except (TypeError, ValueError):
                continue
            out["by_type"][type_] = out["by_type"].get(type_, 0) + points
            out["by_status"][status] = out["by_status"].get(status, 0) + points
            out["total"] += points
            out["units"] += 1
    return out


def cmd_points(args: argparse.Namespace) -> int:
    """Print the points census."""
    census = points_census(args.root)
    if getattr(args, "format", "text") == "json":
        print(json.dumps(census, indent=2, sort_keys=True))
        return 0
    outside_text.tell(
        "points remaining: {total} across {units} unit(s)",
        total=census['total'],
        units=census['units'])
    for label, bucket in (("by type", census["by_type"]), ("by status", census["by_status"])):
        if bucket:
            print(f"  {label}:")
            for key, value in sorted(bucket.items(), key=lambda kv: (-kv[1], kv[0])):
                print(f"    {key:<16} {value:>5}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the chosen subcommand."""
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the same
    # tree. Resolving it at only one call site let the two disagree - the resolved value
    # guarded or advised on the real project while other verbs still read a bare
    # `--root .`, so one invocation could report on two different trees.
    args.root = str(sdlc_md.resolve_root(args))
    # A read taken while a mutation run has a mutant applied is degraded evidence, not
    # forbidden: say so loudly on stderr, then answer the question that was asked.
    warning = sdlc_md.inflight_warning(sdlc_md.resolve_root(args))
    if warning:
        print(warning, file=sys.stderr)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(outside_text.run(main))
