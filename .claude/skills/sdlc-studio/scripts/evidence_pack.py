#!/usr/bin/env python3
"""Evidence pack: one release's change-board evidence, built from committed records alone.

`release_cut.py evidence-pack --version X.Y.Z --reports RPT0001,RPT0002` delegates here. The
pack lists each unit the named signed reports delivered, and for each one states what changed
(its title and points), which criteria passed (its ticked criteria and their Verify lines), who
reviewed it independently (the latest verdict of each reviewing seat that `critic.independence`,
the project's one independence rule, accepts), what is known wrong with it (the reports' known issues that name it) and who is
accountable for it (the principal on its report's signature, with the signing date). Known
issues that name no listed change are carried in one release-level list, so none is lost.

The changes are grouped under one heading per risk class, high then elevated then standard, by the
`Risk-class` the unit's committed file records; a class with no change has no heading, and a unit
whose file records none is listed under standard and says so. A high-risk change names its first
seat's verdict on the review line and its second seat's on a line of its own, or says none is recorded.

After the risk groups, one section lists each story or bug that took the small-change path
(`small_change.py`) and reached a delivered terminal since the previous release: no run report
names it and no signature covers it, so it would otherwise ship unsaid. Each entry gives its
title, the commit that closed it, the base its change is measured from and its independent
review; with none, the section says so. The previous release is read from the committed
`sdlc-studio/reports/releases.jsonl`. A pack written under an annex version before the section
(`SMALL_CHANGES_SINCE`) is rebuilt without it, so it still passes the tag check.

A unit that more than one named report delivered has an entry for each, and each heading names its
report, so no two entries share one. A pack from before that same annex version keeps the plain
headings it was written with.

The head states `evidence_schema`, the evidence annex version the pack was written under
(`sprint_report.EVIDENCE_SCHEMA_VERSION`), and the annex's evidence pack heading lists every
heading and entry label the pack carries (US1252).

Every record is read as a commit holds it (`git show <rev>:<path>`), never from the working
tree and never from `sdlc-studio/.local`: an uncommitted edit to a unit, a report or the verdict
ledger cannot change the pack. A verify run is recorded only in local state, so the pack reads
the committed ticks instead and says so.

A report that is unknown at the revision, carries no signature, or is signed by a blank principal,
one that reads as an agent, or one the committed review ledgers record as a live author of one of
the report's own units refuses the whole build and no pack is written: the text is composed in
full before the one write. A typed `human` author is not refused on that record, and an author
of any other unit is still accepted as a person.

A signature on the report is not taken on its word. `sprint sign` writes one signature to the
report and to the run's tracked record under `sdlc-studio/reports/runs`, so the committed run
record is the signature of record: a report whose run record holds no signature, signs another
report, or disagrees with the report's own signature on principal, date or fingerprint refuses
the build, and so does a report whose figures no longer re-derive (`sprint_report.fingerprint`) the
fingerprint the run record signed. The run record is as editable as the report, so the signature
it holds is checked against its seal: the first commit in the record's history, reachable from
the revision built, whose record signs the report. A record whose signature differs from the
sealed one in any field refuses the build, naming the seal commit, however well the report
agrees with it; a later commit that leaves the record's signature alone still builds. Each
change's accountable line names the run record's principal and that verified fingerprint. A
signature entered under delegation (`sprint_report.delegation`) is said to be so on the line,
with the decision that authorised it; the report and the run record must agree on it, and one
that names no decision refuses. The one exception is a delegation the report alone records, which
`sprint_report.py disclose` adds to a report signed before a signature could carry one: it is
accepted when the decisions log committed at the revision built holds that decision as accepted,
under the id the report spells, and refused otherwise. A report that drops or changes a delegation
its run record holds still refuses.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import critic  # noqa: E402
import sprint_report  # noqa: E402
import transition  # noqa: E402
import verify_ac  # noqa: E402
from lib import risk_class, run_state, sdlc_md  # noqa: E402

REPORTS_REL = "sdlc-studio/reports"
#: The tracked run records `sprint sign` writes the signature of record into.
RUNS_REL = run_state.TRACKED_REL.as_posix()
#: A run id as a report names it; it names a file, so nothing that could leave the folder.
_RUN_RE = re.compile(r"^RUN-[0-9A-Za-z]+$")
LEDGER_REL = "sdlc-studio/reviews/critic-verdicts.md"
DECISIONS_REL = "sdlc-studio/decisions.md"
SELF_CHECKS_REL = f"sdlc-studio/reviews/{critic.SELF_CHECK_FILE}"
#: A release version: semantic, with an optional pre-release or build suffix. It names the
#: pack's file, so nothing that could leave the reports folder is accepted.
_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")
_REPORT_RE = re.compile(r"^RPT\d{4,}$")
RELEASES_REL = f"{REPORTS_REL}/releases.jsonl"
CONFIG_REL = "sdlc-studio/.config.yaml"
#: The annex version that added the small-change section, as (major, minor).
SMALL_CHANGES_SINCE = (1, 15)
_STAMP_RE = re.compile(r"(?m)^evidence_schema: (\d+)\.(\d+)$")
#: A principal that reads as an agent rather than a person: the word agent (or subagent) anywhere
#: in it, as in `the agent`, `sub-agent`, `an AI agent`, `Agent (builder)`, `agent-<id>` and the
#: typed authorship `name; agent; v1`. A letter on either side is not the word, so a person whose
#: name merely contains the letters (Agnes, Agentha, Reagent) is not matched.
_AGENT_RE = re.compile(r"(?<![a-z])(?:sub)?agents?(?![a-z])", re.IGNORECASE)
#: A criterion heading ticked with a checkbox: `- [x] **AC1:** ...`.
_TICKED_BOX_RE = re.compile(r"^\s*[-*]\s+\[[xX]\]")


class PackError(Exception):
    """A refusal: the pack cannot be built, and nothing is written."""


def pack_rel(version: str) -> str:
    """The pack's path, relative to the project root."""
    return f"{REPORTS_REL}/evidence-pack-{version}.md"


def _git(root: Path, *args: str) -> str | None:
    """A read-only git command's output, run from `root`; None when git or the command fails."""
    try:
        proc = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True,
                              encoding="utf-8", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return proc.stdout if proc.returncode == 0 else None


def _show(root: Path, sha: str, rel: str) -> str | None:
    """The committed text of `rel` (relative to `root`) at `sha`, or None when it is absent."""
    return _git(root, "show", f"{sha}:./{rel}")


def _resolve(root: Path, rev: str) -> str:
    if not rev or rev.startswith("-"):
        raise PackError(f"revision {rev!r} is not a revision")
    sha = (_git(root, "rev-parse", "--verify", "--quiet", "--end-of-options",
                f"{rev}^{{commit}}") or "").strip()
    if not sha:
        raise PackError(f"no commit {rev!r} to read the committed records from")
    return sha


def parse_reports(text: str) -> list[str]:
    """The report ids a comma-separated list names, normalised, in order, each once."""
    out: list[str] = []
    for part in (text or "").split(","):
        rid = part.strip().upper()
        if rid and rid not in out:
            out.append(rid)
    return out


def _val(row: dict, key: str):
    cell = row.get(key)
    return cell.get("value") if isinstance(cell, dict) else cell


def _section(report: dict, key: str) -> list[dict]:
    for sec in report.get("sections") or []:
        if isinstance(sec, dict) and sec.get("key") == key:
            return [r for r in sec.get("rows") or [] if isinstance(r, dict)]
    return []


def _signed(report: dict) -> bool:
    sig = report.get("signature")
    return isinstance(sig, dict) and bool(str(sig.get("signed_at") or "").strip())


def unit_authors(ledger_root: Path, units: list[str]) -> list[str]:
    """The author ids the review ledgers under `ledger_root` record on `units`: the Author cell
    of each live verdict row (`critic.unit_review_rounds`, which drops a superseded row) and of
    each self-check row, with a typed author's name beside its cell, less any typed `human`."""
    want = {sdlc_md.norm_id(u) for u in units if str(u).strip()}
    cells = [str(r.get("author") or "") for unit in sorted(want)
             for r in critic.unit_review_rounds(ledger_root, unit)]
    cells += [str(r.get("author") or "") for r in critic.read_self_checks(ledger_root)
              if sdlc_md.norm_id(str(r.get("unit") or "")) in want]
    out: list[str] = []
    for cell in cells:
        typed = sdlc_md.parse_authorship_value(cell.strip()) or {}
        if typed.get("type") == "human":
            continue
        for name in (cell, typed.get("name") or ""):
            if not critic.same_identity(name, "") and name not in out:
                out.append(name)
    return out


def principal_refusal(signature: dict, authors: list[str] | tuple[str, ...] = ()) -> str | None:
    """Why a signature's principal cannot be named accountable, or None when it names a person.

    Refused: a blank principal (no letter or digit); one holding the word agent; and one that
    `authors` (the ids the committed review ledgers record as a live author of the report's own
    units, `unit_authors`) names, the author `sprint sign` refuses. Such an author, other than a
    typed `human` one, is taken as the agent session that wrote the unit, so a builder's model
    name no word rule can see is caught; an author of any other unit is not refused."""
    principal = str((signature or {}).get("principal") or "").strip()
    if not any(ch.isalnum() for ch in principal):
        return "its signature names no principal, so no person is accountable"
    if _AGENT_RE.search(principal):
        return (f"its signature principal {principal!r} reads as an agent, and an agent is "
                "never the accountable person")
    if any(critic.same_identity(principal, author) for author in authors):
        return (f"its signature principal {principal!r} is recorded as an author of the "
                "report's own units in the committed review ledgers, so it is an authoring "
                "agent and never the accountable person")
    return None


def _reopens(record, rid: str) -> int:
    """How many entries of run record `record`'s `reopened` list name report `rid` in their
    `report` field, case and surrounding spaces aside; 0 for a record that is not a mapping or
    a `reopened` value that is not a list. An entry that is not a mapping names no report."""
    entries = record.get("reopened") if isinstance(record, dict) else None
    if not isinstance(entries, list):
        return 0
    return sum(1 for e in entries
               if isinstance(e, dict) and str(e.get("report") or "").strip().upper() == rid)


def _seal(root: Path, sha: str, rel: str, rid: str) -> tuple[str | None, dict | None]:
    """`(commit, signature)`: the seal of report `rid` in the history of run record `rel`
    reachable from `sha`, and the signature it holds. Let n be the count of reopens naming `rid`
    (`_reopens`) the record at `sha` records, and the signature before the reopen be the one the
    last readable record recording fewer than n such reopens held (none when no record did).
    The seal is the first commit whose record records exactly n such reopens and holds a
    signature of `rid` that differs from the signature before the reopen. With no reopen of
    `rid` recorded at `sha` (n is 0) that is the first commit whose record signs `rid`; after a
    recorded reopen it is the first signature made after the last one, so a record that carries
    the pre-reopen signature forward (a re-close filed before `sprint sign`) is not the seal. A
    commit whose record cannot be read, holds no signature, signs another report, records
    another count or holds the signature before the reopen is passed over; `(None, None)` when no
    commit qualifies or git cannot read the history."""
    try:
        want = _reopens(json.loads(_show(root, sha, rel) or ""), rid)
    except ValueError:
        want = 0
    before = None
    for commit in (_git(root, "log", "--reverse", "--format=%H", sha, "--", rel) or "").split():
        try:
            record = json.loads(_show(root, commit, rel) or "")
        except ValueError:
            continue
        sig = record.get("signature") if isinstance(record, dict) else None
        count = _reopens(record, rid)
        if count < want:
            before = sig
        elif (count == want and isinstance(sig, dict) and sig != before
              and str(sig.get("report") or "").strip().upper() == rid):
            return commit, sig
    return None, None


def _unreadable_field(signature) -> str:
    """Why a field of a report's signature block cannot be read, naming the field, or "". Each
    field the check compares is plain text; a list or an object there is malformed, and the
    refusal says which field and keeps the detail after it."""
    if not isinstance(signature, dict):
        return ""
    for key in ("principal", "signed_at", "fingerprint", "report", "decision"):
        value = signature.get(key)
        if isinstance(value, (list, dict)):
            return (f"field {key} could not be read: expected text, found "
                    f"{type(value).__name__} ({json.dumps(value)[:80]})")
    return ""


def _digest_fails(report: dict, sections) -> bool:
    """Whether the fingerprint's own figure walk raises over `sections` in place of the report's."""
    try:
        sprint_report.digest_entries({**report, "sections": sections})
    except (AttributeError, KeyError, TypeError, ValueError):
        return True
    return False


def _unreadable_place(report: dict) -> str:
    """Where the fingerprint's figure walk first fails, as one of these forms:

    - "sections" when the sections value is not a list;
    - `section KEY` when the section apart from its rows is the cause, or `section #N` (its
      place in the list) for a section that is not a mapping or has no `key`;
    - that name then ` rows` or ` unit_rows` when that field is not a list and the walk
      cannot read it;
    - that name then ` rows[N]` or ` unit_rows[N]` when one row is the cause, so a keyless
      section whose fields apart from its rows read is blamed on the first row the walk fails on;
    - "" when it fails nowhere it can be narrowed to.

    Found by running the walk itself over one section, then one field, then one row, at a time.
    """
    sections = report.get("sections")
    if not isinstance(sections, list):
        return "sections"
    for i, sec in enumerate(sections):
        name = f"section {sec['key']}" if isinstance(sec, dict) and "key" in sec else f"section #{i}"
        if not isinstance(sec, dict):
            if _digest_fails(report, [sec]):
                return name
            continue
        bare = {k: v for k, v in sec.items() if k not in ("rows", "unit_rows")}
        if _digest_fails(report, [bare]):
            return name
        for field in ("rows", "unit_rows"):
            rows = sec.get(field)
            if not isinstance(rows, list):
                if rows and _digest_fails(report, [{**bare, field: rows}]):
                    return f"{name} {field}"
                continue
            for n, row in enumerate(rows):
                if _digest_fails(report, [{**bare, field: [row]}]):
                    return f"{name} {field}[{n}]"
    return ""


def _verified_signature(root: Path, sha: str, rid: str, report: dict) -> tuple[dict, str]:
    """`(signature, "")`: the signature the report's run record holds at `sha`, when it is the
    signature sealed (`_seal`: the first signature of the report made after the last reopen
    naming it that the record at `sha` records, or the first signature of it when none is
    recorded), the report's figures
    still re-derive the fingerprint it signed and the report's own signature agrees with it on
    principal, date, fingerprint, report and delegation; `({}, why)` otherwise. A signature only
    the report carries is unsigned in the run record, however its `signed_at` reads. A
    signature rewritten after its seal is refused, whether no reopen of the report is recorded
    or it was rewritten after the first signature made after its last reopen; a record that
    records a reopen of the report and holds no signature made after it has no seal and is
    refused."""
    if bad := _unreadable_field(report.get("signature")):
        return {}, bad
    run_id = str(report.get("run_id") or "").strip()
    if not _RUN_RE.match(run_id):
        return {}, (f"the report names no run ({run_id!r}), so no run record holds its "
                    "signature and it is unsigned in the run record")
    rel = f"{RUNS_REL}/{run_id}.json"
    text = _show(root, sha, rel)
    try:
        record = json.loads(text) if text is not None else None
    except ValueError:
        record = None
    held = record.get("signature") if isinstance(record, dict) else None
    if not isinstance(held, dict) or not str(held.get("fingerprint") or "").strip():
        state = ("holds no signature" if isinstance(record, dict) else
                 "is not committed" if text is None else "could not be read")
        return {}, f"its run record {rel} {state}, so the report is unsigned in the run record"
    signs = str(held.get("report") or "").strip().upper()
    if signs != rid:
        return {}, f"its run record {rel} signs {signs or 'no report'}, not {rid}"
    seal, sealed = _seal(root, sha, rel, rid)
    if seal is None:
        after = " after its last recorded reopen" if _reopens(record, rid) else ""
        return {}, (f"no commit in the history of its run record {rel} could be read as signing "
                    f"{rid}{after}, so the signature it holds cannot be checked against its seal")
    if sealed != held:
        changed = ", ".join(sorted(k for k in {*sealed, *held} if sealed.get(k) != held.get(k)))
        return {}, (f"its run record {rel} holds a signature that differs on {changed} from "
                    f"the one sealed at {seal[:12]}, the first commit whose run record signed "
                    f"{rid}{' after its last recorded reopen' if _reopens(record, rid) else ''}"
                    f": the signature was rewritten after it was sealed")
    want = str(held["fingerprint"]).strip()
    try:
        derived = sprint_report.fingerprint(report)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        where = _unreadable_place(report)
        return {}, (f"the report's sections cannot be read to re-derive its signed fingerprint"
                    f"{': ' + where + ' ' if where else ' '}"
                    f"({type(exc).__name__}: {exc}), so its signature cannot be checked")
    if derived != want:
        return {}, (f"the report no longer re-derives its signed fingerprint: its figures digest "
                    f"to {derived}, but its run record {rel} signed {want}")
    sig = report.get("signature") or {}
    for key in ("principal", "signed_at", "fingerprint", "report"):
        on_report, in_record = str(sig.get(key) or "").strip(), str(held.get(key) or "").strip()
        if on_report != in_record:
            return {}, (f"the report's signature and its run record {rel} disagree on {key}: "
                        f"the report names {on_report!r}, the run record {in_record!r}")
    on_report, in_record = sprint_report.delegation(sig), sprint_report.delegation(held)
    if on_report and in_record is None:
        return _disclosed(root, sha, rel, on_report, held)
    if on_report != in_record:
        return {}, (f"the report's signature and its run record {rel} disagree on delegation: "
                    f"the report names {_delegated(on_report)}, the run record "
                    f"{_delegated(in_record)}")
    if in_record == "":
        return {}, ("its signature was entered under delegation but names no authorising "
                    "decision, so no decision accounts for it")
    return held, ""


def _disclosed(root: Path, sha: str, rel: str, decision: str, held: dict) -> tuple[dict, str]:
    """`(signature, "")` for a delegation the report alone records (`sprint_report.py disclose`):
    the run record's signature with the delegation and its decision added, when the decisions log
    committed at `sha` holds that decision as accepted (`sprint_report.authorising_decision`)
    under the id the report spells; `({}, why)` otherwise. The working copy's log is never read."""
    with tempfile.TemporaryDirectory() as tmp:
        sdlc_md.atomic_write(Path(tmp) / DECISIONS_REL, _show(root, sha, DECISIONS_REL) or "")
        did, why = sprint_report.authorising_decision(tmp, decision)
    if why:
        return {}, (f"the report's signature discloses a delegation under decision {decision} "
                    f"that its run record {rel} does not hold, and the decisions log committed "
                    f"at the revision built does not hold it as accepted "
                    f"({why.split('; ', 1)[0]}): commit the decision to {DECISIONS_REL} as "
                    f"accepted, then build the pack again")
    if did != decision:
        return {}, (f"the report's signature names decision {decision!r}, not {did} as the "
                    f"decisions log spells it, so it is not the disclosure "
                    f"`sprint_report.py disclose` writes")
    return {**held, "delegated": True, "decision": did}, ""


def _delegated(decision: str | None) -> str:
    """How a refusal names one side's delegation (`sprint_report.delegation`)."""
    if decision is None:
        return "no delegation"
    return (f"a delegation under decision {decision}" if decision
            else "a delegation with no decision")


def _read_reports(root: Path, sha: str, ids: list[str], ledger_root: Path) -> list[dict]:
    """Each named report as committed, its signature replaced by the run record's it was
    verified against; every refusal is collected before one is raised. A report's own units are
    every unit row its delivered section records, delivered or not, as `sprint sign` judges
    every unit of the run."""
    out, refusals = [], []
    for rid in ids:
        if not _REPORT_RE.match(rid):
            refusals.append(f"{rid}: not a report id")
            continue
        text = _show(root, sha, f"{REPORTS_REL}/{rid}.json")
        if text is None:
            refusals.append(f"{rid}: no committed report {REPORTS_REL}/{rid}.json at {sha[:12]}")
            continue
        try:
            data = json.loads(text)
        except ValueError as exc:
            refusals.append(f"{rid}: the committed report could not be read ({exc})")
            continue
        if not isinstance(data, dict) or str(data.get("report_id") or "").upper() != rid:
            refusals.append(f"{rid}: the committed file does not hold report {rid}")
        elif not _signed(data):
            refusals.append(f"{rid}: the report is not signed, so it is not evidence")
        elif (held := _verified_signature(root, sha, rid, data))[1]:
            refusals.append(f"{rid}: {held[1]}")
        elif reason := principal_refusal(held[0], unit_authors(
                ledger_root, [str(_val(r, "unit_id") or "") for r in _section(data, "delivered")])):
            refusals.append(f"{rid}: {reason}")
        else:
            out.append({**data, "signature": held[0]})
    if refusals:
        raise PackError("; ".join(refusals))
    return out


def _was_delivered(outcome: str) -> bool:
    """Whether a `unit_outcome` records the unit as delivered, in the forms
    `sprint_report` writes: `delivered`, `delivered - discharged after ...` (a planned unit)
    and `added - <reason>; delivered` (a unit added mid-run). `dropped - ...`, `carried - ...`,
    `carried, not delivered` and `added - <reason>; carried, not delivered` are not; an added
    row is judged by the text after its last `; `, never by a reason that names the word."""
    text = outcome.strip().lower()
    if text.startswith("added - "):
        return text.rsplit("; ", 1)[-1].strip() == "delivered"
    return re.match(r"delivered\b", text) is not None


def _delivered(report: dict) -> list[dict]:
    """The report's delivered rows, planned or added mid-run; never dropped or carried."""
    return [r for r in _section(report, "delivered")
            if _was_delivered(str(_val(r, "unit_outcome") or ""))
            and str(_val(r, "unit_id") or "").strip()]


def _unit_text(root: Path, sha: str, unit: str, row: dict) -> str | None:
    """The unit's committed file: the path its report row cites, else the one file in the
    committed tree named for the unit (a renamed or archived artefact)."""
    cell = row.get("unit_id")
    source = str(cell.get("source") or "") if isinstance(cell, dict) else ""
    if source.endswith(".md") and (text := _show(root, sha, source)) is not None:
        return text
    names = (_git(root, "ls-tree", "-r", "--name-only", sha, "--", "sdlc-studio") or "")
    hits = [n for n in names.splitlines() if Path(n).name.startswith(f"{unit}-")
            and n.endswith(".md")]
    return _show(root, sha, hits[0]) if len(hits) == 1 else None


def _title(unit: str, text: str | None) -> str:
    for line in (text or "").splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            return re.sub(rf"^{re.escape(unit)}\s*[:.-]\s*", "", title) or title
    return "(no committed file found for this unit)"


def _criteria(text: str | None) -> tuple[list[tuple[str, str, str]], list[str]]:
    """(passed, not ticked): each ticked criterion as (id, words, verify), and the ids of the
    rest. A criterion is ticked by a `[x]` box on its heading or a `Verified: yes` line."""
    if not text:
        return [], []
    lines = text.splitlines()
    passed, open_ = [], []
    for block in verify_ac.parse_story(text):
        heading = lines[block.heading_line] if block.heading_line < len(lines) else ""
        ticked = bool(_TICKED_BOX_RE.match(heading)) or (
            str(block.verified_state or "").strip().lower() == "yes")
        if ticked:
            words = verify_ac._criterion_words(block, text)
            passed.append((block.ac_id, words, (block.verifier or "").strip()))
        else:
            open_.append(block.ac_id)
    return passed, open_


def _independent_reviews(ledger_root: Path, unit: str) -> list[dict]:
    """The latest live verdict of each reviewing seat that `critic.independence`, the one
    authority, calls independent: never a self-review, the pre-gate sentinel or a row with no
    recorded author or reviewer. Two spellings `critic.same_identity` reads as one seat are one
    reviewer, kept under the spelling seen first and shown by its latest row."""
    latest: dict[str, dict] = {}
    for row in critic.unit_review_rounds(ledger_root, unit):
        reviewer = str(row.get("reviewer") or "")
        if critic.independence(reviewer, str(row.get("author") or ""),
                               str(row.get("source") or ""))[0]:
            seat = next((k for k in latest if critic.same_identity(k, reviewer)), reviewer)
            latest[seat] = row
    return list(latest.values())


def _known_issues(reports: list[dict]) -> list[tuple[str, str, str]]:
    """Every known-issue row of the reports, as (id, priority, detail), each once, in order."""
    out: list[tuple[str, str, str]] = []
    for rep in reports:
        for row in _section(rep, "known_issues"):
            issue = tuple(str(_val(row, k) or "").strip()
                          for k in ("issue_id", "issue_priority", "issue_detail"))
            if (issue[0] or issue[2]) and issue not in out:
                out.append(issue)
    return out


def _names(unit: str, issue: tuple[str, str, str]) -> bool:
    """True when the issue's id or detail names the unit as a whole id, not a prefix of one."""
    pattern = re.compile(rf"(?<![A-Za-z0-9]){re.escape(unit)}(?![A-Za-z0-9])", re.IGNORECASE)
    return bool(pattern.search(issue[0]) or pattern.search(issue[2]))


def _issue_text(issue: tuple[str, str, str]) -> str:
    iid, priority, detail = issue
    label = f"{iid} ({priority})" if priority else iid
    return f"{label}: {detail.rstrip('.') or 'no detail recorded'}."


def _code_span(text: str) -> str:
    """`text` as one CommonMark code span that reads back as `text` whole: fenced by a backtick
    run one longer than the longest run inside it, and padded with a space on each side when it
    begins or ends with a backtick, the one space a reader strips from each side. Text with no
    backtick keeps its single-backtick span and no padding."""
    fence = "`" * (max((len(run) for run in re.findall(r"`+", text)), default=0) + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _risk(text: str | None) -> tuple[str, bool]:
    """(class, recorded): the unit's committed `Risk-class` tag, else standard and not recorded.
    Only the committed text is read, so a working-tree edit cannot move a change."""
    tag = (sdlc_md.extract_field(text or "", risk_class.FIELD) or "").strip().lower()
    return (tag, True) if tag in risk_class.CLASSES else (risk_class.DEFAULT, False)


def _seen(reviews: list[dict]) -> str:
    return "; ".join(f"{r['reviewer'].strip()} {str(r.get('verdict') or '').strip().upper()} "
                     f"({str(r.get('date') or '').strip()})" for r in reviews)


def _entry(unit: str, rid: str, row: dict, text: str | None, reviews: list[dict],
           issues: list[tuple[str, str, str]], signature: dict,
           klass: str = risk_class.DEFAULT, recorded: bool = True,
           repeated: bool = False) -> list[str]:
    title = _title(unit, text)
    of = f" ({rid})" if repeated else ""
    points = _val(row, "unit_points")
    pts = f"{points} point{'' if points == 1 else 's'}" if points not in (None, "") else (
        "points not recorded")
    passed, open_ = _criteria(text)
    out = [f"### {unit}: {title}{of}", "", f"- What changed: {title} ({pts})."]
    if passed:
        out.append("- Criteria passed:")
        out += [f"  - {ac}: {words} Verify: {_code_span(verify)}" if verify
                else f"  - {ac}: {words}" for ac, words, verify in passed]
    else:
        out.append("- Criteria passed: none ticked.")
    if open_:
        out.append(f"- Criteria not ticked: {', '.join(open_)}.")
    if not recorded:
        out.append("- Risk class: standard (the unit's committed file records no class).")
    first = reviews[:1] if klass == "high" else reviews
    out.append(f"- Independent review: {_seen(first) or 'none recorded'}.")
    if klass == "high":
        out.append("- Second seat verdict: " + (_seen(reviews[1:]) or "none recorded - no second "
                   "independent seat has a verdict on this high-risk change") + ".")
    if issues:
        out.append("- Known issues:")
        out += [f"  - {_issue_text(i)}" for i in issues]
    else:
        out.append("- Known issues: none recorded.")
    signed_on = str(signature.get("signed_at") or "").strip()[:10]
    principal = str(signature.get("principal")).strip()
    signed = f"on {signed_on} over fingerprint {str(signature.get('fingerprint')).strip()}."
    if decision := sprint_report.delegation(signature):
        out.append(f"- Accountable: {principal}, whose signature on its report was entered under "
                   f"delegation, authorised by decision {decision}, {signed}")
    else:
        out.append(f"- Accountable: {principal}, who signed its report {signed}")
    out.append(f"- Report: {rid}.")
    return out + [""]


def written_under(pack: str) -> tuple[int, int]:
    """The annex version the head of a written pack states, (0, 0) for one that states none."""
    stamp = _STAMP_RE.search(pack.split("\n## ", 1)[0])
    return (int(stamp[1]), int(stamp[2])) if stamp else (0, 0)


def _previous_release(root: Path, sha: str, version: str) -> str | None:
    """The release before `version` in the release record committed at `sha`: the one `version`'s
    own record names, or the newest record when it has none yet, with no leading `v`, so a pack
    reads the same built before the cut records the release or after. None when the project has
    recorded none before it; a record that cannot be read refuses the pack."""
    try:
        records = [json.loads(line) for line in (_show(root, sha, RELEASES_REL) or "").splitlines()
                   if line.strip()]
        own = next((rec for rec in records if rec["version"] == version), None)
        name = (own.get("previous") if own else records[-1]["version"] if records else None)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise PackError(f"{RELEASES_REL} cannot be read at {sha[:12]} ({exc!r}), so the changes "
                        f"since the previous release cannot be listed") from exc
    return re.sub(r"^v(?=\d)", "", str(name)) if name else None


def _release_commit(root: Path, sha: str, name: str) -> str:
    """The commit of release `name`: its tag's, or with no such tag the commit that added its
    release record. Refuses the pack when neither can be read."""
    for tag in (f"v{name}", name):
        if at := (_git(root, "rev-parse", "--verify", "--quiet", "--end-of-options",
                       f"refs/tags/{tag}^{{commit}}") or "").strip():
            return at
    added = (_git(root, "log", "--format=%H", "--reverse", f'-S"version": "{name}"', sha, "--",
                  RELEASES_REL) or "").split()
    if not added:
        raise PackError(f"the previous release {name} has no tag here and no commit that recorded "
                        f"it, so the changes since it cannot be listed: fetch its tag")
    return added[0]


def _holding(root: Path, sha: str, since: str | None) -> set[str]:
    """The story and bug files that name the `Small-change` field at `sha`, or gained or lost it
    in a commit after `since`: a unit reopened, or taken by a run, no longer names it at `sha`."""
    span = f"{since}..{sha}" if since else sha
    moved = _git(root, "log", "--format=", "--name-only", "-z", "--no-renames", "-m",
                 f"-G\\*\\*{run_state.SMALL_CHANGE_FIELD}:\\*\\*", span, "--",
                 ":(glob)sdlc-studio/**/US*.md", ":(glob)sdlc-studio/**/BG*.md")
    if moved is None:
        raise PackError(f"the history of the small changes cannot be read over {span}")
    try:
        done = subprocess.run(
            ["git", "grep", "-l", "-z", "-F", f"**{run_state.SMALL_CHANGE_FIELD}:**", sha, "--",
             "sdlc-studio"], cwd=str(root), capture_output=True, text=True, encoding="utf-8",
            timeout=60)
    except (OSError, subprocess.SubprocessError) as exc:
        raise PackError(f"the committed units could not be searched ({exc!r})") from exc
    if done.returncode not in (0, 1):
        raise PackError(f"the committed units could not be searched: {done.stderr.strip()}")
    return ({name.partition(":")[2] for name in done.stdout.split("\0") if name}
            | {name.strip() for name in moved.split("\0") if name.strip()})


def _small_state(text: str | None, type_: str, config_root: Path) -> tuple[bool, str | None]:
    """(delivered, base) of a unit's text: whether its status is a delivered terminal, and its
    `Small-change` value, None when it carries no such field."""
    if text is None:
        return False, None
    canon = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"),
                                     sdlc_md.status_vocab(type_, config_root))
    base = ((sdlc_md.extract_field(text, run_state.SMALL_CHANGE_FIELD) or "").strip()
            if transition.carries_small_change(text) else None)
    return sdlc_md.is_delivered_terminal(type_, canon or ""), base


def _closed_since(root: Path, sha: str, since: str | None, unit: str, type_: str,
                  config_root: Path) -> list[tuple[str, str, str]]:
    """Each delivery of `unit` on the path after `since` (from the start of history when
    None), oldest first, as `(commit, base, the unit's text there)`: a commit at which, carrying the
    field, it reached a delivered terminal. What happened to the unit afterwards
    does not undo it, and a move from one delivered terminal to another (Fixed to Verified) is not
    a second one."""
    span = f"{since}..{sha}" if since else sha
    listed = _git(root, "log", "--format=%H", "--reverse", "--topo-order", span, "--",
                  f":(glob)sdlc-studio/**/{unit}-*.md")
    if listed is None:
        raise PackError(f"the history of {unit} cannot be read over {span}")
    was = _small_state(_unit_text(root, since, unit, {}) if since else None, type_, config_root)
    closed = []
    for commit in listed.split():
        text = _unit_text(root, commit, unit, {})
        now = _small_state(text, type_, config_root)
        if now[0] and now[1] is not None and now != was:
            closed.append((commit, now[1], text or ""))
        was = now
    return closed


def _small_changes(root: Path, sha: str, version: str, scratch: Path,
                   reported: set[str]) -> list[str]:
    """The section naming every unit that reached a delivered terminal on the small-change path
    since the previous release, whatever became of it after. A unit in `reported`, which a named
    report delivered, is listed too: that report's signature covers the run's delivery alone."""
    since = _previous_release(root, sha, version)
    since_sha: str | None = None
    if since:
        try:
            since_sha = _release_commit(root, sha, since)
        except PackError:
            if _holding(root, sha, None):   # with no small change ever, nothing hangs on it
                raise
    units = {sdlc_md.extract_record_id(Path(rel).stem) or "" for rel in
             (_holding(root, sha, since_sha) if since_sha or not since else ())}
    entries: list[str] = []
    for unit in sorted(units):
        type_ = {"US": "story", "BG": "bug"}.get(unit[:2].upper())
        found = type_ and _closed_since(root, sha, since_sha, unit, type_, scratch)
        if not found:
            continue
        reviews = _independent_reviews(scratch, sdlc_md.norm_id(unit))
        text = _unit_text(root, sha, unit, {})
        entries += [f"### {unit}: {_title(unit, text or found[-1][2])}", "",
                    *(f"- Commit: closed at `{closed[:12]}`, its change measured from "
                      + (f"`{base[:12]}`." if base else "no recorded base.")
                      for closed, base, _then in found),
                    f"- Independent review: {_seen(reviews) or 'none recorded'}."]
        if sdlc_md.norm_id(unit) in reported:
            entries.append("- A run named above also delivered this unit: its signature covers "
                           "that delivery, not this change.")
        if text is None:
            entries.append("- Since that close the unit's file was removed.")
        elif not _small_state(text, type_, scratch)[0]:
            entries.append(f"- Since that close the unit was reopened: it is "
                           f"{sdlc_md.extract_field(text, 'Status')} in this release.")
        entries.append("")
    span = f"since release {since}" if since else "in the project's history"
    if not entries:
        return ["## Small changes, outside a run", "",
                f"None: no change took the small-change path to a delivered status {span}.", ""]
    return ["## Small changes, outside a run", "",
            f"Each change below took the small-change path and reached a delivered status {span}. "
            "No run report records that change and no signature covers it: its independent review "
            "is the record behind it.", "", *entries]


def build_pack(root: Path | str, version: str, reports: list[str], rev: str = "HEAD",
               annex: tuple[int, int] | None = None) -> str:
    """The pack's markdown, from the records committed at `rev`; raises PackError to refuse.
    `annex` is the version a pack already written states (`written_under`), so the tag check
    rebuilds it with the sections that version had; None builds it as the current one."""
    root = Path(root)
    if not _VERSION_RE.match(version or ""):
        raise PackError(f"version {version!r} is not a release version such as 6.4.0")
    if not reports:
        raise PackError("name at least one signed report with --reports")
    sha = _resolve(root, rev)
    body: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        # The ledgers' one reader takes a project root, so it is handed the COMMITTED ledgers in
        # a scratch root of its own, so a superseded row is dropped by the reader the review
        # rounds are counted with (`critic.unit_review_rounds`).
        for rel in (LEDGER_REL, SELF_CHECKS_REL, CONFIG_REL):
            sdlc_md.atomic_write(Path(tmp) / rel, _show(root, sha, rel) or "")
        data = _read_reports(root, sha, reports, Path(tmp))
        changes = [(str(rep["report_id"]).upper(), rep["signature"], row,
                    sdlc_md.norm_id(str(_val(row, "unit_id")).strip()))
                   for rep in data for row in _delivered(rep)]
        issues = _known_issues(data)
        tied = {i for i in issues if any(_names(unit, i) for _, _, _, unit in changes)}
        texts = [_unit_text(root, sha, unit, row) for _, _, row, unit in changes]
        older = annex is not None and annex < SMALL_CHANGES_SINCE
        units = [unit for _, _, _, unit in changes]
        for klass in reversed(risk_class.CLASSES):
            heading = f"## {klass.capitalize()}-risk changes"
            for (rid, sig, row, unit), text in zip(changes, texts):
                got, recorded = _risk(text)
                if got != klass:
                    continue
                if heading not in body:
                    body += [heading, ""]
                body += _entry(unit, rid, row, text, _independent_reviews(Path(tmp), unit),
                               [i for i in issues if _names(unit, i)], sig, klass, recorded,
                               repeated=not older and units.count(unit) > 1)
        small = ([] if older else
                 _small_changes(root, sha, version, Path(tmp), {u for _, _, _, u in changes}))
    head = [
        f"# Evidence pack: release {version}", "",
        f"evidence_schema: {sprint_report.EVIDENCE_SCHEMA_VERSION}", "",
        f"Built by `release_cut.py evidence-pack` from the records committed at `{sha[:12]}`, "
        f"over the signed reports {', '.join(reports)}. Uncommitted edits and the tool's local "
        "state are not read.", "",
        "Passed criteria are each unit's ticked criteria and their Verify lines, as its "
        "committed file holds them. A verify run is recorded only in local state, which is not "
        "a committed record, so this pack does not read one.", "",
        "An independent review is the latest verdict of each reviewing seat whose reviewer is "
        "not the unit's recorded author, never a self-review or a unit closed before the "
        "review gate.", "",
        "Changes are grouped by the `Risk-class` their committed file records, high first, then "
        "elevated, then standard; a unit whose file records none is listed under standard and "
        "says so. A high-risk change states its second seat's verdict on a line of its own, or "
        "that none is recorded.", ""]
    if not body:
        body = ["## Changes", "", "The named reports record no delivered unit.", ""]
    rest = [f"- {_issue_text(i)}" for i in issues if i not in tied] or ["- None recorded."]
    tail = ["## Known issues not tied to one change", "",
            "The reports' known issues whose id and detail name none of the changes above.", "",
            *rest, "",
            "## Accountability", "",
            "Each change names the principal recorded on its report's signature, with the signing "
            "date and the fingerprint signed. The signature is the one the run's committed record "
            "holds, and the report's figures re-derive that fingerprint; a report they no longer "
            "re-derive, or whose own signature the run record does not hold, refuses the pack. "
            "A signature entered under delegation says so and names the decision that "
            "authorised it. No record names an accountable person per unit, so every change of a "
            "report names that report's signer; a blank principal, one that reads as an agent or one the "
            "review ledgers record as an author of that report's own units refuses the pack.",
            ""]
    return "\n".join(head + body + small + tail).rstrip("\n") + "\n"


def write_pack(root: Path | str, version: str, reports: list[str], rev: str = "HEAD") -> Path:
    """Build the pack in full, then write it once; a refusal raises before anything is written."""
    text = build_pack(root, version, reports, rev)
    path = Path(root) / pack_rel(version)
    sdlc_md.atomic_write(path, text)
    return path
