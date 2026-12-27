#!/usr/bin/env python3
"""SDLC Studio reconcile: census-based drift detection and mechanical repair.

Builds the file census doctrine rule 3 prescribes - artifact files are the
truth, `_index.md` tables are derived - and reports where the indexes have
drifted. Reconciliation runs in BOTH directions: files -> rows (status mismatch,
missing row) and rows -> files (orphan row: an index row with no file; dead row
link: a row whose linked artefact file does not exist), plus summary-count drift.

Subcommands:
  detect   Census + drift report as JSON/text (READ-ONLY).
  apply    Rewrite drifted status cells, append missing rows, recompute counts (WRITES the index).
  fields   Project file-owned index cells (title/points); `--apply` writes.

Only `detect` is read-only; the judgement calls (orphan-row removal, checkbox/
dependency/PRD-feature drift, CR cascades, changelog) stay with the agent.
`apply --prune-orphans` is the one opt-in exception, and it removes only rows
whose link is provably dead - never an unlinked row, which holds its only copy.

Index archival lives in `archive.py` - the single archive writer. This module owns only
the shared read helper it calls (`master_terminal_rows`).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import conventions, outside_text, risk_class, sdlc_md  # noqa: E402
from lib.outside_text import say  # noqa: E402

# The default sweep, DERIVED from `sdlc_md.ARTIFACT_TYPES` - never hand-listed. A type
# missing from this list is a type NO reconcile path can census: detect, apply,
# `index_derived_issues` and the commit gate (gate.py) all iterate it, so an omission
# exempts a whole index from every automated check while the per-type machinery quietly
# works. That is exactly what happened to `issue` - `sdlc-studio/issues/` was reconciled
# by nothing but a transition-time `apply_type`. `_REPORT_ORDER` only fixes the reporting
# order of the familiar types; a type absent from it is still censused, appended in
# ARTIFACT_TYPES order. (archive.py derives its type list the same way.)
_REPORT_ORDER = ("story", "epic", "cr", "rfc", "issue", "plan", "test-spec", "bug", "workflow")
DEFAULT_TYPES = sorted(
    sdlc_md.ARTIFACT_TYPES,
    key=lambda t: (_REPORT_ORDER.index(t) if t in _REPORT_ORDER else len(_REPORT_ORDER), t),
)

# scope name -> artifact types it covers. The per-type scope names are NOT derivable from the
# directory (`crs` -> change-requests), so they are spelled out; a sibling test asserts every
# ARTIFACT_TYPES member is reachable by some scope, so adding a type without a scope reddens.
SCOPE_TYPES = {
    "stories": ["story"],
    "epics": ["epic"],
    "crs": ["cr"],
    "rfcs": ["rfc"],
    "issues": ["issue"],
    "plans": ["plan"],
    "test-specs": ["test-spec"],
    "bugs": ["bug"],
    "workflows": ["workflow"],
    "indexes": list(DEFAULT_TYPES),
    "meta": [],  # retros/ + reviews/ are checked by meta_index_drift, not the pipeline detectors
}

# Every drift kind this module can emit into a report's `by_kind`, which feeds
# sdlc_md.remediation_lines("reconcile", ...). This is reconcile's finding-kind
# vocabulary and the single source of truth for it: the remediation registry
# (sdlc_md.REMEDIATION["reconcile"]) must carry a hint for each, a guard derives its
# expected key set from this tuple (so a new kind without a hint reddens the guard),
# and a sibling test asserts this tuple matches the kinds actually emitted in source
# (so the tuple itself cannot silently drift from the detectors). Keep it in step with
# the `"kind":` literals in the detectors below.
DRIFT_KINDS = (
    "missing-index",
    "index-status-column",
    "missing-row",
    "status-mismatch",
    "orphan-row",
    "dead-row-link",
    "count-mismatch",
    "breakdown-unticked",
    "epic-status-stale",
    "breakdown-ticked-early",
    "epic-points-stale",
    "link-asymmetry",
    "undecomposed",
    "request-derivable",
    "linked-epics",
    "stale-index-stamp",
    "index-field",
    "spawned-column",
    "supersession-asymmetry",
    "epic-index-derivable",
    "risk-class",
)

# Statuses that do NOT imply a backing file yet. An UNLINKED index row in one of
# these states (or a non-vocabulary state such as a custom "Retired"/"Reserved")
# with no file on disk is an intentional reservation or a documented retirement —
# not an orphan to remove. Only an active/terminal status (Done, In Progress,
# Complete, …) with no file is a real orphan.
#
# The exemption is for UNLINKED rows only. A row that LINKS an artefact file is
# asserting that file exists, whatever its status: when the link is dead the row
# is a phantom, and `_dead_row_links` reports it (the status gate is bypassed).
_NO_FILE_EXPECTED = {
    "Proposed", "Draft", "Deferred", "Superseded", "Withdrawn", "Rejected",
    "Won't Implement", "Won't Fix",
}


# Shared, project-agnostic helpers (id normalisation + status canonicalisation)
# live in sdlc_md so every script handles the same conventions identically.
_norm_id = sdlc_md.norm_id
_canonical_status = sdlc_md.canonical_status


def file_census(type_: str, repo_root: Path) -> dict[str, tuple[str, str]]:
    """Map normalised artifact ID -> (display id, raw Status) from disk (truth)."""
    vocab = sdlc_md.status_vocab(type_, repo_root)
    census: dict[str, tuple[str, str]] = {}
    for path in sdlc_md.artifact_files(type_, repo_root):
        rec = sdlc_md.extract_record_id(path.stem)
        if not rec:
            continue
        # Safe read: a non-UTF-8 / unreadable artefact censuses as "Unknown" (named by validate),
        # never crashes the census - which is on the filer's post-write count recompute AND the
        # pre-commit `reconcile detect` drift gate. One bad file must not abort either.
        status = sdlc_md.extract_field(sdlc_md.read_text_safe(path), "Status") or "Unknown"
        key = _norm_id(rec)
        prev = census.get(key)
        # A file with a recognised status wins over a status-less namesake
        # sharing the ID (e.g. `EP0025-consultations.md` must not clobber the
        # real `EP0025` epic's status).
        if _canonical_status(status, vocab) is not None or prev is None:
            census[key] = (rec, status)
    return census


def _table_cells(line: str) -> list[str] | None:
    """Cells of a markdown table row, or None if not a table row. Thin alias for
    the shared escaped-pipe-aware splitter."""
    return sdlc_md.table_cells(line)


# Legacy vocabulary header (no separator line under it): >2 cells, one of them
# a bare `Status`. Passed to sdlc_md.iter_tables as the header_predicate.
def _vocab_header(aliases: tuple = ()) -> callable:
    """Header predicate: a 3+-cell row naming the status column - exactly
    'Status', or a project-declared alias (conventions.status_column)."""
    def pred(cells: list) -> bool:
        low = [c.lower() for c in cells]
        return len(cells) > 2 and ("status" in low or any(a in low for a in aliases))
    return pred


_VOCAB_HEADER = _vocab_header()  # the unconfigured default


# Alias: the canonical separator regex now lives in sdlc_md (shared by every parser).
_SEP_ROW_RE = sdlc_md.SEP_ROW_RE


def _index_rows_and_summary(text: str, vocab: list,
                            aliases: tuple = ()) -> tuple[dict, dict]:
    """Parse one index file's table rows into ({norm_id: (disp, status)}, {status: count}).

    The Status (and ID) columns are located by each table's **header row**
    (structural: a `|`-row followed by its `| --- |` separator; a vocabulary
    header without a separator still re-pins) and read positionally. A table
    whose header declares NO Status column - the shipped cr.md Dependencies
    table - asserts nothing about status: its rows never overwrite a status
    parsed from a real status table (the `Dependency Status` cell of
    `| CR-0001 | CR-0003 | Complete |` is about CR-0003, not CR-0001). The
    first-matching-cell fallback fires only for header-less blocks and for
    off-schema rows inside a status-column table.
    """
    rows: dict = {}
    summary: dict = {}
    for tbl in sdlc_md.iter_tables(text, header_predicate=_vocab_header(aliases)):
        has_header = tbl["header"] is not None
        lowered = [c.lower() for c in tbl["header"]] if has_header else []
        status_col = sdlc_md.status_column_index(lowered, aliases)
        id_col = lowered.index("id") if "id" in lowered else None
        for _ln, cells in tbl["rows"]:
            if len(cells) == 2 and cells[1].replace(",", "").isdigit():  # `| <Status> | <int> |`
                label = _canonical_status(cells[0], vocab)
                if label:
                    summary[label] = int(cells[1].replace(",", ""))
                continue
            if id_col is not None and id_col < len(cells):
                m = sdlc_md.ID_SEARCH_RE.search(cells[id_col])
                row_id = m.group(0) if m else None
            else:
                row_id = next((sdlc_md.ID_SEARCH_RE.search(c).group(0)
                               for c in cells if sdlc_md.ID_SEARCH_RE.search(c)), None)
            if status_col is not None and status_col < len(cells):
                row_status = _canonical_status(cells[status_col], vocab)
            else:
                row_status = None
            if row_status is None and (not has_header or status_col is not None):
                # header-less block, or a status-column table whose pinned cell is
                # off-schema: find the status by canonical-vocab token. A table
                # that declares no Status column is never scavenged.
                row_status = next((cs for c in cells if (cs := _canonical_status(c, vocab))), None)
            if row_id:
                key = _norm_id(row_id)
                if row_status is not None or key not in rows:
                    rows[key] = (row_id, row_status or "Unknown")
    return rows, summary


def _status_header_diagnosis(text: str, aliases: tuple = ()) -> tuple[bool, str | None]:
    """(does any data table pin an exact Status column?, first status-like
    mis-named header cell otherwise). A project-declared alias counts as exact.

    Only tables with 3+ header cells count - the 2-cell `| Status | Count |`
    summary table says nothing about the data table's schema."""
    has_exact = False
    candidate = None
    for tbl in sdlc_md.iter_tables(text, header_predicate=_vocab_header(aliases)):
        header = tbl["header"]
        if header is None or len(header) < 3 or not tbl["rows"]:
            continue
        low = [c.lower() for c in header]
        if "status" in low or any(a in low for a in aliases):
            has_exact = True
        elif candidate is None:
            candidate = next((c for c in header if "status" in c.lower()), None)
    return has_exact, candidate


def _degenerate_status_parse(index: dict) -> str | None:
    """When every parsed row is Unknown and no data table pins an exact Status
    column, the index has ONE structural defect (a mis-named or absent Status
    header) - not N status drifts. Returns the diagnostic text, else None."""
    rows = index.get("rows") or {}
    if not rows or any(st != "Unknown" for _d, st in rows.values()):
        return None
    has_exact, cand = index.get("status_header") or (True, None)
    if has_exact:
        return None
    n = len(rows)
    if cand:
        return (f"no index table declares an exact 'Status' column, so all {n} "
                f"row(s) parse as Unknown. Header '{cand}' looks like the status "
                f"column - rename it to 'Status', or declare it in "
                f"sdlc-studio/.config.yaml under conventions.status_column")
    return (f"no index table declares an exact 'Status' column, so all {n} "
            f"row(s) parse as Unknown - rename your status header to 'Status', "
            f"declare it in sdlc-studio/.config.yaml under "
            f"conventions.status_column, or add a Status column")


def index_row_ids(text: str) -> list[str]:
    """Every data-row normalised id in one index file, in order, duplicates kept.

    Mirrors `_index_rows_and_summary`'s header-pinned id location, but returns the raw
    sequence (not a {id: ...} dict) so duplicate rows are visible rather than collapsed.
    """
    ids: list[str] = []
    for table in sdlc_md.iter_tables(text, header_predicate=_VOCAB_HEADER):
        lowered = [c.lower() for c in table["header"]] if table["header"] else []
        id_col = lowered.index("id") if "id" in lowered else None
        for _ln, cells in table["rows"]:
            if len(cells) == 2 and cells[1].replace(",", "").isdigit():  # summary row
                continue
            if id_col is not None and id_col < len(cells):
                m = sdlc_md.ID_SEARCH_RE.search(cells[id_col])
                rid = m.group(0) if m else None
            else:
                rid = next((sdlc_md.ID_SEARCH_RE.search(c).group(0)
                            for c in cells if sdlc_md.ID_SEARCH_RE.search(c)), None)
            if rid:
                ids.append(_norm_id(rid))
    return ids


def _within_table_dup_counts(text: str) -> dict[str, int]:
    """For each id, the most times it appears in a SINGLE data table of one index file.

    Scoped per-table: an index may legitimately show an id once in each of several
    table views - the story index ships a per-epic "Stories by Epic" view plus an "All Stories"
    table, so every id appears twice across views without being a duplicate. The bug
    `detect_duplicate_rows` guards is an id repeated WITHIN one table, which `parse_index`
    silently collapses. The table boundary is STRUCTURAL - any header row (a `|`-row
    immediately followed by its `| --- |` separator) flushes and resets the tally -
    never vocabulary-based: the shipped cr.md Dependencies header carries
    `Dependency Status`, not a bare `Status` cell, so a vocabulary match tallied its
    rows into the previous table's scope and a fully-templated project failed its own
    gate. Returns {id: count} only for ids whose within-table count > 1.
    """
    best: dict[str, int] = {}
    for tbl in sdlc_md.iter_tables(text, header_predicate=_VOCAB_HEADER):
        lowered = [c.lower() for c in tbl["header"]] if tbl["header"] else []
        id_col = lowered.index("id") if "id" in lowered else None
        counts: dict[str, int] = {}
        for _ln, cells in tbl["rows"]:
            if len(cells) == 2 and cells[1].replace(",", "").isdigit():  # summary row
                continue
            if id_col is not None and id_col < len(cells):
                m = sdlc_md.ID_SEARCH_RE.search(cells[id_col])
                rid = m.group(0) if m else None
            else:
                rid = next((sdlc_md.ID_SEARCH_RE.search(c).group(0)
                            for c in cells if sdlc_md.ID_SEARCH_RE.search(c)), None)
            if rid:
                k = _norm_id(rid)
                counts[k] = counts.get(k, 0) + 1
        for rid, n in counts.items():
            if n > best.get(rid, 0):
                best[rid] = n
    return {rid: n for rid, n in best.items() if n > 1}


def detect_duplicate_rows(repo_root: Path | str) -> dict:
    """Duplicate index ROWS - the same normalised id appearing more than once **within a single
    data table** of an `_index.md`. `parse_index` keys rows by id into a dict, so a within-table
    duplicate silently overwrites the first: zero drift, gate false-PASS.

        { "duplicates": [ {"type", "id", "count"} ], "count" }

    Detection is per-table: a multi-view index (the story index's per-epic view + its
    All Stories table) lists each id once per view, which is not a duplicate; only a repeat inside
    one table is.
    """
    root = Path(repo_root)
    dups: list[dict] = []
    for type_ in sdlc_md.ARTIFACT_TYPES:
        index_path = root / sdlc_md.ARTIFACT_TYPES[type_][0] / "_index.md"
        if not index_path.exists():
            continue
        counts = _within_table_dup_counts(index_path.read_text(encoding="utf-8"))
        dups.extend({"type": type_, "id": rid, "count": n}
                    for rid, n in sorted(counts.items()))
    return {"duplicates": dups, "count": len(dups)}


def parse_index(type_: str, repo_root: Path) -> dict:
    """Parse a type's _index.md into {rows, summary}. Rows are the live index rows
    UNIONED with any `<type>/archive/**/*.md` sub-index rows - so an
    artifact archived out of the live table is still seen as "in the index" (no false
    missing-row) and the census stays correct. The summary table is the live index's.
    """
    rel, _prefix = sdlc_md.ARTIFACT_TYPES[type_]
    index_path = repo_root / rel / "_index.md"
    result = {"exists": index_path.exists(), "rows": {}, "summary": {}}
    if not index_path.exists():
        return result
    vocab = sdlc_md.status_vocab(type_, repo_root)
    aliases = tuple(conventions.status_aliases(repo_root))
    text = index_path.read_text(encoding="utf-8")
    rows, summary = _index_rows_and_summary(text, vocab, aliases)
    result["summary"] = summary
    result["rows"] = rows
    result["status_header"] = _status_header_diagnosis(text, aliases)
    # Degeneracy is a property of the LIVE index, judged before the archive
    # census merge - one healthy archived row must not mask a mis-named live
    # Status column (the storm and a non-refusing apply would return).
    result["degenerate"] = _degenerate_status_parse(
        {"rows": rows, "status_header": result["status_header"]})
    # Live terminal-row count, also pre-merge: the index-bloat advisory is
    # about the table an agent actually loads, so archived rows never count.
    terminal = sdlc_md.terminal_statuses(type_)
    result["live_terminal_rows"] = sum(
        1 for _d, st in rows.values() if st in terminal)
    _merge_archive_rows(type_, repo_root, result["rows"], vocab, aliases)
    return result


def _merge_archive_rows(type_: str, repo_root: Path, rows: dict, vocab: list,
                        aliases: tuple) -> dict:
    """Union a type's `archive/**` sub-index rows into `rows`, in place - archived
    terminal rows still count toward the census. A LIVE row always wins: an archive row
    only fills in an id absent from the live index. Otherwise a reopened
    (archived-then-live-again) artefact is permanently shadowed by its stale archive
    status - un-clearable drift."""
    archive_dir = repo_root / sdlc_md.ARTIFACT_TYPES[type_][0] / "archive"
    if archive_dir.is_dir():
        for af in sorted(archive_dir.rglob("*.md")):
            arows, _ = _index_rows_and_summary(sdlc_md.read_text_safe(af), vocab, aliases)
            for k, v in arows.items():
                if k not in rows:
                    rows[k] = v
    return rows


def _census_filenames(type_: str, repo_root: Path) -> dict[str, str]:
    """Map normalised artifact id -> the file's name relative to its type directory, so a
    missing-row finding can name the file to link rather than leaving the operator to guess it."""
    names: dict[str, str] = {}
    rel = repo_root / sdlc_md.ARTIFACT_TYPES[type_][0]
    for path in sdlc_md.artifact_files(type_, repo_root):
        rec = sdlc_md.extract_record_id(path.stem)
        if rec:
            names[_norm_id(rec)] = path.relative_to(rel).as_posix()
    return names


DEFAULT_ARCHIVE_AFTER = 30  # live terminal rows before the archive advisory fires


def index_bloat_advisory(type_: str, repo_root: Path,
                         index: dict | None = None) -> str | None:
    """Recommend the progressive-disclosure archive when the LIVE index carries
    more terminal rows than `indexes.archive_after` (config-overridable).
    Advisory only: it never blocks and never runs the archive - rows move only
    when the operator runs archive.py."""
    index = index if index is not None else parse_index(type_, repo_root)
    n = index.get("live_terminal_rows", 0)
    try:
        threshold = int(sdlc_md.project_override(
            repo_root, "indexes.archive_after", DEFAULT_ARCHIVE_AFTER))
    except (TypeError, ValueError):
        threshold = DEFAULT_ARCHIVE_AFTER
    if n <= threshold:
        return None
    rel = sdlc_md.ARTIFACT_TYPES[type_][0]
    return (f"{n} terminal row(s) in the live {type_} index (> {threshold}, "
            f"indexes.archive_after) - keep it bounded: "
            f"{sdlc_md.script_command('archive.py')} archive --type {type_} --release <label> "
            f"(rows move to {rel}/archive/, files stay put, census unaffected)")


def digest_drift_advisory(repo_root: Path | str) -> str | None:
    """Advisory (never blocks): when a closed-artefact digest exists but no longer matches the
    census (a closed artefact added or changed since it was written), recommend regenerating it -
    the same drift discipline as the progressive-disclosure indexes. Returns None when there is no
    digest or it is fresh."""
    import digest as _digest
    if _digest.load(repo_root) is None:
        return None
    if not _digest.is_stale(repo_root):
        return None
    return ("the closed-artefact digest is stale (a closed artefact changed since it was "
            f"written) - regenerate it: {sdlc_md.script_command('digest.py')} build")


def _census_row_drift(type_, census, rows, filenames, vocab, degenerate) -> list[dict]:
    """Per-file drift: a census file missing its index row, or a file/index status mismatch."""
    out: list[dict] = []
    for norm, (disp, fstatus) in sorted(census.items()):
        if norm not in rows:
            fname = filenames.get(norm)
            out.append({"type": type_, "id": disp, "kind": "missing-row",
                        "file_status": fstatus, "index_status": None, "file": fname,
                        "fix": (f"add {disp} ({fstatus}) to the index, linking {fname}"
                                if fname else f"add {disp} ({fstatus}) to the index")})
        else:
            istatus = rows[norm][1]
            fcanon = _canonical_status(fstatus, vocab)
            icanon = _canonical_status(istatus, vocab)
            # Only a file that DECLARES a recognised status can drift from its
            # index row. A file with no status field (legacy docs) or a
            # non-vocabulary status asserts nothing to compare — skip it rather
            # than emit noise every run.
            target = icanon if icanon is not None else istatus
            if not degenerate and fcanon is not None and fcanon != target:
                out.append({"type": type_, "id": disp, "kind": "status-mismatch",
                            "file_status": fstatus, "index_status": istatus,
                            "fix": f"set index status of {disp} to {fstatus}"})
    return out


# --- The other direction: rows -> files --------------------------------------
# The census walks the FILES and fixes their rows. Nothing walked the ROWS, so a row
# pointing at a file that no longer exists was never noticed and the index kept
# advertising an artefact that is not there - the derived-index promise broken in the
# direction reconcile is supposed to make true. A row's markdown link is the row's own
# assertion that the file exists; when the link is dead, the row is a phantom.
_ROW_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+\.md)\)")


def index_row_links(text: str) -> list[tuple[int, str, str]]:
    """(1-based line, display id, link target) for every data row that links its OWN
    artefact file - the link whose filename carries the row's id.

    Only the row's own artefact is checked: a row may also link an epic, a CR or a
    parent story in another column, and those are other rows' business (and other
    directories' relative paths). A row with no self-link asserts nothing about a file -
    it stays a reservation, judged by status alone in `_orphan_row_drift`.
    """
    out: list[tuple[int, str, str]] = []
    for tbl in sdlc_md.iter_tables(text, header_predicate=_VOCAB_HEADER):
        for lineno, cells in tbl["rows"]:
            if len(cells) == 2 and cells[1].replace(",", "").isdigit():  # summary row
                continue
            m = next((sdlc_md.ID_SEARCH_RE.search(c) for c in cells
                      if sdlc_md.ID_SEARCH_RE.search(c)), None)
            if not m:
                continue
            rid = m.group(0)
            for cell in cells:
                for tgt in _ROW_LINK_RE.findall(cell):
                    rec = sdlc_md.extract_record_id(Path(tgt).stem)
                    if rec and _norm_id(rec) == _norm_id(rid):
                        out.append((lineno, rid, tgt))
                        break
    return out


# --- Index freshness stamp ---------------------------------------------------------------
# Every shipped index template opens with a `**Last Updated:**` date, and no writer maintained
# it: an index could claim a freshness weeks older than rows it already carried while detect
# reported no drift, because the stamp sat outside every check - a false assertion in the
# ledger file agents are told to trust.
#
# The stamp is judged against the newest ROW date, never against the clock. A header behind its
# own rows is false; a header ahead of them is simply an index nothing has been added to since.
# Judged against today, every index in every project would re-drift at midnight and `apply`
# would rewrite four files a day to say nothing new.
_INDEX_STAMP_RE = re.compile(r"^(\s*\*\*Last Updated:\*\*\s*)(\d{4}-\d{2}-\d{2})\s*$")
_ISO_DATE_RE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")  # `T` may follow the day


def index_stamp(lines: list) -> tuple[int, str] | None:
    """(0-based line, date) of the index's `**Last Updated:**` header, else None. An index
    that carries no stamp asserts no freshness, so it can never assert a false one."""
    for i, line in enumerate(lines):
        m = _INDEX_STAMP_RE.match(line)
        if m:
            return i, m.group(2)
    return None


def newest_row_date(text: str) -> str | None:
    """The newest date in an index's data rows, read from the Updated column, else Created,
    else Date, else Generated - the date headers the shipped index templates use (story/bug/epic
    carry Created + Updated, change-request/RFC carry a single Date, the report index carries
    Generated).

    None when a data table declares none of them: the rows then date nothing, so there is
    nothing for the stamp to be stale against. ISO dates sort as strings, so no date parsing
    is needed - and a malformed cell simply does not match rather than raising."""
    newest: str | None = None
    for tbl in sdlc_md.iter_tables(text, header_predicate=lambda cells: any(
            c.strip().lower() == "id" for c in cells)):
        lowered = [c.strip().lower() for c in (tbl["header"] or [])]
        col = next((lowered.index(name) for name in ("updated", "created", "date", "generated")
                    if name in lowered), None)
        if col is None:  # iter_tables yields EVERY table, not only the ones matching above
            continue
        for _ln, cells in tbl["rows"]:
            if col >= len(cells):
                continue
            m = _ISO_DATE_RE.search(cells[col])
            if m and (newest is None or m.group(1) > newest):
                newest = m.group(1)
    return newest


def _stale_stamp_drift(type_: str, repo_root: Path) -> list[dict]:
    """Drift for one index whose `**Last Updated:**` header predates its own newest row."""
    rel = sdlc_md.ARTIFACT_TYPES[type_][0]
    index_path = Path(repo_root) / rel / "_index.md"
    if not index_path.exists():
        return []
    text = sdlc_md.read_text_safe(index_path)
    stamp = index_stamp(text.splitlines())
    newest = newest_row_date(text)
    if stamp is None or newest is None or stamp[1] >= newest:
        return []
    return [{"type": type_, "id": None, "kind": "stale-index-stamp",
             "file_status": None, "index_status": None,
             "fix": (f"{rel}/_index.md claims Last Updated {stamp[1]} but carries rows dated "
                     f"{newest} - run `reconcile apply` to restamp it from the rows")}]


def _freshen_stamp(lines: list) -> str | None:
    """Restamp a `**Last Updated:**` header that is behind the newest row date, in place.
    Returns the date written, or None when there was nothing to correct (which is also the
    steady state - so `apply` stays a fixed point instead of rewriting the file every run)."""
    stamp = index_stamp(lines)
    newest = newest_row_date("\n".join(lines))
    if stamp is None or newest is None or stamp[1] >= newest:
        return None
    lines[stamp[0]] = _INDEX_STAMP_RE.sub(rf"\g<1>{newest}", lines[stamp[0]])
    return newest


def _index_files(type_: str, repo_root: Path) -> list[Path]:
    """The index files that carry this type's rows: the live `_index.md` plus any
    release sub-indexes under `<type>/archive/` (parse_index unions those rows into the
    census, so a phantom row hiding in one is just as blind)."""
    rel = repo_root / sdlc_md.ARTIFACT_TYPES[type_][0]
    files = [rel / "_index.md"] if (rel / "_index.md").exists() else []
    archive = rel / "archive"
    if archive.is_dir():
        files.extend(sorted(archive.rglob("*.md")))
    return files


def _link_exists(index_path: Path, target: str) -> bool:
    """Does a row's link target resolve to a real file, read RELATIVE to the index that carries
    it? An archived row lives in an `archive/<release>/` sub-index and carries a `../../`-relative
    link back to the file in the type dir, so the one file-relative resolution is correct for both
    the live index and an archive sub-index.

    No type-dir fallback: it was an accommodation for the old wrong-depth archive links
    (a bare filename resolved against the type dir), all fixed by BG0137. Kept standing, it was the
    second place a regressed link could HIDE - `check_links` (which shed the same fallback) would
    cry a dead link while reconcile silently tolerated it, the LL0016 class of two guards
    disagreeing about what a valid link is. The rows all resolve file-relative now, so the fallback
    only ever masked a regression."""
    return (index_path.parent / target).exists()


def _dead_row_links(type_: str, repo_root: Path) -> list[dict]:
    """An index row that LINKS an artefact file which does not exist - a phantom the
    file census can never see (it walks files, and this file is gone). Status-blind on
    purpose: a `Proposed` row that links a file is claiming that file, so deleting it
    leaves drift exactly as a `Done` row would."""
    out: list[dict] = []
    for index_path in _index_files(type_, repo_root):
        rel = index_path.relative_to(repo_root).as_posix()
        for lineno, disp, target in index_row_links(
                index_path.read_text(encoding="utf-8")):
            if _link_exists(index_path, target):
                continue
            out.append({"type": type_, "id": disp, "kind": "dead-row-link",
                        "file_status": None, "index_status": None,
                        "file": target, "index": rel, "line": lineno,
                        "fix": f"{rel}:{lineno} links {target}, which does not exist - "
                               f"restore the file, or remove the row "
                               f"(reconcile apply --prune-orphans)"})
    return out


def _orphan_row_drift(type_, census, rows, vocab, linked: set | None = None) -> list[dict]:
    """A live index row whose status implies a backing file, but none exists.

    A row already reported as a `dead-row-link` is skipped: that finding is the same
    phantom diagnosed precisely (it names the missing file and is the only safely
    prunable class), and reporting both would double-count one row.
    """
    linked = linked or set()
    out: list[dict] = []
    for norm, (disp, istatus) in sorted(rows.items()):
        if norm not in census and norm not in linked:
            icanon = _canonical_status(istatus, vocab)
            # An UNLINKED row whose status doesn't imply a file yet (Proposed/Draft/…)
            # or is a custom retirement (non-vocabulary) is an intentional reservation,
            # not an orphan — don't flag it.
            if icanon is None or icanon in _NO_FILE_EXPECTED:
                continue
            out.append({"type": type_, "id": disp, "kind": "orphan-row",
                        "file_status": None, "index_status": istatus,
                        "fix": f"remove orphan index row {disp} (no backing file)"})
    return out


def _row_counts(rows, vocab) -> dict[str, int]:
    """Canonical tally of the index ROWS (the authority the summary table summarises)."""
    counts: dict[str, int] = {}
    for _disp, istatus in rows.values():
        rc = _canonical_status(istatus, vocab)
        if rc is not None:
            counts[rc] = counts.get(rc, 0) + 1
    return counts


def _count_mismatch_drift(type_, census, index, row_counts, vocab, degenerate) -> list[dict]:
    """Summary-vs-rows count drift. The summary table summarises the INDEX ROWS, so it is checked
    against the row tally (not the file census) - the right authority for types whose files carry
    no status field (e.g. CRs); per-row file-vs-index drift is caught by status-mismatch."""
    mismatches = [
        {"status": st, "rows": row_counts.get(st, 0), "summary": index["summary"].get(st, 0)}
        for st in sorted(set(index["summary"]) | set(row_counts))
        if index["summary"].get(st, 0) != row_counts.get(st, 0)
    ]
    if not (bool(index["summary"]) and mismatches and not degenerate):
        return []
    # The finding carries its own diagnosis (the mismatched tokens with both
    # numbers) and, when out-of-vocab statuses are the cause, the offending
    # status + carriers + the config remedy - a generic "recompute" hint for a
    # vocab problem is a dead end that apply cannot clear.
    out_of_vocab: dict[str, list[str]] = {}
    for disp, fstatus in sorted(census.values()):
        if fstatus and _canonical_status(fstatus, vocab) is None:
            out_of_vocab.setdefault(fstatus, []).append(disp)
    detail = ", ".join(f"{m['status']} rows={m['rows']} summary={m['summary']}"
                       for m in mismatches)
    if out_of_vocab:
        named = "; ".join(
            f"status '{st}' on {', '.join(ids)} is not in status_vocab.{type_}"
            for st, ids in sorted(out_of_vocab.items()))
        fix = (f"{detail}. Likely cause: {named} - declare it in "
               f"sdlc-studio/.config.yaml under status_vocab.{type_} "
               f"(see reference-config.md), or diagnose with "
               f"{sdlc_md.script_command('validate.py')} check")
    else:
        fix = (f"{detail}. All statuses are in-vocab (stale arithmetic) - "
               f"recompute the summary counts from the index rows")
    return [{"type": type_, "id": None, "kind": "count-mismatch",
             "file_status": None, "index_status": None,
             "mismatches": mismatches,
             "out_of_vocab": out_of_vocab or None,
             "fix": fix}]


def _census_counts(census, vocab) -> dict[str, int]:
    """File-census tally kept for information (status distribution on disk)."""
    counts: dict[str, int] = {}
    for _disp, fstatus in census.values():
        key = _canonical_status(fstatus, vocab) or "Unknown"
        counts[key] = counts.get(key, 0) + 1
    return counts


def detect_type(type_: str, repo_root: Path) -> dict:
    """Compute drift for one type by composing the per-concern drift detectors."""
    census = file_census(type_, repo_root)
    index = parse_index(type_, repo_root)
    filenames = _census_filenames(type_, repo_root)
    vocab = sdlc_md.status_vocab(type_, repo_root)
    rows = index["rows"]
    # A whole-index degenerate parse (mis-named/absent Status column) is one
    # structural defect: name it once and suppress the per-row mismatch storm
    # and the count-mismatch misdiagnosis it would otherwise fabricate.
    degenerate = index.get("degenerate")

    drift: list[dict] = []
    if census and not index["exists"]:
        drift.append({
            "type": type_, "id": None, "kind": "missing-index",
            "file_status": None, "index_status": None,
            "fix": f"create {sdlc_md.ARTIFACT_TYPES[type_][0]}/_index.md from the {len(census)} files",
        })
    if degenerate:
        drift.append({"type": type_, "id": None, "kind": "index-status-column",
                      "file_status": None, "index_status": None, "fix": degenerate})

    drift += _census_row_drift(type_, census, rows, filenames, vocab, degenerate)
    # Both directions: files -> rows (above), and rows -> files (here). A row whose
    # linked file is gone is a phantom the census cannot see.
    dead = _dead_row_links(type_, repo_root)
    drift += dead
    drift += _orphan_row_drift(type_, census, rows, vocab,
                               {_norm_id(d["id"]) for d in dead})
    row_counts = _row_counts(rows, vocab)
    drift += _count_mismatch_drift(type_, census, index, row_counts, vocab, degenerate)
    # The index's own freshness claim, checked like any other cell it asserts.
    drift += _stale_stamp_drift(type_, repo_root)

    bloat = index_bloat_advisory(type_, repo_root, index)
    return {
        "census_total": len(census),
        "census_counts": _census_counts(census, vocab),
        "row_counts": row_counts,
        "index_exists": index["exists"],
        "index_summary": index["summary"],
        "drift": drift,
        "advisories": [bloat] if bloat else [],
    }


# -----------------------------------------------------------------------------
# Meta-index coverage (retros/, reviews/)
#
# These indexes carry house columns (Sprint/Delivered/Blocked, or Title/Date) and NO
# Status column or count-summary block, so the pipeline reconcile above - which pins the
# data table by its Status header and rewrites status cells - cannot own them. This lane
# checks row PRESENCE only: every numbered RETRO/RV file has an index row and every row a
# backing file. It keys on the meta id namespace (RETRO/RV), which the pipeline id regexes
# deliberately exclude, so it needs its own extractor rather than `index_row_ids`.
# -----------------------------------------------------------------------------
# THE object `sdlc_md` holds. The local literal this replaces was commented as avoiding a
# reconcile->next_id import; the lift makes that import unnecessary rather than
# redundant, because the map now comes from a module this one already imports. (The
# earlier wording here claimed reconcile ALREADY imported next_id at module scope. It
# does not, and never did - `grep -c next_id reconcile.py` returned 1, which was that
# comment quoting itself.) Equal-but-distinct copies is the state BG0619 was filed in,
# and two converging while a third drifts is the same defect with a smaller population.
_META_INDEX = sdlc_md.META_TYPES


def _meta_v3_id(token: str | None, prefix: str) -> str | None:
    """`token` when it is a v3 id (`HO-01J2ABCD...`) of the meta family `prefix`, else None. A
    v3 key's ULID opens on digits, so the numeric readers below would truncate it to a number."""
    if token and sdlc_md.is_v3_id(token) and token.split("-", 1)[0].upper() == prefix:
        return token
    return None


def meta_census(type_: str, repo_root: Path | str) -> dict[str, str]:
    """{normalised_id: display_id} for the numbered artefact files of a meta type. Only
    `PREFIX<digits>-...md` and v3 `PREFIX-<ulid>-...md` stems count - LATEST.md, review prompts
    and rehearsal notes living alongside are not numbered artefacts and are skipped."""
    rel, prefix = _META_INDEX[type_]
    d = Path(repo_root) / rel
    pat = re.compile(rf"^{re.escape(prefix)}0*(\d+)-")
    out: dict[str, str] = {}
    for p in (sorted(d.glob(f"{prefix}*.md")) if d.is_dir() else []):
        v3 = _meta_v3_id(sdlc_md.stem_record_id(p.stem), prefix)
        if v3:
            out[sdlc_md.norm_id(v3)] = v3
            continue
        m = pat.match(p.stem)
        if m:
            n = int(m.group(1))
            out[f"{prefix}{n:04d}"] = f"{prefix}-{n:04d}"
    return out


def _meta_index_row_ids(text: str, prefix: str) -> list[str]:
    """Normalised meta ids from the index's data table(s), located by an ID-column header
    (the meta indexes have no Status column, so `_VOCAB_HEADER` never matches them)."""
    idre = re.compile(rf"{re.escape(prefix)}-?0*(\d+)")
    ids: list[str] = []
    for tbl in sdlc_md.iter_tables(
            text, header_predicate=lambda cells: any(c.strip().lower() == "id" for c in cells)):
        lowered = [c.strip().lower() for c in tbl["header"]] if tbl["header"] else []
        if "id" not in lowered:
            # iter_tables yields EVERY separator table, not only ID tables. Confine the lane
            # to the ID-bearing table so a future summary/second table whose prose happens to
            # match RV-?0*\d+ cannot phantom a row (which would mask a real drift item).
            continue
        id_col = lowered.index("id")
        for _ln, cells in tbl["rows"]:
            if id_col >= len(cells):
                continue
            v3 = sdlc_md.ANY_ID_SEARCH_RE.search(cells[id_col])
            if _meta_v3_id(v3.group(0) if v3 else None, prefix):
                ids.append(sdlc_md.norm_id(v3.group(0)))
                continue
            m = idre.search(cells[id_col])
            if m:
                ids.append(f"{prefix}{int(m.group(1)):04d}")
    return ids


#: The meta types whose index rows carry a date column the header stamp is judged against: the
#: report index (`Generated`), and the handoff, retro and review indexes (all `Date`).
_META_STAMPED = ("report", "handoff", "retro", "review")


def meta_index_drift(repo_root: Path | str) -> list[dict]:
    """Drift for the meta indexes (reports/, handoffs/, retros/, reviews/): a numbered file
    with no index row, an index row with no backing file, a wholly missing index, or a
    `Last Updated` stamp older than the index's newest dated row. Same drift-dict shape as
    the pipeline detectors, so items slot straight into the report's `drift` list."""
    root = Path(repo_root)
    drift: list[dict] = []
    for type_ in _META_INDEX:
        rel, prefix = _META_INDEX[type_]
        census = meta_census(type_, root)
        index_path = root / rel / "_index.md"
        if not index_path.exists():
            if census:
                drift.append({"type": type_, "id": None, "kind": "missing-index",
                              "file_status": None, "index_status": None,
                              "fix": f"create {rel}/_index.md from the {len(census)} {prefix} files"})
            continue
        index_text = index_path.read_text(encoding="utf-8")
        rows = set(_meta_index_row_ids(index_text, prefix))
        if type_ in _META_STAMPED:
            stamp, newest = index_stamp(index_text.splitlines()), newest_row_date(index_text)
            if stamp is not None and newest is not None and stamp[1] < newest:
                drift.append({"type": type_, "id": None, "kind": "stale-index-stamp",
                              "file_status": None, "index_status": None,
                              "fix": (f"{rel}/_index.md claims Last Updated {stamp[1]} but "
                                      f"carries rows dated {newest} - run `reconcile apply` "
                                      f"to restamp it from the rows")})
        for norm, disp in sorted(census.items()):
            if norm not in rows:
                drift.append({"type": type_, "id": disp, "kind": "missing-row",
                              "file_status": None, "index_status": None,
                              "fix": f"add {disp} to {rel}/_index.md (artifact new --type {type_})"})
        for norm in sorted(rows):
            if norm not in census:
                disp = f"{prefix}-{norm[len(prefix):]}"
                drift.append({"type": type_, "id": disp, "kind": "orphan-row",
                              "file_status": None, "index_status": None,
                              "fix": f"remove orphan {disp} row from {rel}/_index.md (no backing file)"})
    return drift


def _meta_row_fields(path: Path) -> tuple[str, str]:
    """(title, date) for a meta index append: title from the file's H1 (leading id/prefix
    stripped), date from a `> **Date:**` field or the first ISO date in the stem, else '--'."""
    text = sdlc_md.read_text_safe(path) if path.exists() else ""
    title = path.stem
    m = re.search(r"^#\s+(.+)$", text, re.M)
    if m:
        title = re.sub(r"^(?:RV|RETRO|HO)(?:-[0-9A-HJKMNP-TV-Z]{8,}|[-\s:]*\d+)\s*[-:]\s*", "",
                       m.group(1).strip())
    dm = re.search(r"\*\*Date:\*\*\s*(\d{4}-\d{2}-\d{2})", text)
    if dm:
        return title, dm.group(1)
    sm = re.search(r"(\d{4}-\d{2}-\d{2})", path.stem)
    return title, (sm.group(1) if sm else "--")


def apply_meta(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Append a row for each numbered meta file missing from its index (retros/, reviews/),
    header-driven so the house column order is honoured. Orphan rows and a wholly missing
    index stay report-only - deleting history or fabricating a whole index is a judgement
    call, never mechanical. Returns {appended, missing_unapplied}."""
    root = Path(repo_root)
    result: dict = {"appended": [], "missing_unapplied": [], "created": []}
    for type_ in _META_INDEX:
        rel, prefix = _META_INDEX[type_]
        index_path = root / rel / "_index.md"
        census = meta_census(type_, root)
        if not index_path.exists():
            # CR0277: create a missing meta index (reviews/, retros/) from its template, then fall
            # through to append the census rows. No-op when there are no files to seed.
            made = _create_missing_index(root, type_, rel, dry_run) if census else None
            if made == "would-create":
                result["created"].append(f"{rel}/_index.md (would create)")
                continue
            if made != "created":
                continue
            result["created"].append(f"{rel}/_index.md")
        lines = index_path.read_text(encoding="utf-8").splitlines()
        rows = set(_meta_index_row_ids("\n".join(lines), prefix))
        missing = [(norm, disp) for norm, disp in sorted(census.items()) if norm not in rows]
        aliases = conventions.status_aliases(root)
        hdr = sdlc_md.find_data_header(lines, aliases) if missing else None
        if missing and hdr is None:
            result["missing_unapplied"].extend(disp for _n, disp in missing)
            continue
        changed = False
        for norm, disp in missing:
            key = disp if _meta_v3_id(disp, prefix) else f"{prefix}{int(norm[len(prefix):]):04d}"
            matches = sorted((root / rel).glob(f"{key}-*.md"))
            if not matches:
                result["missing_unapplied"].append(disp)
                continue
            title, date_s = _meta_row_fields(matches[0])
            row = sdlc_md.row_from_header(hdr[1], f"[{disp}]({matches[0].name})", title,
                                          "--", {"date": date_s}, status_aliases=aliases)
            pos = hdr[0] + 2  # past header + separator
            while pos < len(lines) and lines[pos].strip().startswith("|"):
                pos += 1
            lines.insert(pos, row)
            result["appended"].append(disp)
            changed = True
        if type_ in _META_STAMPED and _freshen_stamp(lines):
            changed = True
        if changed and not dry_run:
            sdlc_md.atomic_write(index_path, "\n".join(lines) + "\n")
    return result


# -----------------------------------------------------------------------------
# Epic Story Breakdown checkboxes (every unit type, not only stories)
#
# The live cascade (transition._cascade_epic) ticks a STORY's box via its `Epic` field;
# bugs and CRs listed in a breakdown have no such field, so their boxes were invisible to
# both the cascade and this census - an epic could read Done over a breakdown that
# contradicted its units. This lane compares each checkbox against its unit's
# terminal-ness (the shared sdlc_md.terminal_statuses authority). A line whose id resolves
# to no file (a founding-epic placeholder stub) is skipped, and a `Deferred` unit is
# exempt in both directions (re-activatable: neither box state is provably wrong).
# -----------------------------------------------------------------------------
_BREAKDOWN_BOX_RE = re.compile(r"^\s*- \[( |x|X)\]\s")


_BREAKDOWN_HEADING_RE = re.compile(r"^#{2,3}\s+.*breakdown", re.IGNORECASE)


def declared_breakdown_ids(text: str) -> list[str]:
    """Every id-bearing checkbox line in an epic's Story Breakdown, resolvable or not.

    `_breakdown_units` yields only units it can RESOLVE - it skips a breakdown id with no
    backing file, and a unit file carrying no Status. Those skips are right for drift
    detection (there is nothing to compare) and wrong for judging completion: an
    unresolvable child is unknown, not finished.

    Lives here, beside the regexes, because two subsystems now need the same answer - the
    close derives an epic terminal from these ids, and the close-owed detector decides
    whether a retro accounted for them. When those two disagreed about what a child is, an
    epic could be forgiven off a strict subset of the children its own closure derived from.
    """
    out: list[str] = []
    in_breakdown = False
    for ln in text.splitlines():
        if ln.lstrip().startswith("#"):
            in_breakdown = bool(_BREAKDOWN_HEADING_RE.match(ln.strip()))
            continue
        if not in_breakdown or not _BREAKDOWN_BOX_RE.match(ln):
            continue
        idm = sdlc_md.ID_SEARCH_RE.search(ln)
        if idm:
            out.append(idm.group(0))
    return out


def _breakdown_units(root: Path, text: str):
    """Yield (lineno, ticked, unit_id, unit_type, canonical_status) for each resolvable
    checkbox line INSIDE the epic's Story Breakdown section only. An epic body carries
    other id-bearing checkboxes (Definition of Done items, acceptance criteria, open
    questions - all template-endorsed), and syncing those to a unit's status would tick
    work that was never done; the lane is scoped to the breakdown, where a box means
    exactly 'this unit is delivered'. A unit file with no Status field asserts nothing
    and is skipped (mirrors the census rule)."""
    in_breakdown = False
    for i, ln in enumerate(text.splitlines()):
        if ln.lstrip().startswith("#"):
            in_breakdown = bool(_BREAKDOWN_HEADING_RE.match(ln.strip()))
            continue
        if not in_breakdown:
            continue
        m = _BREAKDOWN_BOX_RE.match(ln)
        if not m:
            continue
        idm = sdlc_md.ID_SEARCH_RE.search(ln)
        if not idm:
            continue
        hit = sdlc_md.find_by_id(root, idm.group(0))
        if not hit:
            continue  # placeholder stub - no backing file, nothing to compare
        upath, utype = hit
        raw = (sdlc_md.extract_field(sdlc_md.read_text_safe(upath), "Status") or "").strip()
        if not raw:
            continue  # no Status field: the unit asserts nothing to compare against
        canon = _canonical_status(raw, sdlc_md.STATUS_VOCAB.get(utype, [])) or raw
        yield i, m.group(1) in ("x", "X"), idm.group(0), utype, canon


def epic_breakdown_drift(repo_root: Path | str) -> list[dict]:
    """Checkbox drift across every epic's Story Breakdown: a terminal unit behind an
    unchecked box (`breakdown-unticked`), or a checked box over a live unit
    (`breakdown-ticked-early` - the direction that masks unfinished work)."""
    root = Path(repo_root)
    drift: list[dict] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        for _ln, ticked, uid, utype, canon in _breakdown_units(root, text):
            if canon == "Deferred":
                continue
            terminal = sdlc_md.is_terminal_status(utype, canon)
            if terminal and not ticked:
                drift.append({"type": "epic", "id": uid, "kind": "breakdown-unticked",
                              "file_status": canon, "index_status": None,
                              "fix": f"tick {uid} ({canon}) in {eid}'s breakdown"})
            elif ticked and not terminal:
                drift.append({"type": "epic", "id": uid, "kind": "breakdown-ticked-early",
                              "file_status": canon, "index_status": None,
                              "fix": f"untick {uid} ({canon}) in {eid}'s breakdown - "
                                     f"a checked box over a live unit masks unfinished work"})
    return drift


def epic_status_stale_drift(repo_root: Path | str) -> list[dict]:
    """An epic still live over a breakdown whose every declared child is terminal.

    The live cascade only ever ticks a BOX. `transition._cascade_epic` rewrites the story's line
    in its parent's Story Breakdown and returns; nothing derives the parent's own Status from its
    children. So the direction that masks UNFINISHED work is caught - `breakdown-ticked-early`,
    and its docstring says that is why - and the direction that masks FINISHED work was caught by
    nothing. On the tree that produced this lane, half the open epics had every child terminal,
    every box ticked, and still read `Draft`, over a `detect` reporting `drift_items=0`. Anything
    reading the delivery backlog to decide what is left - `status backlog`, `backlog_triage`, an
    appetite - reads a number overstated by exactly those epics, and by the requests they deliver.

    No `apply` writer closes an epic this lane names, because closing an epic is a status transition
    and `transition.py set` is where an epic's own gates live. An `apply` that wrote `Done` into the
    file would route around them, which is how the roll-up would come to claim a completion no gate
    had agreed to. The `fix` names the command, and `settle` runs that same transition.

    The status is DERIVED, never assumed Done (`epic_derived_status`): an epic whose every child
    was ruled out rather than built is `Superseded`, so closing it can never claim a delivery.

    Silent in three states, each because the epic asserts nothing to contradict:

    - No breakdown at all, or one whose lines carry no ids: an epic that declares no children
      declares no roll-up, the same rule `epic_points_drift` applies to an absent point total.
    - A declared id that resolves to no file: `declared_breakdown_ids` records that an unresolved
      child is UNKNOWN, not finished, and calling an epic complete off the subset that happens to
      resolve is how a founding epic's placeholder stubs would close it.
    - A `Deferred` child: re-activatable, so neither finished nor live, and exempt here for the
      same reason `epic_breakdown_drift` exempts it in both box directions.
    """
    root = Path(repo_root)
    drift: list[dict] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        canon = _epic_status(text)
        if not canon or sdlc_md.is_terminal_status("epic", canon):
            continue
        children = _finished_breakdown(root, text)
        if children is None:
            continue
        target = epic_derived_status(children)
        drift.append({"type": "epic", "id": eid, "kind": "epic-status-stale",
                      "file_status": canon, "index_status": None,
                      "children": len(children), "target": target,
                      "fix": f"{eid} is `{canon}` and all {len(children)} of its breakdown units "
                             f"are terminal - close it with `transition.py set --id {eid} --status "
                             f"{target}`, which runs the epic's own gates (`reconcile settle` does "
                             f"this at commit; `reconcile apply` deliberately does not, so a "
                             f"completion is never written round them)"})
    return drift


def epic_derived_status(children: "list[tuple[str, str]]") -> str:
    """The terminal an epic derives from a finished breakdown of `(type, status)` children.

    The successful terminal (`Done`) when ANY child was delivered; the epic's abandonment
    terminal (`Superseded`) when every child was ruled out rather than built - Superseded, Won't
    Implement, Won't Fix. Deciding it here, rather than defaulting to `Done`, is what lets a
    commit close a retired epic automatically without claiming a delivery nobody made.
    """
    if any(sdlc_md.is_delivered_terminal(utype, status) for utype, status in children):
        return sdlc_md.default_terminal_status("epic")
    return next(s for s in sdlc_md.STATUS_VOCAB["epic"]
                if sdlc_md.is_terminal_status("epic", s) and sdlc_md.is_decision_terminal(s))


def _epic_status(text: str) -> str | None:
    """An epic's Status in the epic vocabulary (an unknown spelling kept as written), or None
    when the file carries no Status line and so asserts nothing to compare."""
    raw = (sdlc_md.extract_field(text, "Status") or "").strip()
    if not raw:
        return None
    return _canonical_status(raw, sdlc_md.STATUS_VOCAB.get("epic", [])) or raw


def _finished_breakdown(root: Path, text: str) -> "list[tuple[str, str]] | None":
    """The `(type, status)` of every child in a FINISHED breakdown, or None when it is not one.

    Finished means every child terminal, with none of the three silences `epic_status_stale_drift`
    documents: a breakdown is declared, every declared id resolved, and no child is `Deferred`.
    One answer for the lanes that judge a finished breakdown and the lane that must leave it to
    them."""
    declared = declared_breakdown_ids(text)
    if not declared:
        return None
    units = list(_breakdown_units(root, text))
    # Every DECLARED id must have resolved, or the epic's completion rests on a subset.
    if len(units) != len(declared):
        return None
    if any(u_canon == "Deferred" or not sdlc_md.is_terminal_status(utype, u_canon)
           for _ln, _ticked, _uid, utype, u_canon in units):
        return None
    return [(utype, u_canon) for _ln, _t, _u, utype, u_canon in units]


def epic_terminal_undelivered_drift(repo_root: Path | str) -> list[dict]:
    """A `Done` epic over a finished breakdown none of whose children was delivered.

    `epic_derived_status` derives such an epic `Superseded`, but the live lane above skips every
    terminal epic, so an epic closed `Done` while each of its stories was ruled out read as a
    delivery nobody made, and the request it decomposes read as delivered through it.

    Reported under `epic-status-stale` and NEVER written: a terminal status may record a ruling
    (the request was met another way), so neither `apply` nor `settle` rewrites it. The item
    carries `derived`, not `target`, which is the key `settled_items` and `settle` act on, and
    a `blocked_by`, so the commit gate reports it without refusing the commit, and a sprint close
    reports it without refusing the close: the call is the epic's owner's. The owner moves the epic with `transition.py`, or records the ruling that
    keeps it as a `Decision-Override:` on the epic, the recorded escape the transition gates
    honour, read off its own line by their reader, and this lane then leaves it. A line with no
    reason after it records no ruling.

    Only the delivered terminal is judged: a `Superseded` epic with a delivered child is a
    ruling on its face, and a terminal epic over a breakdown that is not finished is outside
    this lane, as it is outside the live one.
    """
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root)
    delivered = sdlc_md.default_terminal_status("epic")
    drift: list[dict] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        if _epic_status(text) != delivered:
            continue
        if transition._rfc_override_reason(text):
            continue
        children = _finished_breakdown(root, text)
        if children is None:
            continue
        derived = epic_derived_status(children)
        if derived == delivered:
            continue
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        drift.append({"type": "epic", "id": eid, "kind": "epic-status-stale",
                      "file_status": delivered, "index_status": None,
                      "children": len(children), "derived": derived,
                      "blocked_by": f"a `{delivered}` epic may record a ruling, so its owner "
                                    f"decides",
                      "fix": f"{eid} is `{delivered}` but none of its {len(children)} breakdown "
                             f"units was delivered, so it derives `{derived}` - move it with "
                             f"`transition.py set --id {eid} --status {derived}`, or record the "
                             f"ruling that keeps it `{delivered}` with `transition.py annotate "
                             f"--id {eid} --field Decision-Override --value <ruling>`; "
                             f"`reconcile apply` and `settle` never rewrite a terminal epic"})
    return drift


#: The epic status a partly delivered breakdown derives, and the child statuses that count as
#: work under way beside a delivered terminal.
_EPIC_WORKING = "In Progress"
_CHILD_UNDER_WAY = frozenset({"In Progress", "Review"})


def epic_partial_delivery_drift(repo_root: Path | str) -> list[dict]:
    """An epic not yet started (a status before `In Progress`) with a child delivered or under
    way, which derives `In Progress`.

    The live lane above derives an epic only once EVERY child is terminal, so a partly delivered
    epic kept the status it was minted with and read as work not started, to `status` and to
    backlog triage, while its stories shipped. A finished breakdown is left to that lane, so the
    two never name one epic. Starting an epic is not a completion, so no ruling can be lost: the
    item carries `target`, so `settle` moves it at commit and `apply_epic_partial_delivery` moves
    it on `apply`, each through `transition.py`, whose gates decide, and never forced.

    The move is asked of `transition` first, as a dry run. Where the epic's own gates allow it,
    `blocked_by` is None and the commit gate reports the item as settled rather than counting it.
    Where they refuse it (one missing a section `quality.require_full_sections` requires, say),
    the item is still reported, with the refusal's first line as `blocked_by` and in its `fix`,
    which carries the remedy where the gate names one (`artifact.py promote` for missing
    sections). `settle` and `apply` are refused the same move and leave the epic as it is. The
    commit gate does not count an item carrying `blocked_by`, and a sprint close whose only drift
    is such items goes on, so a commit that only starts a story is not refused over the epic's
    sections.
    """
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root)
    vocab = sdlc_md.STATUS_VOCAB.get("epic", [])
    if _EPIC_WORKING not in vocab:
        return []
    not_started = vocab[:vocab.index(_EPIC_WORKING)]
    drift: list[dict] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        canon = _epic_status(text)
        if canon not in not_started or _finished_breakdown(root, text) is not None:
            continue
        moved = [uid for _ln, _t, uid, utype, u_canon in _breakdown_units(root, text)
                 if u_canon in _CHILD_UNDER_WAY or sdlc_md.is_delivered_terminal(utype, u_canon)]
        if not moved:
            continue
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        blocked_by = _terminal_refusal(transition, root, eid, _EPIC_WORKING)
        fix = (f"{eid} is `{canon}` but its breakdown has work delivered or under way "
               f"({', '.join(moved)}), so it derives `{_EPIC_WORKING}`")
        if blocked_by:
            fix += (f", but its own gates refuse the move: {blocked_by} - clear that first; "
                    f"until then `reconcile apply` and `reconcile settle` leave it as it is")
        else:
            fix += (f" - `reconcile apply` moves it there through `transition.py`, and "
                    f"`reconcile settle` does so at commit")
        drift.append({"type": "epic", "id": eid, "kind": "epic-status-stale",
                      "file_status": canon, "index_status": None, "moved": moved,
                      "target": _EPIC_WORKING, "blocked_by": blocked_by, "fix": fix})
    return drift


def apply_epic_partial_delivery(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Move every epic `epic_partial_delivery_drift` names to `In Progress`.

    Returns {"synced": [id, ...], "unapplied": [{"id", "target", "reason"}, ...]}. Goes through
    `transition.transition`, as `apply_derivable_requests` does, never forced, so the index row
    follows and the epic's own gates decide; a refusal, whether the detector's dry run named it
    under `blocked_by` or did not foresee it, is returned as data and the rest still run.
    """
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root)
    done: list[str] = []
    unapplied: list[dict] = []
    for d in epic_partial_delivery_drift(root):
        try:
            transition.transition(root, d["id"], d["target"], dry_run=dry_run)
            done.append(d["id"])
        except (ValueError, FileNotFoundError) as exc:
            unapplied.append({"id": d["id"], "target": d["target"],
                              "reason": (str(exc).strip() or type(exc).__name__).splitlines()[0]})
    return {"synced": done, "unapplied": unapplied}


def apply_breakdown(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Mechanically sync every epic-breakdown checkbox to its unit's terminal-ness (both
    directions), the same edit the story cascade performs live. Returns {synced: [ids]}."""
    root = Path(repo_root)
    synced: list[str] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        lines = text.splitlines()
        changed = False
        for i, ticked, uid, utype, canon in _breakdown_units(root, text):
            if canon == "Deferred":
                continue
            want = sdlc_md.is_terminal_status(utype, canon)
            if want != ticked:
                lines[i] = re.sub(r"\[[ xX]\]", "[x]" if want else "[ ]", lines[i], count=1)
                synced.append(uid)
                changed = True
        if changed and not dry_run:
            sdlc_md.atomic_write(epath, "\n".join(lines) + ("\n" if text.endswith("\n") else ""))
    return {"synced": synced}


# -----------------------------------------------------------------------------
# Epic derived point total (the roll-up)
#
# An epic is T-shirt sized (a `Size:` of S/M/L/XL) - its OWN coarse estimate, made before its
# stories exist. Its POINT total is a different thing entirely: the sum of the points of the
# stories beneath it, which exists only AFTER decomposition and is DERIVED, never estimated.
# Derived means checkable, and checkable means it cannot silently drift: reconcile recomputes it
# from the stories every run (LL0034 - a number that can be true in the record and false in
# reality must be computed, not stamped), exactly as the summary counts are recomputed one level
# down. Only an epic that DECLARES the field is reconciled; an epic without it asserts no roll-up
# (the same rule status-mismatch uses for a file with no Status), so this never fabricates drift
# on a legacy epic. A T-shirt `Size` is never read here - only STORY points are summed, so an
# epic's own coarse size can never leak into a points figure.
# -----------------------------------------------------------------------------
EPIC_DERIVED_FIELD = "Derived Point Total"
# Tolerate an optional leading `>` (the blockquote metadata form refine mints), not only a bare
# line - otherwise a wrong BLOCKQUOTE total is drift `apply` cannot clear.
_EPIC_DERIVED_LINE_RE = re.compile(
    r"^(\s*>?[^\S\n]*\*\*" + re.escape(EPIC_DERIVED_FIELD) + r":\*\*[^\S\n]*)(.*)$")


def _parse_leading_int(raw: str | None) -> int | None:
    """The leading integer of a field value (`10`, `10 (derived)`), or None when it carries
    none - an absent field, or an unfilled `{{derived_points}}` placeholder, both of which
    reconcile treats as drift and fills."""
    if not raw or not raw.strip():
        return None
    tok = raw.strip().split()[0].strip("*_`")
    return int(tok) if tok.isdigit() else None


def _epic_story_point_totals(repo_root: Path | str) -> dict[str, int]:
    """{normalised epic id -> sum of its stories' points}. A story counts toward an epic when it
    names that epic (`> **Epic:**`) AND carries a size on the Fibonacci scale; a story with no
    epic, or no points, contributes nothing. Reads STORY points only - never an epic's own Size -
    so a T-shirt size can never be summed into the roll-up."""
    root = Path(repo_root)
    totals: dict[str, int] = {}
    for spath in sdlc_md.artifact_files("story", root):
        text = sdlc_md.read_text_safe(spath)
        epic_ref = sdlc_md.story_epic(text)
        if not epic_ref:
            continue
        pts = sdlc_md.read_points(text)
        if pts is None:
            continue
        m = sdlc_md.LINK_ID_SEARCH_RE.search(epic_ref)
        if not m:
            continue
        key = _norm_id(m.group(0))
        totals[key] = totals.get(key, 0) + pts
    return totals


def epic_points_drift(repo_root: Path | str) -> list[dict]:
    """An epic whose declared `Derived Point Total` does not equal the sum of its stories'
    points. Only epics that CARRY the field are checked - a legacy epic without it asserts no
    roll-up to reconcile, exactly as a file with no Status field cannot status-drift."""
    root = Path(repo_root)
    totals = _epic_story_point_totals(root)
    drift: list[dict] = []
    for epath in sdlc_md.artifact_files("epic", root):
        text = sdlc_md.read_text_safe(epath)
        raw = sdlc_md.extract_field(text, EPIC_DERIVED_FIELD)
        if raw is None:
            continue
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        computed = totals.get(_norm_id(eid), 0)
        if _parse_leading_int(raw) != computed:
            drift.append({"type": "epic", "id": eid, "kind": "epic-points-stale",
                          "file_status": None, "index_status": None,
                          "fix": f"recompute {eid} {EPIC_DERIVED_FIELD} to {computed} "
                                 f"(the sum of its stories' points; declared {raw.strip()!r})"})
    return drift


_LINKED_EPICS_HEADER = "Linked Epics"
_CR_ROW_RE = re.compile(r"^\|\s*\[(CR-?\d+)\]")
#: A cell separator is an UNESCAPED pipe. Markdown escapes a literal pipe inside a cell as
#: `\|`, and splitting on every pipe counts that escape as a separator - which shifts every
#: cell after it, so a header-located column index then addresses the wrong one. Locating
#: the column by header does not save you once the cell count is wrong.
_UNESCAPED_PIPE_RE = re.compile(r"(?<!\\)\|")


def _split_row_cells(line: str) -> list[str]:
    """The cells of a markdown table row, respecting `\\|` escapes."""
    body = line.strip()
    body = body[1:] if body.startswith("|") else body
    body = body[:-1] if body.endswith("|") and not body.endswith(r"\|") else body
    return [c.strip() for c in _UNESCAPED_PIPE_RE.split(body)]


def _linked_epics_column(index_text: str) -> int | None:
    """The zero-based cell index of the Linked Epics column, or None when absent.

    Located by HEADER rather than by position: the CR index has carried a different column
    count across schema versions, and a hardcoded offset would silently rewrite Type or Date
    on an older index.
    """
    for line in index_text.splitlines():
        if _LINKED_EPICS_HEADER.lower() in line.lower() and line.lstrip().startswith("|"):
            cells = _split_row_cells(line)
            for i, c in enumerate(cells):
                if c.lower() == _LINKED_EPICS_HEADER.lower():
                    return i
    return None


def _cr_decomposed_into(root: Path) -> dict:
    """id -> the `Decomposed-into` value each CR file declares. Files are truth."""
    out = {}
    for p in sdlc_md.artifact_files("cr", root):
        value = sdlc_md.extract_field(sdlc_md.read_text_safe(p), "Decomposed-into")
        if value and value.strip():
            cid = sdlc_md.extract_record_id(p.stem) or p.stem
            out[_norm_id(cid)] = value.strip()
    return out


def detect_linked_epics(repo_root: Path | str) -> dict:
    """Rows whose Linked Epics cell disagrees with the CR file's `Decomposed-into`.

    The column shipped as a placeholder and stayed one - every CR in this workspace that had
    been decomposed still showed `--`. A column nothing derives is a column nobody can
    trust, so it is censused from the files like every other derived cell. A CR that was
    never decomposed has no epic to name, so a placeholder there is honest, not drift.
    """
    root = Path(repo_root)
    index_path = root / "sdlc-studio" / "change-requests" / "_index.md"
    if not index_path.is_file():
        return {"drift": []}
    text = index_path.read_text(encoding="utf-8")
    col = _linked_epics_column(text)
    if col is None:
        return {"drift": []}
    declared = _cr_decomposed_into(root)
    drift = []
    for line in text.splitlines():
        m = _CR_ROW_RE.match(line)
        if not m:
            continue
        cid = _norm_id(m.group(1))
        expected = declared.get(cid)
        if not expected:
            continue
        cells = _split_row_cells(line)
        if col < len(cells) and cells[col] != expected:
            drift.append({"id": cid, "kind": "linked-epics",
                          "found": cells[col], "expected": expected,
                          "fix": (f"set the Linked Epics cell of {cid} to '{expected}' "
                                  f"(currently '{cells[col]}') - `reconcile.py apply` does it")})
    return {"drift": drift}


def apply_linked_epics(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Write each CR row's Linked Epics cell from the file's `Decomposed-into`.

    Rewrites ONLY that cell, located by header and split on UNESCAPED pipes, so the
    surrounding row survives intact. Both halves are load-bearing: locating by header
    guards against a differing column count between schema versions, and honouring `\\|`
    guards against a literal pipe inside a cell shifting every cell after it. The first
    version had only the header half and wrote the epic id over the Date column while
    leaving the real cell untouched, so the row lost data AND re-drifted on the next run.

    Idempotent. Returns {synced: [ids]}.
    """
    root = Path(repo_root)
    index_path = root / "sdlc-studio" / "change-requests" / "_index.md"
    drift = detect_linked_epics(root)["drift"]
    if not drift:
        return {"synced": []}
    if dry_run:
        return {"synced": [d["id"] for d in drift]}
    text = index_path.read_text(encoding="utf-8")
    col = _linked_epics_column(text)
    wanted = {d["id"]: d["expected"] for d in drift}
    lines = text.splitlines(True)
    synced = []
    for i, line in enumerate(lines):
        m = _CR_ROW_RE.match(line)
        if not m:
            continue
        cid = _norm_id(m.group(1))
        if cid not in wanted:
            continue
        newline = "\n" if line.endswith("\n") else ""
        cells = _split_row_cells(line)
        if col >= len(cells):
            continue
        cells[col] = wanted[cid]
        lines[i] = "| " + " | ".join(cells) + " |" + newline
        synced.append(cid)
    if synced:
        # atomic_write, not write_text: an index is read by every other lane, and a torn
        # write from an interrupted apply leaves a half-table nothing can parse.
        sdlc_md.atomic_write(index_path, "".join(lines))
    return {"synced": synced}


#: Cells the epic index carries that are DERIVED from the tree rather than authored, and the row
#: pattern that finds an epic row. One definition (`sdlc_md.EPIC_DERIVED_COLUMNS`) so the
#: derivation and the mint path cannot disagree about the shape of a row.
#: The v3 (ULID) spelling `EP-01JQK3F8` is matched through the library's own suffix pattern, so a row
#: written in either id era is found; the sequential `EP\d{3,4}` alternative is unchanged.
_EPIC_ROW_RE = re.compile(r"^\|\s*\[?(EP(?:" + sdlc_md._V3_SUFFIX + r"|\d{3,4}))")


#: A markdown table's separator row (`| --- | :-: |`), which is what identifies the line above it
#: as a header. Matching on the separator rather than on a spelling of the header text is what
#: makes this tolerant of `|ID|Title|`, `| ID     | Title |` and an indented table alike.
_TABLE_SEPARATOR_RE = re.compile(r"^\s*\|(?:\s*:?-{3,}:?\s*\|)+\s*$")


def _table_headers(index_text: str) -> list[tuple[int, list[str]]]:
    """`(line index, header cells)` for EVERY table in the document, in order.

    Every table, not the first one whose header starts `| ID |`. That spelling test failed three
    ways at once: a padded header (`| ID     |`), a header with no spaces (`|ID|`) and an indented
    one all resolved to None, which made the sweep a silent no-op on a fully drifted index; and on
    a multi-table index it read the FIRST table's offsets and applied them to rows in the second,
    writing a story count into whatever column happened to sit there.
    """
    lines = index_text.splitlines()
    out: list[tuple[int, list[str]]] = []
    for i, line in enumerate(lines):
        if i + 1 < len(lines) and line.lstrip().startswith("|") \
                and _TABLE_SEPARATOR_RE.match(lines[i + 1]):
            out.append((i, _split_row_cells(line)))
    return out


def _column_index_for(index_text: str, name: str, line_no: int) -> int | None:
    """The offset of column `name` in the table that CONTAINS `line_no`.

    Per table, because a document may hold several and a row belongs to exactly one of them.
    """
    target = None
    for header_line, cells in _table_headers(index_text):
        if header_line < line_no:
            target = cells
        else:
            break
    if target is None:
        return None
    lowered = [c.strip().lower() for c in target]
    return lowered.index(name.strip().lower()) if name.strip().lower() in lowered else None


def _column_index(index_text: str, name: str) -> int | None:
    """The offset of `name` in the first table that declares it, or None.

    Kept for the whole-document question ("does this index carry a Stories column at all?"). A
    per-ROW answer must come from `_column_index_for`.
    """
    for _, cells in _table_headers(index_text):
        lowered = [c.strip().lower() for c in cells]
        if name.strip().lower() in lowered:
            return lowered.index(name.strip().lower())
    return None


#: Cell values meaning "nobody filled this in".
_EPIC_CELL_PLACEHOLDERS = (sdlc_md.CELL_NOT_STATED, "-", "", "–", "—")


#: One bare id in a Deps cell: letters and digits, joined by single dashes, and nothing else.
_BARE_DEP_RE = re.compile(r"^[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*$")


def _same_dep_set(current: str, expected: str) -> bool:
    """True when `current` names each id of `expected`'s non-empty set once, as a bare id.

    Only the spelling may differ: the case, a ULID id's dash and the order. A comma-separated
    part of `current` that carries anything else (`~~EP0001~~`, `EP0001 (?)`, a lone `(?)`, an
    empty part) or a second mention of one id is not a spelling difference, because the rewrite
    would drop it, so the answer is False.
    """
    parts = [part.strip() for part in current.split(",")]
    if not all(_BARE_DEP_RE.match(part) for part in parts):
        return False
    have = [sdlc_md.norm_id(part) for part in parts]
    if len(set(have)) != len(have):
        return False
    wanted = {sdlc_md.norm_id(part) for part in expected.split(",") if sdlc_md.norm_id(part)}
    return set(have) == wanted


def _epic_cell_is_derivable(current: str, expected: str) -> bool:
    """May `apply` write `expected` over `current`, or must a human rule on it?

    The test is whether the write LOSES anything, not whether the current value is a placeholder.
    That distinction was learned the hard way: a placeholder-only rule made a minted epic's
    censused `0` un-updatable, so wiring the first story to it could never move the cell off zero -
    the derivation had written a real value and then locked itself out of it.

    - A placeholder: fill it. Nothing is lost.
    - A count the census EXCEEDS: the row was merely stale and the tree holds every story it
      claims and more, so writing the larger number loses nothing.
    - A count the census FALLS SHORT of: the row counts stories the tree cannot show. Eight rows
      here record an ESTIMATE made before stories were individually tracked (each equals its
      epic's `**Estimated Story Count:**` and its unlinked `- [x] US:` stubs), so the row is a
      claim about delivered work that never became story artefacts. No story file has ever been
      deleted here, so the first explanation written for this - that the files were gone - was
      simply wrong; the hold is right for the better reason. Held for a human.
    - A Deps list of bare ids that names the same dependencies as `expected`, each once, and
      differs only in how the ids are spelled (a dashless ULID id, a lower-case one, another
      order): rewritten into the derived spelling. Nothing is lost, and holding it warned on every
      run with no repair. A cell that marks an id (`~~EP0001~~`, `EP0001 (?)`, a lone `(?)`) or
      names an id twice is not a spelling difference: the rewrite would drop the mark or the
      repeat, so it is held like any other differing cell.
    - Any other non-numeric cell that differs: held. A dependency the tree no longer sees may
      have been satisfied and removed rather than never declared, and nothing mechanical can tell.
    """
    if current in _EPIC_CELL_PLACEHOLDERS:
        return True
    if _same_dep_set(current, expected):
        return True
    if current.isdigit() and expected.isdigit():
        return int(expected) > int(current)
    return False


def _spell_epic_deps(repo_root: Path, epic_id: str, derived: dict) -> dict:
    """`derived` with its `Deps` cell in the ids' spelling, not the `norm_id` key.

    The derivation reads each dependency as a key (`EP01JQK3G1`), which drops a ULID id's dash, so
    the cell was written, and a correct `EP-01JQK3G1` held, in the wrong spelling. A dependency
    that has an artefact file starts from that file's spelling (`display_id`), which follows the
    project's id scheme and never prose in the epic; one with no file starts from its key. A ULID
    id (a letter prefix, then a digit-led tail `is_v3_id` accepts once dashed) is then written with
    its dash, even where the file's own stem has none, so a dependency on an archived or unsynced
    epic reads as `EP-01JQK3G1`. Only a key whose dashed form `is_v3_id` accepts gains a dash;
    every other key (a sequential id such as `EP0010`, or a letter-prefixed key whose tail the id
    grammar refuses) keeps the spelling it started from, so a sequential id is dashed only where
    its own file stem is (`EP-0009`).
    """
    deps = derived.get("Deps")
    if not deps or deps == sdlc_md.DEPS_DECLARED_NONE:
        return derived
    out = dict(derived)
    out["Deps"] = ", ".join(_spell_dep_key(repo_root, k.strip()) for k in deps.split(","))
    return out


#: Splits a key into a letter prefix and a digit-led tail; `is_v3_id` alone decides the lengths.
_ULID_KEY_RE = re.compile(r"^([A-Za-z]+)(\d[0-9A-Za-z]*)$")


def _spell_dep_key(repo_root: Path, key: str) -> str:
    """One dependency key, spelled as its artefact file spells it, or as the key when no file
    carries it; a ULID id (`is_v3_id` accepts it once dashed) is written with its dash either way."""
    spelled = sdlc_md.display_id(repo_root, key)
    match = _ULID_KEY_RE.match(spelled)
    if match and sdlc_md.is_v3_id(f"{match.group(1)}-{match.group(2)}"):
        return f"{match.group(1)}-{match.group(2)}"
    return spelled


def _epic_index_cells(repo_root: Path, text: str | None = None) -> list[dict]:
    """Every epic row cell the tree can derive, paired with what the row currently carries.

    The split between mechanical drift and a judgement call is made ONCE here, and both callers
    read it, so the detector and the advisory cannot come to disagree about which is which.

    `text` lets `apply` pass the index it is about to rewrite. Reading the file a second time
    inside apply meant the column offsets could belong to a different revision of the index than
    the rows being written - narrow, but it is the exact shape of the failure `apply_linked_epics`
    records, and passing the text removes the window rather than guarding against it downstream.
    """
    index_path = repo_root / "sdlc-studio" / "epics" / "_index.md"
    if text is None:
        if not index_path.is_file():
            return []
        text = index_path.read_text(encoding="utf-8")
    out: list[dict] = []
    for i, line in enumerate(text.splitlines()):
        m = _EPIC_ROW_RE.match(line)
        if not m:
            continue
        rec = m.group(1)
        cells = _split_row_cells(line)
        derived = _spell_epic_deps(repo_root, rec,
                                   sdlc_md.derive_epic_row_cells(repo_root, rec))
        for name in sdlc_md.EPIC_DERIVED_COLUMNS:
            # Resolved against the table THIS row sits in, so a second epic table with different
            # columns cannot lend its offsets to the first one's rows.
            col = _column_index_for(text, name, i)
            if col is None or col >= len(cells) or name not in derived:
                continue
            current, expected = cells[col], derived[name]
            if current == expected:
                continue
            out.append({"id": rec, "line": i, "column": name,
                        "current": current, "expected": expected,
                        "derivable": _epic_cell_is_derivable(current, expected)})
    return out


def epic_index_derivable_drift(repo_root: Path | str) -> list[dict]:
    """Epic index cells holding a PLACEHOLDER the tree can fill (US0477).

    Mechanical only, and that boundary is the whole design. 182 of this repository's rows say `--`
    where a count is derivable, and filling those is pure gain. Nine rows carry a real count the
    census contradicts - the row records a pre-tracking estimate rather than a file count - and
    those are NOT drift: see `epic_index_uncorroborated_advisory`. Reporting them here would leave
    a blocking lane permanently red on a repository nobody had broken, and the only way to clear it
    would be to overwrite eight counts downward, destroying the last trace of that work to tidy a
    number.

    A `Deps` cell has a third state that is not written at all: an epic with no `## Dependencies`
    section has not declared it has none, and stamping the declared-none value across the 157 rows
    in that state would manufacture 157 declarations out of an absence. `derive_epic_row_cells`
    omits the cell entirely there, so it never reaches this loop.
    """
    return [{"type": "epic", "id": c["id"], "kind": "epic-index-derivable",
             "file_status": None, "index_status": None,
             "column": c["column"], "expected": c["expected"], "current": c["current"],
             "derivable": True,
             "fix": f"{c['id']} {c['column']} cell is `{c['current']}`, the tree derives "
                    f"`{c['expected']}`"}
            for c in _epic_index_cells(Path(repo_root)) if c["derivable"]]


def epic_index_uncorroborated_advisory(repo_root: Path | str) -> list[dict]:
    """An epic row carrying a real derived-column value the tree cannot corroborate.

    Advisory, never drift, on the same terms as `already_delivered_advisory`: nothing mechanical
    can settle it. The row says six stories, the census finds none on disk, and which is right
    depends on whether those files were deleted, archived under an older convention, or never
    existed. `apply` never acts on it and it never changes an exit code - but it is PRINTED, since
    a row whose number the tree contradicts is exactly what a reader should be told about.
    """
    return [{"id": c["id"], "column": c["column"], "current": c["current"],
             "expected": c["expected"],
             "note": f"{c['id']} {c['column']} row says `{c['current']}`, the tree derives "
                     f"`{c['expected']}` - left alone: rewriting a real value from a census that "
                     f"cannot corroborate it would drop the only record of it. Correct the row by "
                     f"hand if the tree is right, or leave it as history"}
            for c in _epic_index_cells(Path(repo_root)) if not c["derivable"]]


def _epic_cell_key(cell: dict) -> str:
    """`EP0001.Stories@L12` - the cell's identity, including which ROW it is.

    The line is part of it because one epic may hold several rows (a multi-view index), and one of
    them can be written while another is held. Keyed by id alone, the same string appeared in both
    `synced` and `held` and a reader could not tell which row was which.
    """
    return f"{cell['id']}.{cell['column']}@L{cell['line'] + 1}"


def apply_epic_index_derivable(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Fill the derivable epic cells, and only those. `{synced, held}`.

    `held` is the point: a cell whose real value the census contradicts is counted, named on
    stderr and left alone. A silent hold would be indistinguishable from a cell that matched.
    """
    root = Path(repo_root)
    index_path = root / "sdlc-studio" / "epics" / "_index.md"
    if not index_path.is_file():
        return {"synced": [], "held": []}
    # ONE read, shared by the decision and the write. The columns and the rows below therefore
    # belong to the same revision of the index by construction.
    text = index_path.read_text(encoding="utf-8")
    cells_found = _epic_index_cells(root, text)
    fillable = [c for c in cells_found if c["derivable"]]
    held = [c for c in cells_found if not c["derivable"]]
    for d in held:
        print(f"warning: {d['id']} {d['column']} row says `{d['current']}`, the tree derives "
              f"`{d['expected']}` - left alone: rewriting a real value from a census that cannot "
              f"corroborate it would drop the only record of it", file=sys.stderr)
    if not fillable or dry_run:
        return {"synced": [_epic_cell_key(d) for d in fillable],
                "held": [_epic_cell_key(d) for d in held]}
    # Keyed by LINE, not by id. Keying on the id let one row's verdict act on another row carrying
    # the same epic: a multi-view index (which `_within_table_dup_counts` documents as legitimate)
    # made apply print "EP0001 ... left alone" and then write over that very cell in the second
    # table, destroying unrelated columns. The decision is per row, so the write must be too.
    wanted: dict[int, dict[str, str]] = {}
    for c in fillable:
        wanted.setdefault(c["line"], {})[c["column"]] = c["expected"]
    lines = text.splitlines(True)
    synced = []
    for i, line in enumerate(lines):
        by_column = wanted.get(i)
        if not by_column:
            continue
        m = _EPIC_ROW_RE.match(line)
        cells = _split_row_cells(line)
        for name, value in by_column.items():
            col = _column_index_for(text, name, i)
            if col is None or col >= len(cells):
                continue
            cells[col] = value
            synced.append(_epic_cell_key({"id": m.group(1), "column": name, "line": i}))
        newline = "\n" if line.endswith("\n") else ""
        lines[i] = "| " + " | ".join(cells) + " |" + newline
    if synced:
        sdlc_md.atomic_write(index_path, "".join(lines))
    return {"synced": synced, "held": [_epic_cell_key(d) for d in held]}


def apply_epic_points(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Write each declaring epic's `Derived Point Total` to the sum of its stories' points - the
    same recompute discipline as the summary counts, one level up. Rewrites only the value on the
    field's own line, so the surrounding note survives; idempotent. Returns {synced: [ids]}."""
    root = Path(repo_root)
    totals = _epic_story_point_totals(root)
    synced: list[str] = []
    for epath in sdlc_md.artifact_files("epic", root):
        original = sdlc_md.read_text_safe(epath)
        if sdlc_md.extract_field(original, EPIC_DERIVED_FIELD) is None:
            continue
        eid = sdlc_md.extract_record_id(epath.stem) or epath.stem
        computed = totals.get(_norm_id(eid), 0)
        lines = original.splitlines()
        changed = False
        for i, ln in enumerate(lines):
            m = _EPIC_DERIVED_LINE_RE.match(ln)
            if not m:
                continue
            if _parse_leading_int(m.group(2)) != computed:
                lines[i] = f"{m.group(1)}{computed}"
                changed = True
            break
        if changed:
            synced.append(eid)
            if not dry_run:
                sdlc_md.atomic_write(
                    epath, "\n".join(lines) + ("\n" if original.endswith("\n") else ""))
    return {"synced": synced}


#: A story's `Risk-class` stamp at an anchor `extract_field` reads it from: its own line, or a
#: `·` run sharing a line with other fields. Group 1 runs up to the value; group 2 is the value.
_RISK_CLASS_STAMP_RE = re.compile(
    r"((?:^>?[^\S\n]*|·[^\S\n]*)\*\*" + re.escape(risk_class.FIELD) + r":\*\*[^\S\n]*)"
    r"([A-Za-z]+)", re.M)


def _risk_class_raises(repo_root: Path) -> list[dict]:
    """Each open story whose stamped `Risk-class` ranks below the class its Affects get from the
    component map now: {id, path, stamped, mapped, components}. The one reading `detect` and
    `apply` share, so they cannot disagree on what drifts. A stamp wins over the map
    (`critic.unit_risk_class`), so a map declared or widened after refine leaves every earlier
    story at its old class. Empty with no map declared (every story is then the default class).
    A closed story is history, an unstamped story or a stamp outside the vocabulary is already
    read from the map, and a stamp ABOVE the map may be an operator's raise, which nothing here
    can tell from a class an older map gave: none of them drifts."""
    rmap = risk_class.load_map(repo_root)
    if not rmap.declared:
        return []
    vocab = sdlc_md.status_vocab("story", repo_root)
    raises: list[dict] = []
    for path in sdlc_md.artifact_files("story", repo_root):
        text = sdlc_md.read_text_safe(path)
        stamped = (sdlc_md.extract_field(text, risk_class.FIELD) or "").strip().lower()
        if stamped not in risk_class.CLASSES:
            continue
        status = (sdlc_md.extract_field(text, "Status") or "").strip()
        if sdlc_md.is_terminal_status("story", _canonical_status(status, vocab) or status):
            continue
        mapped, components = rmap.classify(sdlc_md.affects_files(text))
        if risk_class.rank(stamped) < risk_class.rank(mapped):
            raises.append({"id": sdlc_md.extract_record_id(path.stem) or path.stem,
                           "path": path, "stamped": stamped, "mapped": mapped,
                           "components": components})
    return raises


def risk_class_drift(repo_root: Path | str) -> list[dict]:
    """An open story stamped below the class the map gives its Affects (`_risk_class_raises`)."""
    return [{"type": "story", "id": r["id"], "kind": "risk-class",
             "stamped": r["stamped"], "mapped": r["mapped"],
             "file_status": None, "index_status": None,
             "fix": (f"raise {r['id']} {risk_class.FIELD} from {r['stamped']} to {r['mapped']} "
                     f"(its Affects touch {', '.join(r['components'])})")}
            for r in _risk_class_raises(Path(repo_root))]


def apply_risk_class(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Raise each drifting story's `Risk-class` stamp to the class the map gives its Affects,
    rewriting only the stamp's value. It never lowers one: the planner reports no stamp above the
    map, since it may be an operator's deliberate raise. Idempotent.
    Returns {synced: [ids], raised: [{id, from, to}]}."""
    synced: list[str] = []
    raised: list[dict] = []
    for r in _risk_class_raises(Path(repo_root)):
        original = sdlc_md.read_text_safe(r["path"])
        m = next(iter(sdlc_md.field_matches(_RISK_CLASS_STAMP_RE, original)), None)
        if m is None:
            continue
        updated = original[:m.end(1)] + r["mapped"] + original[m.end():]
        synced.append(r["id"])
        raised.append({"id": r["id"], "from": r["stamped"], "to": r["mapped"]})
        if not dry_run:
            sdlc_md.atomic_write(r["path"], updated)
    return {"synced": synced, "raised": raised}


def _artefact_index(repo_root: Path) -> dict[str, tuple[str, str, str]]:
    """{normalised id -> (display id, type, text)} across every artefact type - the one census
    the link checks read, so a child and its parent are looked up the same way whatever their
    types."""
    index: dict[str, tuple[str, str, str]] = {}
    for type_ in sdlc_md.ARTIFACT_TYPES:
        for p in sdlc_md.artifact_files(type_, repo_root):
            cid = sdlc_md.extract_record_id(p.stem)
            if cid:
                index[_norm_id(cid)] = (cid, type_, sdlc_md.read_text_safe(p))
    return index


def link_asymmetry_drift(repo_root: Path | str) -> list[dict]:
    """A declared request<->child link that does not resolve BOTH ways (G3). A decomposition
    writes the link on both sides - the child's `Parent:` and the request's `Decomposed-into:` -
    so a link asserted on one side only, or pointing at an id that resolves to no artefact, is
    drift. The story's `Epic:` link is out of scope here: an epic's Story Breakdown already
    round-trips it (`epic_breakdown_drift`), so this checks the generic `Parent:`/`Decomposed-into:`
    pairing that carries the request layer. Detect-only: which side is authoritative is a
    judgement (was the child mis-parented, or the parent's list stale?), so it is reported for a
    human, never auto-rewritten."""
    root = Path(repo_root)
    index = _artefact_index(root)
    drift: list[dict] = []
    seen: set[tuple[str, str]] = set()

    def emit(child_id: str, child_type: str, why: str, parent_id: str) -> None:
        key = (_norm_id(child_id), _norm_id(parent_id))
        if key in seen:
            return
        seen.add(key)
        drift.append({"type": child_type, "id": child_id, "kind": "link-asymmetry",
                      "file_status": None, "index_status": None, "fix": why})

    # child -> parent: EVERY `Parent:` must resolve, and each parent must name the child back. A
    # shared batch epic (refine --into) carries one Parent line per request it delivers, so all of
    # them are checked, not only the first.
    for cnorm, (cid, ctype, ctext) in index.items():
        for par in sdlc_md.parent_refs(ctext):
            pnorm = _norm_id(par)
            if pnorm not in index:
                emit(cid, ctype, f"{cid} names Parent {par}, which resolves to no artefact", par)
                continue
            pid, ptype, ptext = index[pnorm]
            back = {_norm_id(x) for x in sdlc_md.decomposed_ids(ptext)}
            if cnorm not in back:
                emit(cid, ctype, f"{cid} names Parent {pid}, but {pid} does not list {cid} in its "
                                 f"{sdlc_md.DECOMPOSED_FIELD}", pid)

    # request -> child: every `Decomposed-into:` entry must resolve and name the request back.
    for rnorm, (rid, rtype, rtext) in index.items():
        for child in sdlc_md.decomposed_ids(rtext):
            cnorm = _norm_id(child)
            if cnorm not in index:
                emit(child, rtype, f"{rid} lists child {child} in its "
                                   f"{sdlc_md.DECOMPOSED_FIELD}, which resolves to no artefact", rid)
                continue
            cid, ctype, ctext = index[cnorm]
            # the child must name this request among its parents - a shared batch epic lists one
            # `Parent:` per request it delivers, so membership, not equality with the first.
            if rnorm not in {_norm_id(x) for x in sdlc_md.parent_refs(ctext)}:
                emit(cid, ctype, f"{rid} lists {cid} as a child, but {cid} does not name {rid} "
                                 f"as its {sdlc_md.PARENT_FIELD}", rid)
    return drift


#: The tolerated set of one-sided supersessions, and the reason each is tolerated. A RATCHET, on
#: the same terms as `.verify-lint-baseline.json`: the set may only shrink, and an entry with no
#: reason is not an entry. Introducing this kind against a corpus already carrying ten one-sided
#: pairs would otherwise turn a blocking lane red across a repository nobody had broken, which is
#: how a guard gets switched off in its first week.
SUPERSESSION_WAIVERS_REL = ("sdlc-studio", ".supersession-waivers.json")

#: How a waived pair is keyed: the superseding id, then the superseded one. Direction is part of
#: the key on purpose - waiving `A>B` must not also waive the reversed claim `B>A`, which is a
#: different assertion about which design won.
def supersession_key(superseder: str, superseded: str) -> str:
    return f"{_norm_id(superseder)}>{_norm_id(superseded)}"


def read_supersession_waivers(repo_root: Path | str) -> dict:
    """`{state, pairs, detail}` - a three-state read, never a bare dict.

    An unreadable or malformed waiver file must not read as "nothing is waived": that turns every
    tolerated pair into a fresh finding and buries the real one. `state` is `ok` (a file that
    parsed), `absent` (no file - nothing waived, which is the honest starting state) or `corrupt`.
    """
    path = Path(repo_root).joinpath(*SUPERSESSION_WAIVERS_REL)
    if not path.is_file():
        return {"state": "absent", "pairs": {}, "detail": f"no {path.name}"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"state": "corrupt", "pairs": {}, "detail": f"{path.name}: {exc}"}
    pairs = data.get("pairs") if isinstance(data, dict) else None
    if not isinstance(pairs, dict):
        return {"state": "corrupt", "pairs": {},
                "detail": f"{path.name}: no `pairs` object"}
    # An entry with no stated reason is dropped: an unexplained waiver is a silent exemption, and
    # this is the one place the difference between "judged legitimate" and "forgotten" is recorded.
    kept = {k: v for k, v in pairs.items()
            if isinstance(v, dict) and str(v.get("reason") or "").strip()}
    return {"state": "ok", "pairs": kept, "detail": f"{len(kept)} waived pair(s)"}


def supersession_asymmetry_drift(repo_root: Path | str) -> list[dict]:
    """A supersession one side of the pair records and the other does not.

    A superseded design that never records it keeps reading as live from that direction, which is
    the direction a reader arrives from when they follow a link INTO it. So the pair is checked
    from both ends: the superseding artefact must say what it replaces, and the superseded one must
    say what replaced it.

    Detect-only, like `link_asymmetry_drift`: which side is authoritative is a judgement, and an
    auto-written mirror would be this tool asserting a design decision it cannot make. A partial
    supersession - one artefact replacing some decisions of another that stays live in the rest - is
    legitimate asymmetry rather than drift, so it is waivable by the same mechanism.
    """
    root = Path(repo_root)
    index = _artefact_index(root)
    waivers = read_supersession_waivers(root)
    drift: list[dict] = []
    seen: set[str] = set()
    if waivers["state"] == "corrupt":
        # ONE finding naming the unreadable file, not one per tolerated pair. The state was
        # computed and never read, so a malformed waiver file reported all eleven tolerated pairs
        # as fresh findings with nothing saying the file could not be parsed - burying anything
        # genuinely new, which is the outcome the reader's own docstring says must not happen. The
        # sibling ratchet refuses on a baseline it cannot read; this now does the same.
        return [{"type": "meta", "id": None, "kind": "supersession-asymmetry",
                 "file_status": None, "index_status": None,
                 "fix": f"the supersession waiver file could not be read ({waivers['detail']}) - "
                        f"every tolerated pair would report as new, so nothing is judged until it "
                        f"parses. Fix the JSON, or delete it to start from an empty tolerated set"}]

    # First pass: what each artefact declares, in both directions.
    forward: dict[str, set[str]] = {}     # A -> the ids A says it supersedes
    backward: dict[str, set[str]] = {}    # A -> the ids A says superseded it
    for rnorm, (rid, rtype, rtext) in index.items():
        for dec in sdlc_md.supersession_declarations(rtext, rid):
            if dec["direction"] == sdlc_md.SUPERSEDES:
                forward.setdefault(rnorm, set()).update(dec["ids"])
            elif dec["direction"] == sdlc_md.SUPERSEDED_BY:
                backward.setdefault(rnorm, set()).update(dec["ids"])
            elif dec["ids"]:
                # A declaration naming an id whose direction cannot be read states half a pairing
                # and does not say which half. Reported rather than guessed at: assuming a
                # direction here would invent the very asymmetry this detector looks for.
                _emit_supersession(drift, seen, waivers, rid, rtype, dec["ids"][0],
                                   f"{rid} declares a supersession naming {dec['ids'][0]} whose "
                                   f"direction cannot be read from `{dec['label']}`"
                                   f" - say `Supersedes:` or `Superseded by:`")

    # Second pass: every declared pair, judged from the side that declared it.
    for anorm, targets in sorted(forward.items()):
        aid, atype, _ = index[anorm]
        for bnorm in sorted(targets):
            if bnorm not in index:
                _emit_supersession(drift, seen, waivers, aid, atype, bnorm,
                                   f"{aid} says it supersedes {bnorm}, which resolves to no "
                                   f"artefact", superseder=aid)
                continue
            bid = index[bnorm][0]
            if anorm not in backward.get(bnorm, set()):
                _emit_supersession(drift, seen, waivers, aid, atype, bnorm,
                                   f"{aid} says it supersedes {bid}, but {bid} does not record "
                                   f"being superseded by {aid} - it still reads as live",
                                   superseder=aid)
    for bnorm, sources in sorted(backward.items()):
        bid, btype, _ = index[bnorm]
        for anorm in sorted(sources):
            if anorm not in index:
                _emit_supersession(drift, seen, waivers, bid, btype, anorm,
                                   f"{bid} says it was superseded by {anorm}, which resolves to "
                                   f"no artefact", superseder=anorm)
                continue
            aid = index[anorm][0]
            if bnorm not in forward.get(anorm, set()):
                _emit_supersession(drift, seen, waivers, bid, btype, anorm,
                                   f"{bid} records being superseded by {aid}, but {aid} does not "
                                   f"say it supersedes {bid}", superseder=aid)
    return drift


def _emit_supersession(drift: list, seen: set, waivers: dict, subject_id: str, subject_type: str,
                       counterpart: str, why: str, *, superseder: str | None = None) -> None:
    """One finding per pair, waivers applied.

    `superseder` names which of the two REPLACED the other, so the waiver key is always
    `superseder>superseded` whichever side declared it. It used to be keyed on whoever declared,
    which put ten of the eleven live pairs in the file the other way round - and a `reverse in
    waivers` fallback then hid that, so waiving `A supersedes B` also waived the opposite claim
    about which design won. The key is directional; the lookup is too.

    De-duplication stays direction-agnostic: both ends of one pair report the same fact, and
    without that a symmetric-looking corpus reports every gap twice.
    """
    sup = superseder or subject_id
    sed = counterpart if sup == subject_id else subject_id
    key = supersession_key(sup, sed)
    if key in seen or supersession_key(sed, sup) in seen:
        return
    if key in waivers["pairs"]:
        return
    seen.add(key)
    drift.append({"type": subject_type, "id": subject_id, "kind": "supersession-asymmetry",
                  "file_status": None, "index_status": None, "fix": why})


def _requires_children(type_: str, status: str) -> bool:
    """True when a discovery item of this type+status has been ACCEPTED into the workflow and so
    must have been decomposed. A discovery item is intake until someone accepts it: the create
    state (`Proposed` cr / `Draft` rfc / `Open` issue) is pre-triage intake, and
    `inbox`/`Deferred`/`Blocked` are parked - none is expected to carry children yet. A terminal
    item is closed. Only a live, accepted, non-parked item is expected to have produced work; a
    childless one there is the graveyard G5 guards against (an accepted CR/RFC never refined, an
    Issue never triaged). Keeping the intake states exempt is what keeps `reconcile detect` clean
    on a healthy backlog (the exit-code contract CI relies on)."""
    if not sdlc_md.is_discovery(type_):
        return False
    if sdlc_md.is_terminal_status(type_, status):
        return False
    # exempt the pre-triage intake state (the type's create status), the inbox lane, and the
    # parked states - none is expected to carry children yet. (No "Planned": that is a story
    # status, unreachable here where type_ is always a discovery item.)
    if status in (sdlc_md.create_status(type_), sdlc_md.INBOX_STATUS, "Deferred", "Blocked"):
        return False
    return True


def undecomposed_drift(repo_root: Path | str) -> list[dict]:
    """A discovery item accepted into the workflow (an Approved/In-Progress CR, an In-Review RFC,
    a Triaging Issue) that has NO children (G5). A discovery item is intake, not work, until it is
    decomposed into the units that deliver it; one accepted and never broken down is the intake
    queue rotting into a graveyard. A still-Proposed/Draft/Open item is pre-triage intake and is
    deliberately NOT flagged, so a healthy backlog leaves `reconcile detect` clean. An Issue is
    triaged into bugs; a request is refined into stories/epics - the fix names the right ceremony
    per type."""
    root = Path(repo_root)
    drift: list[dict] = []
    for type_ in sdlc_md.DISCOVERY_TYPES:
        for p in sdlc_md.artifact_files(type_, root):
            text = sdlc_md.read_text_safe(p)
            vocab = sdlc_md.status_vocab(type_, root)
            status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
            if not status or not _requires_children(type_, status):
                continue
            rid = sdlc_md.extract_record_id(p.stem) or p.stem
            if sdlc_md.children_of(root, rid):
                continue
            how = ("triage it into the bugs that deliver its fix (write each bug's `Parent:` and "
                   "this Issue's `Decomposed-into:`)" if type_ == "issue" else
                   "decompose it into the stories/epics that deliver it (write each child's "
                   "`Parent:` and this request's `Decomposed-into:`)")
            drift.append({"type": type_, "id": rid, "kind": "undecomposed",
                          "file_status": status, "index_status": None,
                          "fix": f"{rid} is {status} but has no children - {how}, or close it if "
                                 f"it is not going ahead"})
    return drift


def derivable_request_drift(repo_root: Path | str, explain: bool = True) -> list[dict]:
    """A discovery item whose children have ALL resolved but which has not reached its
    successful terminal: open, or settled at a status that comes before it (an Accepted RFC,
    decided, whose Delivered follows from its requests finishing). A Withdrawn, Superseded or
    Rejected item is closed by a ruling and never derives a delivery.

    The two-backlog workflow says a request reaches its successful terminal by DERIVATION, never
    by assertion. `transition._request_terminal_gate` implemented the guard half - it refuses a
    premature close - but nothing ever performed the closure once it was earned, so a disciplined
    project accumulates delivered requests that still read as open work. Measured on this repo:
    34 of 59 open CRs, with every delivering epic already Done.

    THE GATE IS THE PREDICATE. This asks `_request_terminal_gate` and treats "no block reason" as
    "derivable", rather than deciding for itself whether the children are resolved. Two answers to
    one question is exactly how a detector and the gate it describes drift apart, and it is safe by
    construction: what apply then asserts is precisely what the gate would already have allowed.

    Import is lazy because `transition` imports this module at load time.

    The sweep reads the corpus once: the gate asks `children_of` for every request it weighs,
    and with no cache open (as `apply` and a sprint close call this) each ask walks every
    artefact. The sweep writes nothing, so the cache cannot serve it a stale file.
    """
    with sdlc_md.corpus_cache():
        return _derivable_request_drift(Path(repo_root), explain)


def _derivable_request_drift(root: Path, explain: bool) -> list[dict]:
    """`derivable_request_drift`'s sweep, run inside the corpus cache it opens."""
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    drift: list[dict] = []
    for type_ in sdlc_md.DISCOVERY_TYPES:
        target = sdlc_md.default_terminal_status(type_)
        if not target:
            continue
        vocab = sdlc_md.status_vocab(type_, root)   # loop-invariant: one lookup per type
        settled = sdlc_md.settled_before_success(type_)
        for p in sdlc_md.artifact_files(type_, root):
            text = sdlc_md.read_text_safe(p)
            status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
            if not status or (sdlc_md.is_terminal_status(type_, status)
                              and status not in settled):
                continue
            rid = sdlc_md.extract_record_id(p.stem) or p.stem
            if transition._request_terminal_gate(root, type_, rid, target) is not None:
                # The G2 gate would refuse: not derivable. One refusal is still worth naming: a
                # request refined in part, whose children are all resolved but deliver only the
                # criteria that were refined. The quiet path, which apply and a sprint close walk
                # to transition, never sees it. The children are asked first, so the record's
                # reader loads only where the gate itself has already read the record.
                left = (_unrefined_criteria(text) if explain and transition._request_children_gate(
                    root, type_, rid, target) is None else [])
                if left:
                    named = ", ".join(left)
                    drift.append({
                        "type": type_, "id": rid, "kind": "request-derivable",
                        "file_status": status, "index_status": None, "unrefined": left,
                        "blocked_by": f"it was refined in part, with {named} left unrefined",
                        "fix": f"{rid} is {status} and every child it produced is resolved, but it "
                               f"was refined in part, with {named} left unrefined, so it is not "
                               f"derived {target}. Refine the rest with `refine.py add --request "
                               f"{rid} --unrefined <labels still left, or none>`, or, if they are "
                               f"dropped, clear the record with `transition.py annotate --id "
                               f"{rid} --field Unrefined --value none`"})
                continue
            # G2 is satisfied, but it is not the only gate on the way to `target`. Ask the WHOLE
            # ladder, via a dry run, so the hint names the command that will actually clear this.
            # A drift item whose advertised fix is guaranteed to refuse is worse than no hint: it
            # sends the operator round a loop that cannot terminate.
            #
            # Skipped for `explain=False`, which is how apply calls this: apply is about to
            # attempt the real transition and will surface the same refusal from it. Probing
            # first would run every gate twice for one decision.
            blocked_by = _terminal_refusal(transition, root, rid, target) if explain else None
            if not explain:
                # The key is ABSENT rather than None on this path: it was never computed, and an
                # item that merely looks unblocked is indistinguishable from one that is. A future
                # reader gets a KeyError instead of a silent wrong answer.
                drift.append({"type": type_, "id": rid, "kind": "request-derivable",
                              "file_status": status, "index_status": None,
                              "fix": f"{rid} is {status} but every child it produced is resolved"})
                continue
            if blocked_by:
                fix = (f"{rid} is {status} and every child it produced is resolved, but a gate "
                       f"still refuses {target}: {blocked_by}. `reconcile apply` CANNOT clear "
                       f"this - resolve that first.")
            else:
                fix = (f"{rid} is {status} but every child it produced is resolved - "
                       f"its terminal is DERIVED, so `reconcile apply` sets it {target}")
            drift.append({"type": type_, "id": rid, "kind": "request-derivable",
                          "file_status": status, "index_status": None,
                          "blocked_by": blocked_by, "fix": fix})
    return drift


def unenforced_derivable_advisory(repo_root: Path | str) -> list[dict]:
    """Requests whose recorded children have all resolved, in a project that does not enforce
    two backlogs.

    Such a project closes its requests by assertion, so these
    are neither drift nor derived by `apply`. They are named, each with the command that closes
    it, so a finished request does not sit at its open status unseen. Empty when the project
    enforces the workflow, where `derivable_request_drift` reports them as drift instead."""
    if sdlc_md.two_backlog_enforced(repo_root):
        return []
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root)
    out: list[dict] = []
    for d in derivable_request_drift(repo_root, explain=False):
        target = sdlc_md.default_terminal_status(d["type"])
        # The command is named only when the whole ladder accepts it; otherwise the gate that
        # refuses is named, as the enforced path does, since a hint certain to refuse is worse
        # than none.
        blocked_by = _terminal_refusal(transition, root, d["id"], target)
        head = f"{d['id']} is {d['file_status']} and every child it produced is resolved"
        if blocked_by:
            note = (f"{head}, but a gate still refuses {target}: {blocked_by}. Resolve that "
                    f"first; it is not closed until it passes")
        else:
            note = f"{head}; close it with `transition.py set --id {d['id']} --status {target}`"
        out.append({"id": d["id"], "type": d["type"], "target": target,
                    "blocked_by": blocked_by, "note": note})
    return out


def _unrefined_criteria(text: str) -> list[str]:
    """The criteria a request's `Unrefined:` record names, read by the writer's own reader in
    `refine.py`, which the G2 gate reads too. Import is lazy: refine loads the creation stack,
    which a detect over a tree with no request whose children are all resolved never needs."""
    import refine  # noqa: PLC0415 - lazy, as above
    return refine.unrefined_criteria(text)


def _terminal_refusal(transition, root: Path, rid: str, target: str) -> str | None:
    """The reason the full transition ladder refuses `rid -> target`, or None if it would pass.

    A dry run, so it decides nothing it does not also write: the alternative is restating each
    downstream gate's precondition here, which is the two-answers-to-one-question failure the
    module docstring warns about.
    """
    try:
        transition.transition(root, rid, target, dry_run=True)
    except (ValueError, FileNotFoundError) as exc:
        return (str(exc).strip() or type(exc).__name__).splitlines()[0]
    return None


def apply_derivable_requests(repo_root: Path | str, dry_run: bool = False) -> dict:
    """Derive every request whose children have all resolved.

    Returns {"synced": [id, ...], "unapplied": [{"id", "target", "reason"}, ...]}.

    Goes through `transition.transition`, never a direct write, so the index row, any parent
    cascade and the telemetry event all happen exactly as a hand transition would.

    DRY RUN TAKES THE SAME ROAD. It calls `transition` with `dry_run=True` rather than assuming
    the G2 gate was the only one: the downstream gates deliberately fire on a dry run so that a
    preflight surfaces the refusal a real run would hit. Short-circuiting here made the preflight
    promise 36 derivations where the real sweep delivered 35 - the one number an operator reads
    precisely to avoid that surprise.
    """
    import transition  # noqa: PLC0415 - lazy, as above
    root = Path(repo_root)
    done: list[str] = []
    unapplied: list[dict] = []
    for d in derivable_request_drift(root, explain=False):
        target = sdlc_md.default_terminal_status(d["type"])
        try:
            transition.transition(root, d["id"], target, dry_run=dry_run)
            done.append(d["id"])
        except (ValueError, FileNotFoundError) as exc:
            # A refusal is information, not a crash: record and carry on, so one stuck request
            # cannot block the rest of the sweep. Returned as DATA, not printed and dropped - a
            # caller that cannot see the refusal reports a clean run over a blocked one.
            unapplied.append({"id": d["id"], "target": target,
                              "reason": str(exc).strip().splitlines()[0]})
    return {"synced": done, "unapplied": unapplied}


def unit_corpus(repo_root: Path | str) -> list[dict]:
    """Every triage-type unit with a status, as the dicts the corpus readers share.

    ONE walk for the already-delivered advisory and the review brief's file history, so the two
    cannot disagree about which units exist, what they declare or when they last moved. Each
    dict: id, type, status, terminal, title, tokens, linked (ids it is wired to), affects
    (repo-relative keys) and date (the last date it carries, or None).

    The walk reads every artefact, seconds on a large workspace, so inside an open `corpus_cache`
    it is memoised with the file reads it rests on: a caller rendering several briefs pays once.
    """
    import backlog_triage as bt  # noqa: PLC0415 - lazy: only the corpus readers need it
    from datetime import date  # noqa: PLC0415 - only the walk reads the clock
    root = Path(repo_root)
    with sdlc_md.corpus_cache() as cache:
        key = ("reconcile.unit_corpus", str(root.resolve()))
        if key in cache:
            return cache[key]
        today = date.today().isoformat()   # a future deadline is not a last-touched date
        units: list[dict] = []
        for type_ in bt.TRIAGE_TYPES:
            vocab = sdlc_md.status_vocab(type_, root)
            for p in sdlc_md.artifact_files(type_, root):
                rid = sdlc_md.extract_record_id(p.stem)
                if not rid:
                    continue
                text = sdlc_md.read_text_safe(p)
                status = sdlc_md.canonical_status(sdlc_md.extract_field(text, "Status"), vocab)
                if not status:
                    continue
                # Every id this unit is already WIRED to. A unit and the request it was
                # decomposed from share a title by construction; reporting that pairing as
                # overlap would bury the cases nobody has connected, which are the whole point.
                wiring = " ".join(v for v in (sdlc_md.extract_field(text, f)
                                              for f in ("Delivers", "Epic", "Supersedes")) if v)
                linked = {_norm_id(x) for x in
                          (*sdlc_md.parent_refs(text), *sdlc_md.decomposed_ids(text),
                           *sdlc_md.LINK_ID_SEARCH_RE.findall(wiring))}
                title = sdlc_md.extract_h1_title(text) or ""
                units.append({
                    "id": rid, "type": type_, "status": status,
                    "terminal": sdlc_md.is_terminal_status(type_, status),
                    "title": title, "tokens": bt._tokens(title), "linked": linked,
                    "affects": {a for a in (bt._affect_key(root, x)
                                            for x in sdlc_md.affects_files(text)) if a},
                    "date": bt._last_date(text, today=today),
                })
        cache[key] = units
        return units


# The file-history bounds. Unbounded, the widest Sprint 3 units listed 26-29 prior units
# and the median findings cell ran to 1,139 characters: a section nobody would read.
HISTORY_MAX_UNITS = 5
HISTORY_PER_FILE = 3
HISTORY_MAX_FINDINGS = 3
HISTORY_FINDING_CHARS = 200
HISTORY_HEADING = "History of the files this unit touches"
_HISTORY_NONE = f"{HISTORY_HEADING}: none recorded"
_HISTORY_LEAD = (f"{HISTORY_HEADING} (the most recent delivered units that changed them, and the "
                 f"blocking defects their reviews found - look first for a repeat):")
#: Only these changed code. The terminal set is wider: the 2026-09-24 sweep alone closed 197
#: items without building them.
_CHANGED_CODE = {"story": {"Done"}, "bug": {"Fixed", "Verified"}}
_LC_CODE_RE = re.compile(r"\s*\[LC-\d+\]")


def _history_files(root: Path, affects: list[str]) -> set[str]:
    """The unit's files the history matches on: its declared Affects, keyed as the corpus keys
    them, less test modules and `changelog.d/` fragments - every unit touches those, so matching
    on them lists the newest units of all whatever they changed."""
    import backlog_triage as bt  # noqa: PLC0415 - lazy, as in unit_corpus
    import verify_ac  # noqa: PLC0415 - lazy: the one test-path predicate
    keys = {bt._affect_key(root, a) for a in affects}
    return {k for k in keys if k and not verify_ac.is_test_path(k)
            and "changelog.d/" not in f"/{k}"}


def file_history(repo_root: Path | str, unit_id: str, affects: list[str], *,
                 corpus: list[dict] | None = None) -> list[dict]:
    """The prior units that changed `affects`, bounded and ranked for a brief.

    The three most recent Done stories and Fixed or Verified bugs per file, then at most five of
    those, ranked by how many of the unit's files each changed and then by recency. Each dict is
    a corpus unit plus `shared`, the unit's files it changed. Pass `corpus` (from `unit_corpus`)
    to share one walk across several units."""
    root = Path(repo_root)
    files = _history_files(root, affects)
    if not files:
        return []
    corpus = unit_corpus(root) if corpus is None else corpus
    me = sdlc_md.norm_id(unit_id)
    changed = [u for u in corpus
               if u["status"] in _CHANGED_CODE.get(u["type"], ())
               and sdlc_md.norm_id(u["id"]) != me and u["affects"] & files]

    def recency(u: dict) -> tuple:
        return (u["date"] or "", sdlc_md.norm_id(u["id"]))

    picked: dict[str, dict] = {}
    for f in files:
        for u in sorted((u for u in changed if f in u["affects"]), key=recency,
                        reverse=True)[:HISTORY_PER_FILE]:
            picked[u["id"]] = {**u, "shared": sorted(u["affects"] & files)}
    ranked = sorted(picked.values(), key=lambda u: (len(u["shared"]), *recency(u)),
                    reverse=True)
    return ranked[:HISTORY_MAX_UNITS]


def _cut_finding(item: str) -> str:
    """One finding at most HISTORY_FINDING_CHARS long, its lesson class codes kept at the end."""
    codes = " ".join(dict.fromkeys(c.strip() for c in _LC_CODE_RE.findall(item)))
    body = _LC_CODE_RE.sub("", item).strip()
    tail = f" {codes}" if codes else ""
    room = HISTORY_FINDING_CHARS - len(tail)
    if len(body) > room:
        body = body[:room - 3].rstrip() + "..."
    return body + tail


def blocking_findings(rows: list[dict], unit_id: str) -> list[str]:
    """The first blocking findings the unit's REJECT verdicts recorded, cut for a brief.

    An Issues cell is read with the ledger's own reader (`critic.split_items`), so an escaped
    `;` inside a finding stays in it, after `_clean`'s escapes are undone on the whole cell, code
    spans included, as rows written before spans were left alone carry them there. They are
    undone before the split, as `parse_findings` does: after it, a reviewer's own backslash is
    lost. A finding whose
    OWN origin tag is pre-existing, one whose own tag is the never-blocking [gap], or one marked
    non-blocking, did not hold the unit; one that merely quotes either tag did. A `RULINGS:` item is the reviewer's rulings, skipped
    as `parse_findings` skips it."""
    import critic  # noqa: PLC0415 - lazy: critic owns the verdict ledger's reader
    me = sdlc_md.norm_id(unit_id)
    found: dict[str, None] = {}
    for r in rows:
        if (sdlc_md.norm_id(r.get("unit", "")) != me or r.get("superseded")
                or r.get("verdict", "").upper() != "REJECT"):
            continue
        for item in critic.split_items(critic._unescape(r.get("issues", ""))):
            item = item.strip()
            tag = critic._ORIGIN_TAG.match(item)
            if (not item or item == "-" or "non-blocking" in item.lower()
                    or critic._RULINGS_ITEM.match(item)
                    or (tag and tag.group(1).lower().replace(" ", "-")
                        in ("pre-existing", critic.KIND_GAP))):
                continue
            found[_cut_finding(item)] = None
            if len(found) == HISTORY_MAX_FINDINGS:
                return list(found)
    return list(found)


@outside_text.one_way_out()
def file_history_section(repo_root: Path | str, unit_id: str, affects: list[str], *,
                         corpus: list[dict] | None = None) -> str:
    """The brief's history section: the prior units that changed the unit's files and the blocking
    findings their reviews recorded, or one `none recorded` line. With no verdict ledger there is
    no review record to read, so it reads `none recorded` without walking the corpus.

    In a project that holds text from outside it, every row is printed in one fence under the
    section's opening line (`outside_text`), whichever unit it is of."""
    with sdlc_md.corpus_cache():
        return _file_history_section(Path(repo_root), unit_id, affects, corpus)


def _file_history_section(root: Path, unit_id: str, affects: list[str],
                          corpus: list[dict] | None) -> str:
    """`file_history_section`'s body, run with the corpus cache open."""
    import critic  # noqa: PLC0415 - lazy: critic owns the verdict ledger's reader
    none = say(_HISTORY_NONE) + "\n"
    if not critic.verdicts_path(root).is_file():
        return none
    units = file_history(root, unit_id, affects, corpus=corpus)
    if not units:
        return none
    rows = critic.read_verdicts(root)
    lines, sources = [], []
    for u in units:
        title = re.sub(rf"^{re.escape(u['id'])}:\s*", "", u["title"])
        found = [f"  - {f}" for f in blocking_findings(rows, u["id"])
                 or ["no review findings recorded"]]
        sources += [i for i in critic.external_sources(root, u["id"]) if i not in sources]
        lines.append(f"- {u['id']} ({u['status']}, {u['date'] or 'undated'}) {title}; changed "
                     f"{', '.join(u['shared'])}")
        lines += found
    body = "\n".join(lines)
    shown = outside_text.fence(body, sources) if outside_text.held(root) else body
    return f"{say(_HISTORY_LEAD)}\n{shown}\n"


#: The section as rendered: one of its two exact heading lines, its entry lines, then a blank
#: line or the end of the text. Anchored to all three, so a criterion line that merely starts
#: with the heading text is never taken for the section. An entry's fenced block, up to the line
#: that is its own fence, belongs to the section.
_HISTORY_SECTION_RE = re.compile(
    rf"(?m)^(?:{re.escape(_HISTORY_NONE)}|{re.escape(_HISTORY_LEAD)})\n"
    rf"(?:(?:- |  - )[^\n]*\n"
    rf"|(?P<fence>`{{3,}})external-text source: [^\n]*\n(?:(?!(?P=fence)\n)[^\n]*\n)*"
    rf"(?P=fence)\n)*(?=\n|\Z)")


def strip_file_history(text: str) -> str:
    """`text` without the history section `file_history_section` rendered into it.

    For a digest of a brief: the section moves whenever a unit sharing a file lands or a
    verdict is recorded, so a fingerprint over it would stop matching between briefing and
    recording for reasons that are not the unit's own. The LAST match is the section: both
    briefs render it after the unit's own criteria, the one place author text could echo it."""
    matches = list(_HISTORY_SECTION_RE.finditer(text))
    if not matches:
        return text
    m = matches[-1]
    return text[:m.start()] + text[m.end():]


# The already-delivered lane's bars. Titles alone are not enough and a shared file alone is not
# enough: this lane reports only where BOTH signals are present, because a shared `Affects` is
# already the planner's clustering signal and recycling it as a duplicate claim would bury the
# real cases. MEASURED against this repo's own workspace before the numbers were fixed.
DELIVERED_MIN_SHARED_TOKENS = 4
DELIVERED_SIM = 0.4


def _delivered_overlap(a: set[str], b: set[str]) -> float:
    """The shorter title's distinctive words that reappear in the longer one.

    Containment, not Jaccard. The overlap this lane hunts is usually written up twice at very
    different lengths - a one-line skeleton against a delivered epic's full title - and a union
    denominator scores that pair near zero however plainly the words match."""
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


def already_delivered_advisory(repo_root: Path | str) -> list[dict]:
    """Non-terminal units whose work a TERMINAL unit appears to have already delivered.

    THE BLIND SPOT THIS COMPLEMENTS. The `built-not-closed` check is deliberately mechanical: it
    reads the verification report and fires only where a unit's executable acceptance criteria all
    pass. An ungroomed skeleton carries no `Verify:` lines, so it can never appear in that report -
    and the check built for "this is already done" is therefore structurally blind to the case that
    matters most, work minted before it was groomed. This lane reads no verifier at all. It reads
    titles and declared footprints, so a skeleton is exactly as visible to it as a groomed unit.

    OVERLAP IS NOT FILE-SHARING. Two units touching one file and doing different work is the
    ordinary case, and a shared `Affects` alone is already the planner's clustering signal. So a
    candidate needs BOTH a shared file AND matching wording, and the report says which file is
    shared and how strong the wording match is, rather than asserting a duplicate.

    Advisory, never drift: it is a judgement call about meaning, and nothing mechanical can
    settle it. It never changes an exit code and `apply` never acts on it.
    """
    try:
        corpus = unit_corpus(repo_root)
        open_units = [u for u in corpus if not u["terminal"]]
        delivered = [u for u in corpus if u["terminal"]]
        out: list[dict] = []
        for u in open_units:
            if not u["affects"] or not u["tokens"]:
                continue    # nothing structural to compare: the lane states what it reads
            for d in delivered:
                if _norm_id(d["id"]) in u["linked"] or _norm_id(u["id"]) in d["linked"]:
                    continue    # already wired: their shared title is the decomposition, not a clash
                shared = sorted(u["affects"] & d["affects"])
                if not shared:
                    continue
                if len(u["tokens"] & d["tokens"]) < DELIVERED_MIN_SHARED_TOKENS:
                    continue
                score = _delivered_overlap(u["tokens"], d["tokens"])
                if score < DELIVERED_SIM:
                    continue
                out.append({
                    "id": u["id"], "type": u["type"], "status": u["status"],
                    "delivered": d["id"], "delivered_status": d["status"],
                    "shared": shared, "similarity": round(score, 2),
                    "note": (f"{u['id']} ({u['status']}) may already be delivered by "
                             f"{d['id']} ({d['status']}): {int(score * 100)}% of the shorter "
                             f"title's words match and both declare {', '.join(shared)} - "
                             f"triage before it is built"),
                })
        return sorted(out, key=lambda c: (-c["similarity"], c["id"], c["delivered"]))
    except Exception as exc:  # noqa: BLE001 - an advisory lane must never break detect
        sdlc_md.debug("reconcile.already_delivered_advisory", exc)
        return []


def era_divergence_advisory(repo_root: Path | str) -> str | None:
    """Warn when this clone's config and the workspace's ids tell different era stories: config
    says schema v2 (sequential ids) but v3 ULID-form ids exist - another user or machine is
    filing on v3, or the local .config.yaml is stale/uncommitted. On a multi-user project two
    writers in different modes WILL diverge (one minting sequential ids the other's era already
    abandoned), so surface it before it happens. The inverse (schema 3 with sequential ids
    present) is normal - a forward-only adopt keeps the old ids - so only this direction warns.
    Advisory only: never drift, never the exit code."""
    root = Path(repo_root)
    if sdlc_md.schema_version(root) >= 3:
        return None
    v3 = [rec for t in sdlc_md.ARTIFACT_TYPES for p in sdlc_md.artifact_files(t, root)
          if (rec := sdlc_md.extract_record_id(p.stem)) and sdlc_md.id_number(rec) is None]
    if not v3:
        return None
    sample = ", ".join(sorted(v3)[:3])
    return (f"era divergence: {len(v3)} v3 ULID-form id(s) exist (e.g. {sample}) but this "
            f"clone's config is schema v2 - another user/machine is filing on v3, or "
            f".config.yaml is stale. Align the era across clones (pull, or "
            f"`migrate_v3.py adopt --confirm` / `apply --confirm`) before writers diverge.")


#: Index columns that project a request's DECOMPOSED WORK, by the header text projects use.
#: Read as a set of aliases rather than one spelling: this repo's RFC index says `Spawned CRs`
#: while most of its cells now hold epic ids, and a detector keyed to one header silently
#: exempts every project that named the column anything else.
SPAWNED_COLUMN_ALIASES = ("spawned crs", "spawned", "spawned work", "decomposed into", "children")


def spawned_column_drift(repo_root: Path | str) -> list[dict]:
    """An index cell claiming a request's spawned work that the census disagrees with.

    A one-off backfill corrected 33 false cells here by deriving them from the files, and
    nothing kept them true: the next decomposition left a stale cell exactly as before. A
    column that is right only on the day somebody sweeps it is a column nobody can trust, and
    this one is read by anyone asking what a request produced.

    Compared as SETS of ids, so ordering and separator style are not drift. A cell holding a
    placeholder (`--`) against real children IS drift; real children in the cell against none
    on disk is drift the other way."""
    root = Path(repo_root)
    drift: list[dict] = []
    for type_ in sdlc_md.DISCOVERY_TYPES:
        rel = sdlc_md.ARTIFACT_TYPES.get(type_, (None,))[0]
        if not rel:
            continue
        path = root / rel / "_index.md"
        if not path.is_file():
            continue
        for _line_no, cells, col, rid in _spawned_column_rows(sdlc_md.read_text_safe(path)):
            claimed = {sdlc_md.norm_id(x) for x in sdlc_md.ID_SEARCH_RE.findall(cells[col] or "")}
            actual = {sdlc_md.norm_id(cid) for cid, _t in sdlc_md.children_of(root, rid)}
            if claimed == actual:
                continue
            drift.append({
                "kind": "spawned-column", "type": type_, "id": rid,
                "detail": (f"{rid}: the index claims spawned work {sorted(claimed) or '(none)'} "
                           f"and the census finds {sorted(actual) or '(none)'} - a column that "
                           f"is right only on the day somebody sweeps it is one nobody can "
                           f"trust"),
                # The sets themselves, not only their prose. The writer decides which WAY a cell
                # disagrees before it touches it, and re-deriving them from `detail` would be a
                # second reading of the same question that could answer it differently.
                "claimed": sorted(claimed),
                "actual": sorted(actual),
                # `fix`, which is the key every drift item carries and the one the sweep's
                # printer reads. This item called it `remedy`, so the first index to produce one
                # would have killed `reconcile detect` with a KeyError - unreachable only for as
                # long as the detector found nothing.
                "fix": _spawned_remedy(rel, rid, claimed, actual),
            })
    return drift


def _spawned_column_rows(index_text: str):
    """Yield `(line index, cells, spawned-column offset, id)` for each request row that has one.

    ONE definition, consumed by both the detector and `apply_spawned_column`, because the two
    must agree about which cell holds the claim. A writer that re-derived the offset separately
    is the enumeration defect this module keeps re-filing - and here it would not merely miss a
    row, it would write an epic id over whichever column its own count landed on.

    Re-pins at ANY header carrying an ID column, as `project_fields` does. Pinning once at the
    first table read the SUMMARY table every discovery index opens with - a `| Status | Count |`
    block that carries no spawned column - so the position was None for the rest of the file and
    every data row below was skipped. The detector was inert on every real index while its tests,
    whose fixtures had no summary block, passed. Re-pinning also RESETS the column, so a later
    table that does not carry one is exempt instead of inheriting this table's positions.
    """
    col: int | None = None
    for i, line in enumerate(index_text.splitlines()):
        cells = sdlc_md.table_cells(line)
        if not cells:
            continue
        lowered = [c.strip().lower() for c in cells]
        if "id" in lowered:
            col = next((j for j, h in enumerate(lowered)
                        if any(h.startswith(a) for a in SPAWNED_COLUMN_ALIASES)), None)
            continue
        if col is None or col >= len(cells):
            continue
        m = sdlc_md.ID_SEARCH_RE.search(cells[0])
        if not m:
            continue
        yield i, cells, col, sdlc_md.norm_id(m.group(0))


def apply_spawned_column(repo_root: Path | str, dry_run: bool = False,
                         types: list[str] | None = None) -> dict:
    """Write each request row's spawned-work cell from the census, in the ONE safe direction.

    BG0736. Every other kind in `DRIFT_KINDS` had an `apply_*` writer; this one had a detector,
    a remedy hint and nothing that could act on either, so a decomposition raised the standing
    drift count by one and no command could lower it again. The gate refuses on drift, so the
    tool's own remedy line pointed at an edit of a derived file that the doctrine forbids.

    Only the ADD direction is automated, and the asymmetry is the point rather than an omission.
    A cell the census can see past is derived output and is simply brought up to date. A cell
    naming work the census CANNOT see is the opposite case: the child records no upward link, so
    that cell may be the only surviving record that the link exists, and rewriting it from the
    census would delete the evidence. Those are HELD and reported, exactly as
    `apply_epic_index_derivable` holds a cell the census contradicts.

    Rewrites ONLY the one cell, located by the shared row reader and split on UNESCAPED pipes, so
    a title carrying a literal `\\|` neither shifts the columns nor loses its escape on the way
    back out. Idempotent. Returns {synced: [ids], held: [{id, reason}]}.
    """
    root = Path(repo_root)
    wanted: dict[str, dict[str, str]] = {}
    held: list[dict] = []
    for d in spawned_column_drift(root):
        if types is not None and d["type"] not in types:
            continue
        if set(d["claimed"]) - set(d["actual"]):
            held.append({"id": d["id"], "type": d["type"], "reason": d["fix"]})
            continue
        wanted.setdefault(d["type"], {})[d["id"]] = ", ".join(d["actual"]) or "--"
    if dry_run:
        return {"synced": [rid for m in wanted.values() for rid in m], "held": held}
    synced: list[str] = []
    for type_, by_id in wanted.items():
        rel = sdlc_md.ARTIFACT_TYPES.get(type_, (None,))[0]
        if not rel:
            continue
        path = root / rel / "_index.md"
        text = sdlc_md.read_text_safe(path)
        lines = text.splitlines(True)
        touched = False
        for line_no, _cells, col, rid in _spawned_column_rows(text):
            if rid not in by_id:
                continue
            line = lines[line_no]
            cells = _split_row_cells(line)
            if col >= len(cells):
                continue
            cells[col] = by_id[rid]
            lines[line_no] = ("| " + " | ".join(cells) + " |"
                              + ("\n" if line.endswith("\n") else ""))
            synced.append(rid)
            touched = True
        if touched:
            # atomic_write, not write_text: an index is read by every other lane, and a torn
            # write from an interrupted apply leaves a half-table nothing can parse.
            sdlc_md.atomic_write(path, "".join(lines))
    return {"synced": synced, "held": held}


def _spawned_remedy(rel: str, rid: str, claimed: set, actual: set) -> str:
    """What to do about a disagreeing cell, and it depends on WHICH WAY it disagrees.

    A cell the census can see past is derived output and is simply brought up to date. A cell
    naming work the census CANNOT see is the opposite case: the child file records no upward
    link, so the cell may be the only surviving record that the link exists, and "correct it from
    the census" reads as an instruction to delete evidence. The link is recorded in the child,
    where every other reader can see it, and the cell follows from there."""
    missing = sorted(actual - claimed)
    extra = sorted(claimed - actual)
    parts = []
    if missing:
        parts.append(f"add {', '.join(missing)} to the {rel}/_index.md cell for {rid} - the "
                     f"files already say so")
    if extra:
        parts.append(f"{', '.join(extra)} name(s) no upward link to {rid} in the file: record "
                     f"the link there (`Parent:`, or the spelling this project uses) so the "
                     f"census can see it, and only remove the cell entry if the link is not real "
                     f"- the cell may be the sole record of it")
    return "; ".join(parts) or f"correct the {rel}/_index.md cell for {rid} from the census"


def detect_all(repo_root: Path | str, scope: str | None = None) -> tuple[dict, list[dict]]:
    """(per-type results, every drift item this scope detects). THE sweep.

    One definition of "what drift is on this tree", so nothing downstream can hold a
    smaller one. `cmd_detect` decides its exit code from this list, and gate.py's blocking
    reconcile lane counts it. The lane used to assemble its own total from two of the nine
    sources - the sweep-level detectors were exempt by omission - so a tree on which
    `reconcile detect` exited 1 passed the pre-commit hook and CI, and the documented gate
    disagreed with the executed one. Anything added below is therefore counted by both
    callers on the day it is added, which is the property a hand-kept second list cannot
    have. Advisory lanes stay OUT: they never decide an exit code, so a caller that only
    wants the verdict must not pay for them.
    """
    repo_root = Path(repo_root).resolve()
    # ONE read of the corpus for the whole sweep. Every detector below walks the artefact tree
    # and several resolve ids unit by unit, so uncached this sweep opened 777,732 files and took
    # 22 seconds - paid on every commit, since reconcile is a gate lane. The cache is scoped to
    # this call and closed on the way out (including on an exception), because it cannot see a
    # write and `apply` is the caller sitting right next to this one.
    with sdlc_md.corpus_cache():
        return _detect_all(repo_root, scope)


def _detect_all(repo_root: Path, scope: str | None) -> tuple[dict, list[dict]]:
    """The sweep itself. `detect_all` is the only caller; it owns the corpus cache."""
    types = SCOPE_TYPES.get(scope, DEFAULT_TYPES) if scope else DEFAULT_TYPES
    per_type: dict[str, dict] = {}
    all_drift: list[dict] = []
    for type_ in types:
        result = detect_type(type_, repo_root)
        per_type[type_] = result
        all_drift.extend(result["drift"])
        # A stale index CELL is drift. It used to live only in the separate `fields` verb,
        # which is not run by detect, by apply, or by the gate's reconcile lane - so a bug's
        # Severity or an RFC's Status could disagree with its row while `drift_items` read 0.
        # `status.py` reads the index, which made every backlog figure taken in that state
        # wrong. The index is derived output; a command answering "is it derived" must answer
        # for every cell it carries.
        for item in project_fields(repo_root, type_, dry_run=True)["drift"]:
            all_drift.append({"kind": "index-field", "type": type_, "id": item["id"],
                              "field": item["field"], "index": item["index"],
                              "file": item["file"],
                              "detail": (f"{item['id']}: index {item['field']} is "
                                         f"{item['index']!r}, the artefact says "
                                         f"{item['file']!r}"),
                              "fix": (f"set the index {item['field']} of {item['id']} to "
                                      f"{item['file']!r} (`reconcile.py apply`)")})
    # The meta indexes (retros/, reviews/) run on the default 'all' sweep and on the explicit
    # 'meta' scope, never on a single pipeline scope like 'bugs'.
    if scope in (None, "meta"):
        all_drift.extend(meta_index_drift(repo_root))
    # Breakdown checkboxes run on the default sweep and the 'epics' scope (they belong to
    # the epic files even though the drifting unit may be a bug or CR).
    if scope in (None, "epics"):
        all_drift.extend(epic_breakdown_drift(repo_root))
        all_drift.extend(epic_status_stale_drift(repo_root))
        all_drift.extend(epic_terminal_undelivered_drift(repo_root))
        all_drift.extend(epic_partial_delivery_drift(repo_root))
        all_drift.extend(epic_points_drift(repo_root))
        all_drift.extend(epic_index_derivable_drift(repo_root))
    # A story's risk-class stamp belongs to the story files: the default sweep and 'stories'.
    if scope in (None, "stories"):
        all_drift.extend(risk_class_drift(repo_root))
    # The request<->child link check and the undecomposed check are cross-type (a CR under an RFC,
    # an epic under a CR), so they run on the default full sweep like the meta indexes, not under a
    # single pipeline scope. link-asymmetry is always on (it only fires on links a project chose to
    # write); undecomposed is a HARD workflow rule, so it fires only when the project enforces the
    # two-backlog workflow - an unenforced project is not told its childless CRs are drift.
    if scope is None:
        all_drift.extend(link_asymmetry_drift(repo_root))
        all_drift.extend(supersession_asymmetry_drift(repo_root))
        all_drift.extend(detect_linked_epics(repo_root)["drift"])
        all_drift.extend(spawned_column_drift(repo_root))
        if sdlc_md.two_backlog_enforced(repo_root):
            all_drift.extend(undecomposed_drift(repo_root))
            all_drift.extend(derivable_request_drift(repo_root))
    return per_type, all_drift


def cmd_detect(args: argparse.Namespace) -> int:
    """Run drift detection across the selected scope and report."""
    repo_root = Path(args.root).resolve()
    per_type, all_drift = detect_all(repo_root, args.scope)

    by_kind: dict[str, int] = {}
    for d in all_drift:
        by_kind[d["kind"]] = by_kind.get(d["kind"], 0) + 1

    # When both status drift and count drift are present, fixing the statuses moves the counts -
    # so the summary must be recomputed LAST, after every status edit settles. Signpost that order
    # rather than leave the operator to learn it by watching the count move the wrong way.
    fix_order = None
    if ({"status-mismatch", "missing-row", "orphan-row", "dead-row-link"} & set(by_kind)
            and "count-mismatch" in by_kind):
        fix_order = ("Recommended order: resolve the file/index status mismatches first, "
                     "re-sync the index rows, then recompute counts/summaries LAST "
                     "(fixing statuses moves the counts).")

    report = {
        "generated_at": sdlc_md.now_iso8601(),
        "scope": args.scope or "all",
        "types": per_type,
        "drift": all_drift,
        "fix_order": fix_order,
        "summary": {"drift_items": len(all_drift), "by_kind": by_kind},
    }

    digest_note = digest_drift_advisory(repo_root)
    if digest_note:
        report["digest_advisory"] = digest_note
    era_note = era_divergence_advisory(repo_root)
    if era_note:
        report["era_advisory"] = era_note
    # Cross-type and read-only, so it runs on the full sweep like the other cross-type lanes.
    # Advisory, never drift: "this was already built" is a judgement about meaning, and the exit
    # code answers a mechanical question.
    delivered_notes = already_delivered_advisory(repo_root) if args.scope is None else []
    if delivered_notes:
        report["already_delivered_advisory"] = delivered_notes

    # Advisory only, never drift: an unenforced project closes requests by assertion.
    finished_notes = unenforced_derivable_advisory(repo_root) if args.scope is None else []
    if finished_notes:
        report["finished_request_advisory"] = finished_notes

    if getattr(args, "blocker_sweep", False):
        # advisory lane: report stale-blocked / now-unblocked units. Never affects drift or the
        # exit code - reconcile still succeeds/fails on its own census checks.
        import blocker_sweep
        try:
            sw = blocker_sweep.sweep(repo_root)
            report["blocker_sweep"] = {"now_unblocked": sw["now_unblocked"],
                                       "still_blocked": sw["still_blocked"], "errors": sw["errors"]}
        except Exception as exc:  # noqa: BLE001 - an advisory lane must never break detect
            sdlc_md.debug("reconcile.blocker_sweep", exc)
            report["blocker_sweep"] = {"error": str(exc)}

    out_path = repo_root / "sdlc-studio" / ".local" / "reconcile-report.json"
    if args.write_report:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        for d in all_drift:
            ident = d["id"] or d["type"]
            print(f"{d['kind']:16} {ident}: {d['fix']}")
        for type_, result in per_type.items():
            for a in result.get("advisories", []):
                print(f"advisory ({type_}): {a}")
        if digest_note:
            print(f"advisory (digest): {digest_note}")
        if era_note:
            print(f"advisory (era): {era_note}")
        for n in delivered_notes:
            print(f"advisory (already-delivered): {n['note']}")
        for n in finished_notes:
            print(f"advisory (finished-request): {n['note']}")
        for n_ in epic_index_uncorroborated_advisory(repo_root) if args.scope is None else []:
            print(f"advisory (epic-index-uncorroborated): {n_['note']}")
        print(f"scope={report['scope']} drift_items={len(all_drift)} by_kind={by_kind}")
        hints = sdlc_md.remediation_lines("reconcile", by_kind)
        if hints:
            print("Guidance:")
            for h in hints:
                print(f"  - {h}")
        if fix_order:
            print(fix_order)
        bs = report.get("blocker_sweep")
        if bs and not bs.get("error"):
            if bs["now_unblocked"]:
                print(f"blocker-sweep (advisory): {len(bs['now_unblocked'])} now-unblocked "
                      f"candidate(s): {', '.join(bs['now_unblocked'])}")
            if bs["still_blocked"]:
                print(f"blocker-sweep (advisory): {len(bs['still_blocked'])} still-blocked: "
                      f"{', '.join(bs['still_blocked'])}")
        if args.write_report:
            print(f"wrote {out_path}")
    return 1 if all_drift else 0


def _join_row(cells: list[str]) -> str:
    """Render a table row (escaped-pipe-safe). Thin alias for the shared row writer."""
    return sdlc_md.join_row(cells)


def _plan_status_fixes(rows: dict, census: dict, vocab: list) -> tuple[dict, list]:
    """Status fixes to apply (norm id -> new canonical status) and their change
    records, decided against the file census (mirrors detect_type)."""
    fixes: dict[str, str] = {}
    changes: list[dict] = []
    for norm, (disp, istatus) in rows.items():
        if norm not in census:
            continue
        fcanon = _canonical_status(census[norm][1], vocab)
        icanon = _canonical_status(istatus, vocab)
        target = icanon if icanon is not None else istatus
        if fcanon is not None and fcanon != target:
            fixes[norm] = fcanon
            changes.append({"id": disp, "from": istatus, "to": fcanon})
    return fixes, changes


def _row_id(cells: list, status_col: int, id_col: int | None) -> str | None:
    """The artifact id in a data row - by the ID column, else the first id-bearing cell."""
    if id_col is not None and id_col < len(cells):
        m = sdlc_md.ID_SEARCH_RE.search(cells[id_col])
        return m.group(0) if m else None
    return next((sdlc_md.ID_SEARCH_RE.search(c).group(0)
                 for c in cells if sdlc_md.ID_SEARCH_RE.search(c)), None)


def _summary_cell_rewrite(cells: list, counts: dict, vocab: list) -> str | None:
    """The rewritten line for a 2-col summary count row when its count changed, else
    None (also None for a non-count row such as the `| Status | Count |` header)."""
    raw_label, raw_count = cells
    if not raw_count.replace("*", "").replace(",", "").strip().isdigit():
        return None
    label = raw_label.replace("*", "").strip()
    if label.lower() == "total":
        new = sum(counts.values())
    else:
        canon = _canonical_status(label, vocab)
        if canon is None:
            return None
        new = counts.get(canon, 0)
    bold = "**" if "*" in raw_count else ""
    newcell = f"{bold}{new}{bold}"
    return _join_row([raw_label, newcell]) if newcell != raw_count else None


def _header_kind(cells: list, lowered: list,
                 aliases: tuple = ()) -> tuple[str | None, int | None, int | None]:
    """Classify a table header row: ('summary'|'data'|None, status_col, id_col).
    A declared alias (conventions.status_column) pins the status column exactly
    as 'Status' does - writer parity with the read side."""
    status_i = sdlc_md.status_column_index(lowered, aliases)
    if status_i is None:
        return None, None, None
    if lowered == ["status", "count"]:
        return "summary", None, None
    if len(cells) >= 2:
        return "data", status_i, (lowered.index("id") if "id" in lowered else None)
    return None, None, None


_EMPHASIS_RE = re.compile(r"^(\**|`*)(.*?)(\**|`*)$")


def _reapply_emphasis(old_cell: str, new_token: str) -> str:
    """Re-wrap `new_token` in whatever inline emphasis the old cell carried.

    The reader canonicalises a status by stripping `**`/`*`/backticks (see
    `sdlc_md.canonical_status`); the writer must mirror that on the way out, so a
    bold-wrapped cell stays bold rather than flattening to plain text.
    """
    m = _EMPHASIS_RE.match(old_cell.strip())
    lead, trail = (m.group(1), m.group(3)) if m else ("", "")
    wrap = lead if lead and lead == trail else ""
    return f"{wrap}{new_token}{wrap}"


def _data_row_rewrite(cells: list, status_col: int | None, id_col: int | None,
                      fixes: dict, vocab: list) -> tuple[str, str] | None:
    """The (rewritten line, norm_id) for a data row whose Status drifts (per `fixes`), else None.
    Rewrites ONLY when the pinned Status column actually holds a status - so per-block headers in a
    stacked index are followed correctly, while an off-schema / header-less row is left for the
    operator rather than guessing a cell and risking a clobbered title/field. Detect still reports
    it. Inline emphasis on the status cell (`**Proposed**`) is preserved on write."""
    if status_col is None or status_col >= len(cells):
        return None
    if not _canonical_status(cells[status_col], vocab):  # pinned col is not a status -> don't guess
        return None
    rid = _row_id(cells, status_col, id_col)
    if rid and _norm_id(rid) in fixes:
        cells[status_col] = _reapply_emphasis(cells[status_col], fixes[_norm_id(rid)])
        return _join_row(cells), _norm_id(rid)
    return None


def _rewrite_index_lines(lines: list, fixes: dict, counts: dict, vocab: list,
                         aliases: tuple = (), summaries: bool = True) -> tuple[bool, set]:
    """Rewrite drifted data-row Status cells (per `fixes`) and summary counts in
    `lines`, in place. Returns (whether any summary count changed, the set of norm-ids whose
    Status cell was actually rewritten). A planned fix whose row the writer declines to touch
    (off-schema/header-less) is absent from that set, so the caller can report it as unapplied
    rather than as a landed change. `summaries=False` leaves every summary count as it is: an
    archive sub-index is rewritten for its rows only, and the global counts are the live
    index's to carry."""
    counts_updated = False
    applied: set = set()
    status_col = id_col = None
    in_summary = False
    # An index may carry many `Status | Count` tables (per-epic/per-section roll-ups) plus the one
    # global summary. Only the canonical global summary is reconcile-managed: the block carrying a
    # `Total` row (the template signature), or the sole summary in the file. A scoped per-epic table
    # is author-maintained - stamping the global total into it corrupts it.
    n_summary = sum(1 for ln in lines
                    if (c := _table_cells(ln)) and [x.lower() for x in c] == ["status", "count"])
    for i, line in enumerate(lines):
        cells = _table_cells(line)
        if not cells:
            if not line.strip().startswith("|"):
                in_summary = False  # a blank/non-table line ends a block (a `---` separator does not)
            continue
        kind, sc, ic = _header_kind(cells, [c.lower() for c in cells], aliases)
        if kind == "summary":
            has_total = False
            for j in range(i + 1, len(lines)):  # scan this block for a Total row
                cj = _table_cells(lines[j])
                if cj is None:
                    if not lines[j].strip().startswith("|"):
                        break  # blank/prose ends the block
                    continue   # separator row
                low_cj = [c.lower() for c in cj]
                if "status" in low_cj or any(a in low_cj for a in aliases):
                    break  # next header - block ended
                if len(cj) == 2 and cj[0].replace("*", "").strip().lower() == "total":
                    has_total = True
                    break
            in_summary, status_col, id_col = (has_total or n_summary == 1), None, None
            continue
        if kind == "data":
            in_summary, status_col, id_col = False, sc, ic
            continue
        # A header row _header_kind cannot classify (a Dependencies/Notes table, say) must
        # RESET the tracked columns - otherwise the previous data table's status_col bleeds
        # forward and clobbers an author-maintained cell that happens to be status-shaped.
        if i + 1 < len(lines) and _SEP_ROW_RE.match(lines[i + 1]):
            in_summary, status_col, id_col = False, None, None
            continue
        if in_summary and len(cells) == 2:        # summary count row
            new_line = _summary_cell_rewrite(cells, counts, vocab) if summaries else None
            if new_line is not None:
                lines[i] = new_line
                counts_updated = True
            continue
        rewritten = _data_row_rewrite(cells, status_col, id_col, fixes, vocab)
        if rewritten is not None:
            lines[i], rid = rewritten
            applied.add(rid)
    return counts_updated, applied


def _insert_missing_summary_rows(lines: list, counts: dict, vocab: list,
                                 aliases: tuple = ()) -> tuple[list, list]:
    """Insert `| <Status> | <n> |` rows for in-vocab statuses with a non-zero
    count but no row in the reconcile-managed global summary block (the block
    carrying a Total row, or the sole summary - the same managed-block rule
    the rewriter uses; a scoped per-epic roll-up is never touched). New rows
    land before the Total row. Returns (inserted_statuses, unplaceable) -
    unplaceable is non-empty when a needed row has no managed block to live
    in, so the caller can fail loud instead of exiting 0 over drift.

    Zero summary blocks = no summary contract: nothing asserts counts, so
    nothing is missing (detect's count-mismatch fires only when a summary
    exists, and apply mirrors that authority). Missing is judged against the
    UNION of all blocks' rows - a status with a row anywhere is not missing."""
    n_summary = sum(1 for ln in lines
                    if (c := _table_cells(ln)) and [x.lower() for x in c] == ["status", "count"])
    if n_summary == 0:
        return [], []
    managed_insert_at = None
    present: set = set()
    i = 0
    while i < len(lines):
        cells = _table_cells(lines[i])
        if not (cells and [x.lower() for x in cells] == ["status", "count"]):
            i += 1
            continue
        block_present: set = set()
        total_idx = None
        last_row_idx = i
        j = i + 1
        while j < len(lines):
            cj = _table_cells(lines[j])
            if cj is None:
                if not lines[j].strip().startswith("|"):
                    break  # blank/prose ends the block
                last_row_idx = j  # separator row
                j += 1
                continue
            lo = [c.lower() for c in cj]
            if "status" in lo or any(a in lo for a in aliases):
                break  # next header - block ended
            if len(cj) == 2:
                if cj[0].replace("*", "").strip().lower() == "total":
                    total_idx = j
                else:
                    canon = _canonical_status(cj[0].replace("*", "").strip(), vocab)
                    if canon:
                        block_present.add(canon)
                last_row_idx = j
            j += 1
        present |= block_present  # union across ALL blocks, managed or not
        if managed_insert_at is None and (total_idx is not None or n_summary == 1):
            managed_insert_at = total_idx if total_idx is not None else last_row_idx + 1
        i = j
    missing = [st for st in vocab if counts.get(st, 0) > 0 and st not in present]
    if not missing:
        return [], []
    if managed_insert_at is None:
        return [], missing
    for k, st in enumerate(missing):
        lines.insert(managed_insert_at + k, f"| {st} | {counts[st]} |")
    return missing, []


_DASHED_DISPLAY = {"cr", "rfc"}  # the types whose display ids carry a dash


def _display_id(type_: str, norm: str) -> str:
    """The conventional display form for an appended row's id cell."""
    num = sdlc_md.id_number(norm)
    prefix = sdlc_md.ARTIFACT_TYPES[type_][1].upper()
    if type_ in _DASHED_DISPLAY and num is not None:
        return f"{prefix}-{num:04d}"
    return norm


def _master_data_header(lines: list, census: dict) -> tuple[int, list] | None:
    """The MASTER data table's (line, header cells): among ID-carrying headers,
    the one whose contiguous rows hold the most census artifact ids. A trailing
    view or breakdown table must never capture an appended row - the id would
    parse from the view and certify the incomplete master as clean.

    Census-id ties are disambiguated structurally, never positionally alone:
    a Title column (the canonical index schema) beats a view's bespoke column,
    a richer header beats a narrower breakdown, more rows beat fewer, and only
    then does LAST win (the shipped master-last layouts). Tables identical on
    every axis are indistinguishable - return None so the caller reports the
    rows unapplied loudly instead of fabricating a choice."""
    candidates: list[tuple[tuple, int, list]] = []  # (rank-sans-line, line, cells)
    for i, ln in enumerate(lines):
        cells = _table_cells(ln)
        low = [c.lower() for c in cells] if cells else []
        if not (cells and len(cells) > 2 and "id" in low):
            continue
        score = n_rows = 0
        j = i + 1
        while j < len(lines) and lines[j].strip().startswith("|"):
            n_rows += 1
            m = sdlc_md.ID_SEARCH_RE.search(lines[j])
            if m and _norm_id(m.group(0)) in census:
                score += 1
            j += 1
        rank = (score, int("title" in low), len(cells), n_rows)
        candidates.append((rank, i, cells))
    if not candidates:
        return None
    top = max(c[0] for c in candidates)
    winners = [c for c in candidates if c[0] == top]
    # Indistinguishable mirrors (every top-ranked table has an IDENTICAL header) can never be
    # told apart - return None so the caller reports the rows unapplied loudly. Comparing the
    # whole winner set, not just winners[0] vs winners[-1], catches a 3-way tie whose distinct
    # table sits between two identical mirrors (the first/last check missed it).
    if len(winners) > 1 and len({tuple(c[2]) for c in winners}) == 1:
        return None
    best = max(winners, key=lambda c: c[1])  # distinct headers resolve by position: LAST wins
    return best[1], best[2]


def _plan_missing_appends(lines: list, census: dict, rows: dict) -> tuple:
    """(data header, appendable (norm, disp, status) triples, unappendable
    display ids). Without a pinnable ID-column header nothing is appendable -
    the caller reports those rows loudly instead of guessing a layout."""
    hdr = _master_data_header(lines, census)
    missing = sorted(n for n in census if n not in rows)
    if hdr is None:
        return None, [], [census[n][0] for n in missing]
    return hdr, [(n, *census[n]) for n in missing], []


def _model_corrected_counts(rows: dict, fixes: dict, to_append: list,
                            vocab: list) -> dict:
    """Summary counts for the buffer AS IT WILL BE: existing rows with their
    planned status fixes applied, plus the rows about to be appended."""
    corrected = dict(rows)
    for norm, new in fixes.items():
        corrected[norm] = (rows[norm][0], new)
    for norm, disp, fstatus in to_append:
        corrected[norm] = (disp, _canonical_status(fstatus, vocab) or fstatus)
    return _row_counts(corrected, vocab)


def _table_display_style(lines: list, hdr: tuple, type_: str) -> bool:
    """Does the pinned table's existing id column use the dashed display form?
    Mirror the house rows; fall back to the type convention on an empty table."""
    j = hdr[0] + 1
    while j < len(lines) and lines[j].strip().startswith("|"):
        m = sdlc_md.ID_SEARCH_RE.search(lines[j])
        if m:
            return "-" in m.group(0)
        j += 1
    return type_ in _DASHED_DISPLAY


def _insert_missing_data_rows(lines: list, hdr: tuple, to_append: list,
                              type_: str, root: Path, aliases: tuple = ()) -> list[str]:
    """Insert one header-driven row per missing census file after the pinned
    data table's last contiguous row. Title comes from the artifact file, the
    id cell links the real filename in the table's own display style, and the
    status lands in the pinned status column even when the project declares an
    alias for it (a `--` there would be drift apply itself planted and could
    never repair). Returns the appended norm ids."""
    filenames = _census_filenames(type_, root)
    dashed = _table_display_style(lines, hdr, type_)
    j = hdr[0] + 1
    while j < len(lines) and lines[j].strip().startswith("|"):
        j += 1
    appended: list[str] = []
    for k, (norm, disp, fstatus) in enumerate(to_append):
        fname = filenames.get(norm)
        title = disp
        cells_from_file: dict = {}
        if fname:
            try:
                fv = _file_field_values(sdlc_md.read_text_safe(
                    root / sdlc_md.ARTIFACT_TYPES[type_][0] / fname))
                title = fv["title"] or disp
                # Read as the Stories by Epic view reads it: upper-cased, with the dashless v3
                # form beside the canonical ones, and shown in the epic file's own spelling.
                em = _EPIC_FIELD_ID_RE.search(str(fv.get("epic") or "").upper())
                if em:
                    cells_from_file["epic"] = sdlc_md.display_id(root, em.group(0))
            except OSError:
                pass
        if sdlc_md.is_v3_id(disp):
            shown = disp  # a ULID id is shown as the file spells it, dash included
        else:
            shown = _display_id(type_, norm) if dashed else norm
        link = f"[{shown}]({fname})" if fname else shown
        row = sdlc_md.row_from_header(hdr[1], link, title, fstatus, cells_from_file,
                                      status_aliases=aliases)
        lines.insert(j + k, row)
        appended.append(norm)
    return appended


def _plan_prune(lines: list, rel_index: str, dead: list[dict]) -> tuple[list[int], list[dict], list[dict]]:
    """(0-based line indices to delete, rows pruned here, dead rows this cannot prune).

    Only a row whose LINK is dead is prunable, and only where that row physically lives
    in the file being rewritten. Two deliberate refusals:

    - an unlinked orphan row is never pruned: an inline-only record holds its ONLY copy
      in that row, so deleting it destroys the record rather than a duplicate of it;
    - a dead row in an `archive/` sub-index is reported, not pruned: `archive.py` is the
      one archive writer, and a second writer editing its files is how two incompatible
      layouts get born.
    """
    here = [d for d in dead if d["index"] == rel_index and 0 < d["line"] <= len(lines)]
    elsewhere = [d for d in dead if d not in here]
    return sorted(d["line"] - 1 for d in here), here, elsewhere


def _prune_dead_rows(type_: str, root: Path, index_path: Path, lines: list, vocab: list,
                     aliases: tuple, rows: dict, dead: list[dict]) -> tuple[list, list, dict]:
    """Delete this index's dead-linked rows from `lines` (in place) and return
    (pruned, prune_unapplied, the rows AS THEY WILL BE) - so the caller's summary
    recompute follows the pruned buffer rather than the rows it no longer holds. Rows are
    cut last-line-first, so an earlier row's index is never shifted by a later deletion."""
    _cut, here, elsewhere = _plan_prune(
        lines, index_path.relative_to(root).as_posix(), dead)
    pruned: list[dict] = []
    for d in sorted(here, key=lambda x: x["line"], reverse=True):
        pruned.append({"id": d["id"], "file": d["file"], "row": lines[d["line"] - 1]})
        del lines[d["line"] - 1]
    if here:
        rows, _summary = _index_rows_and_summary("\n".join(lines), vocab, aliases)
        _merge_archive_rows(type_, root, rows, vocab, aliases)
    return pruned, elsewhere, rows


def _create_missing_index(repo_root: Path, type_: str, rel: str, dry_run: bool) -> str | None:
    """Create a missing `_index.md` at `rel` from its template - the same
    `write_empty_index` path `artifact.py` uses, so the created index matches the house style
    (headers, zeroed counts). Returns 'created' / 'would-create' / None (no template to seed from).
    Shared by the pipeline (`apply_type`) and meta (`apply_meta`) apply paths. Lazy import of
    `file_finding` avoids a module-load cycle (file_finding imports reconcile)."""
    import file_finding
    from datetime import date as _date
    idx = Path(repo_root) / rel / "_index.md"
    if idx.exists():
        return None
    tmpl = file_finding.index_template_path(type_)
    if not tmpl.exists():
        return None
    if dry_run:
        return "would-create"
    file_finding.write_empty_index(idx, tmpl, _date.today().isoformat())
    return "created"


def _seed_missing_index(root: Path, type_: str, result: dict, dry_run: bool) -> bool:
    """Handle a missing pipeline index for `apply_type`: create it from the template when
    there are census files to seed, recording the outcome on `result`. Returns True to PROCEED (the
    index now exists - fall through to append rows + recompute counts), False to BAIL (nothing to
    seed, no template, or a dry-run that only reports it would create). Kept out of `apply_type` so
    that function stays under the cognitive-complexity guard."""
    if not file_census(type_, root):
        return False
    made = _create_missing_index(root, type_, sdlc_md.ARTIFACT_TYPES[type_][0], dry_run)
    if made == "would-create":
        result["would_create_index"] = True
        return False
    if made != "created":
        return False
    result["created_index"] = True
    return True


def _rewrite_archived_rows(root: Path, type_: str, fixes: dict, live_ids, vocab: list,
                           aliases: tuple, dry_run: bool) -> set:
    """Rewrite the Status cell of each fixed row the census reads from an `archive/` sub-index.
    Returns the norm-ids whose archived row was rewritten (or would be, on a dry run).

    The census (`_merge_archive_rows`) reads an archived row only for an id with NO live row,
    and from the first sub-index in sorted order that holds it; this writes exactly that row and
    no other. A live row always wins, even one the live writer could not place: rewriting the
    archive beneath it would change a row the census never reads and still leave the drift.
    Only the Status cell changes - rows are never added, moved or removed, so the layout stays
    the one `archive.py` wrote; a hand-aligned table is re-padded around the new value, and
    the file keeps or lacks its final newline as it did. A header-less archived row cannot be
    pinned, so it stays unapplied and is reported, never claimed."""
    archive_dir = root / sdlc_md.ARTIFACT_TYPES[type_][0] / "archive"
    wanted = {k: v for k, v in fixes.items() if k not in live_ids}
    if not wanted or not archive_dir.is_dir():
        return set()
    applied: set = set()
    seen: set = set()
    for af in sorted(archive_dir.rglob("*.md")):
        original = sdlc_md.read_text_safe(af)
        arows, _ = _index_rows_and_summary(original, vocab, aliases)
        here = {k: wanted[k] for k in arows if k in wanted and k not in seen}
        seen.update(arows)
        if not here:
            continue
        lines = original.splitlines()
        _counts, done = _rewrite_index_lines(lines, here, {}, vocab, aliases, summaries=False)
        if not done:
            continue
        applied |= done
        if not dry_run:
            text = "\n".join(lines) + ("\n" if original.endswith("\n") else "")
            sdlc_md.atomic_write(af, sdlc_md.align_padded_tables(text, original))
    return applied


def apply_type(type_: str, repo_root: Path, dry_run: bool = False,
               prune_orphans: bool = False) -> dict:
    """Apply the mechanical index fixes for one type: rewrite each drifted data
    row's Status cell to the file's canonical status, APPEND a row for each
    census file the index is missing (header-driven, matching the table's own
    column order), then recompute the summary counts (from the same parse_index
    authority `detect` uses). Idempotent; cells are re-escaped on write.
    Orphan-row and missing-index stay report-only - removing history is a
    judgement call, never mechanical.

    `prune_orphans` (opt-in, never the default) additionally DELETES rows whose linked
    artefact file is gone (`dead-row-link`). It is off by default because a missing file
    is not proof of a deletion: a bad checkout, an in-flight rename, or a file not yet
    staged all look identical from here, and a silent prune would destroy the row that is
    the artefact's last trace. `detect` always reports the phantom; removing it is the
    operator's call, and each removed row is echoed verbatim as it goes.

    `changes`/`appended` list only the edits that actually landed in the buffer. A
    planned fix the writer could not persist (an off-schema/header-less row or a
    data table with no pinnable ID header) is reported in `unapplied`/
    `missing_unapplied`, never as a change - the tool must not announce an edit it
    did not make. Returns {changes, unapplied, appended, missing_unapplied,
    summary_missing, counts_updated}.
    """
    root = Path(repo_root)
    vocab = sdlc_md.status_vocab(type_, repo_root)
    index_path = root / sdlc_md.ARTIFACT_TYPES[type_][0] / "_index.md"
    result: dict = {"changes": [], "unapplied": [], "counts_updated": False,
                    "appended": [], "missing_unapplied": [], "stamped": None}
    # CR0277: a missing index is now a MECHANICAL fix - `_seed_missing_index` creates it from the
    # template (recording the outcome on `result`); we bail only when it cannot/should not seed,
    # else fall through so the census rows are appended and counts recomputed.
    if not index_path.exists() and not _seed_missing_index(root, type_, result, dry_run):
        return result
    index = parse_index(type_, root)
    diagnosis = index.get("degenerate")
    if diagnosis:
        # apply cannot rewrite status cells it cannot pin, and recomputing the
        # summary against all-Unknown rows would report a sync it did not
        # achieve - refuse loudly and hand back the structural remedy instead
        result["refused"] = diagnosis
        return result
    rows = index["rows"]
    census = file_census(type_, root)
    fixes, planned = _plan_status_fixes(rows, census, vocab)

    original = index_path.read_text(encoding="utf-8")
    lines = original.splitlines()
    aliases = tuple(conventions.status_aliases(root))

    # Phantom rows (opt-in only): delete the rows whose linked file is gone, then re-read
    # the surviving rows so the recomputed summary counts follow the buffer as it will be.
    # `dead_rows` is reported whether or not the operator asked to prune: an index still
    # advertising an artefact that is not there must never leave apply silent ("changed 0
    # row(s)" over a phantom is how BG0135 survived every guard in the gate).
    result["dead_rows"] = _dead_row_links(type_, root)
    result["pruned"], result["prune_unapplied"] = [], []
    if prune_orphans:
        result["pruned"], result["prune_unapplied"], rows = _prune_dead_rows(
            type_, root, index_path, lines, vocab, aliases, rows, result["dead_rows"])

    # Missing rows: append mechanically when (and only when) the data table can
    # be pinned by its own ID-column header - the row is built in the table's
    # column order, so a house layout is honoured, never guessed at.
    hdr, to_append, result["missing_unapplied"] = _plan_missing_appends(lines, census, rows)

    # Model the corrected rows (status fixes + appends) so the count recompute
    # matches what the buffer will actually hold.
    counts = _model_corrected_counts(rows, fixes, to_append, vocab)

    result["counts_updated"], applied = _rewrite_index_lines(
        lines, fixes, counts, vocab, aliases)
    # A fix whose row the census reads from an archive sub-index is written THERE; left to the
    # live pass alone, every transition of an archived unit made drift only a hand edit cleared.
    live_ids = _index_rows_and_summary(original, vocab, aliases)[0].keys()
    applied |= _rewrite_archived_rows(root, type_, fixes, live_ids, vocab, aliases, dry_run)
    if to_append:
        result["appended"] = _insert_missing_data_rows(
            lines, hdr, to_append, type_, root, aliases)
        result["counts_updated"] = True
    inserted, unplaceable = _insert_missing_summary_rows(lines, counts, vocab, aliases)
    if inserted:
        result["counts_updated"] = True
    result["summary_missing"] = unplaceable
    # Last, and against the buffer as it will be written: a row appended above dates the index
    # today, so the freshness stamp must be read after the rows settle, not before.
    result["stamped"] = _freshen_stamp(lines)
    # Partition the planned status fixes by what the writer actually rewrote, so a row it
    # declined to touch is surfaced as unapplied rather than fabricated as a clean flip.
    for ch in planned:
        (result["changes"] if _norm_id(ch["id"]) in applied else result["unapplied"]).append(ch)
    if (result["changes"] or result["counts_updated"] or result["pruned"]
            or result["stamped"]) and not dry_run:
        text = "\n".join(lines) + ("\n" if original.endswith("\n") else "")
        # A row rewritten or appended above is written compact; the aligned-style table it
        # sits in is re-aligned around it, or the index fails markdownlint MD060. Tables this
        # write did not touch are left byte for byte.
        sdlc_md.atomic_write(index_path, sdlc_md.align_padded_tables(text, original))
    # ... then the file-owned CELLS, from the same authority `detect` counts. Run after the
    # write above because it re-reads the index: a row this pass appended must have its cells
    # projected too, or `apply` would leave behind exactly the drift `detect` had just
    # reported. Folded in here rather than left in the standalone `fields` verb, which apply
    # never called - so `apply` could report success over an index it had not finished
    # deriving, and the next `detect` would disagree with it.
    result["fields"] = project_fields(repo_root, type_, dry_run=dry_run)["drift"]
    result["epic_view"] = project_epic_view(root, type_, dry_run=dry_run)
    return result


#: The story index's per-epic view, and the header its tables carry.
_EPIC_VIEW_HEADING = "## Stories by Epic"
_EPIC_VIEW_HEADER = ["ID", "Title", "Status", "Points", "Owner"]


# An epic id as a story's Epic field may spell it: `LINK_ID_SEARCH_RE` narrowed to the EP prefix,
# so the dashless v3 form `artifact.py new --epic` accepts is read beside both canonical forms.
_EPIC_FIELD_ID_RE = re.compile(
    sdlc_md.LINK_ID_SEARCH_RE.pattern.replace("(?:EP|US|PL|BG|TS|WF|SC|RFC|CR|IS)", "(?:EP)", 1),
    sdlc_md.LINK_ID_SEARCH_RE.flags)

def project_epic_view(repo_root: Path | str, type_: str = "story",
                      dry_run: bool = False) -> dict:
    """Derive the story index's `## Stories by Epic` view from the story files: one
    `### [<epic>: <title>](...)` table per epic, a row for each story under it. Returns the
    `{"rows": [story ids whose row the view gained or changed], "rewrote": True}` when the
    view was (or would be) rewritten, and `{}` when it already reads so or is not one this
    writes. A rewrite that only moved the layout carries no rows and still says it rewrote.

    Only the story index has the view. Only a view made of headings and tables in the shipped
    columns is rewritten: a section carrying any other line, or a table of other columns, is a
    project's own layout and is left as written; an index with no such section is not given
    one. Its own writer, beside `project_fields`: the derived-index lane does not
    judge this view, so an index laid out before it existed is not newly reported."""
    if type_ != "story":
        return {}
    root = Path(repo_root)
    index_path = root / sdlc_md.ARTIFACT_TYPES["story"][0] / "_index.md"
    original = sdlc_md.read_text_safe(index_path)
    if not original:
        return {}
    lines = original.splitlines()
    try:
        start = lines.index(_EPIC_VIEW_HEADING)
    except ValueError:
        return {}
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    body = lines[start + 1:end]
    if any(ln.strip() and not ln.lstrip().startswith(("|", "### ")) for ln in body):
        return {}
    headers = [sdlc_md.table_cells(body[i]) for i in range(len(body) - 1)
               if body[i].lstrip().startswith("|") and set(body[i + 1].replace("|", "").split())
               <= {"---"} and body[i + 1].strip()]
    if any(h != _EPIC_VIEW_HEADER for h in headers):
        return {}
    by_epic: dict[str, list[str]] = {}
    written: list[str] = []
    aliases = conventions.status_aliases(root)
    for path in sorted(sdlc_md.artifact_files("story", root)):
        rec = sdlc_md.extract_record_id(path.stem)
        if not rec:
            continue
        text = sdlc_md.read_text_safe(path)
        fv = _file_field_values(text)
        title = _h1_title(text, rec)    # `join_row` escapes a cell's pipes; never twice
        # Read in upper case, so a lowercase spelling of either era is the epic it names, and with
        # the normalised v3 form beside the dashed one, as the epic's own story census reads it.
        em = _EPIC_FIELD_ID_RE.search(str(fv.get("epic") or "").upper())
        epic = sdlc_md.norm_id(em.group(0)) if em else "No epic"
        row = sdlc_md.row_from_header(
            _EPIC_VIEW_HEADER, f"[{rec}]({path.name})", title, fv.get("status") or "--",
            {"points": fv.get("points") or "--"}, derived={"Owner": fv.get("owner") or "--"},
            status_aliases=aliases)
        by_epic.setdefault(epic, []).append(row)
        if row not in body:                 # only a row the view did not already hold
            written.append(rec)
    out: list[str] = []
    for epic in sorted(by_epic):
        hit = sdlc_md.find_by_id(root, epic) if epic != "No epic" else None
        if hit:
            efile = Path(hit[0])
            shown = sdlc_md.extract_record_id(efile.stem) or epic
            etitle = _h1_title(sdlc_md.read_text_safe(efile), shown)
            out.append(f"### [{shown}: {etitle}](../epics/{efile.name})")
        else:
            out.append(f"### {epic}")
        out += ["", "| " + " | ".join(_EPIC_VIEW_HEADER) + " |",
                "|" + " --- |" * len(_EPIC_VIEW_HEADER), *by_epic[epic], ""]
    new = [*lines[:start + 1], "", *out] if out else [*lines[:start + 1], "", *body_tables(body)]
    new += lines[end:]
    if new == lines:
        return {}
    if not dry_run:
        sdlc_md.atomic_write(index_path, "\n".join(new) + ("\n" if original.endswith("\n")
                                                           else ""))
    return {"rows": written, "rewrote": True}


def _h1_title(text: str, rid: str) -> str:
    """An artefact's H1 with its own `<id>: ` prefix removed, in either id schema, or `rid`."""
    m = re.search(r"^#\s+(.+?)\s*$", text or "", re.M)
    head = m.group(1) if m else ""
    lead, sep, rest = head.partition(": ")
    if sep and sdlc_md.norm_id(lead) == sdlc_md.norm_id(rid):
        head = rest
    return head.strip() or rid


def body_tables(body: list[str]) -> list[str]:
    """A view with no story to show keeps what it held, its surrounding blank lines trimmed."""
    while body and not body[0].strip():
        body = body[1:]
    return body


#: Every key `apply_type` sets when the index is not a fixed point of `apply` - i.e. every way
#: the derived-index contract can be broken. Held against `apply_type`'s own result shape by a
#: test, so a new mutating key cannot be added there and forgotten here: that omission is
#: exactly BG0397, where `fields` joined the report and this lane went on reading four keys.
ROW_MUTATING_KEYS = ("changes", "appended", "counts_updated", "fields", "pruned")


def index_derived_issues(repo_root: Path | str, types=None) -> list[str]:
    """Types whose `_index.md` is NOT a fixed point of `apply` - a hand edit or drift the
    derived-index contract forbids (the index is output of the census, never an input).
    Empty list = every index is reproduced by the tool. Uses a dry-run apply, so it reads
    only; a caller (the `index-derived` gate check) turns a non-empty result into a failure."""
    root = Path(repo_root)
    out: list[str] = []
    for t in (types or DEFAULT_TYPES):
        res = apply_type(t, root, dry_run=True)
        if res.get("refused"):
            out.append(f"{t}: index structurally broken - {res['refused']}")
            continue
        # DERIVED from what `apply_type` reports it would change, not from a second list of
        # the kinds someone remembered. `fields` was added to that report and never added
        # here, so 109 stale index cells sat under a green `index-derived` lane - the lane
        # asserting the index IS derived was the one that could not see the newest way it
        # stops being derived.
        moved = [k for k in ROW_MUTATING_KEYS if res.get(k)]
        if moved:
            n = sum(len(res[k]) if isinstance(res[k], list) else 1 for k in moved)
            out.append(f"{t}: index not derived-consistent (apply would change {n} "
                       f"row(s)/cell(s)/counts: {', '.join(moved)}) - regenerate with "
                       f"`reconcile apply`, do not hand-edit")
        elif res.get("stamped"):
            out.append(f"{t}: index Last Updated stamp is behind its own newest row "
                       f"(apply would restamp it {res['stamped']}) - regenerate with "
                       f"`reconcile apply`, do not hand-edit")
    return out


# --- Settle: the mechanical drift a commit fixes rather than refuses -----------------
#: The index drift kinds `apply_type` writes for a pipeline type: rows, counts, cells and stamp.
#: Scoped to DEFAULT_TYPES on purpose - the meta indexes (retros, reviews, handoffs) report
#: `missing-row` too, and `settle` does not write them, so theirs still blocks.
SETTLED_INDEX_KINDS = ("status-mismatch", "missing-row", "count-mismatch", "index-field",
                       "stale-index-stamp")


def settled_items(repo_root: Path | str, drift: list[dict]) -> list[dict]:
    """The items of `drift` that `settle` would actually apply - the ones a gate may report
    without counting, because a commit fixes them rather than a person.

    DERIVED from the writers' own dry runs, never from the kind alone: an index row `apply_type`
    reports it cannot write (`unapplied`, `missing_unapplied`, an unplaceable summary row, a
    structurally broken index) is not settled, and nor is an epic whose derived move
    `transition` would refuse. Claiming otherwise would tell the committer a fix is coming that
    never lands. Every other kind, and every other type, is left out.
    """
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root)
    plans: dict[str, dict] = {}
    out: list[dict] = []
    for d in drift:
        kind, type_ = d.get("kind"), d.get("type")
        if kind == "epic-status-stale" and d.get("target"):
            try:
                transition.transition(root, d["id"], d["target"], dry_run=True)
            except Exception:  # noqa: BLE001 - any refusal or fault means it will not land
                continue
            out.append(d)
            continue
        if kind not in SETTLED_INDEX_KINDS or type_ not in DEFAULT_TYPES:
            continue
        if type_ not in plans:
            plans[type_] = apply_type(type_, root, dry_run=True)
        res = plans[type_]
        blocked = {_norm_id(u["id"]) for u in res.get("unapplied", [])} | {
            _norm_id(str(a)) for a in res.get("missing_unapplied", [])}
        if res.get("refused"):
            continue
        if kind == "count-mismatch" and (blocked or res.get("summary_missing")):
            continue
        if d.get("id") and _norm_id(str(d["id"])) in blocked:
            continue
        out.append(d)
    return out


def _git(top: Path, *args: str) -> str:
    """Run git in `top` through the caller's environment, on purpose: inside a commit hook,
    `GIT_INDEX_FILE` names the index being committed, and that is the one to read and stage."""
    proc = subprocess.run(["git", "-C", str(top), "-c", "core.quotepath=false", *args],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed in {top}: {proc.stderr.strip()}")
    return proc.stdout


def _temporary_index(top: Path) -> str | None:
    """Why staging here would be lost, or None when it is safe.

    `git commit -- <paths>` (`--only`) runs the hook against a TEMPORARY index holding just
    those paths; anything staged into it is committed, but the repository's own index keeps
    the old bytes, so the next plain commit silently reverts it. A plain commit reads the
    repository's index, and `-a`/`-i` its lock, which becomes that index - both safe.
    """
    named = os.environ.get("GIT_INDEX_FILE")
    if not named:
        return None
    own = Path(_git(top, "rev-parse", "--absolute-git-dir").strip()) / "index"
    path = Path(named) if Path(named).is_absolute() else top / named
    if path.resolve() in (own.resolve(), Path(str(own) + ".lock").resolve()):
        return None
    return (f"this commit names its paths (`git commit -- <paths>`), so git is committing from "
            f"a temporary index ({path.name}) and anything staged into it would be reverted by "
            f"the next commit - nothing was settled. Commit the settled files normally: run "
            f"`reconcile.py settle`, then `git commit` without paths")


def _unstaged(top: Path) -> dict[str, str]:
    """Every path (relative to the work tree `top`) whose working-tree bytes differ from the
    index - modified or untracked - mapped to a hash of those bytes."""
    stdout = _git(top, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    fields = stdout.split("\0")
    out: dict[str, str] = {}
    i = 0
    while i < len(fields):
        entry = fields[i]
        i += 1
        if len(entry) < 4:
            continue
        code, rel = entry[:2], entry[3:]
        if code[0] in ("R", "C"):
            i += 1        # a rename/copy entry is followed by its source path
        if code[1] == " ":
            continue      # staged, and the working tree matches what is staged
        try:
            out[rel] = hashlib.sha1((top / rel).read_bytes(),
                                   usedforsecurity=False).hexdigest()   # change detection only
        except OSError:
            out[rel] = "gone"
    return out


def _derivation_inputs(root: Path, artifact_id: str) -> list[Path]:
    """The files a derived close of `artifact_id` is read from: its own, an epic's breakdown
    units, a request's children, and theirs in turn."""
    seen: set[str] = set()
    queue, files = [artifact_id], []
    while queue:
        aid = queue.pop()
        hit = sdlc_md.find_by_id(root, aid)
        if not hit or _norm_id(aid) in seen:
            continue
        seen.add(_norm_id(aid))
        files.append(Path(hit[0]))
        if hit[1] == "epic":
            queue += declared_breakdown_ids(sdlc_md.read_text_safe(hit[0]))
        elif hit[1] in sdlc_md.DISCOVERY_TYPES:
            queue += [child for child, _type in sdlc_md.children_of(root, aid)]
    return files


def close_derived(repo_root: Path | str, held: set[str], top: Path,
                  after: str | None = None) -> tuple[list, list]:
    """Close each epic `epic_status_stale_drift` reports and, where the project enforces two
    backlogs, each request `derivable_request_drift` reports, through `transition.transition`,
    and go round again while a close earns another. `after`, given, keeps to what that unit's
    close finishes: an epic or request with it, or with one closed here, among its children.
    One read from a path in `held` (relative to `top`) is not closed, so no commit carries a
    close derived from work it does not hold. Returns ([(id, from, to)], [(id, reason)])."""
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root).resolve()
    chain = None if after is None else {_norm_id(after)}
    closed: list[tuple[str, str, str]] = []
    refused: list[tuple[str, str]] = []
    tried: set[str] = set()
    progressed = True
    while progressed:
        progressed = False
        found = []
        for d in epic_status_stale_drift(root):
            hit = sdlc_md.find_by_id(root, d["id"])
            found.append((d, d["target"], declared_breakdown_ids(
                sdlc_md.read_text_safe(hit[0]) if hit else "")))
        if sdlc_md.two_backlog_enforced(root):
            found += [(d, sdlc_md.default_terminal_status(d["type"]),
                       [child for child, _type in sdlc_md.children_of(root, d["id"])])
                      for d in derivable_request_drift(root, explain=False)]
        for d, target, children in found:
            key = _norm_id(d["id"])
            if key in tried or (chain is not None
                                and not chain & {_norm_id(c) for c in children}):
                continue
            tried.add(key)
            dirty = sorted({p.resolve().relative_to(top).as_posix()
                            for p in _derivation_inputs(root, d["id"])} & set(held))
            if dirty:
                refused.append((d["id"], f"it derives from unstaged edits in "
                                         f"{', '.join(dirty)} - stage them first"))
                continue
            try:
                transition.transition(root, d["id"], target)
            except Exception as exc:  # noqa: BLE001 - one artefact's fault must not stop the rest
                refused.append((d["id"], (str(exc).strip() or type(exc).__name__)
                                .splitlines()[0]))
                continue
            closed.append((d["id"], d["file_status"], target))
            progressed = True
            if chain is not None:
                chain.add(key)
    return closed, refused


def settle(repo_root: Path | str) -> dict:
    """Apply the drift `settled_items` names and restage exactly the files the fix wrote.

    Two writers, each the one that already owns the change: `transition.transition` closes every
    epic and request `close_derived` finds and starts every epic `epic_partial_delivery_drift`
    reports, each to its DERIVED status and through its own gates; then `apply_type`
    regenerates every pipeline index. A refusal or a fault on one epic or one index is recorded
    and the rest still run; nothing is forced.

    The fix reads the WORKING TREE, so the author's unstaged work must not reach the commit
    through it, directly or derived. A written file is restaged only when it had no unstaged
    edits of its own, and an index only when nothing else in its directory had any either (its
    rows derive from those files); anything else is left in the working tree and named. An epic
    or request whose own file, or any it derives from, carries unstaged edits is not closed. That is
    why this compares hashes before and after rather than restaging every tracked change. Under
    a temporary index (`_temporary_index`) nothing is written or staged at all.

    Returns {skipped: reason|None, closed: [(id, from, to)], started: [(id, from, to)],
    refused: [(id, reason)], restaged: [path], left: [path], index_refused: [(type, reason)]}.
    """
    import transition  # noqa: PLC0415 - lazy: transition imports reconcile at module level
    root = Path(repo_root).resolve()
    # git reports paths from the top of the work tree, which need not be the project root.
    top = Path(_git(root, "rev-parse", "--show-toplevel").strip()).resolve()
    out: dict = {"skipped": _temporary_index(top), "closed": [], "started": [], "refused": [],
                 "restaged": [], "left": [], "index_refused": []}
    if out["skipped"]:
        return out
    before = _unstaged(top)
    out["closed"], out["refused"] = close_derived(root, set(before), top)
    stale = []
    with sdlc_md.corpus_cache():
        for d in epic_partial_delivery_drift(root):
            hit = sdlc_md.find_by_id(root, d["id"])
            dirty = sorted({p.resolve().relative_to(top).as_posix()
                            for p in (_derivation_inputs(root, d["id"]) if hit else [])}
                           & set(before))
            if dirty:
                out["refused"].append((d["id"], f"it derives from unstaged edits in "
                                                f"{', '.join(dirty)} - stage them first"))
            else:
                stale.append(d)
    for d in stale:
        try:
            transition.transition(root, d["id"], d["target"])
            out["started"].append((d["id"], d["file_status"], d["target"]))
        except Exception as exc:  # noqa: BLE001 - one epic's fault must not stop the rest
            out["refused"].append((d["id"], (str(exc).strip() or type(exc).__name__)
                                   .splitlines()[0]))
    for type_ in DEFAULT_TYPES:
        try:
            res = apply_type(type_, root)
        except Exception as exc:  # noqa: BLE001 - one index's fault must not stop the rest
            res = {"refused": f"{type(exc).__name__}: {exc}"}
        if res.get("refused"):
            out["index_refused"].append((type_, res["refused"]))
    after = _unstaged(top)
    written = sorted(p for p, h in after.items() if before.get(p) != h)
    dirty_dirs = {p.rsplit("/", 1)[0] for p in before if "/" in p}

    def _carries_unstaged(p: str) -> bool:
        return p in before or (p.endswith("/_index.md") and p.rsplit("/", 1)[0] in dirty_dirs)
    out["left"] = [p for p in written if _carries_unstaged(p)]
    out["restaged"] = [p for p in written if not _carries_unstaged(p)]
    if out["restaged"]:
        _git(top, "add", "--", *out["restaged"])
    return out


def cmd_settle(args: argparse.Namespace) -> int:
    """Fix the mechanical drift and restage it; name everything it could not settle. Exit 0
    whatever it left: this verb replaces a refusal, so it never becomes one."""
    try:
        res = settle(Path(args.root).resolve())
    except (RuntimeError, OSError) as exc:
        print(f"settle: could not run ({exc})", file=sys.stderr)
        return 2
    if res["skipped"]:
        print(f"skipped: {res['skipped']}")
        return 0
    for eid, frm, to in res["closed"]:
        hit = sdlc_md.find_by_id(Path(args.root).resolve(), eid)
        why = ("every breakdown unit is terminal" if hit and hit[1] == "epic"
               else "every child it produced is resolved")
        print(f"settled {eid}: {frm} -> {to} ({why})")
    for eid, frm, to in res["started"]:
        print(f"settled {eid}: {frm} -> {to} (a breakdown unit is delivered or under way)")
    for path in res["restaged"]:
        print(f"restaged {path}")
    for path in res["left"]:
        print(f"left {path}: it, or an artefact it derives from, carries unstaged edits, so the "
              f"fix is in the working tree and NOT staged - review it and stage it yourself "
              f"(git add -p {path})")
    for eid, reason in res["refused"]:
        print(f"left {eid}: its derived move was refused - {reason}")
    for type_, reason in res["index_refused"]:
        print(f"left the {type_} index: {reason}")
    return 0


# --- File-owned index-cell projection ----------------------------------------
# The index displays per-row fields the FILE owns - Title and Points. `detect`/`apply`
# above sync only Status + counts, so these drift and must be hand-copied (the audited
# story-points read-back). Project them from the file too, so the index is fully derived
#. Persona is deferred: it has no single canonical field in a story (it lives in
# prose), so projecting it would risk the value-clobber class.
_POINTS_RE = re.compile(r"\*\*(?:Story )?Points:\*\*\s*([0-9]+)", re.IGNORECASE)
_TITLE_RE = re.compile(r"^#\s+(\S+?):\s*(.+?)\s*$", re.MULTILINE)
_PERSONA_RE = re.compile(r"^>?\s*\*\*Persona:\*\*\s*(.+?)\s*$", re.MULTILINE)  # canonical field


#: Index columns this pass must NOT write. Two reasons, both about ownership rather than taste.
#: `stories` / `deps` / `linked epics` / `spawned crs` are projections of OTHER artefacts, and
#: `updated` is the index's own bookkeeping - a same-named field appearing in an artefact must
#: not overwrite a correct derived value. `status` has a DEDICATED writer (`apply_type`) that
#: knows what this pass cannot: emphasis to preserve (`**Complete**`), the status vocabulary,
#: a headerless block, and when to decline rather than relocate a status into a title. Two
#: writers for one cell would diverge, and the blunter one would win by running second.
#: They are excluded by name because a same-named field could otherwise appear in an artefact
#: and be projected over a correct derived value. Everything else is decided by whether the
#: artefact carries a field of that column's name - the ROW SCHEMA drives the sync, so a column
#: added to a type is covered without an edit here.
_INDEX_OWNED_COLUMNS = frozenset({
    # Projections of OTHER artefacts. The PLURAL forms were listed and the SINGULAR ones were
    # not, which is the enumeration defect this module keeps re-filing: `epic` and `story` are
    # relationship cells exactly as `stories` and `linked epics` are, and a bug's template
    # carries `> **Epic:** --` as a placeholder. The pass read that stub as authority and wrote
    # `--` over a populated cross-link, reporting `index synced=True`. A relationship is not a
    # file-owned scalar, whichever grammatical number the column heading uses.
    "stories", "deps", "linked epics", "spawned crs",
    "epic", "story", "parent", "rfc", "cr", "delivers", "depends on", "blocked by",
    # The index's own bookkeeping.
    "updated",
    # `status` has a DEDICATED writer (`apply_type`) that knows what this pass cannot: emphasis
    # to preserve (`**Complete**`), the status vocabulary, a headerless block, and when to
    # decline rather than relocate a status into a title. Two writers for one cell diverge, and
    # the blunter one wins by running second. Widened below to the project's declared aliases.
    "status"})


#: Values that are an ABSENCE, not a value. A placeholder must never overwrite a populated cell:
#: an artefact that has not been wired to its epic says so with `--`, and treating that as the
#: truth destroys the wiring the index already recorded.
_PLACEHOLDER_VALUES = frozenset({"--", "-", "tbd", "n/a", "none", ""})


def _owned_columns(repo_root: Path | str) -> frozenset:
    """`_INDEX_OWNED_COLUMNS` widened by the project's declared status-column aliases.

    The exclusion was the literal string `status`, so a project declaring
    `conventions.status_column: [State]` got two writers on one cell - the dedicated status
    writer and this blunt one, with the blunt one running second."""
    try:
        from lib import conventions  # noqa: PLC0415
        aliases = {str(c).strip().lower() for c in conventions.status_aliases(repo_root) or ()}
    except Exception as exc:  # noqa: BLE001 - a conventions read must never break a sync
        sdlc_md.debug("reconcile._owned_columns", exc)
        aliases = set()
    return _INDEX_OWNED_COLUMNS | {a for a in aliases if a}


def _metadata_head(text: str) -> str:
    """The artefact's leading metadata block: the `>`-quoted run before the first `##` heading.

    Everything a writer may project comes from there. Prose below it - a quoted example, an
    archived block, a code fence - is content, and reading it as declaration is how a body
    sentence ends up in an index cell."""
    out: list[str] = []
    for line in (text or "").splitlines():
        if line.startswith("## "):
            break
        out.append(line)
    return "\n".join(out)


def _file_field_values(text: str) -> dict:
    """Every index-projectable value the artefact carries, keyed by lowercased field name.

    Read from the artefact's OWN fields rather than a hand-picked list of three. The
    enumerated version synced title, points and persona and nothing else, so a bug's Severity,
    an RFC's Status and a CR's Priority could each disagree with their index row while
    `detect` reported zero drift - and `status.py` reads the index, so every backlog figure
    taken while that was true was wrong."""
    # The LEADING metadata block only: the run of `> **Field:** value` lines under the H1. An
    # unbounded scan reads a quoted `> **State:** archived` out of a body blockquote and writes
    # it into the index as though the artefact had declared it. Read by `sdlc_md`'s own field
    # reader, so a `·`-joined line gives each field its own value, the one `extract_field` reads.
    out: dict = dict(sdlc_md.metadata_fields(_metadata_head(text)))
    t = next((m for m in _TITLE_RE.finditer(text)
              if sdlc_md.ANY_ID_SEARCH_RE.fullmatch(m.group(1))), None)
    out["title"] = t.group(2).strip() if t else None
    p = _POINTS_RE.search(text)            # `Story Points` and `Points` are one column
    if p:
        out["points"] = p.group(1)
    pe = _PERSONA_RE.search(text)
    # The header's own Persona first: the line pattern reads a joined line to its end.
    out["persona"] = out.get("persona") or (pe.group(1).strip() if pe else None)
    return out


def project_fields(repo_root: Path | str, type_: str = "story", dry_run: bool = True) -> dict:
    """Sync the index's file-owned cells (Title, Points, Persona) from the backing files.

    Detect-or-apply by the same discipline as status. A field absent in the file leaves the
    cell untouched (never blank a value an operator set). Columns are located by the
    data-table header, so an off-schema layout is skipped, not clobbered. Returns
    {drift: [{id, field, index, file}], applied: n}."""
    root = Path(repo_root)
    index_path = root / sdlc_md.ARTIFACT_TYPES[type_][0] / "_index.md"
    if not index_path.exists():
        return {"drift": [], "applied": 0}
    fvals: dict = {}
    for path in sdlc_md.artifact_files(type_, root):
        rec = sdlc_md.extract_record_id(path.stem)
        if rec:
            fvals[_norm_id(rec)] = _file_field_values(sdlc_md.read_text_safe(path))
    original = index_path.read_text(encoding="utf-8")
    lines = original.splitlines()
    aliases = conventions.status_aliases(root)
    cols: dict = {}
    title_col = None
    ncols = 0
    drift: list = []
    changed = False
    for i, line in enumerate(lines):
        cells = _table_cells(line)
        if not cells:
            continue
        lowered = [c.strip().lower() for c in cells]
        # Re-pin at ANY header carrying an ID column. The old condition also demanded Title or
        # Points, so a second block headed `| ID | Status | Severity |` did not re-pin and kept
        # the FIRST block's positions - writing a title into that block's Status cell. Harmless
        # while only three cells were projected and nothing ran this pass on apply; corruption
        # once every column is projected and apply does.
        if "id" in lowered:  # re-pin per header
            # EVERY column the row carries, not three named ones. The header IS the schema, so
            # a column added to a type is projected without an edit here - the enumerated list
            # is the defect this repo keeps re-filing (LL0013).
            owned = _owned_columns(repo_root)
            # The column a status alias claims holds the status, so no field projects into it.
            claimed = sdlc_md.status_alias_column(lowered, aliases)
            cols = {n: i for i, n in enumerate(lowered)
                    if n and n not in owned and i != claimed}
            ncols = len(cells)
            title_col = sdlc_md.title_column(lowered, aliases)
            continue
        if "id" not in cols or cols["id"] >= len(cells):
            continue
        # An OFF-SCHEMA row - more or fewer cells than its header - is skipped whole, never
        # written into. Column positions only mean anything in a row the header describes;
        # projecting by index into a ragged one rewrites whichever cell happens to sit there,
        # which is the value-clobber class this module refuses everywhere else. Widening the
        # sync from three named cells to the whole schema is exactly what made this reachable:
        # with only title/points/persona projected, a four-cell row under a three-column
        # header was mostly harmless; with every column projected it is corruption.
        if len(cells) != ncols:
            continue
        m = sdlc_md.ID_SEARCH_RE.search(cells[cols["id"]])
        if not m:
            continue
        fv = fvals.get(_norm_id(m.group(0)))
        if not fv:
            continue
        row_changed = False
        for field in [c for c in cols if c != "id"]:
            # The header's one title column (`Spec` on a test-spec index when it has no
            # `Title`) reads the file's title when the file has no field of that name. No other
            # column does, so a Sprint or Description beside a Title column is left alone.
            src = field if fv.get(field) is not None else (
                "title" if cols[field] == title_col else field)
            if field in cols and cols[field] < len(cells) and fv.get(src) is not None:
                cur = cells[cols[field]].strip()
                new = str(fv[src]).strip()
                # A PLACEHOLDER never overwrites a populated cell: `--` means "not wired yet",
                # not "wired to nothing", and writing it destroys what the index recorded.
                if new.lower() in _PLACEHOLDER_VALUES and cur:
                    continue
                # A cell already LINKING the value it derives from is in agreement:
                # `[US0345](../stories/US0345-x.md)` and `US0345` say the same thing, and
                # rewriting the first to the second strips a working link every time it runs.
                # A cell holding the value and then the rest of its `·` line is no link: it is
                # the run an end-of-line reader wrote, and is drift.
                if (new and re.search(rf"(?<![A-Za-z0-9]){re.escape(new)}(?![A-Za-z0-9])", cur)
                        and not sdlc_md.is_swallowed_run(cur, new)):
                    continue
                if cur != fv[src]:
                    drift.append({"id": m.group(0), "field": field, "index": cur, "file": fv[src]})
                    cells[cols[field]] = fv[src]
                    row_changed = True
        if row_changed:
            lines[i] = _join_row(cells)
            changed = True
    if changed and not dry_run:
        sdlc_md.atomic_write(index_path,
                             "\n".join(lines) + ("\n" if original.endswith("\n") else ""))
    return {"drift": drift, "applied": len(drift) if (changed and not dry_run) else 0}


# A row's self-link target, captured so a retitle can swap the filename slug in place:
# `[ID](ID-old-slug.md)` becomes `[ID](ID-new-slug.md)`. Anchors are not carried by
# index-row links, so a bare `.md)` boundary is enough.
_RETITLE_LINK_RE = re.compile(r"(\]\()([^)\s]+\.md)(\))")


def retitle_index_row(repo_root: Path | str, type_: str, file_id: str, new_slug: str,
                      new_title: str, dry_run: bool = False) -> bool:
    """Rewrite the index rows for `file_id`: the self-link target's filename to
    `{file_id}-{new_slug}.md`, and the title cell (the one `sdlc_md.title_column` picks: `Title`,
    else the leftmost of its aliases such as `Spec`) to `new_title`. Every data table that
    carries the row is rewritten (a multi-view index lists an id once per view).

    The one index-side writer a deterministic retitle uses - reconcile already owns the
    index, so the title's third surface (the row) is synced from the same place status and
    counts are, not by a bespoke hand-edit. Columns are located by each table's own header
    (as `project_fields` does), so an off-schema table is skipped rather than clobbered.
    Returns True iff at least one row was found: a caller validates the index surface exists
    with `dry_run=True` (which writes nothing) BEFORE renaming the file, so a missing row
    aborts the retitle before any surface is touched."""
    root = Path(repo_root)
    index_path = root / sdlc_md.type_home(type_)[0] / "_index.md"
    if not index_path.exists():
        return False
    norm = _norm_id(file_id)
    original = index_path.read_text(encoding="utf-8")
    lines = original.splitlines()
    aliases = conventions.status_aliases(root)
    cols: dict = {}
    found = False
    changed = False
    for i, line in enumerate(lines):
        cells = _table_cells(line)
        if not cells:
            continue
        lowered = [c.strip().lower() for c in cells]
        if "id" in lowered:  # header row - re-pin the columns for the table that follows
            cols = {n: lowered.index(n) for n in ("id",) if n in lowered}
            tc = sdlc_md.title_column(lowered, aliases)  # `Spec` on a test-spec index with no `Title`
            if tc is not None:
                cols["title"] = tc
            continue
        if "id" not in cols or cols["id"] >= len(cells):
            continue
        # ANY family. `ID_SEARCH_RE`'s alternation is the pipeline prefixes, so a meta row's
        # id cell never matched and the caller was told there was no row to update.
        m = sdlc_md.ANY_ID_SEARCH_RE.search(cells[cols["id"]])
        if not m or _norm_id(m.group(0)) != norm:
            continue
        found = True
        row_changed = False
        for ci, cell in enumerate(cells):
            def _swap(mm, _norm=norm):
                tgt = mm.group(2)
                # ANY family: the link half fails independently of the title cell, so a
                # rename could leave every other surface correct and only this dangling.
                rec = sdlc_md.any_record_id(Path(tgt).stem)
                if rec and _norm_id(rec) == _norm:
                    prefix = tgt[: len(tgt) - len(Path(tgt).name)]
                    return f"{mm.group(1)}{prefix}{file_id}-{new_slug}.md{mm.group(3)}"
                return mm.group(0)
            new_cell = _RETITLE_LINK_RE.sub(_swap, cell)
            if new_cell != cell:
                cells[ci] = new_cell
                row_changed = True
        if "title" in cols and cols["title"] < len(cells) and cells[cols["title"]] != new_title:
            cells[cols["title"]] = new_title
            row_changed = True
        if row_changed:
            lines[i] = _join_row(cells)
            changed = True
    if changed and not dry_run:
        sdlc_md.atomic_write(index_path,
                             "\n".join(lines) + ("\n" if original.endswith("\n") else ""))
    return found


def cmd_fields(args: argparse.Namespace) -> int:
    """Project file-owned index cells (title/points); --apply writes, default reports."""
    r = project_fields(args.root, args.type, dry_run=not args.apply)
    # BG0088: unapplied drift signals a non-zero exit in EVERY format (detect-consistent);
    # once --apply has written the fixes there is no residual drift, so it exits 0.
    rc = 1 if (r["drift"] and not args.apply) else 0
    if args.format == "json":
        print(json.dumps(r, indent=2))
        return rc
    for d in r["drift"]:
        verb = "set" if args.apply else "WOULD set"
        print(f"{verb} {d['id']} {d['field']}: {d['index']!r} -> {d['file']!r}")
    print(f"fields: {len(r['drift'])} drift{' (applied)' if args.apply else ''}")
    return rc


def cmd_apply(args: argparse.Namespace) -> int:
    """Apply mechanical index fixes (status cells + summary counts); --dry-run reports only.
    `--format json` emits the per-type result structures for a programmatic caller."""
    repo_root = Path(args.root).resolve()
    types = SCOPE_TYPES.get(args.scope, DEFAULT_TYPES) if args.scope else DEFAULT_TYPES
    n = 0
    unapplied = 0
    prune = getattr(args, "prune_orphans", False)
    do_meta = args.scope in (None, "meta")
    do_breakdown = args.scope in (None, "epics")
    # The spawned cell lives on the REQUEST indexes, so it belongs to the request scopes and to
    # the full sweep - not to `epics`, where the rest of the relationship writers sit. Scoped by
    # type as well as gated, so `--scope rfcs` does not quietly rewrite the CR index too.
    spawned_types = [t for t in sdlc_md.DISCOVERY_TYPES
                     if args.scope is None or t in SCOPE_TYPES.get(args.scope, [])]
    do_spawned = bool(spawned_types)
    do_risk = args.scope in (None, "stories")   # gated exactly as the detector is
    if getattr(args, "format", "text") == "json":
        by_type = {t: apply_type(t, repo_root, dry_run=args.dry_run, prune_orphans=prune)
                   for t in types}
        if do_meta:
            by_type["meta"] = apply_meta(repo_root, dry_run=args.dry_run)
        if do_breakdown:
            by_type["breakdown"] = apply_breakdown(repo_root, dry_run=args.dry_run)
            by_type["epic_points"] = apply_epic_points(repo_root, dry_run=args.dry_run)
            by_type["epic_progress"] = apply_epic_partial_delivery(repo_root,
                                                                   dry_run=args.dry_run)
            by_type["linked_epics"] = apply_linked_epics(repo_root, dry_run=args.dry_run)
            by_type["epic_index"] = apply_epic_index_derivable(
                repo_root, dry_run=args.dry_run)
        if do_spawned:
            by_type["spawned_column"] = apply_spawned_column(
                repo_root, dry_run=args.dry_run, types=spawned_types)
        if do_risk:
            by_type["risk_class"] = apply_risk_class(repo_root, dry_run=args.dry_run)
        if args.scope is None and sdlc_md.two_backlog_enforced(repo_root):
            by_type["derivable_requests"] = apply_derivable_requests(
                repo_root, dry_run=args.dry_run)
        applied = sum(len(r.get("changes", [])) + len(r.get("appended", []))
                      + len(r.get("pruned", [])) + len(r.get("synced", []))
                      for r in by_type.values())
        blocked = sum(len(r.get("unapplied", [])) + len(r.get("missing_unapplied", []))
                      + len(r.get("prune_unapplied", []))
                      + (1 if r.get("refused") else 0) for r in by_type.values())
        print(json.dumps({"dry_run": args.dry_run, "applied": applied, "unapplied": blocked,
                          "by_type": by_type}, indent=2))
        return 1 if blocked else 0  # JSON mode must signal failure like the text path
    for type_ in types:
        res = apply_type(type_, repo_root, dry_run=args.dry_run, prune_orphans=prune)
        if res.get("refused"):
            print(f"REFUSED {type_}: {res['refused']}")
            unapplied += 1
            continue
        for p in res.get("pruned", []):
            # echo the row verbatim as it goes: the file is already gone, so this row was
            # the artefact's last trace in the tree. It must survive in the run log.
            print(f"{'WOULD prune' if args.dry_run else 'pruned'} {type_} row {p['id']} "
                  f"(links {p['file']}, which does not exist): {p['row']}")
            n += 1
        pruned_ids = {p["id"] for p in res.get("pruned", [])}
        for dr in res.get("dead_rows", []):
            if dr["id"] in pruned_ids:
                continue
            # Never silent: a phantom row apply did not remove is still a phantom.
            remedy = ("restore the file, or edit the archive sub-index (archive.py is the "
                      "one archive writer - reconcile rewrites a Status cell there, never "
                      "removes a row)"
                      if "/archive/" in dr["index"] else
                      "restore the file, or remove the row with "
                      "`reconcile apply --prune-orphans`")
            print(f"WARNING: {type_} row {dr['id']} ({dr['index']}:{dr['line']}) links "
                  f"{dr['file']}, which does not exist - {remedy}", file=sys.stderr)
        # Only when the operator ASKED to prune is an unprunable row an unapplied action.
        unapplied += len(res.get("prune_unapplied", []))
        if res.get("created_index"):
            print(f"created {type_} index (from template)")
            n += 1
        elif res.get("would_create_index"):
            print(f"WOULD create {type_} index (from template)")
            n += 1
        for a in res.get("appended", []):
            print(f"{'WOULD add' if args.dry_run else 'added'} missing {type_} row {a}")
            n += 1
        for a in res.get("missing_unapplied", []):
            print(f"WARNING: could not add missing {type_} row {a} - no UNIQUELY "
                  f"pinnable data table (either no header carries an ID column, or "
                  f"two candidate tables are indistinguishable); fix the layout, "
                  f"then re-run apply", file=sys.stderr)
            unapplied += 1
        for c in res["changes"]:
            print(f"{'WOULD set' if args.dry_run else 'set'} {type_} {c['id']}: {c['from']} -> {c['to']}")
            n += 1
        view = res.get("epic_view") or {}
        if view.get("rewrote"):
            print(f"{'WOULD derive' if args.dry_run else 'derived'} the Stories by Epic view "
                  f"({len(view['rows'])} row(s) gained or changed)")
            n += max(len(view["rows"]), 1)   # a layout-only rewrite still wrote the file
        for f in res.get("fields", []):
            # Counted, for the reason the restamp line below is announced: this pass rewrites
            # rows, and an apply reporting "changed 0 row(s)" while editing 105 of them is the
            # mis-report class the whole module exists to refuse.
            print(f"{'WOULD set' if args.dry_run else 'set'} {type_} {f['id']} "
                  f"{f['field']}: {f['index']!r} -> {f['file']!r}")
            n += 1
        if res["counts_updated"]:
            print(f"{'WOULD recompute' if args.dry_run else 'recomputed'} {type_} summary counts")
        if res.get("stamped"):
            # Announced, not silent: this rewrites the file, and an apply that reports
            # "changed 0 row(s)" while editing five indexes is the mis-report class itself.
            print(f"{'WOULD restamp' if args.dry_run else 'restamped'} {type_} index "
                  f"Last Updated -> {res['stamped']}")
        for u in res["unapplied"]:
            # fail loud: a status the writer could not place in the row (off-schema/header-less)
            # is reported as needing a hand-edit, never as a landed change.
            print(f"WARNING: could not apply {type_} {u['id']}: {u['from']} -> {u['to']} "
                  "- row not in a rewritable layout; edit it by hand", file=sys.stderr)
            unapplied += 1
        for st in res.get("summary_missing", []):
            print(f"WARNING: could not insert a summary row for status '{st}' in the "
                  f"{type_} index - no reconcile-managed summary block (add a Total "
                  f"row to the global summary); counts remain drifted", file=sys.stderr)
            unapplied += 1
    if do_breakdown:
        b = apply_breakdown(repo_root, dry_run=args.dry_run)
        for uid in b["synced"]:
            print(f"{'WOULD sync' if args.dry_run else 'synced'} breakdown checkbox for {uid}")
            n += 1
        ep = apply_epic_points(repo_root, dry_run=args.dry_run)
        for eid in ep["synced"]:
            print(f"{'WOULD recompute' if args.dry_run else 'recomputed'} "
                  f"derived point total for {eid}")
            n += 1
        pd = apply_epic_partial_delivery(repo_root, dry_run=args.dry_run)
        for eid in pd["synced"]:
            print(f"{'WOULD move' if args.dry_run else 'moved'} {eid} to {_EPIC_WORKING} "
                  f"(a child delivered or under way)")
            n += 1
        for u in pd["unapplied"]:
            print(f"could NOT move {u['id']} -> {u['target']}: {u['reason']}", file=sys.stderr)
            unapplied += 1
        le = apply_linked_epics(repo_root, dry_run=args.dry_run)
        for cid in le["synced"]:
            print(f"{'WOULD sync' if args.dry_run else 'synced'} Linked Epics for {cid}")
            n += 1
        ei = apply_epic_index_derivable(repo_root, dry_run=args.dry_run)
        for cell in ei["synced"]:
            print(f"{'WOULD fill' if args.dry_run else 'filled'} derived epic index cell {cell}")
            n += 1
        if ei["held"]:
            # Counted here as well as warned on stderr: a hold the summary does not mention reads
            # as a clean sweep to anyone reading stdout.
            print(f"held {len(ei['held'])} epic index cell(s) whose value the census contradicts "
                  f"- reported, never rewritten (see the warnings on stderr)")
    if do_spawned:
        sc = apply_spawned_column(repo_root, dry_run=args.dry_run, types=spawned_types)
        for rid in sc["synced"]:
            print(f"{'WOULD sync' if args.dry_run else 'synced'} spawned-work cell for {rid}")
            n += 1
        for h in sc["held"]:
            # Counted as unapplied, not merely printed: a cell naming work the census cannot see
            # is a real disagreement that survives the sweep, and one that exits 0 is invisible
            # to the CI that runs this.
            print(f"could NOT sync spawned-work cell for {h['id']}: {h['reason']}",
                  file=sys.stderr)
            unapplied += 1
    if do_risk:
        for r in apply_risk_class(repo_root, dry_run=args.dry_run)["raised"]:
            print(f"{'WOULD raise' if args.dry_run else 'raised'} {r['id']} "
                  f"{risk_class.FIELD}: {r['from']} -> {r['to']}")
            n += 1
    # Full-sweep only, and gated exactly as the detector is: an unenforced project closes its
    # requests by assertion, so nothing here may move them.
    if args.scope is None and sdlc_md.two_backlog_enforced(repo_root):
        dr = apply_derivable_requests(repo_root, dry_run=args.dry_run)
        for rid in dr["synced"]:
            print(f"{'WOULD derive' if args.dry_run else 'derived'} {rid} "
                  f"(every child resolved)")
            n += 1
        for u in dr["unapplied"]:
            # Counted, not just printed: every other unapplied path drives the exit code, and a
            # refused derivation that exits 0 is invisible to the CI that runs this.
            print(f"could NOT derive {u['id']} -> {u['target']}: {u['reason']}",
                  file=sys.stderr)   # as every sibling unapplied message in this command does
            unapplied += 1
    if do_meta:
        m = apply_meta(repo_root, dry_run=args.dry_run)
        for c in m.get("created", []):
            print(f"{'WOULD create' if args.dry_run else 'created'} meta index {c}")
            n += 1
        for a in m["appended"]:
            print(f"{'WOULD add' if args.dry_run else 'added'} missing meta row {a}")
            n += 1
        for a in m["missing_unapplied"]:
            print(f"WARNING: could not add missing meta row {a} - its index has no "
                  f"pinnable ID-column data table; fix the layout, then re-run apply",
                  file=sys.stderr)
            unapplied += 1
    print(f"apply: {'would change' if args.dry_run else 'changed'} {n} row(s)"
          + (f", {unapplied} could not be applied" if unapplied else "")
          + (" [dry-run]" if args.dry_run else ""))
    return 1 if unapplied else 0


def _type_id_in(cell: str, prefix: str) -> str | None:
    """An artifact id of this type in a cell: sequential (US0042, allowing a CR-0042 dash) or a
    ULID (BG-01M3JFAX), the latter read with the shared `sdlc_md._V3_SUFFIX` and tried first."""
    m = re.search(rf"\b{re.escape(prefix)}(?:{sdlc_md._V3_SUFFIX}|-?\d+)\b", cell)
    return m.group(0) if m else None


def master_terminal_rows(text: str, type_: str, repo_root: Path | str) -> dict | None:
    """The archive READ side, shared with `archive.py` (the one archive writer): via
    `sdlc_md.iter_tables` (the one structural boundary,
    no hand-rolled table parsing), find the MASTER data table for `type_` - the status-bearing
    table with the most rows carrying this type's id in its ID column, so a secondary/per-epic
    view can never win selection and cause a double-archive - and classify its id-bearing rows.

    Returns {header_line0, header_cells, rows} where rows = [(line0, id, canonical_status_or_None,
    is_terminal)] (0-based line indices), or None when no master table / no id rows. Status is
    canonicalised against the type vocab; `None` means an unrecognised status (the caller decides
    whether to fail loud). `is_terminal` uses the shared `sdlc_md.terminal_statuses`."""
    root = Path(repo_root)
    prefix = sdlc_md.ARTIFACT_TYPES[type_][1]
    vocab = sdlc_md.status_vocab(type_, root)
    terminal = sdlc_md.terminal_statuses(type_)
    best = None
    best_n = 0
    best_cols = (0, None)
    for tbl in sdlc_md.iter_tables(text, header_predicate=_VOCAB_HEADER):
        hdr = tbl["header"]
        if not hdr:
            continue
        low = [c.strip().lower() for c in hdr]
        if "status" not in low:
            continue
        status_col = low.index("status")
        id_col = low.index("id") if "id" in low else 0
        n = sum(1 for _ln, cells in tbl["rows"]
                if id_col < len(cells) and _type_id_in(cells[id_col], prefix))
        if n > best_n:
            best, best_n, best_cols = tbl, n, (id_col, status_col)
    if best is None:
        return None
    id_col, status_col = best_cols
    rows: list[tuple] = []
    for lineno, cells in best["rows"]:
        if id_col >= len(cells):
            continue
        rid = _type_id_in(cells[id_col], prefix)
        if not rid:
            continue
        raw = cells[status_col].strip() if status_col is not None and status_col < len(cells) else ""
        st = _canonical_status(raw, vocab)
        rows.append((lineno - 1, rid, st, st in terminal))
    return {"header_line0": best["header_line"] - 1, "header_cells": best["header"], "rows": rows}


def build_parser() -> argparse.ArgumentParser:
    """Construct the argparse parser for the detect subcommand."""
    p = argparse.ArgumentParser(
        prog="reconcile.py",
        description="Detect index drift from the artifact-file census (read-only).",
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("detect", help="Census + drift report.")
    d.add_argument("--scope", choices=sorted(SCOPE_TYPES),
                   help="Limit to one scope (default: all index-driven types)")
    d.add_argument("--root", default=".", help="Repo root (default: .)")
    d.add_argument("--format", choices=("text", "json"), default="text")
    d.add_argument("--write-report", action="store_true",
                   help="Also write sdlc-studio/.local/reconcile-report.json")
    d.add_argument("--blocker-sweep", action="store_true",
                   help="Advisory lane: also report now-unblocked / stale-blocked units")
    d.set_defaults(func=cmd_detect)
    a = sub.add_parser("apply", help="Apply mechanical index fixes (status cells + counts).")
    a.add_argument("--scope", choices=sorted(SCOPE_TYPES), help="Limit to one scope")
    a.add_argument("--root", default=".", help="Repo root (default: .)")
    a.add_argument("--dry-run", action="store_true", help="Report changes without writing")
    a.add_argument("--prune-orphans", action="store_true",
                   help="Also DELETE index rows whose linked artefact file does not exist "
                        "(dead-row-link). Off by default: a missing file can be a bad "
                        "checkout, an in-flight rename or an unstaged file, so the removal "
                        "is never automatic. Each pruned row is echoed verbatim. An "
                        "UNLINKED orphan row is never pruned - it holds its only copy.")
    a.add_argument("--format", choices=("text", "json"), default="text",
                   help="Output format (json for programmatic callers)")
    a.set_defaults(func=cmd_apply)
    st = sub.add_parser("settle", help="Fix the mechanical drift a commit would otherwise refuse "
                                       "(indexes, derived epic closes) and restage what it wrote.")
    st.add_argument("--root", default=".", help="Repo root (default: .)")
    st.set_defaults(func=cmd_settle)
    fi = sub.add_parser("fields", help="Project file-owned index cells (title/points).")
    fi.add_argument("--type", default="story", help="Artifact type (default: story)")
    fi.add_argument("--apply", action="store_true", help="Write the cells (default: report only)")
    fi.add_argument("--root", default=".", help="Repo root (default: .)")
    fi.add_argument("--format", choices=("text", "json"), default="text")
    fi.set_defaults(func=cmd_fields)
    # No `archive` subcommand here on purpose: `archive.py` is the ONE archive writer
    # (release-grouped sub-index + live-index pointer). A second writer here relocated the
    # same rows into a different, pointerless layout, and an operator using both silently
    # split a type's terminal rows across two incompatible schemes. reconcile keeps only the
    # shared READ helper (`master_terminal_rows`), which `archive.py` calls.
    sdlc_md.add_global_root(p)
    return p


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and dispatch to the chosen subcommand."""
    parser = build_parser()
    args = parser.parse_args(argv)
    # Resolve the root ONCE and write it back, so every verb below anchors on the tree the
    # run belongs to. The family default `.` means "work it out from here", not "the cwd
    # is the project": otherwise a run from a subdirectory acts on a stray tree and exits 0.
    args.root = str(sdlc_md.resolve_root(args))
    return args.func(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:  # noqa: BLE001 - top-level guard
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
