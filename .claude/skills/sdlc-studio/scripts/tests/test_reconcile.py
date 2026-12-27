"""Unit tests for reconcile.py.

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "reconcile.py"
_spec = importlib.util.spec_from_file_location("reconcile", SCRIPT_PATH)
assert _spec and _spec.loader
reconcile = importlib.util.module_from_spec(_spec)
sys.modules["reconcile"] = reconcile
_spec.loader.exec_module(reconcile)
#: The same module object the tests below import locally - reconcile has already resolved it, so
#: this cannot become a second copy with its own idea of the grammar.
sdlc_md = reconcile.sdlc_md

INDEX = (
    "# Stories\n\n"
    "| Status | Count |\n|---|---|\n| Done | 1 |\n| In Progress | 0 |\n\n"
    "| ID | Title | Status |\n|---|---|---|\n"
    "| [US0001](US0001-login.md) | Login | Draft |\n"
    "| [US0099](US0099-ghost.md) | Ghost | Done |\n"
)


def _fixture(root: Path) -> None:
    d = root / "sdlc-studio" / "stories"
    d.mkdir(parents=True, exist_ok=True)
    (d / "US0001-login.md").write_text("# Login\n\n> **Status:** Done\n", encoding="utf-8")
    (d / "US0002-logout.md").write_text("# Logout\n\n> **Status:** In Progress\n", encoding="utf-8")
    (d / "_index.md").write_text(INDEX, encoding="utf-8")


class CensusTests(unittest.TestCase):
    def test_file_census(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            census = reconcile.file_census("story", root)
            self.assertEqual(
                census,
                {"US0001": ("US0001", "Done"), "US0002": ("US0002", "In Progress")},
            )


class UnreadableArtefactTests(unittest.TestCase):
    """A non-UTF-8 / corrupted artefact (a half-written file from a crashed session) must be NAMED
    (censused Unknown), never crash the census or the drift gate that run on every commit."""

    def test_census_survives_a_non_utf8_artefact(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            b = root / "sdlc-studio" / "bugs"
            b.mkdir(parents=True)
            (b / "BG0001-x.md").write_bytes(b"# BG0001: x\n\xff\xfe not utf-8\n")
            census = reconcile.file_census("bug", root)   # must not raise
            self.assertEqual(census.get("BG0001"), ("BG0001", "Unknown"))

    def test_detect_type_survives_a_non_utf8_artefact(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            b = root / "sdlc-studio" / "bugs"
            b.mkdir(parents=True)
            (b / "BG0001-x.md").write_bytes(b"# BG0001: x\n\xff\xfe\n")
            (b / "_index.md").write_text(
                "# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n| Open | 0 |\n"
                "| **Total** | **0** |\n\n## All\n\n| ID | Title | Status | Severity | Created | "
                "Updated |\n| --- | --- | --- | --- | --- | --- |\n", encoding="utf-8")
            self.assertIsInstance(reconcile.detect_type("bug", root), dict)  # the drift gate survives


class IndexParseTests(unittest.TestCase):
    def test_parse_index_rows_and_summary(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            idx = reconcile.parse_index("story", root)
            self.assertTrue(idx["exists"])
            self.assertEqual(
                idx["rows"],
                {"US0001": ("US0001", "Draft"), "US0099": ("US0099", "Done")},
            )
            self.assertEqual(idx["summary"], {"Done": 1, "In Progress": 0})

    def test_table_cells_respects_escaped_pipe(self) -> None:
        # A cell containing an escaped pipe must not split into extra columns.
        cells = reconcile._table_cells(r"| US0161 | `string \| string[]` match | CR-0045 | 2 | Done |")
        self.assertEqual(len(cells), 5)
        self.assertEqual(cells[0], "US0161")
        self.assertEqual(cells[1], "`string | string[]` match")
        self.assertEqual(cells[4], "Done")

    def test_table_cells_skips_separator(self) -> None:
        self.assertIsNone(reconcile._table_cells("|---|---|"))
        self.assertEqual(reconcile._table_cells("| a | b |"), ["a", "b"])
        self.assertIsNone(reconcile._table_cells("not a row"))


class StatusWordTitleTests(unittest.TestCase):
    def test_title_starting_with_status_word_not_misread(self) -> None:
        # BG0018: a title beginning with a status word must not become the status.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "US0001-x.md").write_text("# X\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n"
                "| ID | Title | Status |\n|---|---|---|\n"
                "| [US0001](US0001-x.md) | Review the login flow | Done |\n",
                encoding="utf-8")
            idx = reconcile.parse_index("story", root)
            self.assertEqual(idx["rows"]["US0001"], ("US0001", "Done"))

    def test_cr_title_complete_read_positionally(self) -> None:
        # The live CR0023 case: title "Complete the gate" must not read as Complete.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True, exist_ok=True)
            (cd / "CR0001-x.md").write_text("# CR\n\n> **Status:** Proposed\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "# CRs\n\n"
                "| ID | Title | Status | Priority |\n|---|---|---|---|\n"
                "| [CR-0001](CR0001-x.md) | Complete the gate | Proposed | High |\n",
                encoding="utf-8")
            idx = reconcile.parse_index("cr", root)
            self.assertEqual(idx["rows"]["CR0001"][1], "Proposed")  # not "Complete"


class TwoLayoutIndexTests(unittest.TestCase):
    def test_status_col_repins_per_header(self) -> None:
        # A second table with a different layout (Status in a different column)
        # must be read against its own header, not the first table's (consuming repo A).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "US0002-x.md").write_text("# US0002: b\n\n> **Status:** Proposed\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n"
                "| Story | Title | Epic | Status | Points | Dependencies |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| US0001 | a | EP0001 | Done | 5 | None |\n\n"
                "## CR-0001 breakdown\n\n"
                "| Story | Title | CR | Points | Status |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| US0002 | b | CR-0001 | 3 | Proposed |\n", encoding="utf-8")
            idx = reconcile.parse_index("story", root)
            self.assertEqual(idx["rows"]["US0001"][1], "Done")      # master: Status @ col 3
            self.assertEqual(idx["rows"]["US0002"][1], "Proposed")  # breakdown: Status @ col 4 (re-pinned)


class DriftTests(unittest.TestCase):
    def test_detects_all_three_classes_plus_count(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            result = reconcile.detect_type("story", root)
            kinds = {(x["kind"], x["id"]) for x in result["drift"]}
            self.assertIn(("status-mismatch", "US0001"), kinds)  # Done vs Draft
            self.assertIn(("missing-row", "US0002"), kinds)       # file, no row
            # US0099's row LINKS US0099-ghost.md, which does not exist: still a phantom
            # row with no file, now diagnosed precisely (BG0135) - it names the dead link
            # rather than inferring the absence from the row's status.
            self.assertIn(("dead-row-link", "US0099"), kinds)     # row, no file
            self.assertTrue(any(k[0] == "count-mismatch" for k in kinds))

    def test_clean_when_index_matches(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# X\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Done | 1 |\n\n"
                "| ID | Status |\n|---|---|\n| [US0001](US0001-x.md) | Done |\n",
                encoding="utf-8",
            )
            self.assertEqual(reconcile.detect_type("story", root)["drift"], [])

    def test_missing_index_reported(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# X\n\n> **Status:** Done\n", encoding="utf-8")
            kinds = {x["kind"] for x in reconcile.detect_type("story", root)["drift"]}
            self.assertIn("missing-index", kinds)


class GuidanceTests(unittest.TestCase):
    def test_guidance_printed(self) -> None:
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)  # yields status-mismatch + missing-row + orphan-row
            buf = io.StringIO()
            with redirect_stdout(buf):
                reconcile.main(["detect", "--scope", "stories", "--root", str(root)])
            out = buf.getvalue()
            self.assertIn("Guidance:", out)
            self.assertIn("status-mismatch ->", out)


class RefactorGuardTests(unittest.TestCase):
    """apply_type was decomposed from cognitive 56 (CR0030, acting on RFC0009's own
    refactor-first signal); guard it from silently regrowing."""

    def test_apply_type_stays_decomposed(self) -> None:
        import ast
        import inspect
        cx_spec = importlib.util.spec_from_file_location(
            "complexity", SCRIPT_PATH.parent / "complexity.py")
        cx = importlib.util.module_from_spec(cx_spec)
        cx_spec.loader.exec_module(cx)
        fn = ast.parse(inspect.getsource(reconcile.apply_type)).body[0]
        self.assertLess(cx.cognitive_complexity(fn), 15)


class MissingIndexCreationTests(unittest.TestCase):
    """CR0277 / US0158: reconcile apply CREATES a missing index from the template."""

    def _bug(self, root: Path) -> None:
        p = root / "sdlc-studio" / "bugs" / "BG0001-x.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("# BG0001: x\n\n> **Status:** Open\n> **Severity:** Low\n", encoding="utf-8")

    def test_dry_run_reports_would_create_and_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._bug(root)
            res = reconcile.apply_type("bug", root, dry_run=True)
            self.assertTrue(res.get("would_create_index"))
            self.assertFalse((root / "sdlc-studio" / "bugs" / "_index.md").exists())

    def test_apply_creates_the_index_populates_it_and_clears_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._bug(root)
            # missing-index drift present before
            self.assertIn("missing-index",
                          {x["kind"] for x in reconcile.detect_type("bug", root)["drift"]})
            res = reconcile.apply_type("bug", root)
            self.assertTrue(res.get("created_index"))
            idx = root / "sdlc-studio" / "bugs" / "_index.md"
            self.assertTrue(idx.exists())
            self.assertIn("BG0001", idx.read_text())              # census row appended
            # drift cleared, and a subsequent apply is idempotent (no re-create)
            self.assertEqual(reconcile.detect_type("bug", root)["drift"], [])
            self.assertFalse(reconcile.apply_type("bug", root).get("created_index"))

    def test_meta_index_created_from_template(self) -> None:
        # a consuming project's case: a first dated review file, no reviews/_index.md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rv = root / "sdlc-studio" / "reviews" / "RV0001-unified.md"
            rv.parent.mkdir(parents=True, exist_ok=True)
            rv.write_text("# RV0001 - Unified Review\n\n> **Date:** 2026-07-15\n", encoding="utf-8")
            res = reconcile.apply_meta(root)
            self.assertTrue(res.get("created"))
            self.assertTrue((root / "sdlc-studio" / "reviews" / "_index.md").exists())

    def test_no_census_no_creation(self) -> None:
        # an empty type (no files) is not seeded a phantom index
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio" / "bugs").mkdir(parents=True)
            res = reconcile.apply_type("bug", root)
            self.assertFalse(res.get("created_index"))
            self.assertFalse((root / "sdlc-studio" / "bugs" / "_index.md").exists())


class ApplyTests(unittest.TestCase):
    def test_apply_fixes_status_and_counts_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)  # US0001 file Done / index Draft; summary Done=1
            res = reconcile.apply_type("story", root)
            self.assertIn("US0001", [c["id"] for c in res["changes"]])  # Draft -> Done
            self.assertTrue(res["counts_updated"])
            kinds = {dd["kind"] for dd in reconcile.detect_type("story", root)["drift"]}
            self.assertNotIn("status-mismatch", kinds)
            self.assertNotIn("count-mismatch", kinds)
            res2 = reconcile.apply_type("story", root)  # idempotent
            self.assertEqual(res2["changes"], [])
            self.assertFalse(res2["counts_updated"])

    def test_apply_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            idx = root / "sdlc-studio" / "stories" / "_index.md"
            before = idx.read_text(encoding="utf-8")
            res = reconcile.apply_type("story", root, dry_run=True)
            self.assertTrue(res["changes"])           # still reports
            self.assertEqual(idx.read_text(encoding="utf-8"), before)  # but no write

    def test_apply_preserves_escaped_pipe_and_is_byte_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            # The literal pipe lives in the FILE's title, so it is still the payload of the
            # round-trip now that BG0380 makes the Title cell derived. A payload only the index
            # carried would just be corrected, and the escaping would go untested.
            (sd / "US0001-x.md").write_text("# US0001: `a | b`\n\n> **Status:** Done\n",
                                            encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n| Status | Count |\n| --- | --- |\n| Done | 0 |\n\n"
                "| ID | Title | Status |\n| --- | --- | --- |\n"
                "| US0001 | `a \\| b` | Draft |\n", encoding="utf-8")
            idx = sd / "_index.md"
            reconcile.apply_type("story", root)
            after1 = idx.read_text(encoding="utf-8")
            self.assertIn("`a \\| b`", after1)  # escaped pipe survived (re-escaped)
            self.assertEqual(reconcile.parse_index("story", root)["rows"]["US0001"][1], "Done")
            reconcile.apply_type("story", root)
            self.assertEqual(idx.read_text(encoding="utf-8"), after1)  # byte-identical

    def test_apply_two_col_data_table_summary_not_zeroed(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n| Status | Count |\n| --- | --- |\n| Done | 1 |\n\n"
                "| ID | Status |\n| --- | --- |\n| US0001 | Done |\n", encoding="utf-8")
            res = reconcile.apply_type("story", root)
            self.assertEqual(res["changes"], [])
            self.assertFalse(res["counts_updated"])  # correct summary not zeroed

    def test_apply_leaves_stray_two_col_row(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n| Status | Count |\n| --- | --- |\n| Done | 1 |\n\n"
                "| ID | Title | Status |\n| --- | --- | --- |\n| US0001 | a | Done |\n\n"
                "## Points by status\n\n| Done | 5 |\n", encoding="utf-8")
            reconcile.apply_type("story", root)
            self.assertIn("| Done | 5 |", (sd / "_index.md").read_text(encoding="utf-8"))

    def test_apply_ignores_row_shorter_than_status_col(self) -> None:
        # A ragged data row with fewer cells than the Status column is a no-op,
        # not a crash (the status_col >= len(cells) guard).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n| Status | Count |\n| --- | --- |\n| Done | 1 |\n\n"
                "| ID | Title | Status |\n| --- | --- | --- |\n"
                "| US0001 | a | Done |\n| US0002 |\n", encoding="utf-8")  # ragged last row
            res = reconcile.apply_type("story", root)  # must not raise
            self.assertIn("| US0002 |", (sd / "_index.md").read_text(encoding="utf-8"))
            self.assertEqual(res["changes"], [])

    def test_apply_appends_missing_but_never_removes_orphans(self) -> None:
        # missing-row is now mechanically applied (header-driven append);
        # a phantom row stays report-only - removing history is never mechanical
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            res = reconcile.apply_type("story", root)
            self.assertEqual(res["appended"], ["US0002"])
            kinds = {dd["kind"] for dd in reconcile.detect_type("story", root)["drift"]}
            self.assertNotIn("missing-row", kinds)   # US0002 appended
            self.assertIn("dead-row-link", kinds)    # US0099 not removed, still reported
            self.assertIn("US0099", (root / "sdlc-studio" / "stories" / "_index.md")
                          .read_text(encoding="utf-8"))


class NormalisationTests(unittest.TestCase):
    """Regression cover for the four false-positive classes fixed 2026-06-10."""

    def test_id_format_hyphen_insensitive(self) -> None:
        # File `CR0001` (no hyphen) vs index row `CR-0001` (hyphen) must MATCH,
        # not double-count as missing-row + orphan-row.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0001-x.md").write_text("# X\n\n> **Status:** Complete\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Complete | 1 |\n\n"
                "| ID | Status |\n|---|---|\n| [CR-0001](CR0001-x.md) | Complete |\n",
                encoding="utf-8",
            )
            kinds = {x["kind"] for x in reconcile.detect_type("cr", root)["drift"]}
            self.assertNotIn("missing-row", kinds)
            self.assertNotIn("orphan-row", kinds)

    def test_decorated_status_canonicalised(self) -> None:
        # File `Done (v2.83.0) · **CR:** CR-0088` vs index `Done` is NOT drift.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text(
                "# X\n\n> **Status:** Done (v2.83.0) · **CR:** CR-0088 · **Points:** 8\n",
                encoding="utf-8",
            )
            (sd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Done | 1 |\n\n"
                "| ID | Status |\n|---|---|\n| [US0001](US0001-x.md) | Done |\n",
                encoding="utf-8",
            )
            self.assertEqual(reconcile.detect_type("story", root)["drift"], [])

    def test_status_less_namesake_does_not_clobber(self) -> None:
        # `EP0001-consultations.md` (no status) must not overwrite EP0001's Done.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "EP0001-real.md").write_text("# Real\n\n> **Status:** Done\n", encoding="utf-8")
            (ed / "EP0001-consultations.md").write_text("# Consults\n\nno status here\n", encoding="utf-8")
            census = reconcile.file_census("epic", root)
            self.assertEqual(census["EP0001"][1], "Done")

    def test_file_without_status_field_not_flagged(self) -> None:
        # A legacy file with no `> **Status:**` line asserts nothing to compare,
        # so it must not status-mismatch against the index every run.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0001-x.md").write_text("# CR-0001\n\n**Requester:** Op\n\nbody only\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Complete | 1 |\n\n"
                "| ID | Status |\n|---|---|\n| [CR-0001](CR0001-x.md) | Complete |\n",
                encoding="utf-8",
            )
            kinds = {x["kind"] for x in reconcile.detect_type("cr", root)["drift"]}
            self.assertNotIn("status-mismatch", kinds)

    def test_reserved_row_is_not_an_orphan(self) -> None:
        # A `Proposed` (or custom `Retired`) index row with no file is an
        # intentional reservation, not an orphan; an active `Done` row with no
        # file IS an orphan.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "_index.md").write_text(
                "| ID | Status |\n|---|---|\n"
                "| EP0050 | Proposed |\n"      # reserved future epic, no file
                "| EP0051 | Retired |\n"        # documented retirement, no file
                "| EP0052 | Done |\n",          # shipped but file vanished -> orphan
                encoding="utf-8",
            )
            orphans = {x["id"] for x in reconcile.detect_type("epic", root)["drift"]
                       if x["kind"] == "orphan-row"}
            self.assertEqual(orphans, {"EP0052"})

    def test_count_checked_against_index_rows_not_file_census(self) -> None:
        # CR files carry no status; the summary must reconcile against the index
        # ROW tally, so a correct summary is clean even though the file census
        # is all-Unknown.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0001-x.md").write_text("# CR-0001\n\nno status line\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Complete | 1 |\n\n"
                "| ID | Status |\n|---|---|\n| [CR-0001](CR0001-x.md) | Complete |\n",
                encoding="utf-8",
            )
            kinds = {x["kind"] for x in reconcile.detect_type("cr", root)["drift"]}
            self.assertNotIn("count-mismatch", kinds)


class DuplicateRowTests(unittest.TestCase):
    def _idx(self, repo, body):
        d = repo / "sdlc-studio" / "stories"; d.mkdir(parents=True, exist_ok=True)
        (d / "_index.md").write_text(
            "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n" + body, encoding="utf-8")

    def test_duplicate_row_detected(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            self._idx(repo, "| US0001 | a | Done |\n| US0001 | dupe | Open |\n| US0002 | b | Done |\n")
            r = reconcile.detect_duplicate_rows(repo)
            self.assertEqual(r["count"], 1)
            self.assertEqual(r["duplicates"][0]["id"], reconcile._norm_id("US0001"))
            self.assertEqual(r["duplicates"][0]["count"], 2)

    def test_norm_id_collapses_dash_variant(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            d2 = repo / "sdlc-studio" / "change-requests"; d2.mkdir(parents=True)
            (d2 / "_index.md").write_text(
                "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR0007 | a | Done |\n| CR-0007 | dash | Done |\n", encoding="utf-8")
            self.assertEqual(reconcile.detect_duplicate_rows(repo)["count"], 1)  # CR0007 == CR-0007

    def test_clean_index_no_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            self._idx(repo, "| US0001 | a | Done |\n| US0002 | b | Done |\n")
            self.assertEqual(reconcile.detect_duplicate_rows(repo)["count"], 0)

    def test_two_view_index_not_flagged(self):  # BG0035
        """The canonical story index ships a per-epic view + an All Stories table; each id
        appears once per view, which is not a duplicate."""
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "stories"; dd.mkdir(parents=True)
            (dd / "_index.md").write_text(
                "# Story Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n| Done | 2 |\n\n"
                "## Stories by Epic\n\n### EP0001\n\n| ID | Title | Status | Points | Owner |\n"
                "| --- | --- | --- | --- | --- |\n| US0001 | a | Done | 3 | x |\n"
                "| US0002 | b | Done | 2 | x |\n\n"
                "## All Stories\n\n| ID | Title | Epic | Status | Points | Persona |\n"
                "| --- | --- | --- | --- | --- | --- |\n| US0001 | a | EP0001 | Done | 3 | p |\n"
                "| US0002 | b | EP0001 | Done | 2 | p |\n", encoding="utf-8")
            self.assertEqual(reconcile.detect_duplicate_rows(repo)["count"], 0)

    def test_within_table_dup_in_two_view_index_still_flagged(self):  # BG0035 guard preserved
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "stories"; dd.mkdir(parents=True)
            (dd / "_index.md").write_text(
                "# Story Index\n\n## Stories by Epic\n\n### EP0001\n\n| ID | Title | Status |\n"
                "| --- | --- | --- |\n| US0001 | a | Done |\n\n"
                "## All Stories\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| US0001 | a | Done |\n| US0001 | dupe-in-same-table | Open |\n", encoding="utf-8")
            r = reconcile.detect_duplicate_rows(repo)
            self.assertEqual(r["count"], 1)
            self.assertEqual(r["duplicates"][0]["count"], 2)

    def test_dependencies_table_not_flagged(self):  # BG0046
        """The shipped cr.md index shape: All CRs table + a Dependencies table whose
        header (`| CR | Depends On | Dependency Status |`) has no bare `Status` cell.
        Each id once per table is not a duplicate - the reset must be structural."""
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            (dd / "_index.md").write_text(
                "# Change Request Registry\n\n## All Change Requests\n\n"
                "| ID | Title | Priority | Status | Type | Linked Epics | Date |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| [CR-0001](CR0001-a.md) | a | P1 | Proposed | f | -- | d |\n"
                "| [CR-0007](CR0007-b.md) | b | P2 | Proposed | f | -- | d |\n\n"
                "## Dependencies\n\n"
                "| CR | Depends On | Dependency Status |\n"
                "| --- | --- | --- |\n"
                "| CR-0001 | CR-0003 | Complete |\n"
                "| CR-0007 | CR-0001 | Proposed |\n", encoding="utf-8")
            r = reconcile.detect_duplicate_rows(repo)
            self.assertEqual(r["count"], 0, r["duplicates"])

    def test_dup_within_dependencies_style_table_still_flagged(self):  # BG0046 true-positive guard
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            (dd / "_index.md").write_text(
                "# Index\n\n## Dependencies\n\n"
                "| CR | Depends On | Dependency Status |\n"
                "| --- | --- | --- |\n"
                "| CR-0001 | CR-0003 | Complete |\n"
                "| CR-0001 | CR-0004 | Proposed |\n", encoding="utf-8")
            r = reconcile.detect_duplicate_rows(repo)
            self.assertEqual(r["count"], 1)
            self.assertEqual(r["duplicates"][0]["count"], 2)


class DependenciesTableStatusPoisonTests(unittest.TestCase):
    """The shipped Dependencies table must not poison status parsing either:
    a `| CR-0001 | CR-0003 | Complete |` row is not a status assertion about
    CR-0001, and a fully-templated, fully-consistent index has zero drift."""

    def _repo(self, d):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        (dd / "CR0001-a.md").write_text(
            "# CR-0001: a\n\n> **Status:** Proposed\n", encoding="utf-8")
        (dd / "CR0002-b.md").write_text(
            "# CR-0002: b\n\n> **Status:** Proposed\n", encoding="utf-8")
        (dd / "_index.md").write_text(
            "# Registry\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
            "| Proposed | 2 |\n\n"
            "## All Change Requests\n\n"
            "| ID | Title | Priority | Status | Type | Linked Epics | Date |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            "| [CR-0001](CR0001-a.md) | a | P1 | Proposed | f | -- | d |\n"
            "| [CR-0002](CR0002-b.md) | b | P2 | Proposed | f | -- | d |\n\n"
            "## Dependencies\n\n"
            "| CR | Depends On | Dependency Status |\n"
            "| --- | --- | --- |\n"
            "| CR-0001 | CR-0003 | Complete |\n", encoding="utf-8")
        return repo

    def test_fully_templated_index_has_zero_drift(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d))
            self.assertEqual(r["drift"], [])

    def test_dependency_row_does_not_overwrite_row_status(self):
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d)
            idx = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(encoding="utf-8")
            rows, _ = reconcile._index_rows_and_summary(
                idx, reconcile.sdlc_md.status_vocab("cr", repo))
            self.assertEqual(rows[reconcile._norm_id("CR0001")][1], "Proposed")

    def test_short_dash_separator_is_a_boundary(self):
        # GFM accepts |--| separators; the structural reset must too.
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            (dd / "_index.md").write_text(
                "# I\n\n## All\n\n| ID | Title | Status |\n|--|--|--|\n"
                "| CR-0001 | a | Proposed |\n\n"
                "## Dependencies\n\n| CR | Depends On | Dependency Status |\n|--|--|--|\n"
                "| CR-0001 | CR-0002 | Complete |\n", encoding="utf-8")
            self.assertEqual(reconcile.detect_duplicate_rows(repo)["count"], 0)


class DegenerateStatusHeaderTests(unittest.TestCase):
    """An index whose data table mis-names (or lacks) its Status column parses
    every row as Unknown. That is ONE structural defect, not N status drifts:
    detect must emit a single diagnostic naming the offending header, and apply
    must refuse rather than rewrite summary counts it cannot reconcile."""

    def _repo(self, d, status_header="Effective Status"):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        for i, st in ((1, "Proposed"), (2, "Proposed"), (3, "Complete")):
            (dd / f"CR000{i}-x.md").write_text(
                f"# CR-000{i}: x\n\n> **Status:** {st}\n", encoding="utf-8")
        (dd / "_index.md").write_text(
            "# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
            "| Proposed | 2 |\n| Complete | 1 |\n"
            f"\n## All\n\n| ID | Title | {status_header} |\n| --- | --- | --- |\n"
            "| CR-0001 | x | Proposed |\n| CR-0002 | x | Proposed |\n"
            "| CR-0003 | x | Complete |\n",
            encoding="utf-8")
        return repo

    def test_misnamed_header_one_diagnostic_not_a_storm(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d))
            kinds = [x["kind"] for x in r["drift"]]
            self.assertEqual(kinds.count("index-status-column"), 1, r["drift"])
            self.assertNotIn("status-mismatch", kinds)
            self.assertNotIn("count-mismatch", kinds)
            f = next(x for x in r["drift"] if x["kind"] == "index-status-column")
            self.assertIn("Effective Status", f["fix"])   # offender named
            self.assertIn("rename", f["fix"].lower())      # remedy named

    def test_absent_status_column_still_one_diagnostic(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d, status_header="State"))
            kinds = [x["kind"] for x in r["drift"]]
            self.assertEqual(kinds.count("index-status-column"), 1, r["drift"])
            self.assertNotIn("status-mismatch", kinds)

    def test_healthy_index_single_drift_unchanged(self):
        # the pre-check must not swallow a real one-row drift on a well-formed index
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, status_header="Status")
            idx = repo / "sdlc-studio" / "change-requests" / "_index.md"
            idx.write_text(idx.read_text(encoding="utf-8").replace(
                "| CR-0003 | x | Complete |", "| CR-0003 | x | Proposed |"),
                encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            kinds = [x["kind"] for x in r["drift"]]
            self.assertNotIn("index-status-column", kinds)
            self.assertIn("status-mismatch", kinds)

    def test_all_rows_out_of_vocab_is_not_misdiagnosed_as_header(self):
        # a proper Status header whose every row carries an out-of-vocab token is
        # a vocab problem (count-mismatch self-diagnosis), not a header problem
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            (dd / "CR0001-x.md").write_text(
                "# CR-0001: x\n\n> **Status:** Shipped\n", encoding="utf-8")
            (dd / "_index.md").write_text(
                "# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
                "| Proposed | 1 |\n"
                "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0001 | x | Shipped |\n", encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            self.assertNotIn("index-status-column",
                             [x["kind"] for x in r["drift"]])

    def test_apply_refuses_degenerate_index_untouched(self):
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d)
            idx = repo / "sdlc-studio" / "change-requests" / "_index.md"
            before = idx.read_text(encoding="utf-8")
            res = reconcile.apply_type("cr", repo)
            self.assertEqual(res["changes"], [])
            self.assertFalse(res["counts_updated"])
            self.assertEqual(idx.read_text(encoding="utf-8"), before)

    def test_declared_status_alias_parses_cleanly(self):
        # RFC-0023: a project that declares its house header under
        # conventions.status_column gets a clean parse - no diagnostic, no drift
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent - conventions degrade to defaults")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d)
            (repo / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column:\n    - Effective Status\n",
                encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            self.assertEqual(r["drift"], [])

    def test_declared_alias_apply_rewrites_the_aliased_column(self):
        # writer parity: an alias the READ side accepts must be rewritable by
        # apply, else apply recomputes counts against rows it cannot fix and
        # detect-after shows MORE drift than before
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent - conventions degrade to defaults")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, status_header="Effective Status")
            (repo / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column:\n    - Effective Status\n",
                encoding="utf-8")
            idx = repo / "sdlc-studio" / "change-requests" / "_index.md"
            # seed one genuine drift: CR0003's file says Complete, row says Proposed
            idx.write_text(idx.read_text(encoding="utf-8").replace(
                "| CR-0003 | x | Complete |", "| CR-0003 | x | Proposed |"),
                encoding="utf-8")
            before = reconcile.detect_type("cr", repo)["drift"]
            self.assertEqual([x["kind"] for x in before if x["id"]],
                             ["status-mismatch"])
            res = reconcile.apply_type("cr", repo)
            self.assertEqual([c["id"] for c in res["changes"]], ["CR-0003"])
            self.assertEqual(res["unapplied"], [])
            self.assertEqual(reconcile.detect_type("cr", repo)["drift"], [])

    def test_diagnostic_names_the_conventions_knob(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d))
            f = next(x for x in r["drift"] if x["kind"] == "index-status-column")
            self.assertIn("conventions.status_column", f["fix"])

    def test_archive_row_does_not_defeat_the_diagnosis(self):
        # one healthy archived row must not mask a degenerate LIVE index:
        # degeneracy is a property of the live table, judged before the
        # archive census merge
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d)
            arch = repo / "sdlc-studio" / "change-requests" / "archive"
            arch.mkdir()
            (arch / "2025.md").write_text(
                "# Archived\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0099 | old | Superseded |\n", encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            kinds = [x["kind"] for x in r["drift"]]
            self.assertEqual(kinds.count("index-status-column"), 1, r["drift"])
            self.assertNotIn("status-mismatch", kinds)
            self.assertNotIn("count-mismatch", kinds)
            # and apply still refuses - no half-written summary
            idx = repo / "sdlc-studio" / "change-requests" / "_index.md"
            before = idx.read_text(encoding="utf-8")
            res = reconcile.apply_type("cr", repo)
            self.assertTrue(res.get("refused"))
            self.assertEqual(idx.read_text(encoding="utf-8"), before)

    def test_apply_command_reports_refusal_and_exits_nonzero(self):
        # L-0004: the wiring, not only the helper - the CLI must say REFUSED
        # and exit 1, never print a clean "changed 0 row(s)" success
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = reconcile.main(["apply", "--root", str(repo)])
            self.assertEqual(rc, 1)
            self.assertIn("REFUSED", buf.getvalue())
            self.assertIn("Effective Status", buf.getvalue())


class SeparatorLessHeaderTests(unittest.TestCase):
    def test_vocab_header_repins_case_insensitively(self):
        # A separator-less table is re-pinned by the vocabulary-header
        # predicate, which must case-fold: without the header pin the row
        # would be scavenged and 'Done deal' would win over the Status cell
        rows, _ = reconcile._index_rows_and_summary(
            "| ID | Notes | Status |\n| US0001 | Done deal | Draft |\n",
            ["Draft", "Done"])
        self.assertEqual(rows["US0001"][1], "Draft")


class SummaryRowInsertionTests(unittest.TestCase):
    """A status flip into a status ABSENT from the summary must not leave apply
    exiting 0 over a count-mismatch it just created: the writer inserts the
    missing in-vocab row into the reconcile-managed global summary block
    (before Total), touches no scoped per-epic table, and exits non-zero
    naming the residual when no managed block can take the row."""

    def _repo(self, d, index_text):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        (dd / "CR0001-a.md").write_text(
            "# CR-0001: a\n\n> **Status:** Approved\n", encoding="utf-8")
        (dd / "_index.md").write_text(index_text, encoding="utf-8")
        return repo

    GLOBAL = ("# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
              "| Proposed | 1 |\n| **Total** | **1** |\n"
              "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
              "| CR-0001 | a | Proposed |\n")

    def test_missing_row_inserted_before_total_and_clean_after(self):
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, self.GLOBAL)
            res = reconcile.apply_type("cr", repo)
            self.assertEqual([c["id"] for c in res["changes"]], ["CR-0001"])
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            lines = [ln.strip() for ln in text.splitlines()]
            self.assertIn("| Approved | 1 |", lines)
            self.assertLess(lines.index("| Approved | 1 |"),
                            lines.index("| **Total** | **1** |"))
            self.assertIn("| Proposed | 0 |", lines)
            self.assertEqual(reconcile.detect_type("cr", repo)["drift"], [])

    def test_scoped_per_epic_summary_never_gains_rows(self):
        scoped = (self.GLOBAL +
                  "\n## EP0001 roll-up\n\n| Status | Count |\n| --- | --- |\n"
                  "| Proposed | 1 |\n")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, scoped)
            reconcile.apply_type("cr", repo)
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            rollup = text.split("## EP0001 roll-up")[1]
            self.assertNotIn("Approved", rollup)   # author-maintained block untouched

    def test_no_summary_block_at_all_is_not_drift(self):
        # zero Status|Count blocks = no summary contract: nothing asserts
        # counts, so apply must exit 0 untouched - detect's count-mismatch
        # only fires when a summary exists, and apply mirrors that authority
        bare = ("# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0001 | a | Approved |\n")
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, bare)
            before = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = reconcile.main(["apply", "--root", str(repo)])
            self.assertEqual(rc, 0, err.getvalue())
            self.assertNotIn("could not insert", err.getvalue())
            self.assertEqual((repo / "sdlc-studio" / "change-requests" /
                              "_index.md").read_text(encoding="utf-8"), before)

    def test_unplaceable_names_only_statuses_absent_everywhere(self):
        # a status that already has a row in an UNMANAGED block is not
        # "missing" - the warning must name only statuses absent from every
        # summary block
        twin = ("# Index\n\n## A\n\n| Status | Count |\n| --- | --- |\n"
                "| Approved | 1 |\n"
                "\n## B\n\n| Status | Count |\n| --- | --- |\n"
                "| Proposed | 0 |\n"
                "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0001 | a | Approved |\n")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, twin)
            res = reconcile.apply_type("cr", repo)
            self.assertEqual(res["summary_missing"], [])  # Approved has a row in A

    def test_unplaceable_missing_row_exits_nonzero_named(self):
        # two Total-less summaries: neither is the managed block, so the row
        # cannot be placed - apply must say so and exit 1, never a clean 0
        twin = ("# Index\n\n## A\n\n| Status | Count |\n| --- | --- |\n"
                "| Proposed | 1 |\n"
                "\n## B\n\n| Status | Count |\n| --- | --- |\n"
                "| Proposed | 1 |\n"
                "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| CR-0001 | a | Proposed |\n")
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, twin)
            buf = io.StringIO()
            err = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = reconcile.main(["apply", "--root", str(repo)])
            self.assertEqual(rc, 1)
            self.assertIn("Approved", buf.getvalue() + err.getvalue())


class SelfDiagnosingCountMismatchTests(unittest.TestCase):
    """count-mismatch findings carry their own diagnosis: the mismatched status
    tokens with both numbers, and - when out-of-vocab statuses are the cause -
    the offending status, its artifacts, and the status_vocab remedy."""

    def _repo(self, d, cr2_status="Built", summary="| Proposed | 2 |\n"):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        (dd / "CR0001-a.md").write_text(
            "# CR-0001: a\n\n> **Status:** Proposed\n", encoding="utf-8")
        (dd / "CR0002-b.md").write_text(
            f"# CR-0002: b\n\n> **Status:** {cr2_status}\n", encoding="utf-8")
        (dd / "_index.md").write_text(
            "# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n" + summary +
            "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| CR-0001 | a | Proposed |\n| CR-0002 | b | {cr2_status} |\n",
            encoding="utf-8")
        return repo

    def test_out_of_vocab_cause_is_named_with_remedy(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d))
            finds = [x for x in r["drift"] if x["kind"] == "count-mismatch"]
            self.assertEqual(len(finds), 1)
            f = finds[0]
            self.assertIn("Proposed rows=1 summary=2", f["fix"])       # numbers travel
            self.assertIn("'Built'", f["fix"])                          # offender named
            self.assertIn("CR0002", f["fix"])                           # carrier named
            self.assertIn("status_vocab.cr", f["fix"])                  # the config remedy
            self.assertIn("validate", f["fix"])                         # sibling tool routed
            self.assertEqual(f["mismatches"],
                             [{"status": "Proposed", "rows": 1, "summary": 2}])
            self.assertEqual(f["out_of_vocab"], {"Built": ["CR0002"]})

    def test_arithmetic_only_keeps_recompute_hint(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type(
                "cr", self._repo(d, cr2_status="Complete", summary="| Proposed | 2 |\n"))
            finds = [x for x in r["drift"] if x["kind"] == "count-mismatch"]
            self.assertEqual(len(finds), 1)
            f = finds[0]
            self.assertIn("recompute the summary counts", f["fix"])     # generic hint kept
            self.assertNotIn("status_vocab", f["fix"])                  # no false vocab blame
            self.assertIsNone(f["out_of_vocab"])
            self.assertIn({"status": "Proposed", "rows": 1, "summary": 2}, f["mismatches"])

    def test_declaring_the_status_in_config_clears_it(self):
        try:
            import yaml  # noqa: F401 - soft dependency, mirrors project_override
        except ImportError:
            self.skipTest("PyYAML absent - project_override degrades to defaults")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, summary="| Proposed | 1 |\n| Built | 1 |\n")
            (repo / "sdlc-studio" / ".config.yaml").write_text(
                "status_vocab:\n  cr:\n    - Built\n", encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            self.assertEqual([x for x in r["drift"] if x["kind"] == "count-mismatch"], [])


class CountBlockScopeTests(unittest.TestCase):
    def test_per_epic_count_table_not_corrupted(self):
        # BG0026: per-epic Status|Count tables (no Total) must survive; only the global summary
        # (the block with a Total, or the sole summary) is recomputed.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); sd = root / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "US0002-b.md").write_text("# US0002: b\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-a.md) | a | Done |\n| [US0002](US0002-b.md) | b | Done |\n\n"
                "### EP0001\n\n| Status | Count |\n| --- | --- |\n| Done | 6 |\n\n"
                "## Status summary\n\n| Status | Count |\n| --- | --- |\n| Done | 99 |\n| **Total** | **99** |\n",
                encoding="utf-8")
            reconcile.apply_type("story", root)
            out = (sd / "_index.md").read_text()
            self.assertIn("| Done | 6 |", out)        # per-epic preserved (the BG0026 corruption)
            self.assertIn("| Done | 2 |", out)        # global recomputed (was 99 -> 2)
            self.assertIn("**Total** | **2**", out)   # global total recomputed

    def test_sole_summary_without_total_still_recomputed(self):
        # no regression: a single summary (even Total-less) is still managed
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); sd = root / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-a.md) | a | Done |\n\n"
                "## Summary\n\n| Status | Count |\n| --- | --- |\n| Done | 5 |\n", encoding="utf-8")
            reconcile.apply_type("story", root)
            self.assertIn("| Done | 1 |", (sd / "_index.md").read_text())  # recomputed (sole summary)


    def test_adjacent_blocks_no_scan_bleed(self):
        # the Total-scan must stop at the block boundary: a per-epic block (no Total) directly
        # before the global block (with Total) must NOT inherit the global's Total.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); sd = root / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# S\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-a.md) | a | Done |\n\n"
                "### EP0001\n\n| Status | Count |\n| --- | --- |\n| Done | 6 |\n\n"
                "## Summary\n\n| Status | Count |\n| --- | --- |\n| Done | 9 |\n| **Total** | **9** |\n",
                encoding="utf-8")
            reconcile.apply_type("story", root)
            out = (sd / "_index.md").read_text()
            self.assertIn("| Done | 6 |", out)        # per-epic untouched (no scan-bleed)
            self.assertIn("**Total** | **1**", out)   # global recomputed to 1

    def test_multiple_summaries_none_with_total_left_alone(self):
        # documented boundary: 2+ summaries, none with a Total -> none recomputed (don't-corrupt
        # beats don't-recompute). Both per-epic-style counts are preserved verbatim.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); sd = root / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# S\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-a.md) | a | Done |\n\n"
                "### EP0001\n\n| Status | Count |\n| --- | --- |\n| Done | 6 |\n\n"
                "### EP0002\n\n| Status | Count |\n| --- | --- |\n| Done | 8 |\n",
                encoding="utf-8")
            reconcile.apply_type("story", root)
            out = (sd / "_index.md").read_text()
            self.assertIn("| Done | 6 |", out)
            self.assertIn("| Done | 8 |", out)        # both preserved; neither stamped


class MultiSchemaStatusTests(unittest.TestCase):
    def _bug(self, d, id_, status):
        (d / f"{id_}-x.md").write_text(f"# {id_}: x\n\n> **Status:** {status}\n", encoding="utf-8")

    def test_offschema_row_status_read_by_vocab_not_position(self):
        # BG0032: a stacked/off-schema row (extra column) must have its Status found by vocab token,
        # not the pinned column - else it reads "Unknown" -> phantom status-mismatch.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0001", "Fixed"); self._bug(bd, "BG0002", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0001 | a | Fixed |\n| BG0002 | b | note | Fixed |\n", encoding="utf-8")
            drift = reconcile.detect_type("bug", root)["drift"]
            self.assertEqual([x for x in drift if x["kind"] == "status-mismatch"], [])

    def test_perblock_header_multischema_rewrites_correct_column(self):
        # real stacked-schema case: each block has its own header, so status_col re-pins per block
        # and apply rewrites the right column (block 2 has Status at col1).
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0001", "Fixed"); self._bug(bd, "BG0002", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n| BG0001 | a | Fixed |\n\n"
                "## Older\n\n| ID | Status | Severity |\n| --- | --- | --- |\n| BG0002 | Open | High |\n",
                encoding="utf-8")
            reconcile.apply_type("bug", root)
            out = (bd / "_index.md").read_text()
            self.assertIn("| BG0002 | Fixed | High |", out)   # col1 (re-pinned) corrected, severity intact

    def test_offschema_extra_column_row_not_clobbered_on_apply(self):
        # BG0032 safety: when the pinned column is NOT a status (off-schema extra-column row), apply
        # declines rather than guess - it must never overwrite the title/another field.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0002", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0002 | b | note | Open |\n", encoding="utf-8")
            reconcile.apply_type("bug", root)
            out = (bd / "_index.md").read_text()
            self.assertIn("| BG0002 | b | note | Open |", out)  # left intact - no clobber, no guess

    def test_orphan_row_never_deleted_by_apply(self):
        # BG0031: an inline-only record (index row, no file) is report-only - apply must not remove it.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0001", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0001 | a | Fixed |\n| BG0081 | inline-only | Fixed |\n", encoding="utf-8")
            reconcile.apply_type("bug", root)
            self.assertIn("| BG0081 | inline-only | Fixed |", (bd / "_index.md").read_text())

    def test_apply_never_clobbers_title_starting_with_status_word(self):
        # critic edge: pinned col is a non-vocab value AND the title leads with a status word. apply
        # must NOT relocate the status into the title (data loss) - it declines.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0003", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0003 | Open the dialog on load | TBD |\n", encoding="utf-8")  # title leads 'Open'; col2 non-vocab
            reconcile.apply_type("bug", root)
            out = (bd / "_index.md").read_text()
            # The STATUS cell is what must survive: a non-vocabulary value in the pinned column
            # is not a status the writer may replace, and relocating one into a title leading
            # with a status word is the data loss this pins. BG0380 made apply derive the
            # file-owned cells too, so the stale TITLE is now corrected - a different, intended
            # behaviour. Asserted per cell rather than on the whole row, so this test keeps
            # saying what it was written to say.
            self.assertIn("| TBD |", out, "a non-vocabulary status cell was overwritten")
            self.assertNotIn("Open the dialog on load | Fixed", out,
                             "the status was relocated into the title")

    def test_headerless_block_status_read_by_vocab(self):
        # the legitimate fallback: a block with no Status header -> status found by vocab token.
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            self._bug(bd, "BG0005", "Fixed")
            (bd / "_index.md").write_text(
                "# Bugs\n\n- prose, no table header\n\n| BG0005 | x | Fixed |\n", encoding="utf-8")
            drift = reconcile.detect_type("bug", root)["drift"]
            self.assertEqual([x for x in drift if x["kind"] == "status-mismatch"], [])


class FieldProjectionTests(unittest.TestCase):
    """CR0082: reconcile projects file-owned index cells (title, points) from the files."""

    def _setup(self, root: Path) -> None:
        d = root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        (d / "US0001-login.md").write_text(
            "# US0001: Login flow\n\n> **Status:** Draft\n\n**Story Points:** 5\n", encoding="utf-8")
        (d / "_index.md").write_text(
            "# Stories\n\n## All Stories\n\n"
            "| ID | Title | Epic | Status | Points | Persona |\n"
            "|---|---|---|---|---|---|\n"
            "| [US0001](US0001-login.md) | Login | EP0001 | Draft | -- | Priya |\n",
            encoding="utf-8")

    def test_detect_reports_title_and_points_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._setup(root)
            r = reconcile.project_fields(root, dry_run=True)
            fields = {x["field"]: x for x in r["drift"]}
            self.assertEqual(fields["title"]["file"], "Login flow")
            self.assertEqual(fields["points"]["file"], "5")
            # dry-run wrote nothing
            self.assertIn("| Login |", (root / "sdlc-studio" / "stories" / "_index.md").read_text())

    def test_apply_syncs_cells_then_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._setup(root)
            reconcile.project_fields(root, dry_run=False)
            text = (root / "sdlc-studio" / "stories" / "_index.md").read_text()
            self.assertIn("| Login flow | EP0001 | Draft | 5 | Priya |", text)
            self.assertEqual(reconcile.project_fields(root, dry_run=True)["drift"], [])  # idempotent

    def test_persona_projected_from_canonical_field(self) -> None:  # CR0097
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "US0001-x.md").write_text(
                "# US0001: Login\n\n> **Status:** Draft\n> **Persona:** Priya\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n## All\n\n| ID | Title | Status | Persona |\n|---|---|---|---|\n"
                "| [US0001](US0001-x.md) | Login | Draft | -- |\n", encoding="utf-8")
            reconcile.project_fields(root, dry_run=False)
            self.assertIn("| Priya |", (sd / "_index.md").read_text())

    def test_absent_file_field_left_untouched(self) -> None:
        # Persona has no canonical file field, and a file without Points must not blank the cell.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._setup(root)
            # remove the Points field from the file -> the index Points cell must stay as-is
            f = root / "sdlc-studio" / "stories" / "US0001-login.md"
            f.write_text("# US0001: Login\n\n> **Status:** Draft\n", encoding="utf-8")
            (root / "sdlc-studio" / "stories" / "_index.md").write_text(
                "# Stories\n\n## All\n\n| ID | Title | Status | Points |\n|---|---|---|---|\n"
                "| [US0001](US0001-login.md) | Login | Draft | 8 |\n", encoding="utf-8")
            reconcile.project_fields(root, dry_run=False)
            self.assertIn("| 8 |", (root / "sdlc-studio" / "stories" / "_index.md").read_text())


class WriterFidelityTests(unittest.TestCase):
    """The reconcile writer must persist what it claims and report what it could not -
    never present a no-op as a clean apply (the fail-loud discipline)."""

    def test_claimed_edit_that_does_not_persist_is_not_reported_as_changed(self) -> None:
        # The sharpest field defect: a row whose Status the reader finds by vocab fallback
        # (off-schema, status not in the pinned column) is planned as a fix, but the writer
        # declines to guess the cell - so nothing persists. apply must NOT report it as a
        # change; it must surface it as unapplied. Buffer-diff is the contract.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0265-x.md").write_text("# CR-0265: t\n\n> **Status:** Complete\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "# CRs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [CR-0265](CR0265-x.md) | t | extra | **Proposed** |\n", encoding="utf-8")
            before = (cd / "_index.md").read_text(encoding="utf-8")
            res = reconcile.apply_type("cr", root)
            after = (cd / "_index.md").read_text(encoding="utf-8")
            self.assertEqual(after, before)  # nothing actually changed on disk
            # the claimed-but-unapplied fix must not be reported as a landed change
            self.assertEqual(res["changes"], [])
            self.assertIn("CR-0265", [u["id"] for u in res["unapplied"]])

    def test_apply_command_warns_on_unapplied_edit(self) -> None:
        # The text command must warn (stderr) and return non-zero, never a clean "set ... -> ...".
        import io
        from contextlib import redirect_stderr, redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0265-x.md").write_text("# CR-0265: t\n\n> **Status:** Complete\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "# CRs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [CR-0265](CR0265-x.md) | t | extra | **Proposed** |\n", encoding="utf-8")
            out_buf, err_buf = io.StringIO(), io.StringIO()
            with redirect_stdout(out_buf), redirect_stderr(err_buf):
                rc = reconcile.main(["apply", "--scope", "crs", "--root", str(root)])
            out, err = out_buf.getvalue(), err_buf.getvalue()
            self.assertEqual(rc, 1)  # non-zero: an edit could not be made
            self.assertIn("could not apply", err)
            self.assertNotIn("set cr CR-0265", out)  # not reported as a landed flip
            self.assertIn("could not be applied", out)  # summary line is honest

    def test_bold_wrapped_status_persisted_with_emphasis_preserved(self) -> None:
        # BG0043 (a): a bold-wrapped status cell is rewritten AND keeps its emphasis on write,
        # mirroring the reader's tolerant canonicalisation rather than flattening to plain text.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0265-x.md").write_text("# CR-0265: t\n\n> **Status:** Complete\n", encoding="utf-8")
            (cd / "_index.md").write_text(
                "# CRs\n\n| ID | Title | Status | Priority |\n| --- | --- | --- | --- |\n"
                "| [CR-0265](CR0265-x.md) | t | **Proposed** | High |\n", encoding="utf-8")
            res = reconcile.apply_type("cr", root)
            out = (cd / "_index.md").read_text(encoding="utf-8")
            self.assertIn("CR-0265", [c["id"] for c in res["changes"]])
            self.assertIn("| **Complete** |", out)  # re-wrapped, not flattened to | Complete |
            self.assertNotIn("| Complete |", out)


class FixOrderSignpostTests(unittest.TestCase):
    """CR0122 (a): when both status drift and count drift are present, the detect output must
    state the recommended order - resolve status mismatches first, recompute counts/summaries last."""

    def test_signpost_emitted_when_status_and_count_both_drift(self) -> None:
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)  # US0001 status-mismatch + a count-mismatch
            buf = io.StringIO()
            with redirect_stdout(buf):
                reconcile.main(["detect", "--scope", "stories", "--root", str(root)])
            out = buf.getvalue().lower()
            self.assertIn("recommended order", out)
            # counts/summaries recomputed last
            self.assertIn("last", out)

    def test_no_signpost_when_only_count_drift(self) -> None:
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-x.md").write_text("# X\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "| Status | Count |\n|---|---|\n| Done | 9 |\n\n"
                "| ID | Status |\n|---|---|\n| [US0001](US0001-x.md) | Done |\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                reconcile.main(["detect", "--scope", "stories", "--root", str(root)])
            self.assertNotIn("recommended order", buf.getvalue().lower())


class MissingRowFilenameTests(unittest.TestCase):
    """CR0122 (b): a missing/mismatched index-row finding emits the artifact's actual filename
    / relative path on disk, not just the bare id, so the index link can be wired without guessing."""

    def test_missing_row_fix_carries_filename(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bd = root / "sdlc-studio" / "bugs"
            bd.mkdir(parents=True)
            (bd / "BG0136-suspense-csr-bail.md").write_text(
                "# BG0136: x\n\n> **Status:** Open\n", encoding="utf-8")
            (bd / "_index.md").write_text(
                "# Bugs\n\n| ID | Status |\n|---|---|\n", encoding="utf-8")
            drift = reconcile.detect_type("bug", root)["drift"]
            missing = [x for x in drift if x["kind"] == "missing-row"]
            self.assertEqual(len(missing), 1)
            self.assertEqual(missing[0]["file"], "BG0136-suspense-csr-bail.md")
            self.assertIn("BG0136-suspense-csr-bail.md", missing[0]["fix"])


class BG0044RegressionTests(unittest.TestCase):
    """BG0044: the per-epic count sub-tables must survive the global summary recompute -
    the count recompute is scoped to the canonical global summary (its Total-row signature)."""

    def test_per_epic_done_block_survives_global_recompute(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0001-a.md").write_text("# US0001: a\n\n> **Status:** Done\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# Stories\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [US0001](US0001-a.md) | a | Done |\n\n"
                "### EP0001\n\n| Status | Count |\n| --- | --- |\n| Done | 6 |\n\n"
                "## Status summary\n\n| Status | Count |\n| --- | --- |\n"
                "| Done | 99 |\n| **Total** | **99** |\n", encoding="utf-8")
            reconcile.apply_type("story", root)
            out = (sd / "_index.md").read_text(encoding="utf-8")
            self.assertIn("| Done | 6 |", out)        # per-epic block unchanged
            self.assertIn("**Total** | **1**", out)   # global summary recomputed only


class IndexBloatAdvisoryTests(unittest.TestCase):
    """The archive process must be RECOMMENDED, not just shipped: when live
    terminal rows exceed indexes.archive_after the detect result carries an
    advisory naming the count, the threshold, and the archive command - and
    it never blocks (not a drift item, exit code unaffected)."""

    def _repo(self, d, n_terminal, archived=0):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        rows = []
        for i in range(1, n_terminal + 1):
            (dd / f"CR{i:04d}-x.md").write_text(
                f"# CR-{i:04d}: x\n\n> **Status:** Complete\n", encoding="utf-8")
            rows.append(f"| CR-{i:04d} | x | Complete |")
        (dd / "_index.md").write_text(
            "# Index\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            + "\n".join(rows) + "\n", encoding="utf-8")
        if archived:
            ad = dd / "archive" / "r1"; ad.mkdir(parents=True)
            arows = []
            for i in range(900, 900 + archived):
                (dd / f"CR{i:04d}-y.md").write_text(
                    f"# CR-{i:04d}: y\n\n> **Status:** Complete\n", encoding="utf-8")
                arows.append(f"| CR-{i:04d} | y | Complete |")
            (ad / "cr.md").write_text(
                "# archive\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                + "\n".join(arows) + "\n", encoding="utf-8")
        return repo

    def test_over_threshold_fires_named_advisory(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d, 35))
            advs = r.get("advisories") or []
            self.assertEqual(len(advs), 1, r)
            self.assertIn("35", advs[0])
            self.assertIn("30", advs[0])                       # threshold named
            self.assertIn("archive.py archive --type cr", advs[0])
            self.assertNotIn("index-bloat", [x["kind"] for x in r["drift"]])

    def test_under_threshold_silent(self):
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d, 10))
            self.assertEqual(r.get("advisories") or [], [])

    def test_archived_rows_do_not_count(self):
        # 40 archived terminal rows + 5 live: the live index is bounded - silent
        with tempfile.TemporaryDirectory() as d:
            r = reconcile.detect_type("cr", self._repo(d, 5, archived=40))
            self.assertEqual(r.get("advisories") or [], [])
            self.assertEqual(r["drift"], [])                   # census union intact

    def test_config_threshold_respected(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, 10)
            (repo / "sdlc-studio" / ".config.yaml").write_text(
                "indexes:\n  archive_after: 5\n", encoding="utf-8")
            r = reconcile.detect_type("cr", repo)
            self.assertEqual(len(r.get("advisories") or []), 1)

    def test_detect_command_exit_zero_on_advisory_only(self):
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, 35)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = reconcile.main(["detect", "--root", str(repo)])
            self.assertEqual(rc, 0, buf.getvalue())
            self.assertIn("advisory", buf.getvalue())
            self.assertIn("drift_items=0", buf.getvalue())


class MissingRowCellsTests(unittest.TestCase):
    """apply's appended row carries the cells the file itself decides."""

    INDEX = ("# Test Specs\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
             "| Draft | 1 |\n| **Total** | **1** |\n"
             "\n## All\n\n| ID | Spec | Epic | Cases | Automated | Status |\n"
             "| --- | --- | --- | --- | --- | --- |\n"
             "| [TS-0001](TS0001-one.md) | one | EP0001 | -- | -- | Draft |\n")

    def _apply(self, epic_line):
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        repo = Path(d.name)
        dd = repo / "sdlc-studio" / "test-specs"; dd.mkdir(parents=True)
        (dd / "TS0001-one.md").write_text("# TS-0001: one\n\n> **Status:** Draft\n",
                                          encoding="utf-8")
        body = f"# TS-0002: Login flow\n\n> **Status:** Draft\n{epic_line}\n"
        (dd / "TS0002-login-flow.md").write_text(body, encoding="utf-8")
        (dd / "_index.md").write_text(self.INDEX, encoding="utf-8")
        reconcile.apply_type("test-spec", repo)
        text = (dd / "_index.md").read_text(encoding="utf-8")
        row = next(ln for ln in text.splitlines() if "TS0002" in ln or "TS-0002" in ln)
        return [c.strip() for c in row.strip().strip("|").split("|")]

    def test_missing_test_spec_row_carries_title_and_epic(self):
        cells = self._apply("> **Epic:** [EP0007: Auth](../../epics/EP0007-auth.md)")
        self.assertEqual(cells[1], "Login flow")
        self.assertEqual(cells[2], "EP0007")
        self.assertEqual(cells[5], "Draft")

    def test_missing_row_without_epic_field_keeps_placeholder(self):
        cells = self._apply("")
        self.assertEqual(cells[1], "Login flow")
        self.assertEqual(cells[2], "--")

    def test_missing_row_epic_cell_ignores_a_non_epic_id(self):
        for field in ("> **Epic:** none (raised from BG0042)",
                      "> **Epic:** none (raised from BG-01M9AHBC)",
                      "> **Epic:** US0007"):
            with self.subTest(field=field):
                self.assertEqual(self._apply(field)[2], "--")

    def test_missing_v3_test_spec_row_carries_the_ulid_epic(self):
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            ss = repo / "sdlc-studio"
            dd = ss / "test-specs"; dd.mkdir(parents=True)
            (ss / ".config.yaml").write_text("schema_version: 3\n", encoding="utf-8")
            (dd / "TS-01M98450-login.md").write_text(
                "# TS-01M98450: Login\n\n> **Status:** Draft\n"
                "> **Epic:** [EP-01M9AHBC: Auth](../epics/EP-01M9AHBC-auth.md)\n",
                encoding="utf-8")
            (dd / "_index.md").write_text(
                "# Test Specs\n\n| ID | Spec | Epic | Cases | Automated | Status |\n"
                "| --- | --- | --- | --- | --- | --- |\n", encoding="utf-8")
            reconcile.apply_type("test-spec", repo)
            text = (dd / "_index.md").read_text(encoding="utf-8")
            row = next(ln for ln in text.splitlines() if "TS-01M98450" in ln)
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            self.assertEqual(cells[2], "EP-01M9AHBC")


class AddedStoryRowEpicCellTests(unittest.TestCase):
    """apply's added story row names the epic the Stories by Epic view groups the story under."""

    def _cell(self, epic_field: str, with_epic_file: bool = True) -> str:
        d = tempfile.TemporaryDirectory(); self.addCleanup(d.cleanup)
        repo = Path(d.name)
        ss = repo / "sdlc-studio"
        sd = ss / "stories"; sd.mkdir(parents=True)
        (ss / ".config.yaml").write_text("schema_version: 3\n", encoding="utf-8")
        if with_epic_file:
            ed = ss / "epics"; ed.mkdir()
            (ed / "EP-01M9AHBC-auth.md").write_text(
                "# EP-01M9AHBC: Auth\n\n> **Status:** Draft\n", encoding="utf-8")
        (sd / "US-01M98450-login.md").write_text(
            f"# US-01M98450: Login\n\n> **Status:** Draft\n> **Epic:** {epic_field}\n",
            encoding="utf-8")
        (sd / "_index.md").write_text(
            "# Stories\n\n## All Stories\n\n| ID | Title | Epic | Status | Points | Persona |\n"
            "| --- | --- | --- | --- | --- | --- |\n", encoding="utf-8")
        reconcile.apply_type("story", repo)
        text = (sd / "_index.md").read_text(encoding="utf-8")
        row = next(ln for ln in text.splitlines() if "US-01M98450" in ln)
        return [c.strip() for c in row.strip().strip("|").split("|")][2]

    def test_a_dashless_or_lowercase_v3_epic_field_fills_the_epic_cell(self):
        for field in ("EP01M9AHBC", "ep-01m9ahbc", "ep01m9ahbc", "EP-01M9AHBC",
                      "[EP01M9AHBC: Auth](../epics/EP-01M9AHBC-auth.md)"):
            with self.subTest(field=field):
                self.assertEqual(self._cell(field), "EP-01M9AHBC")

    def test_a_dashless_epic_with_no_file_still_fills_the_cell(self):
        self.assertEqual(self._cell("ep01m9ahbc", with_epic_file=False), "EP01M9AHBC")

    def test_a_non_epic_field_keeps_the_placeholder(self):
        self.assertEqual(self._cell("US0007"), "--")


class MissingRowAppendTests(unittest.TestCase):
    """apply appends missing index rows mechanically (header-driven, matching
    the table's own column order) - a consuming project hand-authored 23 rows
    because missing-row was report-only. Orphans stay report-only; a table the
    writer cannot pin reports the rows unapplied and exits non-zero."""

    def _repo(self, d, index_text, files=(1, 2, 3)):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        for i in files:
            (dd / f"CR{i:04d}-thing-{i}.md").write_text(
                f"# CR-{i:04d}: thing {i}\n\n> **Status:** Proposed\n", encoding="utf-8")
        (dd / "_index.md").write_text(index_text, encoding="utf-8")
        return repo

    BASE = ("# Index\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
            "| Proposed | 1 |\n| **Total** | **1** |\n"
            "\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [CR-0001](CR0001-thing-1.md) | thing 1 | Proposed |\n")

    def test_missing_rows_appended_and_clean_after(self):
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, self.BASE)
            res = reconcile.apply_type("cr", repo)
            self.assertEqual(sorted(res.get("appended", [])), ["CR0002", "CR0003"])
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertIn("thing 2", text)
            self.assertIn("(CR0003-thing-3.md)", text)     # link to the real file
            self.assertIn("| Proposed | 3 |", text)         # counts include appends
            self.assertEqual(reconcile.detect_type("cr", repo)["drift"], [])

    def test_custom_column_order_respected(self):
        custom = ("# Index\n\n## All\n\n| Status | ID | Title |\n| --- | --- | --- |\n"
                  "| Proposed | [CR-0001](CR0001-thing-1.md) | thing 1 |\n")
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, custom, files=(1, 2))
            res = reconcile.apply_type("cr", repo)
            self.assertEqual(res.get("appended", []), ["CR0002"])
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            row = next(ln for ln in text.splitlines() if "CR0002" in ln)
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            self.assertEqual(cells[0], "Proposed")          # status in column 0
            self.assertIn("CR-0002", cells[1])              # id in column 1
            self.assertEqual(reconcile.detect_type("cr", repo)["drift"], [])

    def test_unpinnable_table_reports_unapplied_nonzero(self):
        # no ID-column data header anywhere: the writer must not guess
        weird = ("# Index\n\n## All\n\n| Ref | Title | Status |\n| --- | --- | --- |\n"
                 "| CR-0001 | thing 1 | Proposed |\n")
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, weird, files=(1, 2))
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = reconcile.main(["apply", "--root", str(repo)])
            self.assertEqual(rc, 1)
            self.assertIn("CR0002", buf.getvalue() + err.getvalue())
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertNotIn("CR0002", text)                 # nothing guessed in

    def test_orphan_rows_stay_report_only(self):
        # the row LINKS CR0099-gone.md, so the phantom is diagnosed as a dead-row-link
        # (BG0135). The invariant is unchanged: apply never removes it, detect always
        # reports it - only an explicit --prune-orphans may cut it.
        orphan = self.BASE + "| [CR-0099](CR0099-gone.md) | gone | Complete |\n"
        with tempfile.TemporaryDirectory() as d:
            repo = self._repo(d, orphan)
            reconcile.apply_type("cr", repo)
            text = (repo / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertIn("CR-0099", text)                   # never removed
            kinds = [x["kind"] for x in reconcile.detect_type("cr", repo)["drift"]]
            self.assertIn("dead-row-link", kinds)            # still reported


class AppendTargetingTests(unittest.TestCase):
    """Critic round: the append must honour an aliased status column and pin
    the MASTER table (where the census rows live), never a trailing view."""

    def test_aliased_status_column_gets_the_status_not_dashes(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent")
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            (repo / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column: [State]\n", encoding="utf-8")
            for i in (1, 2):
                (dd / f"CR{i:04d}-t{i}.md").write_text(
                    f"# CR-{i:04d}: t{i}\n\n> **Status:** Proposed\n", encoding="utf-8")
            (dd / "_index.md").write_text(
                "# I\n\n## All\n\n| ID | Title | State |\n| --- | --- | --- |\n"
                "| [CR-0001](CR0001-t1.md) | t1 | Proposed |\n", encoding="utf-8")
            res = reconcile.apply_type("cr", repo)
            self.assertEqual(res["appended"], ["CR0002"])
            row = next(ln for ln in (dd / "_index.md").read_text(encoding="utf-8")
                       .splitlines() if "CR0002" in ln)
            self.assertIn("Proposed", row)      # status lands in the aliased column
            self.assertNotIn("--", row)
            self.assertEqual(reconcile.detect_type("cr", repo)["drift"], [])
            # idempotent: second apply plants nothing new
            self.assertEqual(reconcile.apply_type("cr", repo)["appended"], [])

    def _view_repo(self, d, master_rows, view_rows):
        repo = Path(d)
        dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
        for i in (1, 2, 3):
            (dd / f"CR{i:04d}-t{i}.md").write_text(
                f"# CR-{i:04d}: t{i}\n\n> **Status:** Proposed\n", encoding="utf-8")
        (dd / "_index.md").write_text(
            "# I\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            + "".join(f"| [CR-000{i}](CR000{i}-t{i}.md) | t{i} | Proposed |\n"
                      for i in master_rows)
            + "\n## Blocked view\n\n| ID | Blocker | Status |\n| --- | --- | --- |\n"
            + "".join(f"| [CR-000{i}](CR000{i}-t{i}.md) | none | Proposed |\n"
                      for i in view_rows), encoding="utf-8")
        return repo, dd

    def _assert_master_append(self, dd, res, expect=("CR0003",)):
        self.assertEqual(res["appended"], list(expect))
        text = (dd / "_index.md").read_text(encoding="utf-8")
        master, view = text.split("## Blocked view")
        for rid in expect:
            self.assertIn(rid, master)       # appended to the master table
            self.assertNotIn(rid, view)      # the view is author-maintained

    def test_append_pins_the_master_table_not_a_trailing_view(self):
        with tempfile.TemporaryDirectory() as d:
            repo, dd = self._view_repo(d, master_rows=(1, 2), view_rows=(1,))
            self._assert_master_append(dd, reconcile.apply_type("cr", repo))

    def test_append_pins_the_master_even_on_a_census_id_tie(self):
        # Sam's battery case D: master and view each hold ONE census id - a
        # tie must not hand the append to the trailing view (the id would
        # parse from the view and certify the incomplete master as clean)
        with tempfile.TemporaryDirectory() as d:
            repo, dd = self._view_repo(d, master_rows=(1,), view_rows=(1,))
            self._assert_master_append(dd, reconcile.apply_type("cr", repo),
                                       expect=("CR0002", "CR0003"))

    def test_single_epic_story_tie_still_resolves_to_the_master(self):
        # the shipped story layout ALSO ties (per-epic view first, All
        # Stories master LAST) - the disambiguator must keep that green
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            sd = repo / "sdlc-studio" / "stories"; sd.mkdir(parents=True)
            for i in (1, 2):
                (sd / f"US000{i}-s{i}.md").write_text(
                    f"# US000{i}: s{i}\n\n> **Status:** Draft\n", encoding="utf-8")
            (sd / "_index.md").write_text(
                "# S\n\n## Stories by Epic\n\n"
                "| Story | Title | CR | Points | Status |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| [US0001](US0001-s1.md) | s1 | CR-1 | 3 | Draft |\n"
                "\n## All Stories\n\n"
                "| ID | Title | Epic | Status | Points | Dependencies |\n"
                "| --- | --- | --- | --- | --- | --- |\n"
                "| [US0001](US0001-s1.md) | s1 | EP1 | Draft | 3 | None |\n",
                encoding="utf-8")
            res = reconcile.apply_type("story", repo)
            self.assertEqual(res["appended"], ["US0002"])
            text = (sd / "_index.md").read_text(encoding="utf-8")
            by_epic, master = text.split("## All Stories")
            self.assertIn("US0002", master)
            self.assertNotIn("US0002", by_epic)

    def test_identical_mirror_tables_refuse_loudly(self):
        # two indistinguishable ID tables: appending to either is a guess -
        # report unapplied and exit 1, never fabricate a choice
        import contextlib, io
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            for i in (1, 2):
                (dd / f"CR{i:04d}-t{i}.md").write_text(
                    f"# CR-{i:04d}: t{i}\n\n> **Status:** Proposed\n", encoding="utf-8")
            table = ("| ID | Title | Status |\n| --- | --- | --- |\n"
                     "| [CR-0001](CR0001-t1.md) | t1 | Proposed |\n")
            (dd / "_index.md").write_text(
                "# I\n\n## A\n\n" + table + "\n## B (mirror)\n\n" + table,
                encoding="utf-8")
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = reconcile.main(["apply", "--root", str(repo)])
            self.assertEqual(rc, 1)
            self.assertIn("CR0002", buf.getvalue() + err.getvalue())
            self.assertNotIn("CR0002",
                             (dd / "_index.md").read_text(encoding="utf-8"))

    def test_display_form_mirrors_existing_rows(self):
        # a house table using undashed CR ids gets an undashed append
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            dd = repo / "sdlc-studio" / "change-requests"; dd.mkdir(parents=True)
            for i in (1, 2):
                (dd / f"CR{i:04d}-t{i}.md").write_text(
                    f"# CR-{i:04d}: t{i}\n\n> **Status:** Proposed\n", encoding="utf-8")
            (dd / "_index.md").write_text(
                "# I\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| [CR0001](CR0001-t1.md) | t1 | Proposed |\n", encoding="utf-8")
            reconcile.apply_type("cr", repo)
            row = next(ln for ln in (dd / "_index.md").read_text(encoding="utf-8")
                       .splitlines() if "t2" in ln)
            self.assertIn("[CR0002]", row)       # undashed, matching the house rows


class ApplyJsonFormatTests(unittest.TestCase):
    """US0080/CR0187: `reconcile apply --format json` emits the per-type result structures."""

    def test_apply_json(self) -> None:
        import argparse
        import io
        import json
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            sd = repo / "sdlc-studio" / "bugs"; sd.mkdir(parents=True)
            (sd / "_index.md").write_text(
                "# B\n\n## All\n\n| ID | Title | Status | Severity | Created | Updated |\n"
                "| --- | --- | --- | --- | --- | --- |\n", encoding="utf-8")
            buf = io.StringIO()
            with redirect_stdout(buf):
                reconcile.cmd_apply(argparse.Namespace(root=str(repo), scope=None,
                                                       dry_run=True, format="json"))
            j = json.loads(buf.getvalue())
            self.assertIn("by_type", j)
            self.assertIn("applied", j)
            self.assertTrue(j["dry_run"])


class FormatJsonParityTests(unittest.TestCase):
    """US0102/CR0187: every reconcile subcommand speaks --format json (parity locked so a
    new subcommand cannot ship text-only)."""

    _SUBS = ("detect", "apply", "fields")

    def test_every_subparser_exposes_format_json(self) -> None:
        import argparse
        parser = reconcile.build_parser()
        sub = next(a for a in parser._actions
                   if isinstance(a, argparse._SubParsersAction))
        for name in self._SUBS:
            self.assertIn(name, sub.choices, f"{name} subcommand missing")
            fmt = next((ac for ac in sub.choices[name]._actions
                        if ac.dest == "format"), None)
            self.assertIsNotNone(fmt, f"{name} has no --format")
            self.assertIn("json", fmt.choices, f"{name} --format lacks json")

    def test_each_subcommand_emits_valid_json(self) -> None:
        import io
        import json
        import contextlib
        argv = {
            "detect": ["detect"],
            "apply": ["apply", "--dry-run"],
            "fields": ["fields"],
        }
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            for name in self._SUBS:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    reconcile.main(argv[name] + ["--root", str(root), "--format", "json"])
                json.loads(buf.getvalue())  # raises if not valid JSON


class ReopenedArchiveDriftTests(unittest.TestCase):
    """BG0081: a live row must win over an archive row for the same id - a reopened
    (archived-then-live-again) artefact was shadowed by its archive row, giving permanent
    un-clearable status-mismatch + count drift."""

    def _seed(self, root: Path) -> None:
        d = root / "sdlc-studio" / "stories"
        (d / "archive" / "2026-06").mkdir(parents=True)
        (d / "US0001-x.md").write_text(
            "# US0001: x\n\n> **Status:** In Progress\n", encoding="utf-8")
        (d / "_index.md").write_text(
            "# Stories\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n"
            "| In Progress | 1 |\n| **Total** | **1** |\n\n## All\n\n"
            "| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [US0001](US0001-x.md) | x | In Progress |\n", encoding="utf-8")
        (d / "archive" / "2026-06" / "story.md").write_text(
            "# Archived\n\n## All\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [US0001](../../US0001-x.md) | x | Done |\n", encoding="utf-8")

    def test_live_row_wins_over_archive_row(self) -> None:
        with tempfile.TemporaryDirectory() as dd:
            root = Path(dd)
            self._seed(root)
            self.assertEqual(reconcile.parse_index("story", root)["rows"]["US0001"][1],
                             "In Progress")

    def test_reopened_artefact_has_no_drift(self) -> None:
        with tempfile.TemporaryDirectory() as dd:
            root = Path(dd)
            self._seed(root)
            self.assertEqual(reconcile.detect_type("story", root)["drift"], [])


class IndexRewriterColumnBleedTests(unittest.TestCase):
    """BG0082: an unclassifiable header (e.g. a Dependencies table) must RESET the tracked
    status/id columns - otherwise the previous data table's column index bleeds forward and
    the rewriter clobbers an author-maintained cell that happens to be status-shaped."""

    def test_status_col_does_not_bleed_into_a_following_table(self) -> None:
        vocab = ["Proposed", "In Progress", "Complete", "Blocked"]
        lines = (
            "## All\n\n"
            "| ID | Title | Status |\n| --- | --- | --- |\n"
            "| [CR-0001](CR0001-x.md) | x | Proposed |\n\n"
            "## Dependencies\n\n"
            "| CR | Depends on | Notes |\n| --- | --- | --- |\n"
            "| CR-0001 | CR-0003 | Blocked until review lands |\n"
        ).splitlines()
        # a fix for CR-0001's real Status (Proposed -> Complete) must NOT touch the
        # Dependencies row's 3rd cell (which starts with the vocab word 'Blocked')
        fixes = {"CR0001": "Complete"}
        _cu, applied = reconcile._rewrite_index_lines(lines, fixes, {}, vocab)
        joined = "\n".join(lines)
        self.assertIn("| [CR-0001](CR0001-x.md) | x | Complete |", joined)
        self.assertIn("| CR-0001 | CR-0003 | Blocked until review lands |", joined)


class JsonExitCodeTests(unittest.TestCase):
    """BG0088: --format json must signal failure with the same exit code as the text path."""

    def test_apply_json_exit_matches_text_on_unapplied(self) -> None:
        import io
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as dd:
            root = Path(dd)
            d = root / "sdlc-studio" / "stories"
            d.mkdir(parents=True)
            (d / "US0001-x.md").write_text("# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
            # an index with no rewritable ID-column data table -> the fix is unapplied
            (d / "_index.md").write_text(
                "# Stories\n\n## All\n\nno data table here\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                rc_json = reconcile.main(["apply", "--scope", "stories", "--root", str(root),
                                          "--format", "json"])
                rc_text = reconcile.main(["apply", "--scope", "stories", "--root", str(root)])
            self.assertEqual(rc_json, rc_text)


class MasterHeaderTieBreakTests(unittest.TestCase):
    """_master_data_header must compare ALL equally-ranked winners, not just the first and
    last. With two identical mirrors bracketing a distinct table, the old first-vs-last check
    saw winners[0]==winners[-1] and wrongly declared them indistinguishable (returned None)."""

    def test_distinct_table_between_mirrors_still_resolves(self) -> None:
        census = {"US0001": ("US-0001", "Done")}  # _master_data_header needs 3+ column tables
        lines = (
            "| ID | Col | Foo |\n| --- | --- | --- |\n| US0001 | a | x |\n\n"
            "| ID | Col | Bar |\n| --- | --- | --- |\n| US0001 | a | y |\n\n"
            "| ID | Col | Foo |\n| --- | --- | --- |\n| US0001 | a | z |\n"
        ).splitlines()
        hdr = reconcile._master_data_header(lines, census)
        self.assertIsNotNone(hdr)                       # old code returned None here
        self.assertEqual(hdr[1], ["ID", "Col", "Foo"])  # LAST equally-ranked table wins

    def test_all_identical_mirrors_return_none(self) -> None:
        census = {"US0001": ("US-0001", "Done")}
        lines = (
            "| ID | Col | Foo |\n| --- | --- | --- |\n| US0001 | a | x |\n\n"
            "| ID | Col | Foo |\n| --- | --- | --- |\n| US0001 | a | z |\n"
        ).splitlines()
        self.assertIsNone(reconcile._master_data_header(lines, census))


class EpicBreakdownTests(unittest.TestCase):
    """BG0101: an epic's Story Breakdown checkboxes must be reconciled for EVERY unit type
    listed (bug/CR/story), not only stories - a terminal unit behind an unchecked box (or a
    checked box over a live unit) is drift, and apply syncs it mechanically."""

    @staticmethod
    def _fixture(root: Path) -> Path:
        for rel, fname, body in [
            ("epics", "EP0001-alpha.md",
             "# EP0001: Alpha\n\n> **Status:** In Progress\n\n## Story Breakdown\n\n"
             "- [ ] [BG0001](../bugs/BG0001-x.md) - fixed bug, box unchecked (drift)\n"
             "- [x] [CR0001](../change-requests/CR0001-y.md) - live CR, box checked (drift)\n"
             "- [ ] [US0001](../stories/US0001-z.md) - live story, box unchecked (clean)\n"
             "- [ ] US9999 - placeholder stub with no backing file (skipped, never drift)\n"),
            ("bugs", "BG0001-x.md", "# BG0001: x\n\n> **Status:** Fixed\n"),
            ("change-requests", "CR0001-y.md", "# CR0001: y\n\n> **Status:** In Progress\n"),
            ("stories", "US0001-z.md", "# US0001: z\n\n> **Status:** In Progress\n"),
        ]:
            d = root / "sdlc-studio" / rel
            d.mkdir(parents=True, exist_ok=True)
            (d / fname).write_text(body, encoding="utf-8")
        return root

    def test_detect_flags_both_directions_and_skips_placeholders(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            drift = reconcile.epic_breakdown_drift(self._fixture(Path(d)))
            kinds = {(x["id"], x["kind"]) for x in drift}
            self.assertIn(("BG0001", "breakdown-unticked"), kinds)   # terminal, box empty
            self.assertIn(("CR0001", "breakdown-ticked-early"), kinds)  # live, box checked
            self.assertEqual(len(drift), 2)  # US0001 clean, US9999 placeholder skipped

    def test_apply_syncs_boxes_both_ways(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(Path(d))
            res = reconcile.apply_breakdown(root)
            self.assertEqual(sorted(res["synced"]), ["BG0001", "CR0001"])
            text = (root / "sdlc-studio" / "epics" / "EP0001-alpha.md").read_text(encoding="utf-8")
            self.assertIn("- [x] [BG0001]", text)
            self.assertIn("- [ ] [CR0001]", text)
            self.assertEqual(reconcile.epic_breakdown_drift(root), [])  # now clean
            self.assertEqual(reconcile.apply_breakdown(root)["synced"], [])  # idempotent

    def test_checkboxes_outside_the_breakdown_are_never_touched(self) -> None:
        # Critic repro: a Definition of Done item mentioning a Fixed unit must not be
        # ticked - a box outside the Story Breakdown does not mean "unit delivered".
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"; ed.mkdir(parents=True)
            bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            (bd / "BG0001-x.md").write_text("# BG0001: x\n\n> **Status:** Fixed\n",
                                            encoding="utf-8")
            (ed / "EP0001-a.md").write_text(
                "# EP0001: A\n\n> **Status:** In Progress\n\n"
                "## Story Breakdown\n\n- [ ] [BG0001](../bugs/BG0001-x.md) - the unit\n\n"
                "## Definition of Done\n\n"
                "- [ ] Verify BG0001 fix is documented in the README\n",
                encoding="utf-8")
            drift = reconcile.epic_breakdown_drift(root)
            self.assertEqual(len(drift), 1)          # ONLY the breakdown box
            res = reconcile.apply_breakdown(root)
            self.assertEqual(res["synced"], ["BG0001"])
            text = (ed / "EP0001-a.md").read_text(encoding="utf-8")
            self.assertIn("- [x] [BG0001]", text)                       # breakdown synced
            self.assertIn("- [ ] Verify BG0001 fix is documented", text)  # DoD untouched

    def test_status_less_unit_asserts_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"; ed.mkdir(parents=True)
            bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            (bd / "BG0002-y.md").write_text("# BG0002: y\n\nno status field\n",
                                            encoding="utf-8")
            (ed / "EP0001-a.md").write_text(
                "# EP0001: A\n\n> **Status:** In Progress\n\n"
                "## Story Breakdown\n\n- [x] [BG0002](../bugs/BG0002-y.md)\n",
                encoding="utf-8")
            self.assertEqual(reconcile.epic_breakdown_drift(root), [])
            self.assertEqual(reconcile.apply_breakdown(root)["synced"], [])

    def test_detect_runs_in_the_default_sweep(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(Path(d))
            rc = reconcile.main(["detect", "--root", str(root)])
            self.assertEqual(rc, 1)  # breakdown drift alone must make detect non-zero


class EpicStatusStaleTests(unittest.TestCase):
    """BG0503: an epic still live over a breakdown whose every declared child is terminal.

    THE MUTANT, named before the tests: delete the `epic_status_stale_drift` call from
    `detect_all`'s epics scope, or invert `if sdlc_md.is_terminal_status("epic", canon): continue`.
    Either leaves a Draft epic with every child Done reported as clean, which is the exact tree
    this bug was filed against - fifteen such epics over a `detect` printing `drift_items=0`.

    Driven through `reconcile.main(["detect"])` and not only the helper, because the defect was
    never in the comparison: it was that no sweep performed one. A helper test would have passed
    on the day the bug was filed.
    """

    @staticmethod
    def _epic(root: Path, body: str) -> Path:
        d = root / "sdlc-studio" / "epics"
        d.mkdir(parents=True, exist_ok=True)
        (d / "EP0001-a.md").write_text(body, encoding="utf-8")
        return root

    @staticmethod
    def _unit(root: Path, rel: str, fname: str, status: str) -> None:
        d = root / "sdlc-studio" / rel
        d.mkdir(parents=True, exist_ok=True)
        rec = fname.split("-", 1)[0]
        (d / fname).write_text(f"# {rec}: x\n\n> **Status:** {status}\n", encoding="utf-8")

    def _finished(self, root: Path, epic_status: str = "Draft") -> Path:
        """An epic in `epic_status` whose two declared children are both terminal."""
        self._unit(root, "stories", "US0001-z.md", "Done")
        self._unit(root, "bugs", "BG0001-x.md", "Fixed")
        return self._epic(root,
                          f"# EP0001: A\n\n> **Status:** {epic_status}\n\n## Story Breakdown\n\n"
                          "- [x] [US0001](../stories/US0001-z.md)\n"
                          "- [x] [BG0001](../bugs/BG0001-x.md)\n")

    def test_a_live_epic_over_a_finished_breakdown_is_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            drift = reconcile.epic_status_stale_drift(self._finished(Path(d)))
            self.assertEqual([("EP0001", "epic-status-stale")],
                             [(x["id"], x["kind"]) for x in drift])
            self.assertEqual(2, drift[0]["children"])
            self.assertIn("transition.py set --id EP0001 --status Done", drift[0]["fix"])

    def test_the_default_sweep_reports_it_and_detect_exits_non_zero(self) -> None:
        """The half that matters. The bug was a detector nobody called, so a passing helper
        proves nothing about the tree an operator actually runs `detect` over."""
        with tempfile.TemporaryDirectory() as d:
            root = self._finished(Path(d))
            _per_type, all_drift = reconcile.detect_all(root, None)
            self.assertIn("epic-status-stale", {x["kind"] for x in all_drift})
            self.assertEqual(1, reconcile.main(["detect", "--root", str(root)]))

    def test_a_terminal_epic_is_not_reported(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual([], reconcile.epic_status_stale_drift(
                self._finished(Path(d), epic_status="Done")))

    def test_one_live_child_holds_the_epic_open(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "stories", "US0001-z.md", "Done")
            self._unit(root, "bugs", "BG0001-x.md", "Open")
            self._epic(root, "# EP0001: A\n\n> **Status:** Draft\n\n## Story Breakdown\n\n"
                             "- [x] [US0001](../stories/US0001-z.md)\n"
                             "- [ ] [BG0001](../bugs/BG0001-x.md)\n")
            self.assertEqual([], reconcile.epic_status_stale_drift(root))

    def test_a_deferred_child_is_neither_finished_nor_live(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "stories", "US0001-z.md", "Done")
            self._unit(root, "stories", "US0002-w.md", "Deferred")
            self._epic(root, "# EP0001: A\n\n> **Status:** Draft\n\n## Story Breakdown\n\n"
                             "- [x] [US0001](../stories/US0001-z.md)\n"
                             "- [x] [US0002](../stories/US0002-w.md)\n")
            self.assertEqual([], reconcile.epic_status_stale_drift(root))

    def test_an_unresolvable_child_is_unknown_not_finished(self) -> None:
        """A founding epic's placeholder stubs resolve to no file. Closing the epic off the
        subset that happens to resolve is how six of this repo's oldest epics would be
        declared complete on a census that can see none of their children."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "stories", "US0001-z.md", "Done")
            self._epic(root, "# EP0001: A\n\n> **Status:** Draft\n\n## Story Breakdown\n\n"
                             "- [x] [US0001](../stories/US0001-z.md)\n"
                             "- [x] US9999 - placeholder stub, no backing file\n")
            self.assertEqual([], reconcile.epic_status_stale_drift(root))

    def test_an_epic_declaring_no_breakdown_asserts_no_rollup(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._epic(Path(d), "# EP0001: A\n\n> **Status:** Draft\n\nNo breakdown here.\n")
            self.assertEqual([], reconcile.epic_status_stale_drift(root))

    def test_apply_never_writes_this_one(self) -> None:
        """Detect-only by design: closing an epic is a transition, and `transition.py set` is
        where the epic's own gates live. The mutant is an applier that writes `Done` into the
        file - it would route round them, and this asserts the status is untouched by a full
        `apply` that has just seen the drift."""
        with tempfile.TemporaryDirectory() as d:
            root = self._finished(Path(d))
            epath = root / "sdlc-studio" / "epics" / "EP0001-a.md"
            before = epath.read_text(encoding="utf-8")
            reconcile.main(["apply", "--root", str(root)])
            self.assertIn("> **Status:** Draft", epath.read_text(encoding="utf-8"))
            self.assertEqual(before.count("Status:"),
                             epath.read_text(encoding="utf-8").count("Status:"))
            self.assertEqual(1, len(reconcile.epic_status_stale_drift(root)))  # still reported

    # BG1551: a Done epic none of whose children was delivered. The live lane skips every
    # terminal epic, so such an epic and the request it decomposes read as delivered.

    def _ruled_out(self, root: Path, epic_status: str = "Done") -> Path:
        """An epic in `epic_status` whose two declared children were both ruled out."""
        self._unit(root, "stories", "US0001-z.md", "Superseded")
        self._unit(root, "stories", "US0002-w.md", "Won't Implement")
        self._epic(root, f"# EP0001: A\n\n> **Status:** {epic_status}\n\n## Story Breakdown\n\n"
                         "- [x] [US0001](../stories/US0001-z.md)\n"
                         "- [x] [US0002](../stories/US0002-w.md)\n")
        return self._indexed(root, epic_status)

    @staticmethod
    def _naming(drift: list[dict], eid: str = "EP0001") -> list[dict]:
        return [x for x in drift if x.get("id") == eid]

    @staticmethod
    def _indexed(root: Path, status: str) -> Path:
        """EP0001's index row, so the sweep's row lanes have nothing to say about it."""
        (root / "sdlc-studio" / "epics" / "_index.md").write_text(
            "# Epics\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| [EP0001](EP0001-a.md) | A | {status} |\n", encoding="utf-8")
        return root

    def test_a_done_epic_over_all_superseded_children_is_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d))
            _per_type, all_drift = reconcile.detect_all(root, None)
            items = self._naming(all_drift)
            self.assertEqual(1, len(items), items)
            item = items[0]
            self.assertEqual(("epic-status-stale", "Done", "Superseded", 2),
                             (item["kind"], item["file_status"], item["derived"],
                              item["children"]))
            self.assertIn("transition.py set --id EP0001 --status Superseded", item["fix"])
            self.assertIn("`Done`", item["fix"])
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(1, reconcile.main(["detect", "--root", str(root)]))
            self.assertRegex(out.getvalue(), r"epic-status-stale EP0001: EP0001 is `Done`")
            # The epics scope runs the lane too, and the live lane (settle's input) never sees it.
            self.assertEqual(1, len(self._naming(reconcile.detect_all(root, "epics")[1])))
            self.assertEqual([], reconcile.epic_status_stale_drift(root))

    def test_the_draft_control_is_still_the_live_lane(self) -> None:
        # The bug's positive control: the same children under a Draft epic are the live lane's.
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d), epic_status="Draft")
            self.assertEqual("Superseded", reconcile.epic_status_stale_drift(root)[0]["target"])
            self.assertEqual([], reconcile.epic_terminal_undelivered_drift(root))

    def test_a_done_epic_over_a_delivered_child_is_not_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "stories", "US0001-z.md", "Done")
            self._unit(root, "stories", "US0002-w.md", "Superseded")
            self._epic(root, "# EP0001: A\n\n> **Status:** Done\n\n## Story Breakdown\n\n"
                             "- [x] [US0001](../stories/US0001-z.md)\n"
                             "- [x] [US0002](../stories/US0002-w.md)\n")
            self.assertEqual([], self._naming(reconcile.detect_all(self._indexed(root, "Done"),
                                                                   None)[1]))

    def test_a_terminal_epic_the_lane_cannot_judge_is_not_drift(self) -> None:
        # Each is silent for its own reason: a Superseded epic is a ruling on its face; a live,
        # Deferred or unresolvable child is not a finished breakdown; no breakdown, no roll-up.
        cases = {
            "superseded epic": ("Superseded", "Done", "Superseded", ""),
            "superseded epic, nothing delivered": ("Superseded", "Superseded", "Won't Implement",
                                                   ""),
            "live child": ("Done", "Superseded", "Draft", ""),
            "deferred child": ("Done", "Superseded", "Deferred", ""),
            "unresolvable child": ("Done", "Superseded", "Superseded",
                                   "- [x] US9999 - placeholder stub\n"),
        }
        for name, (epic, first, second, extra) in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self._unit(root, "stories", "US0001-z.md", first)
                self._unit(root, "stories", "US0002-w.md", second)
                self._epic(root, f"# EP0001: A\n\n> **Status:** {epic}\n\n## Story Breakdown\n\n"
                                 "- [x] [US0001](../stories/US0001-z.md)\n"
                                 f"- [x] [US0002](../stories/US0002-w.md)\n{extra}")
                self.assertEqual([], reconcile.epic_terminal_undelivered_drift(root))
        with tempfile.TemporaryDirectory() as d:
            root = self._epic(Path(d), "# EP0001: A\n\n> **Status:** Done\n\nNo breakdown.\n")
            self.assertEqual([], reconcile.epic_terminal_undelivered_drift(root))

    def test_apply_reports_a_terminal_epic_and_does_not_rewrite_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d))
            epath = root / "sdlc-studio" / "epics" / "EP0001-a.md"
            before = epath.read_text(encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                reconcile.main(["apply", "--root", str(root)])
                reconcile.main(["apply", "--root", str(root), "--format", "json"])
            self.assertEqual(before, epath.read_text(encoding="utf-8"))
            drift = reconcile.detect_all(root, None)[1]
            self.assertEqual(1, len(self._naming(drift)))   # still reported
            # ... and counted: no commit-time settle claims it, since none would write it.
            self.assertEqual([], self._naming(reconcile.settled_items(root, drift)))
            self.assertNotIn("target", self._naming(drift)[0])

    def test_the_commit_gate_reports_it_without_refusing(self) -> None:
        # The owner's call: carried as `blocked_by`, which the gate's tally reports, not counts.
        spec = importlib.util.spec_from_file_location("gate_for_bg1551",
                                                      SCRIPT_PATH.parent / "gate.py")
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d))
            item = reconcile.epic_terminal_undelivered_drift(root)[0]
            self.assertIn("owner decides", item["blocked_by"])
            self.assertEqual(1, gate.reconcile_drift_tally(str(root))["blocked"])

    def test_a_recorded_ruling_keeps_a_done_epic(self) -> None:
        # The ruling the fix names, recorded with the command it names, is honoured.
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d))
            fix = reconcile.epic_terminal_undelivered_drift(root)[0]["fix"]
            self.assertIn("transition.py annotate --id EP0001 --field Decision-Override", fix)
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_PATH.parent / "transition.py"), "annotate", "--id",
                 "EP0001", "--field", "Decision-Override", "--value", "met by US0002's successor",
                 "--root", str(root)], capture_output=True, text=True, timeout=120, check=False)
            self.assertEqual(0, proc.returncode, proc.stderr)
            self.assertEqual([], reconcile.epic_terminal_undelivered_drift(root))
            self.assertEqual([], self._naming(reconcile.detect_all(root, None)[1]))

    def test_an_empty_ruling_is_not_a_ruling(self) -> None:
        # A Decision-Override line with nothing after it records no ruling, so the epic is
        # still reported; the field reader returns such a line as whitespace, not empty.
        with tempfile.TemporaryDirectory() as d:
            root = self._ruled_out(Path(d))
            epath = root / "sdlc-studio" / "epics" / "EP0001-a.md"
            epath.write_text(epath.read_text(encoding="utf-8").replace(
                "> **Status:** Done\n", "> **Status:** Done\n> **Decision-Override:**   \n", 1),
                encoding="utf-8")
            self.assertEqual(1, len(reconcile.epic_terminal_undelivered_drift(root)))

    def test_the_kind_is_registered_and_carries_a_remediation_hint(self) -> None:
        self.assertIn("epic-status-stale", reconcile.DRIFT_KINDS)
        hint = sdlc_md.REMEDIATION["reconcile"]["epic-status-stale"]
        self.assertIn("transition.py set", hint)
        self.assertIn("apply", hint)
        # Each shape the lane reports is named with the command that clears it: the terminal
        # epic with nothing delivered, and the not-yet-started epic with a moved child.
        self.assertIn("--field Decision-Override", hint)
        self.assertIn("never rewritten", hint)
        self.assertRegex(hint, r"Draft, Ready or Approved epic .* In Progress, and `reconcile "
                               r"apply` moves it")
        self.assertIn("one whose own gates refuse the move is reported with the refusal", hint)


class EpicPartialDeliveryTests(unittest.TestCase):
    """BG1552: an epic not yet started with a child delivered or under way derives In Progress.

    The live lane derives an epic only once every child is terminal, so a partly delivered epic
    kept its minted status over a `detect` reporting nothing. Driven through `reconcile.main`.
    """

    def setUp(self) -> None:
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.rows: list[tuple[str, str]] = []

    def _story(self, sid: str, status: str) -> None:
        d = self.root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}-s.md").write_text(f"# {sid}: s\n\n> **Status:** {status}\n",
                                       encoding="utf-8")

    def _epic(self, eid: str, status: str, children: dict[str, str], extra: str = "") -> Path:
        for sid, st in children.items():
            self._story(sid, st)
        d = self.root / "sdlc-studio" / "epics"
        d.mkdir(parents=True, exist_ok=True)
        lines = "".join(f"- [ ] [{sid}](../stories/{sid}-s.md)\n" for sid in children)
        path = d / f"{eid}-e.md"
        path.write_text(f"# {eid}: e\n\n> **Status:** {status}\n\n## Story Breakdown\n\n"
                        f"{lines}{extra}", encoding="utf-8")
        self.rows.append((eid, status))
        (d / "_index.md").write_text(
            "# Epics\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            + "".join(f"| [{e}]({e}-e.md) | e | {s} |\n" for e, s in self.rows),
            encoding="utf-8")
        return path

    def _naming(self, eid: str, scope: str | None = None) -> list[dict]:
        return [x for x in reconcile.detect_all(self.root, scope)[1] if x.get("id") == eid]

    def _main(self, *argv: str) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = reconcile.main([*argv, "--root", str(self.root)])
        return code, out.getvalue(), err.getvalue()

    def _status(self, path: Path) -> str:
        return sdlc_md.extract_field(path.read_text(encoding="utf-8"), "Status")

    def _index_status(self, eid: str) -> str:
        text = (self.root / "sdlc-studio" / "epics" / "_index.md").read_text(encoding="utf-8")
        row = next(ln for ln in text.splitlines() if ln.startswith(f"| [{eid}]"))
        return row.strip("|").split("|")[2].strip()

    def test_a_draft_epic_with_a_done_child_is_reported_as_in_progress(self) -> None:
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        items = self._naming("EP0001")
        self.assertEqual(1, len(items), items)
        self.assertEqual(("epic-status-stale", "Draft", "In Progress", ["US0001"]),
                         (items[0]["kind"], items[0]["file_status"], items[0]["target"],
                          items[0]["moved"]))
        # A move settle makes at commit, so the commit gate does not count it.
        self.assertIsNone(items[0]["blocked_by"])
        self.assertEqual(items, reconcile.settled_items(self.root, items))
        self.assertIn("`reconcile settle` does so at commit", items[0]["fix"])
        code, out, _err = self._main("detect")
        self.assertEqual(1, code)
        self.assertRegex(out, r"epic-status-stale EP0001: EP0001 is `Draft` but .*\(US0001\).*"
                              r"derives `In Progress`")
        self.assertEqual(1, len(self._naming("EP0001", "epics")))

    def test_an_all_draft_epic_and_an_in_progress_epic_are_not_reported(self) -> None:
        self._epic("EP0002", "Ready", {"US0003": "In Progress", "US0004": "Draft"})
        self._epic("EP0003", "Draft", {"US0005": "Draft", "US0006": "Draft"})
        self._epic("EP0004", "In Progress", {"US0007": "Done", "US0008": "Draft"})
        self.assertEqual(["US0003"], [x["moved"] for x in self._naming("EP0002")][0])
        self.assertEqual([], self._naming("EP0003"))
        self.assertEqual([], self._naming("EP0004"))

    def test_apply_writes_in_progress_and_a_second_detect_is_clean(self) -> None:
        partly = self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        finished = self._epic("EP0005", "Draft", {"US0009": "Done", "US0010": "Done"})
        code, out, _err = self._main("apply")
        self.assertIn("moved EP0001 to In Progress", out)
        self.assertEqual("In Progress", self._status(partly))
        self.assertEqual("In Progress", self._index_status("EP0001"))
        self.assertEqual([], self._naming("EP0001"))
        # The finished epic is the live lane's: left at Draft, still reported there alone.
        self.assertEqual("Draft", self._status(finished))
        self.assertEqual(["Done"], [x.get("target") for x in self._naming("EP0005")])

    def test_apply_dry_run_and_json_report_without_writing(self) -> None:
        partly = self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        code, out, _err = self._main("apply", "--dry-run")
        self.assertIn("WOULD move EP0001 to In Progress", out)
        self.assertEqual("Draft", self._status(partly))
        code, out, _err = self._main("apply", "--dry-run", "--format", "json")
        self.assertEqual(["EP0001"], json.loads(out)["by_type"]["epic_progress"]["synced"])
        self.assertEqual("Draft", self._status(partly))
        code, out, _err = self._main("apply", "--format", "json")
        self.assertEqual("In Progress", self._status(partly))

    def test_a_refused_move_is_counted_and_named_and_never_forced(self) -> None:
        # A refusal the detector's dry run did not foresee: apply names it, and does not force
        # the move round the gate that refused it.
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        import transition  # noqa: PLC0415 - the module reconcile's lazy import resolves

        def refuse_unless_forced(*_args, dry_run=False, force=False, **_kw) -> None:
            if not (dry_run or force):
                raise ValueError("")
        with unittest.mock.patch.object(transition, "transition",
                                        side_effect=refuse_unless_forced):
            code, _out, err = self._main("apply")
            res = reconcile.apply_epic_partial_delivery(self.root)
        self.assertEqual(1, code)
        self.assertIn("could NOT move EP0001 -> In Progress: ValueError", err)
        self.assertEqual({"synced": [], "unapplied": [
            {"id": "EP0001", "target": "In Progress", "reason": "ValueError"}]}, res)

    def test_which_epics_and_children_count(self) -> None:
        # Approved is not started; Review is under way; Ready, Planned, ruled-out and Deferred
        # children are not; a Done child beside a Deferred or unresolvable one moves the epic.
        cases = [
            ("EP0011", "Approved", {"US0021": "Done", "US0022": "Draft"}, "", True),
            ("EP0012", "Draft", {"US0023": "Review", "US0024": "Draft"}, "", True),
            ("EP0013", "Draft", {"US0025": "Planned", "US0026": "Draft"}, "", False),
            ("EP0014", "Draft", {"US0027": "Superseded", "US0028": "Draft"}, "", False),
            ("EP0015", "Draft", {"US0029": "Done", "US0030": "Deferred"}, "", True),
            ("EP0016", "Draft", {"US0031": "Done"}, "- [ ] US9999 - placeholder stub\n", True),
            ("EP0017", "Done", {"US0032": "Done", "US0033": "Draft"}, "", False),
            ("EP0018", "Draft", {"US0034": "Ready", "US0035": "Draft"}, "", False),
        ]
        for eid, status, children, extra, want in cases:
            self._epic(eid, status, children, extra)
        got = {x["id"] for x in reconcile.epic_partial_delivery_drift(self.root)}
        self.assertEqual({eid for eid, *_rest, want in cases if want}, got)

    def test_a_commit_that_starts_a_story_is_settled_not_refused(self) -> None:
        # The commit hook settles before the gate reads drift: the epic moves with the story
        # started under it and is restaged, and the gate counts nothing on the way.
        import os  # noqa: PLC0415
        import gitutil  # noqa: PLC0415 - hermetic git for the fixture
        spec = importlib.util.spec_from_file_location("gate_for_bg1552",
                                                      SCRIPT_PATH.parent / "gate.py")
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        path = self._epic("EP0001", "Draft", {"US0001": "Ready", "US0002": "Draft"})
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"],
                    self.root)
        self._story("US0001", "In Progress")
        gitutil.git(["add", "-A"], self.root)
        tally = gate.reconcile_drift_tally(str(self.root))
        self.assertEqual(1, tally["settled"].get("epic-status-stale"), tally)
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            res = reconcile.settle(self.root)
            code, out, _err = self._main("settle")
        self.assertEqual(([("EP0001", "Draft", "In Progress")], []),
                         (res["started"], res["closed"]))
        self.assertIn("sdlc-studio/epics/EP0001-e.md", res["restaged"])
        self.assertEqual("In Progress", self._status(path))
        self.assertEqual("In Progress", self._index_status("EP0001"))
        self.assertEqual([], self._naming("EP0001"))
        self.assertEqual(0, gate.reconcile_drift_tally(str(self.root))["count"])
        staged = gitutil.git(["diff", "--cached", "--name-only"], self.root,
                            text=True).stdout.split()
        self.assertIn("sdlc-studio/epics/EP0001-e.md", staged)
        self.assertEqual(0, code)
        self.assertNotIn("EP0001", out)        # the second settle has nothing left to move

    def test_settle_names_the_start_it_makes(self) -> None:
        import os  # noqa: PLC0415
        import gitutil  # noqa: PLC0415 - hermetic git for the fixture
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            code, out, _err = self._main("settle")
        self.assertEqual(0, code)
        self.assertIn("settled EP0001: Draft -> In Progress (a breakdown unit is delivered or "
                      "under way)", out)

    def test_settle_leaves_a_start_that_derives_from_unstaged_edits(self) -> None:
        # The story was started in the working tree but not staged: settle moves nothing the
        # commit would not carry, and names why.
        import os  # noqa: PLC0415
        import gitutil  # noqa: PLC0415 - hermetic git for the fixture
        path = self._epic("EP0001", "Draft", {"US0001": "Ready", "US0002": "Draft"})
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)
        self._story("US0001", "In Progress")
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            res = reconcile.settle(self.root)
            code, out, _err = self._main("settle")
        self.assertEqual([], res["started"])
        self.assertEqual(["EP0001"], [eid for eid, _why in res["refused"]])
        self.assertIn("unstaged edits in sdlc-studio/stories/US0001-s.md", res["refused"][0][1])
        self.assertEqual("Draft", self._status(path))
        self.assertEqual(0, code)
        self.assertIn("left EP0001: its derived move was refused - it derives from unstaged "
                      "edits", out)

    def _require_full_sections(self) -> Path:
        cfg = self.root / "sdlc-studio" / ".config.yaml"
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text("quality:\n  require_full_sections: true\n", encoding="utf-8")
        return cfg

    def _gate(self):
        spec = importlib.util.spec_from_file_location("gate_for_bg1552",
                                                      SCRIPT_PATH.parent / "gate.py")
        gate = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(gate)
        return gate

    def _refusal(self, eid: str) -> str:
        import transition  # noqa: PLC0415 - the module reconcile's lazy import resolves
        with self.assertRaises(ValueError) as refused:
            transition.transition(self.root, eid, "In Progress", dry_run=True)
        return str(refused.exception).strip().splitlines()[0]

    def test_an_epic_whose_own_gates_refuse_the_move_is_reported_blocked_and_left(self) -> None:
        # A gate on the epic refuses In Progress: detect still names it, with the refusal and
        # the remedy it gives under `blocked_by`, so the commit gate reports it without counting
        # it, and apply leaves it where the gate holds it.
        cfg = self._require_full_sections()
        path = self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        reason = self._refusal("EP0001")
        self.assertIn("`artifact.py promote --id <id> --to full`", reason)
        items = self._naming("EP0001")
        self.assertEqual(1, len(items), items)
        self.assertEqual(("epic-status-stale", "Draft", "In Progress", ["US0001"], reason),
                         (items[0]["kind"], items[0]["file_status"], items[0]["target"],
                          items[0]["moved"], items[0]["blocked_by"]))
        self.assertEqual([], reconcile.settled_items(self.root, items))
        code, out, _err = self._main("detect")
        self.assertEqual(1, code)
        self.assertIn("epic-status-stale EP0001: EP0001 is `Draft` but its breakdown has work "
                      "delivered or under way (US0001), so it derives `In Progress`, but its "
                      f"own gates refuse the move: {reason} - clear that first", out)
        tally = self._gate().reconcile_drift_tally(str(self.root))
        self.assertEqual(1, tally["blocked"], tally)
        self.assertNotIn("epic-status-stale", tally["settled"])
        code, out, err = self._main("apply")
        self.assertEqual(1, code)
        self.assertIn(f"could NOT move EP0001 -> In Progress: {reason}", err)
        self.assertNotIn("moved EP0001", out)
        self.assertEqual("Draft", self._status(path))
        self.assertEqual("Draft", self._index_status("EP0001"))
        self.assertEqual([reason], [x["blocked_by"] for x in self._naming("EP0001")])
        self.assertEqual(0, self._gate().reconcile_drift_tally(str(self.root))["count"])
        # The positive control: the same tree without the policy is free and settled.
        cfg.write_text("", encoding="utf-8")
        items = self._naming("EP0001")
        self.assertEqual([None], [x.get("blocked_by") for x in items])
        self.assertEqual(items, reconcile.settled_items(self.root, items))

    def test_settle_never_forces_a_start_its_gates_refuse(self) -> None:
        # A refusal at settle's own move (the detector's dry run passed): the epic is left and
        # the refusal recorded, not forced round the gate that refused it.
        import os  # noqa: PLC0415
        import gitutil  # noqa: PLC0415 - hermetic git for the fixture
        import transition  # noqa: PLC0415 - the module reconcile's lazy import resolves
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)

        def refuse_unless_forced(*_args, dry_run=False, force=False, **_kw) -> None:
            if not (dry_run or force):
                raise ValueError("held")
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True), \
                unittest.mock.patch.object(transition, "transition",
                                           side_effect=refuse_unless_forced):
            res = reconcile.settle(self.root)
        self.assertEqual(([], [("EP0001", "held")]), (res["started"], res["refused"]))

    def test_a_refusal_with_no_message_is_named_by_its_type(self) -> None:
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        import transition  # noqa: PLC0415 - the module reconcile's lazy import resolves
        with unittest.mock.patch.object(transition, "transition", side_effect=ValueError("")):
            items = self._naming("EP0001")
        self.assertEqual(["ValueError"], [x["blocked_by"] for x in items])

    def test_a_commit_under_an_epic_its_gates_hold_is_not_refused(self) -> None:
        # The commit hook's path when the epic's own gates refuse the move: settle leaves it,
        # naming the refusal, restages nothing for it, and the gate counts nothing.
        import os  # noqa: PLC0415
        import gitutil  # noqa: PLC0415 - hermetic git for the fixture
        self._require_full_sections()
        path = self._epic("EP0001", "Draft", {"US0001": "Ready", "US0002": "Draft"})
        gitutil.git(["init", "-q"], self.root)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"],
                    self.root)
        self._story("US0001", "In Progress")
        gitutil.git(["add", "-A"], self.root)
        reason = self._refusal("EP0001")
        with unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            res = reconcile.settle(self.root)
            code, out, _err = self._main("settle")
        self.assertEqual(([], [("EP0001", reason)]), (res["started"], res["refused"]))
        self.assertNotIn("sdlc-studio/epics/EP0001-e.md", res["restaged"])
        self.assertEqual("Draft", self._status(path))
        self.assertEqual(0, code)
        self.assertIn(f"left EP0001: its derived move was refused - {reason}", out)
        tally = self._gate().reconcile_drift_tally(str(self.root))
        self.assertEqual((0, 1), (tally["count"], tally["blocked"]), tally)

    def test_a_sprint_close_passes_over_an_epic_its_gates_hold(self) -> None:
        # The close's reconcile step goes on when the only drift is an epic its gates hold.
        sprint = importlib.util.module_from_spec(importlib.util.spec_from_file_location(
            "sprint_for_bg1552", SCRIPT_PATH.parent / "sprint.py"))
        sprint.__spec__.loader.exec_module(sprint)
        self._require_full_sections()
        path = self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        self._main("apply")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            ok, detail, remedy = sprint._close_reconcile(self.root, None, {})
        self.assertEqual((True, "no mechanical drift; 1 item(s) awaiting a decision (EP0001) - "
                                "reported, not clearable by apply", ""), (ok, detail, remedy))
        self.assertEqual("Draft", self._status(path))

    def test_reference_epic_states_the_rule_the_script_holds(self) -> None:
        # The page's In Progress line names Done children and every status the lane moves.
        page = (SCRIPT_PATH.parent.parent / "reference-epic.md").read_text(encoding="utf-8")
        line = next(ln for ln in page.splitlines() if "→ Epic In Progress" in ln)
        self.assertIn("Done while others remain open", line)
        vocab = sdlc_md.STATUS_VOCAB["epic"]
        for status in vocab[:vocab.index("In Progress")]:
            with self.subTest(status=status):
                self.assertIn(status, line)
        self.assertIn("`apply` moves it", line)
        self.assertIn("names the refusal where they do not", line)

    def test_a_vocabulary_without_in_progress_has_no_partial_lane(self) -> None:
        self._epic("EP0001", "Draft", {"US0001": "Done", "US0002": "Draft"})
        with unittest.mock.patch.dict(sdlc_md.STATUS_VOCAB,
                                      {"epic": ["Draft", "Ready", "Done", "Superseded"]}):
            self.assertEqual([], reconcile.epic_partial_delivery_drift(self.root))
        self.assertEqual(1, len(reconcile.epic_partial_delivery_drift(self.root)))


class EraDivergenceTests(unittest.TestCase):
    """Multi-user era warning: config says v2 but v3 ULID ids exist in the workspace -
    another writer is on v3 (or config is stale). Advisory only, one direction only."""

    def test_v2_config_with_v3_ids_warns(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            (bd / "BG-01JQK3F8-x.md").write_text("# BG-01JQK3F8: x\n\n> **Status:** Open\n",
                                                 encoding="utf-8")
            note = reconcile.era_divergence_advisory(root)  # no config -> schema 2
            self.assertIsNotNone(note)
            self.assertIn("era divergence", note)
            self.assertIn("BG-01JQK3F8", note)

    def test_v3_config_with_mixed_ids_is_silent(self) -> None:
        # forward-only adopt keeps sequential ids beside ULIDs - NOT divergence
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text("schema_version: 3\n",
                                                               encoding="utf-8")
            bd = root / "sdlc-studio" / "bugs"; bd.mkdir()
            (bd / "BG0001-old.md").write_text("# BG0001: old\n\n> **Status:** Open\n",
                                              encoding="utf-8")
            (bd / "BG-01JQK3F8-new.md").write_text("# BG-01JQK3F8: new\n\n> **Status:** Open\n",
                                                   encoding="utf-8")
            self.assertIsNone(reconcile.era_divergence_advisory(root))

    def test_pure_v2_is_silent(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bd = root / "sdlc-studio" / "bugs"; bd.mkdir(parents=True)
            (bd / "BG0001-x.md").write_text("# BG0001: x\n\n> **Status:** Open\n",
                                            encoding="utf-8")
            self.assertIsNone(reconcile.era_divergence_advisory(root))


class MetaIndexTests(unittest.TestCase):
    """retros/ and reviews/ coverage: row presence only, house columns tolerated, the meta id
    namespace (RETRO/RV) that the pipeline id regexes exclude."""

    @staticmethod
    def _reviews(root: Path, files: list[str], rows: list[str]) -> None:
        d = root / "sdlc-studio" / "reviews"
        d.mkdir(parents=True, exist_ok=True)
        for f in files:
            (d / f).write_text(f"# {f}\n\n> **Date:** 2026-07-01\n", encoding="utf-8")
        body = "| ID | Title | Date |\n| --- | --- | --- |\n" + "".join(rows)
        (d / "_index.md").write_text("# Review Index\n\n" + body, encoding="utf-8")

    def test_clean_when_every_file_has_a_row(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md", "RV0002-b.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n",
                           "| [RV-0002](RV0002-b.md) | B | 2026-07-01 |\n"])
            self.assertEqual(reconcile.meta_index_drift(root), [])

    def test_missing_row_detected(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md", "RV0002-b.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n"])
            drift = reconcile.meta_index_drift(root)
            self.assertEqual([(x["kind"], x["id"]) for x in drift], [("missing-row", "RV-0002")])

    def test_orphan_row_detected(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n",
                           "| [RV-0009](RV0009-gone.md) | Gone | 2026-07-01 |\n"])
            drift = reconcile.meta_index_drift(root)
            self.assertEqual([(x["kind"], x["id"]) for x in drift], [("orphan-row", "RV-0009")])

    def test_non_numbered_neighbours_are_not_census(self) -> None:
        # LATEST.md, prompts and rehearsal notes live in reviews/ but are not numbered
        # artefacts - they must never be flagged as a missing row.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n"])
            rv = root / "sdlc-studio" / "reviews"
            (rv / "LATEST.md").write_text("# latest\n", encoding="utf-8")
            (rv / "repo-review-prompt.md").write_text("# prompt\n", encoding="utf-8")
            self.assertEqual(reconcile.meta_index_drift(root), [])

    def test_second_non_id_table_cannot_phantom_a_row(self) -> None:
        # iter_tables yields every separator table; a summary/second table whose prose
        # matches RV-?0*\d+ must NOT be read as an index row (it would mask real drift).
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rv = root / "sdlc-studio" / "reviews"
            rv.mkdir(parents=True, exist_ok=True)
            (rv / "RV0001-a.md").write_text("# a\n> **Date:** 2026-07-01\n", encoding="utf-8")
            (rv / "RV0002-b.md").write_text("# b\n> **Date:** 2026-07-01\n", encoding="utf-8")
            (rv / "_index.md").write_text(
                "# Review Index\n\n"
                "| Bucket | Note |\n| --- | --- |\n| misc | see RV0002 for context |\n\n"
                "| ID | Title | Date |\n| --- | --- | --- |\n"
                "| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n",
                encoding="utf-8")
            # RV-0002 is genuinely missing its row; the phantom 'RV0002' in the note table
            # must not suppress that finding.
            drift = reconcile.meta_index_drift(root)
            self.assertEqual([(x["kind"], x["id"]) for x in drift], [("missing-row", "RV-0002")])

    def test_missing_index_reported(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rv = root / "sdlc-studio" / "reviews"
            rv.mkdir(parents=True, exist_ok=True)
            (rv / "RV0001-a.md").write_text("# a\n", encoding="utf-8")
            drift = reconcile.meta_index_drift(root)
            self.assertIn(("missing-index", "review"),
                          [(x["kind"], x["type"]) for x in drift])

    def test_apply_appends_missing_row_header_driven(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md", "RV0002-b.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n"])
            res = reconcile.apply_meta(root)
            self.assertEqual(res["appended"], ["RV-0002"])
            self.assertEqual(reconcile.meta_index_drift(root), [])  # now clean
            text = (root / "sdlc-studio" / "reviews" / "_index.md").read_text(encoding="utf-8")
            self.assertIn("[RV-0002](RV0002-b.md)", text)

    def test_detect_scope_meta_and_all_include_meta(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._reviews(root, ["RV0001-a.md", "RV0002-b.md"],
                          ["| [RV-0001](RV0001-a.md) | A | 2026-07-01 |\n"])
            # scope 'meta' runs ONLY the meta lane (exit 1 on drift)
            self.assertEqual(reconcile.main(["detect", "--scope", "meta", "--root", str(root)]), 1)
            # a single pipeline scope must NOT drag meta drift in
            self.assertEqual(reconcile.main(["detect", "--scope", "bugs", "--root", str(root)]), 0)


class DeadRowLinkTests(unittest.TestCase):
    """BG0135: the index is DERIVED, and reconcile is what makes that true - in BOTH
    directions. An index row that LINKS an artefact file is asserting that file exists;
    when the file is gone the row is a phantom, whatever its status.

    The blind spot was the status gate: a freshly-filed CR is `Proposed`, and a
    `Proposed` row with no file was read as an intentional reservation, so deleting the
    file left a phantom row that `detect` (drift_items=0), `apply` ("changed 0 row(s)")
    and `validate` (errors=0) all called clean. A reservation has no link; a link is a
    promise. Drive the public CLI - a guard that cannot fail is not a guard.
    """

    BASE = ("# CRs\n\n"
            "| Status | Count |\n| --- | --- |\n| Proposed | 1 |\n| **Total** | **1** |\n\n"
            "## All Changes\n\n"
            "| ID | Title | Status |\n| --- | --- | --- |\n")

    def _repo(self, d: str, rows: str) -> Path:
        root = Path(d)
        cd = root / "sdlc-studio" / "change-requests"
        cd.mkdir(parents=True)
        (cd / "_index.md").write_text(self.BASE + rows, encoding="utf-8")
        return root

    def _detect(self, root: Path):
        return reconcile.detect_type("cr", root)["drift"]

    def test_proposed_row_linking_a_deleted_file_is_drift(self) -> None:
        # The exact BG0135 repro: file a CR (Proposed), delete its file, keep the row.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            drift = self._detect(root)
            kinds = {x["kind"] for x in drift}
            self.assertIn("dead-row-link", kinds)
            item = next(x for x in drift if x["kind"] == "dead-row-link")
            self.assertEqual(item["id"], "CR-0261")
            self.assertIn("CR0261-probe.md", item["file"])       # names the missing file
            # and the CLI must FAIL, not merely mention it
            self.assertEqual(reconcile.main(["detect", "--root", str(root)]), 1)

    def test_row_whose_file_exists_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            (root / "sdlc-studio" / "change-requests" / "CR0261-probe.md").write_text(
                "# CR-0261: Probe\n\n> **Status:** Proposed\n", encoding="utf-8")
            self.assertEqual(self._detect(root), [])
            self.assertEqual(reconcile.main(["detect", "--root", str(root)]), 0)

    def test_unlinked_reservation_row_is_still_not_drift(self) -> None:
        # The reservation exemption survives: a Proposed row with NO link claims no file.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| CR-0262 | Reserved | Proposed |\n")
            self.assertEqual(self._detect(root), [])

    def test_dead_link_and_orphan_row_are_not_double_counted(self) -> None:
        # A Complete row with a dead link is ONE finding (the precise one), not two.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0263](CR0263-gone.md) | Gone | Complete |\n")
            kinds = [x["kind"] for x in self._detect(root) if x["kind"] in
                     ("dead-row-link", "orphan-row")]
            self.assertEqual(kinds, ["dead-row-link"])

    def test_apply_never_prunes_a_dead_row_by_default(self) -> None:
        # A missing file can be a bad checkout, an in-flight rename or an unstaged file.
        # apply must NOT silently delete the row; detect must keep reporting it.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            reconcile.main(["apply", "--root", str(root)])
            text = (root / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertIn("CR-0261", text)
            self.assertIn("dead-row-link", {x["kind"] for x in self._detect(root)})

    def test_apply_warns_loudly_about_the_row_it_will_not_prune(self) -> None:
        # "changed 0 row(s)" over a phantom is how this survived the whole gate. apply
        # declines to prune, but it must never be SILENT about what it left behind.
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                reconcile.main(["apply", "--root", str(root)])
            self.assertIn("CR-0261", err.getvalue())
            self.assertIn("CR0261-probe.md", err.getvalue())

    def test_prune_orphans_flag_removes_the_row_and_recomputes_counts(self) -> None:
        # ...and only when the operator explicitly asks for it.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| [CR-0261](CR0261-probe.md) | Probe | Proposed |\n")
            reconcile.main(["apply", "--prune-orphans", "--root", str(root)])
            text = (root / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertNotIn("CR-0261", text)
            self.assertIn("| **Total** | **0** |", text)   # summary follows the rows
            self.assertEqual(self._detect(root), [])

    def test_archived_row_resolves_file_relative(self) -> None:
        # archive.py moves the ROW to `<type>/archive/<release>/` and leaves the FILE in the type
        # dir, so the archived row carries a `../../`-relative link back to it (BG0137). It
        # resolves file-relative to the sub-index - not a phantom. (BG0142 removed the old type-dir
        # fallback that tolerated a bare-name link; the correct form is the relative one.)
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "")
            cd = root / "sdlc-studio" / "change-requests"
            (cd / "CR0100-shipped.md").write_text(
                "# CR-0100: Shipped\n\n> **Status:** Complete\n", encoding="utf-8")
            arch = cd / "archive" / "v1.0.0"
            arch.mkdir(parents=True)
            (arch / "cr.md").write_text(
                "| ID | Status |\n| --- | --- |\n"
                "| [CR-0100](../../CR0100-shipped.md) | Complete |\n",
                encoding="utf-8")
            self.assertNotIn("dead-row-link", {x["kind"] for x in self._detect(root)})

    def test_archived_row_with_no_file_is_reported_but_never_pruned_here(self) -> None:
        # A phantom in an archive sub-index is reported - but archive.py is the ONE archive
        # writer, so reconcile refuses to edit its files and says so (exit 1, nothing lost).
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "")
            arch = root / "sdlc-studio" / "change-requests" / "archive" / "v1.0.0"
            arch.mkdir(parents=True)
            sub = arch / "cr.md"
            sub.write_text(
                "| ID | Status |\n| --- | --- |\n| [CR-0101](CR0101-gone.md) | Complete |\n",
                encoding="utf-8")
            self.assertIn("dead-row-link", {x["kind"] for x in self._detect(root)})
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = reconcile.main(["apply", "--prune-orphans", "--root", str(root)])
            self.assertEqual(rc, 1)                               # asked, could not comply
            self.assertIn("CR-0101", sub.read_text(encoding="utf-8"))   # row untouched
            self.assertIn("archive", err.getvalue())

    def test_prune_leaves_an_unlinked_orphan_row_alone(self) -> None:
        # An inline-only record (no link) holds its ONLY copy in that row - never prune it.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "| CR-0264 | inline-only | Complete |\n")
            reconcile.main(["apply", "--prune-orphans", "--root", str(root)])
            text = (root / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertIn("inline-only", text)
            self.assertIn("orphan-row", {x["kind"] for x in self._detect(root)})


class EpicDerivedPointTotalTests(unittest.TestCase):
    """CR0268: an epic's point total is DERIVED - the sum of its stories' points, recomputed by
    reconcile so it can never drift from the stories beneath it. An epic is T-shirt sized (Size),
    never pointed, and a Size is never summed into the roll-up."""

    @staticmethod
    def _fixture(root: Path, declared: str = "0", points=(3, 5, 2)) -> Path:
        ed = root / "sdlc-studio" / "epics"
        ed.mkdir(parents=True, exist_ok=True)
        (ed / "EP0001-alpha.md").write_text(
            "# EP0001: Alpha\n\n> **Status:** In Progress\n\n## Sizing\n\n"
            "**Size:** L\n\n"
            "_T-shirt estimate, made before decomposition._\n\n"
            f"**Derived Point Total:** {declared}\n\n"
            "_DERIVED - recomputed by reconcile._\n", encoding="utf-8")
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True, exist_ok=True)
        for i, p in enumerate(points, 1):
            (sd / f"US000{i}-s{i}.md").write_text(
                f"# US000{i}: Story {i}\n\n> **Status:** Draft\n"
                f"> **Epic:** EP0001\n> **Points:** {p}\n", encoding="utf-8")
        return root

    def test_roll_up_is_the_sum_of_story_points(self) -> None:
        # Three stories of 3+5+2 have a DERIVED total of 10; a stale declared 0 is drift, and
        # apply writes the computed 10. The load-bearing behaviour.
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(Path(d), declared="0")
            self.assertEqual([(x["id"], x["kind"]) for x in reconcile.epic_points_drift(root)],
                             [("EP0001", "epic-points-stale")])
            reconcile.apply_epic_points(root)
            text = (root / "sdlc-studio" / "epics" / "EP0001-alpha.md").read_text(encoding="utf-8")
            self.assertIn("**Derived Point Total:** 10", text)
            self.assertIn("_DERIVED - recomputed by reconcile._", text)  # the note survives
            self.assertEqual(reconcile.epic_points_drift(root), [])          # now clean
            self.assertEqual(reconcile.apply_epic_points(root)["synced"], [])  # idempotent

    def test_changing_a_story_updates_the_epic_total(self) -> None:
        # In sync at 10, then a story goes 3 -> 8: the roll-up must follow to 15.
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(Path(d), declared="10")
            self.assertEqual(reconcile.epic_points_drift(root), [])
            s1 = root / "sdlc-studio" / "stories" / "US0001-s1.md"
            s1.write_text(s1.read_text(encoding="utf-8").replace(
                "**Points:** 3", "**Points:** 8"), encoding="utf-8")
            self.assertEqual([x["kind"] for x in reconcile.epic_points_drift(root)],
                             ["epic-points-stale"])
            reconcile.apply_epic_points(root)
            text = (root / "sdlc-studio" / "epics" / "EP0001-alpha.md").read_text(encoding="utf-8")
            self.assertIn("**Derived Point Total:** 15", text)

    def test_a_size_is_never_summed_and_a_legacy_epic_never_drifts(self) -> None:
        # An epic that declares only a T-shirt Size (no Derived Point Total field) asserts no
        # roll-up: it is never flagged, and its Size is never read as a number to sum.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "EP0002-beta.md").write_text(
                "# EP0002: Beta\n\n> **Status:** In Progress\n\n## Sizing\n\n**Size:** XL\n",
                encoding="utf-8")
            sd = root / "sdlc-studio" / "stories"
            sd.mkdir(parents=True)
            (sd / "US0009-x.md").write_text(
                "# US0009: X\n\n> **Status:** Draft\n> **Epic:** EP0002\n> **Points:** 8\n",
                encoding="utf-8")
            self.assertEqual(reconcile.epic_points_drift(root), [])
            self.assertEqual(reconcile.apply_epic_points(root)["synced"], [])

    def test_detect_surfaces_the_roll_up_on_the_epics_scope(self) -> None:
        # The public path: `detect --scope epics` must carry the stale roll-up in its drift list.
        import argparse
        import io
        import json
        from contextlib import redirect_stdout
        with tempfile.TemporaryDirectory() as d:
            root = self._fixture(Path(d), declared="4")  # declared 4, stories sum to 10
            buf = io.StringIO()
            with redirect_stdout(buf):
                reconcile.cmd_detect(argparse.Namespace(
                    root=str(root), scope="epics", format="json",
                    write_report=False, blocker_sweep=False))
            report = json.loads(buf.getvalue())
            kinds = {x["kind"] for x in report["drift"]}
            self.assertIn("epic-points-stale", kinds)


class ArchiveLinkFallbackTests(unittest.TestCase):
    """BG0142: `_link_exists` resolves a row's link ONLY file-relative to the index that carries
    it - no type-dir fallback. An archived row carries a `../../`-relative link and resolves; a
    regressed BARE-name archive link (the old wrong-depth form the fallback used to tolerate) is
    now reported as a dead link, agreeing with `check_links`."""

    def _fixture(self, repo: Path) -> None:
        sd = repo / "sdlc-studio" / "stories"
        (sd / "archive" / "v1").mkdir(parents=True)
        # two real files live in the type dir (archive moves the ROW, not the FILE)
        (sd / "US0001-good.md").write_text("# US0001: g\n\n> **Status:** Done\n", encoding="utf-8")
        (sd / "US0002-bare.md").write_text("# US0002: b\n\n> **Status:** Done\n", encoding="utf-8")
        (sd / "_index.md").write_text(
            "# Stories\n\n| Status | Count |\n|---|---|\n| Done | 2 |\n", encoding="utf-8")

    def test_correct_relative_archive_link_resolves(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            self._fixture(repo)
            (repo / "sdlc-studio" / "stories" / "archive" / "v1" / "story.md").write_text(
                "# Archived\n\n| ID | Title | Status |\n|---|---|---|\n"
                "| [US0001](../../US0001-good.md) | g | Done |\n", encoding="utf-8")
            dead = [x["id"] for x in reconcile._dead_row_links("story", repo)]
            self.assertNotIn("US0001", dead)   # ../../ resolves file-relative

    def test_bare_name_archive_link_is_now_reported_dead(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            self._fixture(repo)
            # the regressed form: a bare filename. The file exists in the TYPE DIR, so the old
            # type-dir fallback tolerated it; file-relative from archive/v1 it does not resolve.
            (repo / "sdlc-studio" / "stories" / "archive" / "v1" / "story.md").write_text(
                "# Archived\n\n| ID | Title | Status |\n|---|---|---|\n"
                "| [US0002](US0002-bare.md) | b | Done |\n", encoding="utf-8")
            dead = [x["id"] for x in reconcile._dead_row_links("story", repo)]
            self.assertIn("US0002", dead)      # no fallback: the regression is caught


class DriftKindVocabularyTests(unittest.TestCase):
    """DRIFT_KINDS must be the true emission vocabulary, not a restated answer key.

    The remediation guard (test_sdlc_md) derives its expected reconcile key set from
    reconcile.DRIFT_KINDS; if that tuple could silently drift from the detectors, the
    guard would inherit the same blind spot the bug exists to kill. This ties the
    tuple to what the module actually emits by scanning the source for `"kind":`
    literals - so a detector that emits a new kind not in DRIFT_KINDS reddens here.
    """

    def test_drift_kinds_matches_kinds_emitted_in_source(self) -> None:
        src = SCRIPT_PATH.read_text(encoding="utf-8")
        emitted = set(re.findall(r'"kind":\s*"([a-z-]+)"', src))
        self.assertEqual(
            emitted, set(reconcile.DRIFT_KINDS),
            "DRIFT_KINDS drifted from the `\"kind\":` literals the detectors emit")


CR_INDEX_HEADER = (
    "# Change Requests\n\n"
    "| Status | Count |\n|---|---|\n| Complete | 1 |\n\n"
    "| ID | Title | Status | Priority | Type | Date | Linked Epics |\n"
    "|---|---|---|---|---|---|---|\n")


def _cr_fixture(root: Path, decomposed: str | None = "EP0007",
                cell: str = "--") -> Path:
    """A CR whose file names its epic while the index row shows a placeholder."""
    d = root / "sdlc-studio" / "change-requests"
    d.mkdir(parents=True, exist_ok=True)
    body = "# CR-0001: c\n\n> **Status:** Complete\n"
    if decomposed:
        body += f"> **Decomposed-into:** {decomposed}\n"
    body += "\n## Summary\n\nx\n"
    (d / "CR0001-c.md").write_text(body, encoding="utf-8")
    (d / "_index.md").write_text(
        CR_INDEX_HEADER
        + f"| [CR-0001](CR0001-c.md) | c | Complete | Medium | Improvement | 2026-07-19 | {cell} |\n",
        encoding="utf-8")
    return d / "_index.md"


class LinkedEpicsCensusTests(unittest.TestCase):
    """US0256 AC1: a Linked Epics cell that contradicts the file is drift.

    The column shipped as a placeholder and stayed one: across this workspace all 63 CRs
    carrying a real `Decomposed-into` showed `--`. A column nothing derives is a column
    nobody can trust, so the census reads the files and reports the disagreement.
    """

    def test_a_placeholder_cell_over_a_decomposed_cr_is_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _cr_fixture(root)
            drift = reconcile.detect_linked_epics(root)["drift"]
            self.assertEqual(len(drift), 1, drift)
            self.assertEqual(drift[0]["id"], "CR0001")
            self.assertEqual(drift[0]["expected"], "EP0007")

    def test_a_cell_that_already_matches_is_not_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _cr_fixture(root, cell="EP0007")
            self.assertEqual(reconcile.detect_linked_epics(root)["drift"], [])

    def test_a_cr_that_was_never_decomposed_is_not_drift(self) -> None:
        """An undecomposed CR has no epic to name; a placeholder is the honest cell."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _cr_fixture(root, decomposed=None)
            self.assertEqual(reconcile.detect_linked_epics(root)["drift"], [])

    def test_multiple_epics_are_compared_whole(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _cr_fixture(root, decomposed="EP0041, EP0081", cell="EP0041")
            drift = reconcile.detect_linked_epics(root)["drift"]
            self.assertEqual(len(drift), 1)
            self.assertEqual(drift[0]["expected"], "EP0041, EP0081")


class LinkedEpicsApplyTests(unittest.TestCase):
    """US0256 AC2: apply writes the column from the files, and only that column."""

    def test_apply_syncs_the_cell_from_the_file(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = _cr_fixture(root)
            res = reconcile.apply_linked_epics(root)
            self.assertEqual(res["synced"], ["CR0001"])
            row = [l for l in idx.read_text(encoding="utf-8").splitlines()
                   if l.startswith("| [CR-0001]")][0]
            self.assertTrue(row.rstrip().endswith("| EP0007 |"), row)
            self.assertIn("| Complete |", row)   # the other cells survive
            self.assertIn("| 2026-07-19 |", row)

    def test_apply_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _cr_fixture(root)
            reconcile.apply_linked_epics(root)
            self.assertEqual(reconcile.apply_linked_epics(root)["synced"], [])

    def test_a_pipe_inside_a_cell_does_not_shift_the_columns(self) -> None:
        """An escaped pipe in a cell must not move every cell after it.

        Splitting on every `|` counts an escaped one as a separator, so the header-located
        column index then addresses the WRONG cell: the epic id was written over the Date,
        destroying it, while the Linked Epics cell stayed `--` so the next run re-drifted.
        Locating the column by header does not help once the cell count is wrong.
        """
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cr = root / "sdlc-studio" / "change-requests"
            cr.mkdir(parents=True)
            (cr / "CR0001-x.md").write_text(
                "# CR-0001: x\n\n> **Status:** Complete\n> **Decomposed-into:** EP0078\n",
                encoding="utf-8")
            row = (r"| [CR-0001](CR0001-x.md) | Support the a \| b operator | Complete "
                   r"| P2 | Improvement | 2026-07-14 | -- |")
            idx = cr / "_index.md"
            idx.write_text(CR_INDEX_HEADER + row + "\n", encoding="utf-8")

            drift = reconcile.detect_linked_epics(root)["drift"]
            self.assertEqual(drift[0]["found"], "--",
                             "detect read the wrong cell: it is reporting the Date column")

            reconcile.apply_linked_epics(root)
            after = [l for l in idx.read_text(encoding="utf-8").splitlines()
                     if l.startswith("| [CR-0001]")][0]
            self.assertIn("2026-07-14", after, "the Date cell was destroyed")
            self.assertIn(r"\|", after, "the escaped pipe was broken apart")
            self.assertTrue(after.rstrip().endswith("| EP0078 |"), after)

    def test_apply_is_idempotent_with_an_escaped_pipe(self) -> None:
        """The re-drift half: a corrupted write leaves the real cell untouched, so the
        next run finds the same drift and corrupts the row again."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cr = root / "sdlc-studio" / "change-requests"
            cr.mkdir(parents=True)
            (cr / "CR0001-x.md").write_text(
                "# CR-0001: x\n\n> **Status:** Complete\n> **Decomposed-into:** EP0078\n",
                encoding="utf-8")
            idx = cr / "_index.md"
            idx.write_text(CR_INDEX_HEADER + (
                r"| [CR-0001](CR0001-x.md) | a \| b | Complete | P2 | Improvement "
                r"| 2026-07-14 | -- |") + "\n", encoding="utf-8")
            reconcile.apply_linked_epics(root)
            self.assertEqual(reconcile.apply_linked_epics(root)["synced"], [],
                             "still drifting after apply - the wrong cell was written")

    def test_dry_run_reports_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = _cr_fixture(root)
            before = idx.read_text(encoding="utf-8")
            res = reconcile.apply_linked_epics(root, dry_run=True)
            self.assertEqual(res["synced"], ["CR0001"])
            self.assertEqual(idx.read_text(encoding="utf-8"), before)


class BlockingFindingsTests(unittest.TestCase):
    """The blocking defects a lane brief's file history lists are read from REJECT rows, and a
    row's `RULINGS:` item records the reviewer's rulings, never a defect."""

    def test_a_rulings_item_is_not_a_blocking_finding(self) -> None:
        """Mutants: listing every item of the cell (the rulings read as a defect); skipping
        only an item that opens `RULINGS:` in capitals; skipping any item that mentions
        `rulings:`, so a finding about them is lost too. The row is read back from a ledger
        file, as the brief reads it."""
        import critic  # noqa: PLC0415 - the ledger writer and reader the brief uses
        finding = "BLOCKING: [new] the parser drops a row (lib/x.py:4)"
        about = "BLOCKING: [new] the reader loses a row's rulings: line (lib/x.py:9)"
        cells = {"capitals": (f"{finding}; RULINGS: BG0001 CLOSED - the gate is fixed", finding),
                 "lower case": (f"{finding}; rulings: BG0001 CLOSED - the gate is fixed", finding),
                 "a finding about rulings": (f"RULINGS: BG0001 CLOSED; {about}", about)}
        for name, (issues, want) in cells.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                ledger = critic.verdicts_path(root)
                ledger.parent.mkdir(parents=True, exist_ok=True)
                ledger.write_text(critic._TABLE + "| US0001 | REJECT | qa-seat | builder | "
                                  f"2026-11-01 | - | full | - | {issues} |\n", encoding="utf-8")
                rows = critic.read_verdicts(root)
                self.assertEqual(1, len(rows), "premise: the row reads back")
                self.assertEqual([want], reconcile.blocking_findings(rows, "US0001"))


sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
import loader  # noqa: E402  - the shared script importer, used by the sweep tests below

NOT_UTF8 = b"# US0003: corrupt\n\n> **Status:** Draft\n\xff\xfe not utf8\n"


def _corrupt_workspace(root: Path) -> None:
    """A workspace holding one healthy artefact and one non-UTF-8 artefact per scanned type,
    plus a non-UTF-8 deploy ledger - the half-written wreckage a crashed session leaves."""
    ws = root / "sdlc-studio"
    for sub, healthy, corrupt in (
        ("stories", "US0001-login.md", "US0003-corrupt.md"),
        ("bugs", "BG0001-x.md", "BG0003-corrupt.md"),
        ("epics", "EP0001-e.md", "EP0003-corrupt.md"),
        ("test-specs", "TS0001-s.md", "TS0003-corrupt.md"),
        ("change-requests", "CR0001-c.md", "CR0003-corrupt.md"),
        ("rfcs", "RFC0001-r.md", "RFC0003-corrupt.md"),
        ("issues", "IS0001-i.md", "IS0003-corrupt.md"),
    ):
        d = ws / sub
        d.mkdir(parents=True, exist_ok=True)
        (d / healthy).write_text(
            f"# {healthy.split('-')[0]}: ok\n\n> **Status:** Draft\n> **Epic:** EP0001\n"
            "\n## Acceptance Criteria\n\n### AC1: ok\n\n- **Verify:** manual eyeball\n",
            encoding="utf-8",
        )
        (d / corrupt).write_bytes(NOT_UTF8)
    (ws / "deploy-log.md").write_bytes(NOT_UTF8)


class NonUtf8ScannerRegressionTests(unittest.TestCase):
    """Every swept scanner completes over a workspace holding a non-UTF-8 artefact.

    Before the sweep each of these raised UnicodeDecodeError and aborted the whole pass - one
    corrupt file from a crashed session took the entire workspace scan down with it.
    """

    def test_status_scanners_survive(self) -> None:
        status = loader.load_script("status")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _corrupt_workspace(root)
            census = status.backlog(root)
            self.assertTrue(census, "backlog censused nothing - the scan did not reach the tree")
            self.assertIsInstance(status.discovery_awaiting(root), dict)
            self.assertIsInstance(status.tranche_members(root, "T1"), list)

    def test_verify_ac_scanners_survive(self) -> None:
        verify_ac = loader.load_script("verify_ac")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _corrupt_workspace(root)
            stories = sorted((root / "sdlc-studio" / "stories").glob("*.md"))
            self.assertEqual(len(stories), 2)
            self.assertIsInstance(verify_ac.duplicate_verifiers(stories), list)
            self.assertIsInstance(verify_ac.epic_stories(root, "EP0001"), list)
            self.assertIn("AC Coverage Matrix", verify_ac.scaffold_ac_matrix(root, "EP0001"))
            self.assertIsInstance(verify_ac.epic_test_spec_check(root, "EP0001"), dict)
            corrupt = root / "sdlc-studio" / "stories" / "US0003-corrupt.md"
            self.assertIsInstance(verify_ac.ts_check(corrupt), list)

    def test_verify_story_survives_and_names_the_file(self) -> None:
        """A body that reads back empty must be NAMED, not counted as a clean zero-AC pass -
        the whole point of the default is that something downstream says so."""
        verify_ac = loader.load_script("verify_ac")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _corrupt_workspace(root)
            corrupt = root / "sdlc-studio" / "stories" / "US0003-corrupt.md"
            buf = io.StringIO()
            with contextlib.redirect_stderr(buf):
                report = verify_ac.verify_story(corrupt, True, 5, root, allow_shell=False)
            self.assertEqual(report.ac_count, 0)
            self.assertIn("US0003-corrupt.md", buf.getvalue())
            self.assertIn("unreadable", buf.getvalue().lower())

    def test_deploy_metrics_survives(self) -> None:
        deploy = loader.load_script("deploy")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _corrupt_workspace(root)
            out = deploy.metrics(root)
            self.assertTrue(out["applicable"], "an unreadable ledger must not read as absent")


class LoudIndexReadTests(unittest.TestCase):
    """The opposite direction: an index read stays bare and loud.

    A missing or corrupt `_index.md` is a real error. Defaulting it to an empty body would
    report "no rows" and mask exactly the derived-index drift reconcile exists to catch, so
    these reads must keep raising. If a future sweep makes everything safe, this goes red.
    """

    def test_corrupt_index_raises_rather_than_reading_empty(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            (root / "sdlc-studio" / "stories" / "_index.md").write_bytes(NOT_UTF8)
            with self.assertRaises(UnicodeDecodeError):
                reconcile.parse_index("story", root)

    def test_a_healthy_index_still_parses(self) -> None:
        """Guards the test above: it must fail on the corruption, not on a broken call."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            parsed = reconcile.parse_index("story", root)
            self.assertTrue(parsed["exists"])
            self.assertIn("US0001", parsed["rows"])

    def test_a_missing_index_is_reported_not_defaulted(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            (root / "sdlc-studio" / "stories" / "_index.md").unlink()
            self.assertFalse(reconcile.parse_index("story", root)["exists"])

class DerivableRequestDriftTests(unittest.TestCase):
    """CR0364: G2 was a gate with no counterpart.

    `transition._request_terminal_gate` REFUSES a request reaching its successful terminal until
    every child resolves. Nothing ever performed the closure once it was earned, so on this repo
    34 of 59 open CRs sat In Progress with every delivering epic already Done, and the discovery
    backlog over-reported remaining work by roughly 44 per cent while reconcile reported zero
    drift.

    The detector must ask the GATE rather than reimplement "are the children resolved". Two
    answers to one question is how BG0207 and BG0211 both happened.
    """

    def _repo(self, enforce=True):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        (root / "sdlc-studio").mkdir(parents=True)
        if enforce:
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "two_backlog:\n  enforce: true\n", encoding="utf-8")
        return root

    def _cr(self, root, cid="CR0001", status="In Progress", children=("US0001",), parent=None):
        d = root / "sdlc-studio" / "change-requests"
        d.mkdir(parents=True, exist_ok=True)
        into = f"> **Decomposed-into:** {', '.join(children)}\n" if children else ""
        par = f"> **Parent:** {parent}\n" if parent else ""
        (d / f"{cid}-x.md").write_text(
            f"# CR-{cid[2:]}: c\n\n> **Status:** {status}\n> **Size:** M\n{par}{into}\n"
            "## Summary\n\nx\n", encoding="utf-8")
        (d / "_index.md").write_text(
            "# CRs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| [{cid}]({cid}-x.md) | c | {status} |\n", encoding="utf-8")

    def _story(self, root, sid, status, parent="CR0001"):
        d = root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{sid}-s.md").write_text(
            f"# {sid}: s\n\n> **Status:** {status}\n> **Parent:** {parent}\n> **Points:** 2\n",
            encoding="utf-8")
        # The row carries the story's REAL status. A placeholder here is not inert: the sweep
        # cannot rewrite it, so every apply in this class reported a spurious unapplied row and
        # any count assertion had to be loosened around noise the fixture invented.
        rows = "".join(
            f"| [{p.stem.split('-')[0]}]({p.name}) | s | "
            f"{reconcile.sdlc_md.extract_field(p.read_text(encoding='utf-8'), 'Status')} |\n"
            for p in sorted(d.glob("US*.md")))
        (d / "_index.md").write_text(
            "# Stories\n\n| ID | Title | Status |\n| --- | --- | --- |\n" + rows, encoding="utf-8")

    def _kinds(self, root):
        return reconcile.derivable_request_drift(root)

    def test_a_request_with_all_children_resolved_is_reported(self):
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        got = self._kinds(root)
        self.assertEqual(len(got), 1, got)
        self.assertEqual(got[0]["id"], "CR0001")
        self.assertIn(got[0]["kind"], reconcile.DRIFT_KINDS)

    def test_the_derivable_kind_is_registered(self):
        """Registered in BOTH places a kind has to appear, which is what makes this test carry
        weight the reporting tests do not: as a known kind, and with a fix hint. A kind missing
        from the remediation registry reports drift an operator has no documented route to
        clear."""
        self.assertIn("request-derivable", reconcile.DRIFT_KINDS)
        hint = reconcile.sdlc_md.REMEDIATION["reconcile"].get("request-derivable", "")
        self.assertIn("reconcile apply", hint)
        self.assertIn("CANNOT clear", hint)   # the blocked case is documented, not just the happy one

    def test_detector_delegates_to_the_g2_gate(self):
        """AC2: swap the gate's verdict and the detector must follow.

        A detector carrying its own child-resolution logic would keep reporting the request as
        derivable and pass every other test in this class.
        """
        import transition
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        self.assertEqual(len(self._kinds(root)), 1)      # derivable via the real gate
        original = transition._request_terminal_gate
        try:
            transition._request_terminal_gate = lambda *a, **k: "SENTINEL refusal"
            self.assertEqual(self._kinds(root), [],
                             "the detector reimplements the gate instead of calling it")
        finally:
            transition._request_terminal_gate = original

    def test_a_childless_request_is_never_derivable(self):
        root = self._repo()
        self._cr(root, children=())
        self.assertEqual(self._kinds(root), [])

    def test_one_unresolved_child_blocks_derivation(self):
        root = self._repo()
        self._cr(root, children=("US0001", "US0002"))
        self._story(root, "US0001", "Done")
        self._story(root, "US0002", "In Progress")
        self.assertEqual(self._kinds(root), [])

    def test_a_dropped_child_counts_as_resolved(self):
        root = self._repo()
        self._cr(root, children=("US0001", "US0002"))
        self._story(root, "US0001", "Done")
        self._story(root, "US0002", "Won't Implement")
        self.assertEqual(len(self._kinds(root)), 1)

    def test_unenforced_project_reports_no_derivable_requests(self):
        root = self._repo(enforce=False)
        self._cr(root)
        self._story(root, "US0001", "Done")
        # Through the CLI sweep, which is where the two_backlog gating lives - calling the
        # detector directly would bypass the very condition under test.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "detect"])
        self.assertNotIn("request-derivable", buf.getvalue())
        # ...and the same workspace WITH enforcement does report it, so this is not vacuous.
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "two_backlog:\n  enforce: true\n", encoding="utf-8")
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "detect"])
        self.assertIn("request-derivable", buf2.getvalue())

    def test_apply_derives_the_request_terminal(self):
        """Through `reconcile apply`, the COMMAND - not the function it calls.

        The first version of this test called `apply_derivable_requests` directly and passed
        while the CLI did nothing at all, because the function was never wired into `cmd_apply`.
        The AC says "when reconcile apply runs"; testing the helper tests a different claim.
        """
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "apply"])
        body = (root / "sdlc-studio" / "change-requests" / "CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** Complete", body)
        self.assertIn("derived CR0001", buf.getvalue())

    def test_apply_dry_run_changes_nothing(self):
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "apply", "--dry-run"])
        body = (root / "sdlc-studio" / "change-requests" / "CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** In Progress", body)
        self.assertIn("WOULD derive CR0001", buf.getvalue())

    def test_apply_goes_through_transition(self):
        # AC2: not a direct file write - the index cascade and telemetry must still run.
        import transition
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        seen = []
        original = transition.transition
        try:
            def spy(r, aid, status, **kw):
                seen.append((aid, status))
                return original(r, aid, status, **kw)
            transition.transition = spy
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                reconcile.apply_derivable_requests(root)
        finally:
            transition.transition = original
        self.assertEqual(seen, [("CR0001", "Complete")])
        idx = (root / "sdlc-studio" / "change-requests" / "_index.md").read_text(encoding="utf-8")
        self.assertIn("Complete", idx)

    def test_apply_is_idempotent(self):
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            reconcile.apply_derivable_requests(root)
            again = reconcile.derivable_request_drift(root)
        self.assertEqual(again, [])

    # --- A request whose G2 gate passes but which a LATER gate still refuses. ---------------
    # G2 is not the only gate on the road to a terminal, and every fixture above uses a CR with
    # a clean ladder, so none of them can tell an honest preflight from a dishonest one. This is
    # the production shape: RFC0046's children were all resolved and its accept gate still
    # refused on an open decision.

    def _rfc_with_open_decision(self, root, rid="RFC0001", status="In Review"):
        d = root / "sdlc-studio" / "rfcs"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{rid}-r.md").write_text(
            f"# {rid}: r\n\n> **Status:** {status}\n> **Decomposed-into:** CR0001\n\n"
            "## Decisions\n\n| ID | Question | Status |\n| --- | --- | --- |\n"
            "| D1 | should we | Open |\n", encoding="utf-8")
        (d / "_index.md").write_text(
            "# RFCs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| [{rid}]({rid}-r.md) | r | {status} |\n", encoding="utf-8")

    def _resolved_rfc_child(self, root, rid="RFC0001"):
        """The RFC's only child CR, already Complete - so G2 itself is satisfied and the only
        thing left standing between the RFC and Delivered is the accept gate."""
        self._cr(root, status="Complete", children=("US0001",), parent=rid)
        self._story(root, "US0001", "Done")

    def test_dry_run_reports_the_refusal_a_real_run_would_hit(self):
        """The preflight must not promise a derivation the real sweep refuses.

        The first cut appended the id and skipped `transition` entirely on a dry run, so only
        the G2 gate was ever consulted: `apply --dry-run` said 36 where `apply` delivered 35.
        """
        root = self._repo()
        self._rfc_with_open_decision(root)
        self._resolved_rfc_child(root)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            dry = reconcile.apply_derivable_requests(root, dry_run=True)
            real = reconcile.apply_derivable_requests(root, dry_run=False)
        self.assertEqual(dry["synced"], [], "dry run promised a derivation the gate refuses")
        self.assertEqual([u["id"] for u in dry["unapplied"]], ["RFC0001"])
        # The whole point: preflight and real run agree.
        self.assertEqual(dry["synced"], real["synced"])
        self.assertEqual([u["id"] for u in dry["unapplied"]],
                         [u["id"] for u in real["unapplied"]])
        # ...and the dry run wrote nothing.
        body = (root / "sdlc-studio" / "rfcs" / "RFC0001-r.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** In Review", body)

    def test_a_refused_derivation_is_returned_as_data_not_only_printed(self):
        root = self._repo()
        self._rfc_with_open_decision(root)
        self._resolved_rfc_child(root)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            res = reconcile.apply_derivable_requests(root)
        self.assertEqual(len(res["unapplied"]), 1, res)
        u = res["unapplied"][0]
        self.assertEqual((u["id"], u["target"]), ("RFC0001", "Delivered"))
        self.assertIn("Open decision", u["reason"])

    def test_a_refused_derivation_drives_a_non_zero_exit(self):
        """Every other unapplied path in `cmd_apply` fails the command; this one exited 0, so a
        CI running `reconcile apply` could not see that a derivation had been refused."""
        root = self._repo()
        self._rfc_with_open_decision(root)
        self._resolved_rfc_child(root)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = reconcile.main(["--root", str(root), "apply"])
        self.assertEqual(rc, 1, out.getvalue() + err.getvalue())
        # The refusal goes to stderr, as every sibling unapplied message does; the summary line
        # (stdout) is what a human reads as the verdict.
        self.assertIn("could NOT derive RFC0001", err.getvalue())
        self.assertIn("1 could not be applied", out.getvalue())

    def test_a_clean_apply_exits_zero(self):
        """Positive control for the exit-code test above: nothing blocked, so nothing to report.
        Without it, 'always exit 1' would satisfy the refusal test."""
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = reconcile.main(["--root", str(root), "apply"])
        self.assertEqual(rc, 0)

    def test_the_apply_path_omits_the_field_it_did_not_compute(self):
        """`explain=False` skips the ladder probe, so `blocked_by` is ABSENT, not None: an item
        that merely looks unblocked must not be mistakable for one that was checked."""
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        quiet = reconcile.derivable_request_drift(root, explain=False)
        self.assertNotIn("blocked_by", quiet[0])
        self.assertIn("blocked_by", reconcile.derivable_request_drift(root)[0])

    def test_the_json_path_surfaces_a_refusal(self):
        """A programmatic caller saw `{"synced": [...]}` only, so a blocked run read as clean."""
        root = self._repo()
        self._rfc_with_open_decision(root)
        self._resolved_rfc_child(root)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            rc = reconcile.main(["--root", str(root), "apply", "--format", "json"])
        payload = json.loads(buf.getvalue())
        self.assertEqual(rc, 1)
        self.assertEqual(payload["unapplied"], 1)
        self.assertEqual(
            [u["id"] for u in payload["by_type"]["derivable_requests"]["unapplied"]], ["RFC0001"])

    def test_the_fix_hint_does_not_advertise_a_command_that_cannot_work(self):
        """A drift item whose remedy is guaranteed to refuse is a loop with no exit."""
        root = self._repo()
        self._rfc_with_open_decision(root)
        self._resolved_rfc_child(root)
        got = [d for d in reconcile.derivable_request_drift(root) if d["id"] == "RFC0001"]
        self.assertEqual(len(got), 1, got)
        self.assertTrue(got[0]["blocked_by"], "the blocking gate was not recorded")
        self.assertIn("CANNOT clear", got[0]["fix"])

    def test_an_unblocked_request_still_advertises_apply(self):
        """The counterpart to the test above - otherwise 'never advertise apply' would pass it."""
        root = self._repo()
        self._cr(root)
        self._story(root, "US0001", "Done")
        d = self._kinds(root)[0]
        self.assertIsNone(d["blocked_by"])
        self.assertIn("`reconcile apply` sets it Complete", d["fix"])

    def test_apply_is_gated_by_two_backlog_not_only_detect(self):
        """The apply-side guard had no test: mutating BOTH `cmd_apply` guards to drop the
        `two_backlog_enforced` clause left this class entirely green. An unenforced project
        closes its requests by assertion, so nothing here may move them."""
        root = self._repo(enforce=False)
        self._cr(root)
        self._story(root, "US0001", "Done")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "apply"])
        body = (root / "sdlc-studio" / "change-requests" / "CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** In Progress", body)
        self.assertNotIn("derived CR0001", buf.getvalue())
        # ...and the same workspace WITH enforcement does derive it, so this is not vacuous.
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "two_backlog:\n  enforce: true\n", encoding="utf-8")
        buf2 = io.StringIO()
        with contextlib.redirect_stdout(buf2), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "apply"])
        body2 = (root / "sdlc-studio" / "change-requests" / "CR0001-x.md").read_text(encoding="utf-8")
        self.assertIn("> **Status:** Complete", body2)

    def test_apply_is_gated_by_two_backlog_in_the_json_path_too(self):
        """Both `cmd_apply` guards are real: the JSON path has its own."""
        root = self._repo(enforce=False)
        self._cr(root)
        self._story(root, "US0001", "Done")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            reconcile.main(["--root", str(root), "apply", "--format", "json"])
        payload = json.loads(buf.getvalue())
        self.assertNotIn("derivable_requests", payload["by_type"])


class AcceptedRfcDerivesDeliveredTests(unittest.TestCase):
    """An Accepted RFC is decided and settled; Delivered follows once the requests it spawned
    have all finished. Accepted is in the terminal set, so the derivable sweep has to look past
    it to the successful terminal, and only from a settled status that comes before it: a
    Withdrawn or Superseded RFC is closed by a ruling and never derives a delivery."""

    def _repo(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        (root / "sdlc-studio").mkdir(parents=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "two_backlog:\n  enforce: true\n", encoding="utf-8")
        return root

    def _rfc(self, root, status="Accepted", into="CR0001"):
        d = root / "sdlc-studio" / "rfcs"
        d.mkdir(parents=True, exist_ok=True)
        (d / "RFC0001-r.md").write_text(
            f"# RFC0001: r\n\n> **Status:** {status}\n> **Decomposed-into:** {into}\n\n"
            "## Open Decisions\n\n| # | Decision | Status |\n| --- | --- | --- |\n"
            "| D1 | which store | Resolved: the file store |\n", encoding="utf-8")
        (d / "_index.md").write_text(
            "# RFCs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
            f"| [RFC0001](RFC0001-r.md) | r | {status} |\n", encoding="utf-8")

    def _cr(self, root, status):
        d = root / "sdlc-studio" / "change-requests"
        d.mkdir(parents=True, exist_ok=True)
        (d / "CR0001-c.md").write_text(
            f"# CR0001: c\n\n> **Status:** {status}\n> **Parent:** RFC0001\n", encoding="utf-8")

    def _status(self, root):
        return sdlc_md.extract_field(
            (root / "sdlc-studio" / "rfcs" / "RFC0001-r.md").read_text(encoding="utf-8"),
            "Status")

    def test_an_accepted_rfc_whose_requests_finished_derives_delivered(self):
        root = self._repo()
        self._rfc(root)
        self._cr(root, "Complete")
        drift = reconcile.derivable_request_drift(root)
        self.assertEqual([(d["id"], d["kind"]) for d in drift],
                         [("RFC0001", "request-derivable")], drift)
        self.assertIn("sets it Delivered", drift[0]["fix"])
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            res = reconcile.apply_derivable_requests(root)
        self.assertEqual(res, {"synced": ["RFC0001"], "unapplied": []})
        self.assertEqual(self._status(root), "Delivered")
        self.assertEqual(reconcile.derivable_request_drift(root), [])

    def test_an_accepted_rfc_with_an_open_request_stays_accepted(self):
        root = self._repo()
        self._rfc(root)
        self._cr(root, "Proposed")
        self.assertEqual(reconcile.derivable_request_drift(root), [])
        self.assertEqual(reconcile.undecomposed_drift(root), [])

    def test_a_decision_only_rfc_is_settled_and_quiet(self):
        """Accepted with nothing beneath it and its Decomposed-into line reading `none -
        <reason>`: no undecomposed item, no derivation, and settled in the shared terminal set."""
        root = self._repo()
        self._rfc(root, into="none - decided before decomposition was recorded")
        self.assertEqual(reconcile.undecomposed_drift(root), [])
        self.assertEqual(reconcile.derivable_request_drift(root), [])
        self.assertTrue(sdlc_md.is_terminal_status("rfc", "Accepted"))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            res = reconcile.apply_derivable_requests(root)
        self.assertEqual(res, {"synced": [], "unapplied": []})
        self.assertEqual(self._status(root), "Accepted")

    def test_only_a_settled_status_before_the_successful_terminal_derives(self):
        for status in ("Withdrawn", "Superseded", "Delivered"):
            with self.subTest(status=status):
                root = self._repo()
                self._rfc(root, status=status)
                self._cr(root, "Complete")
                self.assertEqual(reconcile.derivable_request_drift(root), [])
        self.assertEqual(sdlc_md.settled_before_success("rfc"), {"Accepted"})
        for type_ in sdlc_md.STATUS_VOCAB:
            if type_ != "rfc":
                with self.subTest(type_=type_):
                    self.assertEqual(sdlc_md.settled_before_success(type_), set())
        self.assertEqual(sdlc_md.settled_before_success("no-such-type"), set())

    def test_the_sweep_weighs_every_request_inside_one_corpus_cache(self):
        """Every Accepted RFC is weighed now, each a `children_of` walk when no cache is open,
        so the sweep opens one, and closes it before apply writes anything."""
        import transition  # noqa: PLC0415 - the module object reconcile imports lazily
        root = self._repo()
        self._rfc(root)
        self._cr(root, "Complete")
        seen = []
        real = transition._request_terminal_gate

        def spy(*args, **kwargs):
            seen.append(sdlc_md.corpus_cache_active())
            return real(*args, **kwargs)

        self.assertFalse(sdlc_md.corpus_cache_active())
        with unittest.mock.patch.object(transition, "_request_terminal_gate", spy):
            drift = reconcile.derivable_request_drift(root, explain=False)
        self.assertEqual([d["id"] for d in drift], ["RFC0001"])
        self.assertEqual(seen, [True])
        self.assertFalse(sdlc_md.corpus_cache_active())


class AlreadyDeliveredAdvisoryTests(unittest.TestCase):
    """US0415: `built-not-closed` reads the verification report, so an UNGROOMED skeleton - which
    carries no `Verify:` lines and therefore can never appear in that report - is invisible to the
    one check built for "this is already done". That is the case that matters most: work minted
    before it was groomed, satisfied by a later sprint, and never noticed. This lane reads titles
    and declared footprints instead, so a skeleton is exactly as visible as a groomed unit."""

    def _unit(self, root: Path, type_: str, cid: str, title: str, status: str,
              affects: str = "src/prose.py", extra: str = "") -> None:
        d = root / reconcile.sdlc_md.ARTIFACT_TYPES[type_][0]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{cid}-x.md").write_text(
            f"# {cid}: {title}\n\n> **Status:** {status}\n> **Affects:** {affects}\n{extra}\n"
            "## Summary\n\ns\n", encoding="utf-8")

    OPEN_TITLE = "prose reaches every creation script without a shell"
    DONE_TITLE = ("prose reaches every creation script without a shell: a shared fields-file "
                  "helper adopted across the prose writers")

    def test_a_skeleton_a_delivered_unit_satisfies_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            # The skeleton: no ACs at all, so no verifier could ever place it in the report the
            # built-not-closed check reads. That is precisely why this lane exists.
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft")
            self._unit(root, "epic", "EP0146", self.DONE_TITLE, "Done")
            notes = reconcile.already_delivered_advisory(root)
            self.assertEqual([(n["id"], n["delivered"]) for n in notes], [("EP0125", "EP0146")])
            self.assertEqual(notes[0]["shared"], ["src/prose.py"])
            self.assertIn("EP0146", notes[0]["note"])

    def test_a_shared_file_alone_is_not_reported(self) -> None:
        # AC2, and the control that decides whether the lane is worth having: a shared `Affects`
        # is ALREADY the planner's clustering signal, and recycling it as a duplicate claim would
        # bury the real cases. Two units on one file doing different work is the ordinary case.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft")
            self._unit(root, "epic", "EP0146",
                       "the velocity tail records a delivered sprint's measured points", "Done")
            self.assertEqual(reconcile.already_delivered_advisory(root), [])

    def test_matching_wording_on_different_files_is_not_reported(self) -> None:
        # The other half of the same rule: wording alone is not enough either. Both signals, or
        # nothing - otherwise the lane reports on vocabulary.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft", affects="src/prose.py")
            self._unit(root, "epic", "EP0146", self.DONE_TITLE, "Done", affects="src/other.py")
            self.assertEqual(reconcile.already_delivered_advisory(root), [])

    def test_an_open_unit_is_not_reported_against_another_open_one(self) -> None:
        # The claim is "a DELIVERED sprint already satisfied this". Two open units overlapping is
        # a planning question the backlog-triage duplicate lens already owns.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft")
            self._unit(root, "epic", "EP0146", self.DONE_TITLE, "Draft")
            self.assertEqual(reconcile.already_delivered_advisory(root), [])

    def test_a_unit_already_wired_to_the_delivered_one_is_not_reported(self) -> None:
        # An epic and the request it was decomposed from share a title BY CONSTRUCTION. The
        # cases worth reporting are the ones nobody has connected.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft",
                       extra="> **Parent:** CR0351\n")
            self._unit(root, "cr", "CR0351", self.DONE_TITLE, "Complete",
                       extra="> **Decomposed-into:** EP0125\n")
            self.assertEqual(reconcile.already_delivered_advisory(root), [])

    def test_the_lane_is_advisory_and_never_moves_the_exit_code(self) -> None:
        # A judgement about meaning must never fail a gate. `detect` reports it and still exits 0.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft")
            self._unit(root, "epic", "EP0146", self.DONE_TITLE, "Done")
            # Make the index agree, so drift is genuinely 0 and the exit code below is about the
            # advisory alone. BOTH appliers: `apply_type` settles the status rows, and the derived
            # cells are a separate applier - without it these rows carry unfilled `--` counts and
            # this test fails on somebody else's drift kind rather than on its own subject.
            reconcile.apply_type("epic", root)
            reconcile.apply_epic_index_derivable(root)
            buf, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
                rc = reconcile.main(["--root", str(root), "detect"])
            self.assertEqual(rc, 0, buf.getvalue())
            self.assertIn("advisory (already-delivered)", buf.getvalue())
            self.assertIn("EP0146", buf.getvalue())

    def test_an_unreadable_backlog_degrades_to_no_advisory(self) -> None:
        # An advisory lane must never break detect. Nothing to report beats a traceback.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._unit(root, "epic", "EP0125", self.OPEN_TITLE, "Draft")
            (root / "sdlc-studio" / "epics" / "EP0146-x.md").write_bytes(b"\xff\xfe not utf8")
            self.assertEqual(reconcile.already_delivered_advisory(root), [])


class EveryArtifactTypeIsCensusedTests(unittest.TestCase):
    """BG0330: the type lists were hand-written and omitted `issue`, so `sdlc-studio/issues/`
    was censused by NO path - detect, apply, the index-derived check and the commit gate all
    swept eight of the nine artefact types. The per-type machinery already handled it
    (`detect_type("issue", ...)` returned the right drift); nothing ever called it, so
    status-mismatch, missing-row, orphan-row and count drift in that index were exempt from
    every automated check.

    The two list guards below are the ones that hold for a FUTURE type as well: they compare
    against `sdlc_md.ARTIFACT_TYPES`, so re-hardcoding either list reddens them.
    """

    IDX = ("# Issues\n\n"
           "| Status | Count |\n| --- | --- |\n| Open | 1 |\n| **Total** | **1** |\n\n"
           "| ID | Title | Status |\n| --- | --- | --- |\n"
           "| [IS0001](IS0001-thing.md) | Thing | Open |\n")

    def _repo(self, d: str) -> Path:
        root = Path(d)
        di = root / "sdlc-studio" / "issues"
        di.mkdir(parents=True)
        (di / "IS0001-thing.md").write_text("# IS0001: Thing\n\n> **Status:** Triaging\n",
                                            encoding="utf-8")
        (di / "_index.md").write_text(self.IDX, encoding="utf-8")
        return root

    def test_default_sweep_covers_every_artifact_type(self) -> None:
        self.assertEqual(set(reconcile.DEFAULT_TYPES),
                         set(reconcile.sdlc_md.ARTIFACT_TYPES))

    def test_every_artifact_type_is_reachable_by_a_scope(self) -> None:
        covered = {t for types in reconcile.SCOPE_TYPES.values() for t in types}
        self.assertEqual(covered, set(reconcile.sdlc_md.ARTIFACT_TYPES))
        self.assertEqual(set(reconcile.SCOPE_TYPES["indexes"]),
                         set(reconcile.sdlc_md.ARTIFACT_TYPES))

    def test_default_detect_reports_issue_index_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = reconcile.main(["detect", "--root", str(root)])
            self.assertEqual(rc, 1, buf.getvalue())
            self.assertIn("IS0001", buf.getvalue())

    def test_the_issues_scope_selects_the_issue_type(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = reconcile.main(["detect", "--scope", "issues", "--root", str(root)])
            self.assertEqual(rc, 1, buf.getvalue())
            self.assertIn("IS0001", buf.getvalue())

    def test_default_apply_reconciles_the_issue_index(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            with contextlib.redirect_stdout(io.StringIO()):
                reconcile.main(["apply", "--root", str(root)])
            text = (root / "sdlc-studio" / "issues" / "_index.md").read_text(encoding="utf-8")
            self.assertIn("Triaging", text)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(reconcile.main(["detect", "--root", str(root)]), 0)

    def test_index_derived_check_covers_the_issues_index(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            self.assertTrue(any(x.startswith("issue:")
                                for x in reconcile.index_derived_issues(root)),
                            reconcile.index_derived_issues(root))


class StaleIndexStampTests(unittest.TestCase):
    """BG0342: an index's `**Last Updated:**` header is an assertion nothing maintained.

    Every artefact index carries the stamp and every writer ignored it, so all four indexes
    claimed a freshness weeks older than rows they already held - and `detect` said
    drift_items=0, because the stamp sat outside every check. The stamp is judged against the
    newest row date (never against the clock): a header behind its own rows is false, a header
    ahead of them is simply an index nothing has added to since.
    """

    def _repo(self, d: str, stamp: str | None = "2026-06-20",
              updated: str = "2026-07-27") -> Path:
        root = Path(d)
        sd = root / "sdlc-studio" / "stories"
        sd.mkdir(parents=True)
        (sd / "US0001-login.md").write_text("# US0001: Login\n\n> **Status:** Done\n",
                                            encoding="utf-8")
        header = f"**Last Updated:** {stamp}\n\n" if stamp else ""
        (sd / "_index.md").write_text(
            "# Story Index\n\n" + header
            + "| Status | Count |\n| --- | --- |\n| Done | 1 |\n| **Total** | **1** |\n\n"
            "| ID | Title | Status | Created | Updated |\n| --- | --- | --- | --- | --- |\n"
            f"| [US0001](US0001-login.md) | Login | Done | 2026-07-01 | {updated} |\n",
            encoding="utf-8")
        return root

    def _kinds(self, root: Path) -> set:
        return {x["kind"] for x in reconcile.detect_type("story", root)["drift"]}

    def test_detect_flags_a_stamp_older_than_the_newest_row(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            self.assertIn("stale-index-stamp", self._kinds(root))

    def test_the_finding_names_both_dates(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            fix = next(x["fix"] for x in reconcile.detect_type("story", root)["drift"]
                       if x["kind"] == "stale-index-stamp")
            self.assertIn("2026-06-20", fix)
            self.assertIn("2026-07-27", fix)

    def test_a_current_stamp_is_not_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, stamp="2026-07-27")
            self.assertEqual(self._kinds(root), set())

    def test_a_stamp_ahead_of_the_rows_is_not_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, stamp="2026-08-01")
            self.assertEqual(self._kinds(root), set())

    def test_an_index_with_no_stamp_asserts_nothing_and_is_not_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, stamp=None)
            self.assertEqual(self._kinds(root), set())

    def test_a_single_date_column_index_is_checked_too(self) -> None:
        # change-requests and RFCs carry one `Date` column, not Created + Updated. Reading
        # only the story shape exempted two of the four indexes the bug was filed over.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cd = root / "sdlc-studio" / "change-requests"
            cd.mkdir(parents=True)
            (cd / "CR0001-c.md").write_text("# CR0001: c\n\n> **Status:** Complete\n",
                                            encoding="utf-8")
            (cd / "_index.md").write_text(
                "# Change Request Index\n\n**Last Updated:** 2026-07-04\n\n"
                "| Status | Count |\n| --- | --- |\n| Complete | 1 |\n| **Total** | **1** |\n\n"
                "| ID | Title | Status | Priority | Type | Date | Linked Epics |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| [CR0001](CR0001-c.md) | c | Complete | Medium | Improvement "
                "| 2026-07-27 | -- |\n", encoding="utf-8")
            kinds = {x["kind"] for x in reconcile.detect_type("cr", root)["drift"]}
            self.assertIn("stale-index-stamp", kinds)
            reconcile.apply_type("cr", root)
            self.assertIn("**Last Updated:** 2026-07-27",
                          (cd / "_index.md").read_text(encoding="utf-8"))

    def test_apply_restamps_the_header_from_the_newest_row(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            res = reconcile.apply_type("story", root)
            self.assertEqual(res["stamped"], "2026-07-27")
            idx = root / "sdlc-studio" / "stories" / "_index.md"
            self.assertIn("**Last Updated:** 2026-07-27", idx.read_text(encoding="utf-8"))
            self.assertNotIn("stale-index-stamp", self._kinds(root))

    def test_apply_dry_run_reports_the_restamp_without_writing_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            idx = root / "sdlc-studio" / "stories" / "_index.md"
            before = idx.read_text(encoding="utf-8")
            res = reconcile.apply_type("story", root, dry_run=True)
            self.assertEqual(res["stamped"], "2026-07-27")
            self.assertEqual(idx.read_text(encoding="utf-8"), before)

    def test_restamping_settles_it_is_not_re_applied_every_run(self) -> None:
        # The stamp is derived from the rows, never from today, so a second apply is a
        # no-op - a clock-stamped header would re-drift the index every single day.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            reconcile.apply_type("story", root)
            idx = root / "sdlc-studio" / "stories" / "_index.md"
            after = idx.read_text(encoding="utf-8")
            res2 = reconcile.apply_type("story", root)
            self.assertIsNone(res2["stamped"])
            self.assertEqual(idx.read_text(encoding="utf-8"), after)
            self.assertEqual(reconcile.index_derived_issues(root, ["story"]), [])

    def test_the_derived_index_gate_sees_a_stale_stamp(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            self.assertTrue(any(x.startswith("story:")
                                for x in reconcile.index_derived_issues(root, ["story"])),
                            reconcile.index_derived_issues(root, ["story"]))

    def test_detect_exits_non_zero_on_a_stale_stamp(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = reconcile.main(["detect", "--scope", "stories", "--root", str(root)])
            self.assertEqual(rc, 1, buf.getvalue())
            self.assertIn("stale-index-stamp", buf.getvalue())

    def test_apply_announces_the_restamp_it_is_about_to_make(self) -> None:
        # An apply that says "changed 0 row(s)" while rewriting the file is the mis-report
        # class this whole sweep exists to kill.
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                reconcile.main(["apply", "--scope", "stories", "--root", str(root),
                                "--dry-run"])
            self.assertIn("WOULD restamp", buf.getvalue())
            self.assertIn("2026-07-27", buf.getvalue())

    def test_a_row_insert_leaves_the_index_freshly_stamped(self) -> None:
        # The one call site that matters: every mint (artifact.py, file_finding.py,
        # triage_noise.py) appends its row through append_index_row, which finishes by
        # calling apply_type - so a new row must not leave the header behind.
        sys.path.insert(0, str(SCRIPT_PATH.parent))
        import file_finding
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, stamp="2026-07-27")
            sd = root / "sdlc-studio" / "stories"
            (sd / "US0002-logout.md").write_text("# US0002: Logout\n\n> **Status:** Draft\n",
                                                 encoding="utf-8")
            self.assertTrue(file_finding.append_index_row(
                root, "story",
                "| [US0002](US0002-logout.md) | Logout | Draft | 2026-07-28 | 2026-07-28 |"))
            self.assertIn("**Last Updated:** 2026-07-28",
                          (sd / "_index.md").read_text(encoding="utf-8"))
            self.assertNotIn("stale-index-stamp", self._kinds(root))


class EveryIndexCellIsDerivedTests(unittest.TestCase):
    """BG0380. The index is documented as derived output that must never be hand-authored, and
    `reconcile` is named as the thing that syncs it. It synced three cells - title, points,
    persona - from a hand-picked list, so a bug's Severity, an RFC's Status or a CR's Priority
    could disagree with its row while `detect` reported `drift_items`=0. `status.py` reads the
    index, so every backlog figure taken in that state was wrong."""

    HEADER = "| ID | Title | Status | Severity | Created | Updated |"

    def _repo(self, tmp: Path, severity_in_index: str = "Medium") -> Path:
        bugs = tmp / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        (bugs / "BG0001-a-defect.md").write_text(
            "# BG0001: a defect\n\n> **Status:** Open\n> **Severity:** Critical\n"
            "> **Points:** 2\n> **Created:** 2026-07-28\n\n## Summary\n\nx\n",
            encoding="utf-8")
        (bugs / "_index.md").write_text(
            f"# Bugs\n\n{self.HEADER}\n| --- | --- | --- | --- | --- | --- |\n"
            f"| [BG0001](BG0001-a-defect.md) | a defect | Open | {severity_in_index} "
            f"| 2026-07-28 | 2026-07-28 |\n", encoding="utf-8")
        return tmp

    def test_a_stale_severity_cell_is_drift(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            found = reconcile.project_fields(root, "bug", dry_run=True)["drift"]
            self.assertTrue(any(f["field"] == "severity" and f["file"] == "Critical"
                                for f in found), found)

    def test_detect_counts_it_so_drift_items_cannot_read_zero(self) -> None:
        """The standalone `fields` verb already saw title drift, and nothing ran it: not
        `detect`, not `apply`, not the gate's reconcile lane. A drift no gate counts is a
        drift the tree carries indefinitely."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            _, drift = reconcile.detect_all(root, scope="bugs")
            self.assertTrue(any(x.get("kind") == "index-field" and x.get("field") == "severity"
                                for x in drift), drift)

    def test_apply_repairs_it_and_a_second_detect_is_clean(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            reconcile.apply_type("bug", root, dry_run=False)
            self.assertIn("Critical", (root / "sdlc-studio/bugs/_index.md").read_text())
            _, drift = reconcile.detect_all(root, scope="bugs")
            self.assertEqual([x for x in drift if x.get("kind") == "index-field"], [])

    def test_an_already_derived_index_reports_nothing(self) -> None:
        """The other direction: the check must not fire on a correct index, or it becomes a
        constant and an operator learns to ignore it."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d), severity_in_index="Critical")
            _, drift = reconcile.detect_all(root, scope="bugs")
            self.assertEqual([x for x in drift if x.get("kind") == "index-field"], [])

    def test_the_schema_drives_it_so_a_new_column_needs_no_edit(self) -> None:
        """The fix must not be a longer hand-picked list. A column the code has never heard
        of is projected because the artefact carries a field of that name."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            (bugs / "BG0001-a-defect.md").write_text(
                "# BG0001: a defect\n\n> **Status:** Open\n> **Severity:** Low\n"
                "> **Points:** 2\n> **Squadron:** Blue\n\n## Summary\n\nx\n",
                encoding="utf-8")
            (bugs / "_index.md").write_text(
                "# Bugs\n\n| ID | Title | Status | Severity | Squadron |\n"
                "| --- | --- | --- | --- | --- |\n"
                "| [BG0001](BG0001-a-defect.md) | a defect | Open | Low | Red |\n",
                encoding="utf-8")
            found = reconcile.project_fields(root, "bug", dry_run=True)["drift"]
            self.assertTrue(any(f["field"] == "squadron" and f["file"] == "Blue" for f in found),
                            found)

    def test_a_column_projected_from_other_artefacts_is_left_alone(self) -> None:
        """An epic's Stories cell and a CR's Linked Epics are derived from OTHER artefacts.
        Projecting a same-named field over them would clobber a correct derived value, so the
        schema-driven sync has a floor."""
        self.assertIn("stories", reconcile._INDEX_OWNED_COLUMNS)
        self.assertIn("linked epics", reconcile._INDEX_OWNED_COLUMNS)
        self.assertNotIn("severity", reconcile._INDEX_OWNED_COLUMNS)


class SchemaSyncSafetyTests(unittest.TestCase):
    """The BG0380 widening - from three named cells to every column - made three clobber
    routes reachable that were harmless while almost nothing was projected. Each is pinned
    here with the shape that actually corrupted a row while the fix was being built."""

    def _bug_file(self, bugs: Path, ident: str, title: str, severity: str) -> None:
        (bugs / f"{ident}-x.md").write_text(
            f"# {ident}: {title}\n\n> **Status:** Open\n> **Severity:** {severity}\n"
            "> **Points:** 1\n\n## Summary\n\nx\n", encoding="utf-8")

    def test_an_off_schema_row_is_skipped_whole(self) -> None:
        """A row with more or fewer cells than its header describes: column positions mean
        nothing in it, so projecting by index rewrites whichever cell happens to sit there."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            self._bug_file(bugs, "BG0001", "real title", "Critical")
            idx = bugs / "_index.md"
            idx.write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0001 | a note | Open | trailing |\n", encoding="utf-8")
            reconcile.project_fields(root, "bug", dry_run=False)
            self.assertIn("| BG0001 | a note | Open | trailing |", idx.read_text(),
                          "an off-schema row was written into")

    def test_a_second_block_with_its_own_header_uses_its_own_columns(self) -> None:
        """Two data tables, different schemas. Failing to re-pin at the second header wrote
        the first block's Title position into the second block's Status cell."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            self._bug_file(bugs, "BG0002", "second block title", "Critical")
            idx = bugs / "_index.md"
            idx.write_text(
                "# Bugs\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
                "| BG0001 | x | Open |\n\n## Older\n\n| ID | Severity | Points |\n"
                "| --- | --- | --- |\n| BG0002 | Low | 9 |\n", encoding="utf-8")
            reconcile.project_fields(root, "bug", dry_run=False)
            out = idx.read_text()
            self.assertIn("| BG0002 | Critical | 1 |", out,
                          "the second block's own columns were not used")
            self.assertNotIn("second block title | ", out,
                             "a title was written into a block that has no Title column")

    def test_a_literal_pipe_in_a_projected_value_is_escaped_on_write(self) -> None:
        """A value containing `|` must be re-escaped, or it splits the row and every column
        after it shifts."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            self._bug_file(bugs, "BG0001", "a | b", "Low")
            idx = bugs / "_index.md"
            idx.write_text(
                "# Bugs\n\n| ID | Title | Severity |\n| --- | --- | --- |\n"
                "| BG0001 | stale | Low |\n", encoding="utf-8")
            reconcile.project_fields(root, "bug", dry_run=False)
            row = [ln for ln in idx.read_text().splitlines() if "BG0001" in ln][0]
            self.assertEqual(len(reconcile._table_cells(row)), 3,
                             "the projected pipe split the row into an extra column")

    def test_the_status_cell_is_left_to_its_own_writer(self) -> None:
        """`status` has a dedicated writer that knows about emphasis, the status vocabulary
        and when to decline. Two writers for one cell diverge, and the blunter one wins by
        running second."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            crs = root / "sdlc-studio" / "change-requests"
            crs.mkdir(parents=True)
            (crs / "CR0001-x.md").write_text(
                "# CR-0001: t\n\n> **Status:** Complete\n> **Priority:** High\n",
                encoding="utf-8")
            idx = crs / "_index.md"
            idx.write_text(
                "# CRs\n\n| ID | Title | Status | Priority |\n| --- | --- | --- | --- |\n"
                "| [CR-0001](CR0001-x.md) | t | **Complete** | Low |\n", encoding="utf-8")
            reconcile.project_fields(root, "cr", dry_run=False)
            out = idx.read_text()
            self.assertIn("**Complete**", out, "emphasis on the status cell was stripped")
            self.assertIn("High", out, "the priority cell was not derived")


class RelationshipCellsAreNotOverwrittenTests(unittest.TestCase):
    """The BG0380 widening destroyed cross-links in any project using the SHIPPED bug index
    template. `_INDEX_OWNED_COLUMNS` listed the plural projection columns and not the singular
    ones, so `Epic` and `Story` were treated as file-owned scalars - and a bug carries
    `> **Epic:** --` as a placeholder. `transition set` wrote `--` over a populated cross-link
    and reported `index synced=True`."""

    HEADER = "| ID | Title | Severity | Priority | Status | Epic | Story | Created |"

    def _repo(self, tmp: Path) -> Path:
        bugs = tmp / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        (bugs / "BG0001-x.md").write_text(
            "# BG0001: Login fails\n\n> **Status:** Open\n> **Severity:** High\n"
            "> **Epic:** --\n> **Story:** --\n> **Created:** 2026-07-28\n\n"
            "## Summary\n\nx\n\n## Acceptance Criteria\n\n- [ ] fixed\n", encoding="utf-8")
        (bugs / "_index.md").write_text(
            f"# Bugs\n\n{self.HEADER}\n| --- | --- | --- | --- | --- | --- | --- | --- |\n"
            f"| [BG0001](BG0001-x.md) | Login fails | High | High | Open | EP0012 | US0345 "
            f"| 2026-07-28 |\n", encoding="utf-8")
        return tmp

    def test_a_placeholder_never_overwrites_a_populated_cell(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            reconcile.apply_type("bug", root, dry_run=False)
            row = (root / "sdlc-studio/bugs/_index.md").read_text()
            self.assertIn("EP0012", row, "the epic cross-link was destroyed by a `--` stub")
            self.assertIn("US0345", row, "the story cross-link was destroyed by a `--` stub")

    def test_a_relationship_column_is_owned_whatever_its_grammatical_number(self) -> None:
        """The enumeration listed `stories` and not `story`. A relationship is not a file-owned
        scalar, whichever heading the template uses."""
        for col in ("epic", "story", "stories", "linked epics", "parent"):
            with self.subTest(column=col):
                self.assertIn(col, reconcile._INDEX_OWNED_COLUMNS)

    def test_a_placeholder_in_a_PROJECTED_column_is_still_refused(self) -> None:
        """The relationship exclusion above shadows the placeholder guard for epic/story, so
        without this the guard is never exercised and a mutant removing it survives. A column
        that IS projected - Severity here - must still refuse a `--` over a real value: `--`
        means "not set yet", never "set to nothing"."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            (bugs / "BG0001-x.md").write_text(
                "# BG0001: b\n\n> **Status:** Open\n> **Severity:** --\n\n"
                "## Summary\n\nx\n\n## Acceptance Criteria\n\n- [ ] fixed\n",
                encoding="utf-8")
            (bugs / "_index.md").write_text(
                "# B\n\n| ID | Title | Status | Severity |\n| --- | --- | --- | --- |\n"
                "| [BG0001](BG0001-x.md) | b | Open | High |\n", encoding="utf-8")
            reconcile.project_fields(root, "bug", dry_run=False)
            self.assertIn("High", (bugs / "_index.md").read_text(),
                          "a `--` placeholder overwrote a populated severity")

    def test_a_placeholder_still_fills_an_EMPTY_cell(self) -> None:
        """The guard is about not DESTROYING; it must not stop the index recording an absence
        the row has no value for at all."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            (bugs / "BG0001-x.md").write_text(
                "# BG0001: b\n\n> **Status:** Open\n> **Severity:** High\n\n"
                "## Summary\n\nx\n\n## Acceptance Criteria\n\n- [ ] fixed\n",
                encoding="utf-8")
            (bugs / "_index.md").write_text(
                "# B\n\n| ID | Title | Status | Severity |\n| --- | --- | --- | --- |\n"
                "| [BG0001](BG0001-x.md) | b | Open |  |\n", encoding="utf-8")
            reconcile.project_fields(root, "bug", dry_run=False)
            self.assertIn("High", (bugs / "_index.md").read_text())

    def test_a_cell_already_linking_the_value_is_left_alone(self) -> None:
        """`[US0345](../stories/US0345-x.md)` and `US0345` say the same thing; rewriting the
        first to the second strips a working link on every run."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            wf = root / "sdlc-studio" / "workflows"
            wf.mkdir(parents=True)
            (wf / "WF0001-x.md").write_text(
                "# WF0001: w\n\n> **Status:** In Progress\n> **Current Phase:** Implement\n",
                encoding="utf-8")
            (wf / "_index.md").write_text(
                "# W\n\n| ID | Current Phase | Status |\n| --- | --- | --- |\n"
                "| [WF0001](WF0001-x.md) | [Implement](../phases/implement.md) | In Progress |\n",
                encoding="utf-8")
            reconcile.project_fields(root, "workflow", dry_run=False)
            self.assertIn("[Implement](", (wf / "_index.md").read_text())

    def test_a_declared_status_alias_is_left_to_the_status_writer(self) -> None:
        """The exclusion was the literal string `status`, so a project declaring
        `conventions.status_column: [State]` got two writers on one cell - and the blunt one
        ran second."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                'conventions:\n  status_column: ["State"]\n', encoding="utf-8")
            (bugs / "BG0001-x.md").write_text(
                "# BG0001: b\n\n> **Status:** Fixed\n> **Severity:** High\n\n"
                "## Summary\n\nx\n\n## Acceptance Criteria\n\n- [ ] fixed\n",
                encoding="utf-8")
            (bugs / "_index.md").write_text(
                "# B\n\n| ID | Title | State | Severity |\n| --- | --- | --- | --- |\n"
                "| [BG0001](BG0001-x.md) | b | Open | High |\n", encoding="utf-8")
            self.assertNotIn("state", {f["field"] for f in
                                       reconcile.project_fields(root, "bug", dry_run=True)["drift"]})

    def test_a_field_quoted_in_the_BODY_is_not_read_as_a_declaration(self) -> None:
        """`_ANY_FIELD_RE` scanned the whole document, so a quoted `> **State:** archived` in a
        body blockquote became an index cell."""
        text = ("# BG0001: b\n\n> **Status:** Fixed\n\n## Summary\n\n"
                "The old doc said:\n\n> **Status:** archived\n")
        self.assertEqual(reconcile._file_field_values(text)["status"], "Fixed")


class IndexDerivedSeesFieldDriftTests(unittest.TestCase):
    """BG0397. `apply_type` gained a `fields` result (the projected index cells) and
    `index_derived_issues` went on testing four keys, so the ONE lane whose job is to assert
    the index is derived was green over 109 stale cells. It is the sole backing of gate.py's
    `index-derived` check, so the commit gate asserted it too."""

    def _repo(self, d: Path, severity: str) -> Path:
        bugs = d / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        (bugs / "BG0001-a-bug.md").write_text(
            "# BG0001: a bug\n\n> **Status:** Open\n> **Severity:** High\n", encoding="utf-8")
        (bugs / "_index.md").write_text(
            "# Bug Index\n\n**Last Updated:** 2026-07-29\n\n## Summary\n\n"
            "| Status | Count |\n| --- | --- |\n| Open | 1 |\n| **Total** | **1** |\n\n"
            "## All Bugs\n\n| ID | Title | Status | Severity |\n| --- | --- | --- | --- |\n"
            f"| [BG0001](BG0001-a-bug.md) | a bug | Open | {severity} |\n", encoding="utf-8")
        return d

    def test_a_stale_index_cell_fails_the_index_derived_lane(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d), severity="Low")   # the file says High
            issues = reconcile.index_derived_issues(root, types=["bug"])
        self.assertTrue(issues, "a stale Severity cell left the derived-index lane green")
        self.assertIn("fields", issues[0], "the report names WHICH way it is underived")

    def test_a_derived_index_still_passes(self) -> None:
        """The discriminating half - a lane that always fails is not a lane."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d), severity="High")
            self.assertEqual([], reconcile.index_derived_issues(root, types=["bug"]))

    def test_the_lane_checks_every_key_that_makes_apply_write(self) -> None:
        """The derivation, taken from `apply_type`'s own WRITE CONDITION rather than restated.

        "The index is not a fixed point of apply" means exactly "apply would write", so the
        keys in that `if` are the authority - a second hand-kept list beside it is how `fields`
        was forgotten in the first place. A key added to the write condition and not to
        `ROW_MUTATING_KEYS` reddens here, which is the property the enumeration cannot have.

        `apply_type`'s other list-valued results are deliberately NOT in scope: `dead_rows`,
        `prune_unapplied` and `summary_missing` are report-only by design, because removing
        history is a judgement call and never mechanical.
        """
        import ast
        import inspect
        tree = ast.parse(inspect.getsource(reconcile.apply_type))
        writers: set[str] = set()
        for node in ast.walk(tree):
            # `if (result["a"] or result["b"] ...) and not dry_run:` - the guard on the write.
            if not isinstance(node, ast.If):
                continue
            src = ast.unparse(node.test)
            if "not dry_run" not in src:
                continue
            writers |= {n.slice.value for n in ast.walk(node.test)
                        if isinstance(n, ast.Subscript)
                        and isinstance(n.value, ast.Name) and n.value.id == "result"
                        and isinstance(n.slice, ast.Constant)}
        self.assertTrue(writers, "the write condition could not be read - this guard is inert")
        # `stamped` is handled by its own branch in the lane, with its own message.
        missing = sorted(writers - set(reconcile.ROW_MUTATING_KEYS) - {"stamped"})
        self.assertFalse(
            missing,
            f"apply_type WRITES the index when {missing} is set and index_derived_issues never "
            f"looks at it - add it to ROW_MUTATING_KEYS. That omission is BG0397 recurring")
        self.assertIn("fields", reconcile.ROW_MUTATING_KEYS,
                      "`fields` is applied by its own writer, outside the condition above, so "
                      "it has to be named explicitly - and it is the one that was missed")


class SpawnedColumnStaysTrueTests(unittest.TestCase):
    """BG0359. A one-off backfill corrected 33 false cells in the RFC index by deriving them
    from the files, and NOTHING kept them true: reconcile did not check the column, so the next
    decomposition left a stale cell exactly as before. A column that is right only on the day
    somebody sweeps it is one nobody can trust - and this one is read by anyone asking what a
    request produced."""

    def _repo(self, cell: str, header: str = "Spawned CRs") -> Path:
        d = Path(tempfile.mkdtemp(prefix="spawned_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        (d / "sdlc-studio" / "rfcs").mkdir(parents=True)
        (d / "sdlc-studio" / "epics").mkdir(parents=True)
        (d / "sdlc-studio" / "rfcs" / "RFC0001-x.md").write_text(
            "# RFC0001: x\n\n> **Status:** Accepted\n", encoding="utf-8")
        (d / "sdlc-studio" / "epics" / "EP0001-y.md").write_text(
            "# EP0001: y\n\n> **Status:** Draft\n> **Parent:** RFC0001\n", encoding="utf-8")
        (d / "sdlc-studio" / "rfcs" / "_index.md").write_text(
            f"# RFC Index\n\n| ID | Title | Status | {header} |\n| --- | --- | --- | --- |\n"
            f"| [RFC0001](RFC0001-x.md) | x | Accepted | {cell} |\n", encoding="utf-8")
        return d

    def test_a_stale_cell_is_reported(self) -> None:
        drift = reconcile.spawned_column_drift(self._repo("--"))
        self.assertEqual(1, len(drift), "a placeholder cell against a real child is drift")
        self.assertIn("EP0001", drift[0]["detail"])
        self.assertEqual("spawned-column", drift[0]["kind"])

    def test_a_true_cell_is_not(self) -> None:
        """The discriminating half - a detector that always fires is not a detector."""
        self.assertEqual([], reconcile.spawned_column_drift(self._repo("EP0001")))

    def test_a_cell_claiming_work_that_does_not_exist_is_reported(self) -> None:
        """Drift the other way: the column can be wrong by over-claiming as readily as by
        under-claiming, and a check that only looked for missing ids would pass a fabrication."""
        drift = reconcile.spawned_column_drift(self._repo("EP0001, EP9999"))
        self.assertEqual(1, len(drift))
        self.assertIn("EP9999", drift[0]["detail"])

    def test_the_column_is_found_under_any_of_its_names(self) -> None:
        """This repo's header says `Spawned CRs` while most of its cells hold EPIC ids, and
        renaming it is a cross-file change. A detector keyed to one spelling would silently
        exempt every project that named the column anything else."""
        for header in ("Spawned CRs", "Spawned work", "Decomposed into", "Children"):
            with self.subTest(header=header):
                self.assertEqual(1, len(reconcile.spawned_column_drift(
                    self._repo("--", header=header))))

    def test_an_index_without_the_column_is_not_drift(self) -> None:
        drift = reconcile.spawned_column_drift(self._repo("--", header="Author"))
        self.assertEqual([], drift, "a project that has no such column owes nothing")

    def test_the_sweep_includes_it(self) -> None:
        """A detector nothing calls reports nothing - the inert-mechanism class this repo has
        just spent a sprint on."""
        _per_type, drift = reconcile.detect_all(self._repo("--"))
        self.assertIn("spawned-column", {d.get("kind") for d in drift})


class SpawnedColumnPastTheSummaryTableTests(unittest.TestCase):
    """BG0406, the half BG0359 left. The detector pinned its column from the FIRST table in the
    file, and every discovery index opens with a `## Summary` status/count block that carries no
    such column - so the position was None for the whole file and every data row below it was
    skipped. Inert on every real index, while its own fixtures, which had no summary block,
    passed. Two correct implementations of the same read already sat in this module.

    Unblinded it was also WRONG: `children_of` had no reader for the `RFC:` field this corpus
    uses for the RFC-to-CR link, so it called true cells drift and offered to blank them.
    Measured over the full historical RFC index (57 rows), that was 16 rows reported of which 7
    named links the census simply could not see."""

    SUMMARY = ("## Summary\n\n| Status | Count |\n| --- | --- |\n| Accepted | 1 |\n"
               "| **Total** | **1** |\n\n## All RFCs\n\n")

    def _repo(self, cell: str, *, summary: bool = True, child: str = "epic-parent") -> Path:
        """The real shape: a Summary table, THEN the data table. `child` selects the spelling of
        the upward link the child file carries."""
        d = Path(tempfile.mkdtemp(prefix="spawned_summary_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        (d / "sdlc-studio" / "rfcs").mkdir(parents=True)
        (d / "sdlc-studio" / "epics").mkdir(parents=True)
        (d / "sdlc-studio" / "change-requests").mkdir(parents=True)
        (d / "sdlc-studio" / "rfcs" / "RFC0001-x.md").write_text(
            "# RFC0001: x\n\n> **Status:** Accepted\n", encoding="utf-8")
        if child == "epic-parent":
            (d / "sdlc-studio" / "epics" / "EP0001-y.md").write_text(
                "# EP0001: y\n\n> **Status:** Draft\n> **Parent:** RFC0001\n", encoding="utf-8")
        elif child == "cr-rfc-field":
            (d / "sdlc-studio" / "change-requests" / "CR0001-y.md").write_text(
                "# CR0001: y\n\n> **Status:** Complete\n> **RFC:** RFC-0001\n", encoding="utf-8")
        elif child == "cr-rfc-sentinel":
            (d / "sdlc-studio" / "change-requests" / "CR0001-y.md").write_text(
                "# CR0001: y\n\n> **Status:** Complete\n> **RFC:** --\n", encoding="utf-8")
        (d / "sdlc-studio" / "rfcs" / "_index.md").write_text(
            "# RFC Index\n\n" + (self.SUMMARY if summary else "")
            + f"| ID | Title | Status | Spawned CRs |\n| --- | --- | --- | --- |\n"
              f"| [RFC0001](RFC0001-x.md) | x | Accepted | {cell} |\n", encoding="utf-8")
        return d

    def test_the_column_is_found_past_a_summary_table(self) -> None:
        """The mutant: pin the header once, at the first table. Every real index then reports
        nothing, which is the state this bug was filed on."""
        drift = reconcile.spawned_column_drift(self._repo("--"))
        self.assertEqual(1, len(drift), "the stale cell below a Summary table went unseen")
        self.assertIn("EP0001", drift[0]["detail"])

    def test_the_summary_rows_are_not_read_as_data(self) -> None:
        """The other way to pass the test above: stop looking for a header at all and read every
        row. The summary block's rows carry no artefact id, and its `| **Total** | **1** |` row
        must not be reported as a request whose spawned work went missing."""
        self.assertEqual([], reconcile.spawned_column_drift(self._repo("EP0001")),
                         "a true cell, plus a Summary table, produced drift from nowhere")

    def test_a_child_linked_by_the_rfc_field_is_not_drift(self) -> None:
        """The corpus spelling `children_of` could not see. The cell is TRUE and the detector
        called it drift, with a remedy that offered to blank it."""
        self.assertEqual([], reconcile.spawned_column_drift(
            self._repo("CR0001", child="cr-rfc-field")),
            "a CR linked to its RFC by the field this corpus writes was invisible to the census")

    def test_an_unfilled_rfc_field_links_nothing(self) -> None:
        """The discriminator on the other side: reading the field must not turn every request
        that HAS one into a child. A sentinel value is an absence."""
        drift = reconcile.spawned_column_drift(self._repo("CR0001", child="cr-rfc-sentinel"))
        self.assertEqual(1, len(drift), "a `--` RFC field was read as a link to the RFC")

    def test_an_over_claiming_cell_is_not_told_to_blank_itself(self) -> None:
        """A cell naming work no file links back may be the only record that the link exists.
        Told to 'correct it from the census', an operator deletes that record - which is how a
        detector becomes worse than none."""
        drift = reconcile.spawned_column_drift(self._repo("EP0001, EP9999"))
        self.assertEqual(1, len(drift))
        remedy = drift[0]["fix"]
        self.assertIn("EP9999", remedy, "the remedy does not say which entry is unsupported")
        self.assertIn("record the link", remedy)
        self.assertIn("sole record", remedy)
        # ...and the other direction still just brings the derived cell up to date
        under = reconcile.spawned_column_drift(self._repo("--"))[0]["fix"]
        self.assertIn("add EP0001", under)
        self.assertNotIn("sole record", under)

    def test_the_sweep_prints_the_item_rather_than_dying_on_it(self) -> None:
        """Through the shipped command, because the library call cannot see this. Every drift
        item carries a `fix` and the printer reads it; this one carried a `remedy`, so the first
        index ever to produce an item killed `reconcile detect` with `error: 'fix'` - a crash
        that was unreachable only while the detector was blind."""
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT_PATH), "detect", "--root", str(self._repo("--"))],
            capture_output=True, text=True, check=False)
        self.assertNotIn("error:", proc.stdout + proc.stderr,
                         "the sweep died rendering its own drift item")
        self.assertIn("spawned-column", proc.stdout)
        self.assertEqual(1, proc.returncode, "drift was found and the exit code did not say so")


class SpawnedColumnIsRepairableTests(unittest.TestCase):
    """BG0736. `spawned-column` was the one kind in `DRIFT_KINDS` with a detector and no writer:
    `apply` reported `changed 0 row(s)` against an item `detect` kept emitting, at every scope.
    The gate refuses on drift, so decomposing a request blocked every subsequent commit and the
    only remedy the tool named was an edit of a derived file the doctrine forbids."""

    def _repo(self, cell: str, title: str = "x") -> Path:
        d = Path(tempfile.mkdtemp(prefix="spawned_apply_"))
        self.addCleanup(__import__("shutil").rmtree, d, ignore_errors=True)
        (d / "sdlc-studio" / "rfcs").mkdir(parents=True)
        (d / "sdlc-studio" / "epics").mkdir(parents=True)
        (d / "sdlc-studio" / "rfcs" / "RFC0001-x.md").write_text(
            "# RFC0001: x\n\n> **Status:** Accepted\n", encoding="utf-8")
        (d / "sdlc-studio" / "epics" / "EP0001-y.md").write_text(
            "# EP0001: y\n\n> **Status:** Draft\n> **Parent:** RFC0001\n", encoding="utf-8")
        (d / "sdlc-studio" / "rfcs" / "_index.md").write_text(
            "# RFC Index\n\n| ID | Title | Status | Spawned CRs |\n| --- | --- | --- | --- |\n"
            f"| [RFC0001](RFC0001-x.md) | {title} | Accepted | {cell} |\n", encoding="utf-8")
        return d

    def _cell(self, root: Path) -> str:
        row = [ln for ln in (root / "sdlc-studio" / "rfcs" / "_index.md")
               .read_text(encoding="utf-8").splitlines() if "RFC0001" in ln][0]
        return reconcile._split_row_cells(row)[3]

    def test_a_stale_cell_is_brought_up_to_date(self) -> None:
        """The mutant: `apply_spawned_column` returning {"synced": []} without writing, which is
        precisely the state before this fix - a detector firing into a sweep that cannot act."""
        root = self._repo("--")
        res = reconcile.apply_spawned_column(root)
        self.assertEqual(["RFC0001"], res["synced"])
        self.assertEqual("EP0001", self._cell(root))
        self.assertEqual([], reconcile.spawned_column_drift(root),
                         "the sweep must be able to return the tree to zero drift")

    def test_the_repair_is_idempotent(self) -> None:
        """A writer that re-reports a row it already wrote makes every later sweep look dirty."""
        root = self._repo("--")
        reconcile.apply_spawned_column(root)
        self.assertEqual({"synced": [], "held": []}, reconcile.apply_spawned_column(root))

    def test_a_cell_claiming_work_the_census_cannot_see_is_held_not_rewritten(self) -> None:
        """The mutant: writing `", ".join(actual)` unconditionally. The child records no upward
        link, so the cell may be the ONLY surviving record that the link exists - deriving it
        from the census then deletes the evidence rather than correcting it."""
        root = self._repo("EP0001, EP9999")
        res = reconcile.apply_spawned_column(root)
        self.assertEqual([], res["synced"])
        self.assertEqual(["RFC0001"], [h["id"] for h in res["held"]])
        self.assertEqual("EP0001, EP9999", self._cell(root),
                         "held means UNCHANGED - an assertion that only looked for EP9999 passed "
                         "a writer that held the row and still dropped the id the census sees")

    def test_the_rest_of_the_row_survives_an_escaped_pipe(self) -> None:
        """The mutant: rewriting through `sdlc_md.table_cells`, which UNESCAPES `\\|`. The cell
        would be written back with a bare pipe and every column after it would shift on the next
        read - the exact failure `apply_linked_epics` records in its own docstring."""
        root = self._repo("--", title=r"push \| release")
        reconcile.apply_spawned_column(root)
        cells = reconcile._split_row_cells(
            [ln for ln in (root / "sdlc-studio" / "rfcs" / "_index.md")
             .read_text(encoding="utf-8").splitlines() if "RFC0001" in ln][0])
        self.assertEqual(4, len(cells), "the escaped pipe split the row into a new column")
        self.assertEqual(r"push \| release", cells[1])
        self.assertEqual("EP0001", cells[3])

    def test_the_shipped_apply_clears_it(self) -> None:
        """Through the CLI, because the wiring is the half a library test cannot see - this kind
        had a working detector for a whole release while `apply` never called anything for it."""
        root = self._repo("--")
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT_PATH), "apply", "--root", str(root)],
            capture_output=True, text=True, check=False)
        self.assertIn("spawned-work cell for RFC0001", proc.stdout)
        self.assertEqual(0, proc.returncode,
                         "the positive control for AC9 - a sweep holding nothing exits clean")
        self.assertEqual([], reconcile.spawned_column_drift(root))

    def test_dry_run_names_the_row_and_writes_nothing(self) -> None:
        """A dry run that already wrote is the worst of both - it reports a plan and performs it."""
        root = self._repo("--")
        before = (root / "sdlc-studio" / "rfcs" / "_index.md").read_text(encoding="utf-8")
        self.assertEqual(["RFC0001"], reconcile.apply_spawned_column(root, dry_run=True)["synced"])
        self.assertEqual(before, (root / "sdlc-studio" / "rfcs" / "_index.md")
                         .read_text(encoding="utf-8"))

    def test_the_writer_touches_only_the_rows_it_was_asked_for(self) -> None:
        """Three ways a row is none of the writer's business, one branch each. It walks EVERY row
        in the index rather than only the drifted ones, so each has to be recognised: a row whose
        cell is already true, a continuation row carrying no id in its first cell, and an index
        whose header never adopted the column at all. A writer that pinned a default offset, or
        keyed a row off whatever id the regex found elsewhere in the line, would write an epic id
        into whichever column happened to sit there."""
        root = self._repo("--")
        index = root / "sdlc-studio" / "rfcs" / "_index.md"
        base = index.read_text(encoding="utf-8")

        with self.subTest("a row whose cell the census already agrees with"):
            index.write_text(base + "| [RFC0002](RFC0002-q.md) | q | Draft | -- |\n",
                             encoding="utf-8")
            (root / "sdlc-studio" / "rfcs" / "RFC0002-q.md").write_text(
                "# RFC0002: q\n\n> **Status:** Draft\n", encoding="utf-8")
            self.assertEqual(["RFC0001"], reconcile.apply_spawned_column(root)["synced"])
            self.assertIn("| q | Draft | -- |", index.read_text(encoding="utf-8"))

        with self.subTest("a row the reader cannot key"):
            # The note names RFC0001 - the id the writer IS carrying. Naming any other id made
            # this subtest vacuous: the `rid not in by_id` guard skipped the row for the wrong
            # reason and it passed against the very mutant it exists to catch.
            index.write_text(base + "|  | a note about RFC0001 | | -- |\n", encoding="utf-8")
            reconcile.apply_spawned_column(root)
            self.assertIn("| a note about RFC0001 | | -- |", index.read_text(encoding="utf-8"))

        with self.subTest("an index that never adopted the column"):
            no_column = (
                "# RFC Index\n\n| ID | Title | Status | Author |\n| --- | --- | --- | --- |\n"
                "| [RFC0001](RFC0001-x.md) | x | Accepted | someone |\n")
            index.write_text(no_column, encoding="utf-8")
            self.assertEqual({"synced": [], "held": []}, reconcile.apply_spawned_column(root))
            self.assertEqual(no_column, index.read_text(encoding="utf-8"))

    def test_the_json_apply_path_reports_it_too(self) -> None:
        """`--format json` is a separate dispatch, and a writer wired into only one of the two is
        the shape of defect this module has shipped before."""
        root = self._repo("--")
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT_PATH), "apply", "--root", str(root),
             "--format", "json"], capture_output=True, text=True, check=False)
        payload = json.loads(proc.stdout)
        self.assertEqual(["RFC0001"], payload["by_type"]["spawned_column"]["synced"])

    def test_the_cli_reports_a_held_cell_and_exits_non_zero(self) -> None:
        """A disagreement the sweep could not resolve that exits 0 is invisible to the CI that
        runs this - every sibling unapplied path in this command drives the exit code."""
        root = self._repo("EP0001, EP9999")
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT_PATH), "apply", "--root", str(root)],
            capture_output=True, text=True, check=False)
        self.assertIn("could NOT sync spawned-work cell for RFC0001", proc.stderr)
        self.assertNotEqual(0, proc.returncode)

    def test_a_scoped_apply_does_not_reach_another_type_s_index(self) -> None:
        """`--scope rfcs` rewriting the CR index would be a sweep doing more than it was asked."""
        root = self._repo("--")
        (root / "sdlc-studio" / "change-requests").mkdir(parents=True)
        cr_index = root / "sdlc-studio" / "change-requests" / "_index.md"
        cr_index.write_text(
            "# CR Index\n\n| ID | Title | Status | Spawned CRs |\n| --- | --- | --- | --- |\n"
            "| [CR0001](CR0001-z.md) | z | Proposed | -- |\n", encoding="utf-8")
        (root / "sdlc-studio" / "change-requests" / "CR0001-z.md").write_text(
            "# CR0001: z\n\n> **Status:** Proposed\n", encoding="utf-8")
        (root / "sdlc-studio" / "epics" / "EP0002-w.md").write_text(
            "# EP0002: w\n\n> **Status:** Draft\n> **Parent:** CR0001\n", encoding="utf-8")
        before = cr_index.read_text(encoding="utf-8")
        reconcile.apply_spawned_column(root, types=["rfc"])
        self.assertEqual(before, cr_index.read_text(encoding="utf-8"))
        self.assertEqual("EP0001", self._cell(root), "the scoped type was skipped too")


class CorpusReadOnceTests(unittest.TestCase):
    """US0531/US0532 (CR0465). Every sweep detector walks the artefact tree, and several resolve
    an id or list a request's children unit by unit - each of those a fresh walk that opens and
    reads every file. One `reconcile detect` over this repository opened 777,732 files and took
    22 seconds, paid on every commit because reconcile is a gate lane.

    The reads are counted, not timed. A timing assertion on a shared machine is a flake; the
    read count is the thing that was quadratic and it is deterministic."""

    @staticmethod
    def _workspace(root: Path, n_units: int) -> None:
        ws = root / "sdlc-studio"
        for rel in ("stories", "epics", "bugs"):
            (ws / rel).mkdir(parents=True, exist_ok=True)
        (ws / "epics" / "EP0001-parent.md").write_text(
            "# EP0001: parent\n\n> **Status:** In Progress\n", encoding="utf-8")
        for i in range(1, n_units + 1):
            (ws / "stories" / f"US{i:04d}-unit.md").write_text(
                f"# US{i:04d}: unit {i}\n\n> **Status:** Done\n> **Epic:** EP0001\n",
                encoding="utf-8")

    @staticmethod
    def _count_reads(fn):
        """How many artefact files `fn` opens. Patched on the Path class the walkers use."""
        import pathlib
        real = pathlib.Path.read_text
        seen = []

        def counting(self, *a, **kw):
            seen.append(str(self))
            return real(self, *a, **kw)

        pathlib.Path.read_text = counting
        try:
            fn()
        finally:
            pathlib.Path.read_text = real
        return len([p for p in seen if p.endswith(".md")])

    def _sweep(self, root: Path, n_units: int):
        """A sweep whose LOOKUP COUNT scales with the corpus, which is what a real detector
        pass does: it visits every unit, not one unit six times.

        A fixed lookup count is why the pin below was inert for its whole life. With a constant
        six lookups, an uncached run reads `6 x N` and a cached run reads `N`: both are linear
        in N, so doubling the corpus doubles BOTH and the ratio is 2.0 whether the cache exists
        or not. Neutering `corpus_cache` cost a 9x read increase and moved the asserted ratio
        by nothing at all. Scaling the lookups makes the uncached case quadratic and the cached
        case linear, which is the difference the assertion claims to be measuring.
        """
        from lib import sdlc_md
        self._workspace(root, n_units)

        def run() -> None:
            with sdlc_md.corpus_cache():
                for i in range(1, n_units + 1):     # a detector pass visits every unit
                    sdlc_md.find_by_id(root, f"US{i:04d}")
                    sdlc_md.children_of(root, "EP0001")
        return run

    def test_the_corpus_is_read_once_per_run(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            reads = self._count_reads(self._sweep(root, 20))
            # 21 artefacts. Two indexes are built (by-id and by-parent), each reading the
            # corpus once, and the file walk behind them is itself memoised - so the ceiling
            # is a small constant multiple of the corpus, NOT twelve walks of it.
            self.assertLessEqual(reads, 21 * 3,
                                 f"{reads} reads for 21 artefacts - the corpus is still being "
                                 f"re-read per lookup")

    def test_the_read_count_does_not_scale_with_unit_count(self) -> None:
        """US0532. The pin. Uncached, doubling the units roughly QUADRUPLES the reads, because
        each of the N lookups walks a corpus of N files - the sweep is quadratic. Cached,
        doubling the units doubles them: every file is still read, but only once, so the sweep
        is linear. A ceiling between the two therefore separates a cached sweep from an
        uncached one, and a return to per-unit reading is a red test rather than a slower gate
        nobody attributes.

        The lookups must scale with the corpus for that to hold. They did not until BG0456: a
        constant six lookups makes BOTH cases linear, so the ratio sat at 2.0 with the cache
        live and at 2.0 with it neutered, and this assertion passed over a 9x regression."""
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            small = self._count_reads(self._sweep(Path(d1), 20))
            large = self._count_reads(self._sweep(Path(d2), 40))
        ratio = large / max(small, 1)
        self.assertLess(ratio, 3.0,
                        f"reads grew {ratio:.1f}x when the corpus doubled - that is per-unit "
                        f"reading, not per-run")

    def test_the_PRODUCTION_sweep_holds_the_cache_open(self) -> None:
        """BG0419 AC4. Every test above builds its OWN sweep and opens `corpus_cache()` inside
        the fixture, so they prove the cache works and never that `reconcile.detect_all` uses
        it. Replacing the `with sdlc_md.corpus_cache():` in `detect_all` with a null context
        left all eleven of them passing - the production wrapper was unpinned for its whole
        life, which is the mechanism-with-no-caller shape one level up: the caller is what was
        untested, not the mechanism.

        This drives `detect_all` itself and holds it to a read count that only the cache can
        meet.

        MUTANT: replace `with sdlc_md.corpus_cache():` in `reconcile.detect_all` with a null
        context. This test must redden; none of its siblings can."""
        import reconcile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 30)
            reads = self._count_reads(lambda: reconcile.detect_all(root))
        # MEASURED, not guessed. Over these 31 artefacts `detect_all` reads 157 files with the
        # cache held open and 283 with it neutered - about 5x the corpus against about 9x. The
        # ceiling sits between the two, so it discriminates; a looser one passes both and pins
        # nothing, which is how the first draft of this very test survived its own mutant.
        self.assertLess(reads, 31 * 7,
                        f"{reads} reads over 31 artefacts - `detect_all` is not holding the "
                        f"corpus cache open, so every detector re-reads the tree")

    def test_the_sweep_fixture_ISSUES_a_lookup_per_unit(self) -> None:
        """BG0456. The precondition the ratio pin above silently depends on, asserted directly.

        A ratio test cannot report why it is inert. With a constant lookup count both the cached
        and the uncached sweep are linear in the corpus, so the ratio is 2.0 either way and the
        assertion holds over a total loss of the cache - which is how it passed for its whole
        life. What makes the ratio meaningful is that the lookups THEMSELVES scale, and that is
        a different fact from the ratio, so it needs its own assertion rather than a share of
        one. Shrink the fixture back to a fixed count and this reddens immediately, naming the
        cause, while the ratio test goes on passing and says nothing."""
        from lib import sdlc_md
        counts = {}
        for n in (20, 40):
            with tempfile.TemporaryDirectory() as d:
                real = sdlc_md.find_by_id
                seen = []

                def counting(root, rid, _real=real, _seen=seen):
                    _seen.append(rid)
                    return _real(root, rid)

                sdlc_md.find_by_id = counting
                try:
                    self._sweep(Path(d), n)()
                finally:
                    sdlc_md.find_by_id = real
                counts[n] = len(seen)
        self.assertEqual(counts[20], 20, f"{counts[20]} lookups over 20 units")
        self.assertEqual(counts[40], 40, f"{counts[40]} lookups over 40 units - a fixture whose "
                                         f"lookup count does not scale makes the ratio pin inert")

    def test_a_repeated_file_walk_reads_the_corpus_once(self) -> None:
        """The file memo on its own. The sweep test above passes on the child index alone, so
        without this the memo behind it could be deleted and nothing would redden - which is
        what mutation testing found."""
        from lib import sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 15)
            with sdlc_md.corpus_cache():
                first = self._count_reads(lambda: sdlc_md.artifact_files("story", root))
                second = self._count_reads(lambda: sdlc_md.artifact_files("story", root))
        self.assertGreater(first, 0, "the first walk reads the corpus")
        self.assertEqual(0, second, f"{second} reads on the second walk - the memo is not held")

    def test_a_repeated_id_lookup_does_not_rewalk_the_corpus(self) -> None:
        """The by-id index on its own. `find_by_id` was 650 calls, each a full walk of every
        type.

        The read COUNT cannot see this - the file memo has already removed the reads - so the
        assertion is that the corpus is not WALKED again. Mutation testing is what exposed the
        gap: deleting the index left the read-count test green, because the memo underneath it
        was doing the work the test was crediting to the index.
        """
        from lib import sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 15)
            walks = []
            real = sdlc_md.artifact_files

            def counting(type_, repo_root):
                walks.append(type_)
                return real(type_, repo_root)

            with unittest.mock.patch.object(sdlc_md, "artifact_files", counting), \
                    sdlc_md.corpus_cache():
                sdlc_md.find_by_id(root, "US0003")
                built = len(walks)
                for i in range(1, 16):
                    sdlc_md.find_by_id(root, f"US{i:04d}")
                after = len(walks) - built
        self.assertGreater(built, 0, "the index is built on the first lookup")
        self.assertEqual(0, after,
                         f"{after} corpus walks for 15 further lookups - the index is not held")

    def test_the_index_keeps_the_first_match_the_linear_walk_returned(self) -> None:
        """Two files can carry one id - a corpus this project's duplicate-id guard exists to
        REPORT, not to resolve. Until it is resolved the memo must return whichever file the
        walk returned, or a fast lookup silently changes which of the two a caller edits."""
        from lib import sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 2)
            (root / "sdlc-studio" / "stories" / "US0001-a-clashing-duplicate.md").write_text(
                "# US0001: a clashing duplicate\n\n> **Status:** Done\n", encoding="utf-8")
            self.assertEqual(
                2, len([p for p in (root / "sdlc-studio" / "stories").glob("US0001*")]),
                "the fixture must actually contain a duplicate, or this proves nothing")
            uncached = sdlc_md.find_by_id(root, "US0001")
            with sdlc_md.corpus_cache():
                cached = sdlc_md.find_by_id(root, "US0001")
        self.assertEqual(uncached, cached,
                         "the index resolved a duplicate id differently from the walk")

    def test_the_cache_answers_exactly_what_the_walk_answered(self) -> None:
        """The load-bearing test, and the one a speed-up story is most likely to omit. A memo
        that is fast and wrong is worse than the cost it removed."""
        from lib import sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 12)
            uncached_children = sdlc_md.children_of(root, "EP0001")
            uncached_find = sdlc_md.find_by_id(root, "US0007")
            uncached_missing = sdlc_md.find_by_id(root, "US9999")
            with sdlc_md.corpus_cache():
                self.assertEqual(uncached_children, sdlc_md.children_of(root, "EP0001"))
                self.assertEqual(uncached_find, sdlc_md.find_by_id(root, "US0007"))
                self.assertEqual(uncached_missing, sdlc_md.find_by_id(root, "US9999"))
            self.assertEqual(12, len(uncached_children), "the fixture must have children to compare")
            self.assertIsNotNone(uncached_find)
            self.assertIsNone(uncached_missing, "an absent id is absent under both paths")

    def test_the_cache_is_off_unless_a_caller_opens_it(self) -> None:
        """A memo that outlives its read serves a writer a stale corpus, and `reconcile apply`
        sits beside the sweep this exists for. Off by default, and closed on the way out."""
        from lib import sdlc_md
        self.assertFalse(sdlc_md.corpus_cache_active())
        with sdlc_md.corpus_cache():
            self.assertTrue(sdlc_md.corpus_cache_active())
        self.assertFalse(sdlc_md.corpus_cache_active())

    def test_the_cache_closes_even_when_the_sweep_raises(self) -> None:
        from lib import sdlc_md
        with contextlib.suppress(RuntimeError), sdlc_md.corpus_cache():
            raise RuntimeError("a detector blew up mid-sweep")
        self.assertFalse(sdlc_md.corpus_cache_active(),
                         "a leaked cache would serve every later write a stale corpus")

    def test_a_nested_cache_does_not_replace_the_outer_one(self) -> None:
        """A sweep that calls a helper which also takes the cache must not get a second, emptier
        one - that would re-read the corpus and quietly undo the fix."""
        from lib import sdlc_md
        with sdlc_md.corpus_cache() as outer:
            outer["probe"] = 1
            with sdlc_md.corpus_cache() as inner:
                self.assertIs(outer, inner)
            self.assertTrue(sdlc_md.corpus_cache_active(),
                            "the inner block must not close the outer cache")
        self.assertFalse(sdlc_md.corpus_cache_active())

    def test_a_trust_names_call_bypasses_the_cache_in_both_directions(self) -> None:
        """`trust_names` yields `(path, None)` for a trusted file, so its result differs from an
        ordinary walk's by construction. Serving one from the other's memo would hand a caller
        the opposite of what it asked for."""
        from lib import sdlc_md
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._workspace(root, 3)
            with sdlc_md.corpus_cache():
                plain = dict(sdlc_md.iter_artifact_files("story", root))
                trusted = dict(sdlc_md.iter_artifact_files(
                    "story", root, trust_names={"US0001-unit.md"}))
                again = dict(sdlc_md.iter_artifact_files("story", root))
        self.assertTrue(all(v is not None for v in plain.values()))
        self.assertTrue(any(v is None for v in trusted.values()), "the elision must happen")
        self.assertEqual(plain, again, "the trusted call must not poison the ordinary memo")


#: Every supersession spelling THIS CORPUS carries, measured with `supersession_declarations` and
#: pinned here. The story's AC said six; there are eleven, and the five it missed are the free-prose
#: and dated forms - exactly the ones a field-name allowlist reads as an absence, which turns a
#: recorded supersession into a report of drift that does not exist. Two id forms are covered
#: because the corpus uses both (`CR-0132` and `CR0132`), one of them inside a markdown link.
CORPUS_SPELLINGS = (
    ("> **Superseded-by:** CR0132", "superseded-by", ["CR0132"]),
    ("> **Superseded by:** CR-0132", "superseded-by", ["CR0132"]),
    ("> **Superseded by:** [RFC-0012](../rfcs/RFC0012-progressive-disclosure-indexes.md)",
     "superseded-by", ["RFC0012"]),
    ("> **Supersedes:** CR0019", "supersedes", ["CR0019"]),
    ("> **Partially superseded by:** [RFC-0038](RFC0038-x.md) decisions **D5**",
     "superseded-by", ["RFC0038"]),
    ("> **Supersedes (in part):** [RFC-0034](RFC0034-x.md) decisions **D1**",
     "supersedes", ["RFC0034"]),
    ("> **Superseded 2026-07-04 by [CR-0142](CR0142-retire.md).**", "superseded-by", ["CR0142"]),
    ("> **Superseded 2026-06-22:** accepted by operator override", "superseded-by", []),
    ("> **Superseded (2026-07-04, operator-approved at sprint planning).** Same defect class",
     "superseded-by", []),
    ("**Superseded by RFC0055 (guided init).** This RFC's first-mile loop is realised",
     "superseded-by", ["RFC0055"]),
    ("> **Superseded by the sdlc-studio.com website.**", "superseded-by", []),
    ("> **Supersedes / Superseded by:** supersedes CR0019", "supersedes", ["CR0019"]),
)


def _artefact(root: Path, kind: str, rec: str, body: str) -> None:
    d = root / "sdlc-studio" / kind
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{rec}-x.md").write_text(f"# {rec}: a thing\n\n> **Status:** Done\n{body}\n",
                                   encoding="utf-8")


class SupersessionTests(unittest.TestCase):
    """A supersession only one side of the pair records (US0484).

    The asymmetry matters in one specific direction: a superseded design that never records it
    keeps reading as LIVE to a reader who arrives at it from a link, which is the direction most
    readers arrive from. The detector is detect-only for the same reason `link_asymmetry_drift` is -
    which side is authoritative is a judgement about which design won.
    """

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="supersede_"))
        self.addCleanup(__import__("shutil").rmtree, self.root, ignore_errors=True)

    def _drift(self):
        return reconcile.supersession_asymmetry_drift(self.root)

    def _waive(self, **pairs) -> None:
        (self.root / "sdlc-studio").mkdir(parents=True, exist_ok=True)
        (self.root / "sdlc-studio" / ".supersession-waivers.json").write_text(
            json.dumps({"pairs": {k.replace("__", ">"): {"reason": v}
                                  for k, v in pairs.items()}}), encoding="utf-8")

    def test_a_one_sided_supersession_is_reported(self) -> None:
        """AC1. And it names WHICH side is missing: without that the reader has to open both
        artefacts to find out where to write.

        MUTANT: check only the forward direction. The corpus's asymmetry runs the other way in ten
        of its eleven pairs - the superseded artefact records it and the superseder does not - so a
        forward-only detector reports almost none of the real thing.
        """
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "")
        drift = self._drift()
        self.assertEqual(1, len(drift), drift)
        self.assertEqual("supersession-asymmetry", drift[0]["kind"])
        self.assertIn("CR0090 does not record being superseded by CR0100", drift[0]["fix"])
        # ...and the mirror case, where the superseded side is the one that recorded it.
        _artefact(self.root, "change-requests", "CR0080", "> **Superseded by:** CR0070")
        _artefact(self.root, "change-requests", "CR0070", "")
        fixes = [d["fix"] for d in self._drift()]
        self.assertTrue(any("CR0070 does not say it supersedes CR0080" in f for f in fixes),
                        f"the backward direction went unreported: {fixes}")

    def test_every_corpus_spelling_and_id_form_is_recognised(self) -> None:
        """AC2, against the ELEVEN spellings measured in the corpus rather than the six the AC
        named. Each is asserted for direction AND for the ids it names, so a spelling that parses
        into the wrong direction fails here rather than producing a reversed pair.

        MUTANT: match the label against a set of known field names. Five of these carry the verb in
        free prose (`Superseded 2026-07-04 by ...`, `Superseded by RFC0055 (guided init).`) and
        would be read as no declaration at all - which reports a recorded supersession as drift.
        """
        for text, direction, ids in CORPUS_SPELLINGS:
            with self.subTest(spelling=text[:60]):
                got = sdlc_md.supersession_declarations(text, "CR9999")
                self.assertEqual(1, len(got), f"not recognised as one declaration: {got}")
                self.assertEqual(direction, got[0]["direction"])
                self.assertEqual(ids, got[0]["ids"])

    def test_the_template_placeholder_is_not_a_declaration(self) -> None:
        """The control on the test above. The combined field ships empty in fourteen artefacts; if
        the placeholder parsed as a declaration naming nothing, every one would be a finding."""
        for value in ("--", "-", "–", "", "None"):
            with self.subTest(value=value):
                self.assertEqual(
                    [], sdlc_md.supersession_declarations(
                        f"> **Supersedes / Superseded by:** {value}", "CR9999"))

    def test_the_id_grammar_excludes_decision_rows(self) -> None:
        """A partial supersession names decision rows (`decisions **D5** and workstreams **WS3**`),
        which are not artefacts. Nothing filters them out, because the id grammar cannot produce
        one - and that premise is pinned HERE rather than defended by a filter.

        A filter was written for this and a mutant proved it could never fire: removing it changed
        no test. So the premise is asserted directly - and asserted on the property that actually
        does the work, which is NOT the prefix set. Adding `D|WS` to the prefixes still matches
        nothing, because an id needs four digits and a decision row has one or two. That digit
        floor is the load-bearing half, so it is what is pinned.
        """
        self.assertEqual([], sdlc_md.ID_SEARCH_RE.findall("decisions D5 and workstreams WS3"))
        self.assertEqual([], sdlc_md.ID_SEARCH_RE.findall("CR12 and US999"),
                         "an id shorter than four digits matched - a two-digit decision row could "
                         "then be read as an artefact whatever the prefix set says")
        self.assertTrue(sdlc_md.ID_SEARCH_RE.findall("CR0132"), "the control: a real id matches")
        got = sdlc_md.supersession_declarations(
            "> **Supersedes (in part):** [RFC-0034](RFC0034-x.md) decisions **D1** and **D5**",
            "RFC0038")
        self.assertEqual(["RFC0034"], got[0]["ids"],
                         "a decision row was read as a supersession counterpart")

    def test_an_artefact_does_not_supersede_ITSELF(self) -> None:
        """A body mentioning its own id near the verb - `RFC-0038 replaced the model those rest
        on` - must not become a self-pair. Reported, that is a finding nobody can act on."""
        got = sdlc_md.supersession_declarations(
            "> **Supersedes (in part):** [RFC-0034](x.md) - RFC-0038 replaces the token model",
            "RFC0038")
        self.assertEqual(["RFC0034"], got[0]["ids"])
        _artefact(self.root, "rfcs", "RFC0038", "> **Supersedes:** RFC-0038")
        self.assertEqual([], self._drift(), "an artefact was reported as superseding itself")

    def test_a_direction_that_cannot_be_read_is_reported_not_guessed(self) -> None:
        """A combined field naming an id with no verb in its value states half a pairing without
        saying which half.

        MUTANT: default it to one direction. That invents the asymmetry this detector looks for -
        it would report the counterpart as missing a declaration it was never asked for.
        """
        got = sdlc_md.supersession_declarations(
            "> **Supersedes / Superseded by:** CR0090", "CR0100")
        self.assertEqual(sdlc_md.SUPERSESSION_AMBIGUOUS, got[0]["direction"])
        _artefact(self.root, "change-requests", "CR0100",
                  "> **Supersedes / Superseded by:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "")
        drift = self._drift()
        self.assertEqual(1, len(drift))
        self.assertIn("direction cannot be read", drift[0]["fix"])

    def test_a_symmetric_pair_is_not_reported(self) -> None:
        """AC5. The detector must not manufacture work."""
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "> **Superseded by:** CR0100")
        self.assertEqual([], self._drift())

    def test_a_partial_supersession_is_waivable(self) -> None:
        """AC4. A partial supersession is legitimate asymmetry, not drift - and it is waived by the
        same mechanism as anything else, so there is one place to look for an exemption."""
        _artefact(self.root, "rfcs", "RFC0038",
                  "> **Supersedes (in part):** [RFC-0034](RFC0034-x.md) decisions **D1** and **D5**")
        _artefact(self.root, "rfcs", "RFC0034", "")
        self.assertEqual(1, len(self._drift()), "the unwaived pair must report first")
        self._waive(RFC0038__RFC0034="only D1 and D5 are replaced; D2-D4 remain live and "
                                     "underpin the superseding model")
        self.assertEqual([], self._drift())

    def test_a_waiver_is_DIRECTIONAL(self) -> None:
        """MUTANT: key the waiver on an unordered pair. `A supersedes B` and `B supersedes A` are
        different claims about which design won, and waiving one must not waive the other."""
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "")
        self._waive(CR0100__CR0090="judged legitimate")
        self.assertEqual([], self._drift())
        self.assertEqual("CR0100>CR0090", reconcile.supersession_key("CR-0100", "CR0090"),
                         "the key must normalise the hyphenated id form")

    def test_a_waiver_with_no_stated_reason_does_not_waive(self) -> None:
        """An unexplained exemption is indistinguishable from a forgotten one. This file is the one
        place that difference is recorded, so an entry without a reason is not an entry."""
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "")
        (self.root / "sdlc-studio" / ".supersession-waivers.json").write_text(
            json.dumps({"pairs": {"CR0100>CR0090": {"reason": "   "}}}), encoding="utf-8")
        self.assertEqual(1, len(self._drift()), "a reasonless waiver silently exempted a pair")

    def test_a_CORRUPT_waiver_file_is_not_read_as_nothing_waived(self) -> None:
        """MUTANT: swallow the parse error and return an empty set. Every tolerated pair would then
        report at once and bury whatever was genuinely new in the same run."""
        (self.root / "sdlc-studio").mkdir(parents=True, exist_ok=True)
        p = self.root / "sdlc-studio" / ".supersession-waivers.json"
        p.write_text("{not json", encoding="utf-8")
        self.assertEqual("corrupt", reconcile.read_supersession_waivers(self.root)["state"])
        p.write_text(json.dumps({"waivers": {}}), encoding="utf-8")
        self.assertEqual("corrupt", reconcile.read_supersession_waivers(self.root)["state"],
                         "a document with no `pairs` object must not read as a clean empty set")
        p.unlink()
        self.assertEqual("absent", reconcile.read_supersession_waivers(self.root)["state"])

    def test_a_CORRUPT_waiver_file_makes_the_DETECTOR_refuse(self) -> None:
        """The level that matters, and the level the sibling test above does not reach.

        Asserting the reader's return string proved nothing about the sweep: the state was computed
        and never read, so a malformed file reported every tolerated pair as a fresh finding with
        nothing saying it could not be parsed - burying whatever was genuinely new. An independent
        review caught the test asserting one level below its own name.
        """
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "")
        (self.root / "sdlc-studio" / ".supersession-waivers.json").write_text(
            "{not json", encoding="utf-8")
        drift = self._drift()
        self.assertEqual(1, len(drift), "a corrupt waiver file did not produce ONE refusal")
        self.assertIn("could not be read", drift[0]["fix"])
        self.assertNotIn("still reads as live", drift[0]["fix"],
                         "the per-pair findings were reported over an unreadable waiver file")

    def test_an_id_that_resolves_to_no_artefact_is_reported(self) -> None:
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR7777")
        drift = self._drift()
        self.assertEqual(1, len(drift))
        self.assertIn("resolves to no artefact", drift[0]["fix"])

    def test_each_pair_is_reported_ONCE(self) -> None:
        """Both ends describe the same gap. Reported from each end, a repo would show double the
        findings it has and the waiver set would need two entries per pair to clear one."""
        _artefact(self.root, "change-requests", "CR0100", "> **Supersedes:** CR0090")
        _artefact(self.root, "change-requests", "CR0090", "> **Supersedes:** CR0100")
        self.assertEqual(1, len(self._drift()), "the reciprocal claim reported twice")


EPIC_INDEX_HEADER = (
    "# Epics\n\n"
    "| Status | Count |\n|---|---|\n| Draft | 1 |\n\n"
    "| ID | Title | Status | Stories | Deps | Created | Updated |\n"
    "| --- | --- | --- | --- | --- | --- | --- |\n"
)


class EpicIndexDerivedTests(unittest.TestCase):
    """The epic index's derived cells (US0477).

    Two definitions of an epic row existed: the shipped `templates/indexes/epic.md` declared
    `Owner`/`Target` while every one of this repository's live rows carries `Deps`/`Created`/
    `Updated`. The foundation put one importable answer in `lib/sdlc_md.py`; this is the sweep that
    reads it.

    The load-bearing rule is what apply does NOT touch. A placeholder is filled from the census; a
    cell carrying a real value the census contradicts is advisory, never drift and never rewritten.
    Nine rows here are in that state, eight of them claiming story counts for epics whose files
    exist nowhere - overwriting those to make the numbers tidy would destroy the last record of
    that work, and reporting them as drift would leave a blocking lane permanently red.
    """

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="epicidx_"))
        self.addCleanup(__import__("shutil").rmtree, self.root, ignore_errors=True)
        self.epics = self.root / "sdlc-studio" / "epics"
        self.epics.mkdir(parents=True)

    def _index(self, *rows: str, header: str = EPIC_INDEX_HEADER) -> None:
        (self.epics / "_index.md").write_text(header + "".join(r + "\n" for r in rows),
                                              encoding="utf-8")

    def _epic(self, rec: str, deps: str | None = None) -> None:
        body = [f"# {rec}: an epic", "", "> **Status:** Draft", ""]
        if deps is not None:
            body += ["## Dependencies", "", "### Blocked By", "",
                     "| Dependency | Type | Status | Owner |", "| --- | --- | --- | --- |"]
            body += deps.splitlines()
        (self.epics / f"{rec}-x.md").write_text("\n".join(body) + "\n", encoding="utf-8")

    def _story(self, rec: str, epic: str) -> None:
        d = self.root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{rec}-x.md").write_text(
            f"# {rec}: a story\n\n> **Status:** Draft\n> **Epic:** {epic}\n", encoding="utf-8")

    def _cells(self, rec: str) -> list[str]:
        text = (self.epics / "_index.md").read_text(encoding="utf-8")
        line = next(l for l in text.splitlines() if l.startswith(f"| [{rec}]"))
        return reconcile._split_row_cells(line)

    def test_the_stories_cell_is_censused_and_zero_stories_writes_zero(self) -> None:
        """AC1. Zero is a DERIVED FACT, so it is written as `0` - a value a row can carry - rather
        than left as the placeholder it is indistinguishable from otherwise.

        MUTANT: treat a zero census as "nothing to write". The row then keeps `--` forever, and the
        sibling mint story's agreement check has no deterministic answer for a childless epic.
        """
        self._epic("EP0001")
        self._epic("EP0002")
        for s in ("US0001", "US0002", "US0003"):
            self._story(s, "EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |",
                    "| [EP0002](EP0002-x.md) | B | Draft | -- | -- | d | d |")
        drift = reconcile.epic_index_derivable_drift(self.root)
        by = {(d["id"], d["column"]): d for d in drift}
        self.assertEqual("3", by[("EP0001", "Stories")]["expected"])
        self.assertEqual("--", by[("EP0001", "Stories")]["current"])
        self.assertEqual("0", by[("EP0002", "Stories")]["expected"],
                         "an epic with no stories must derive the string '0'")

        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual("3", self._cells("EP0001")[3])
        self.assertEqual("0", self._cells("EP0002")[3])
        # Second pass silent: an apply that re-reports its own work is not idempotent.
        self.assertEqual([], reconcile.epic_index_derivable_drift(self.root))

    def test_deps_has_three_states_and_an_absent_section_is_not_drift(self) -> None:
        """AC2. The third state is the point: "nobody said" is not "the epic says there are none",
        and 157 of this repository's epic files are in it.

        MUTANT: derive `None` for an absent section. Every one of those rows would be stamped with
        a declaration its epic never made - manufacturing 157 facts out of an absence, which is the
        defect CR0436 was filed for.
        """
        self._epic("EP0001", "| EP0009 | Epic | Done | X |\n| EP0002 | Epic | Done | X |")
        self._epic("EP0002", "")            # declared, empty
        self._epic("EP0003", None)          # no section at all
        self._index("| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |",
                    "| [EP0002](EP0002-x.md) | B | Draft | -- | -- | d | d |",
                    "| [EP0003](EP0003-x.md) | C | Draft | -- | -- | d | d |")
        deps = {d["id"]: d["expected"]
                for d in reconcile.epic_index_derivable_drift(self.root) if d["column"] == "Deps"}
        self.assertEqual("EP0009, EP0002", deps.get("EP0001"), "file order is the author's choice")
        self.assertEqual(sdlc_md.DEPS_DECLARED_NONE, deps.get("EP0002"))
        self.assertNotIn("EP0003", deps,
                         "an epic with no Dependencies section had a Deps cell invented for it")
        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual("--", self._cells("EP0003")[4],
                         "the absent-section row was written anyway")
        self.assertNotEqual(sdlc_md.CELL_NOT_STATED, sdlc_md.DEPS_DECLARED_NONE,
                            "the two states must stay distinguishable")

    def test_apply_rewrites_only_the_derived_cell_on_a_shifted_or_escaped_row(self) -> None:
        """AC3. Both halves are load-bearing, and `apply_linked_epics` records what happens without
        them: the first version wrote an id over the Date column and left the real cell untouched,
        so the row lost data AND re-drifted next run.

        MUTANT: split on every `|`. The escaped pipe inside the title shifts every later cell, so
        the count lands in Deps and the title is truncated.
        """
        self._epic("EP0001")
        self._story("US0001", "EP0001")
        # Stories sits at cell 5 here, NOT the 3 the canonical index puts it at. The first version
        # of this fixture only swapped Status and Title, which left Stories at 3 - so a mutant
        # hardcoding `return 3` passed it, and the header lookup was never exercised at all.
        header = ("# Epics\n\n| ID | Created | Updated | Deps | Status | Stories | Title |\n"
                  "| --- | --- | --- | --- | --- | --- | --- |\n")
        self._index(
            r"| [EP0001](EP0001-x.md) | 2026-01-01 | 2026-01-02 | -- | Draft | -- | A \| B |",
            header=header)
        text = (self.epics / "_index.md").read_text(encoding="utf-8")
        self.assertEqual(5, reconcile._column_index(text, "Stories"),
                         "the fixture must put Stories somewhere other than the canonical offset")
        reconcile.apply_epic_index_derivable(self.root)
        cells = self._cells("EP0001")
        self.assertEqual("1", cells[5], "the count did not land in the Stories column")
        self.assertEqual(r"A \| B", cells[6], "the escaped pipe was not honoured - the title lost "
                                             "data or shifted every cell after it")
        self.assertEqual("2026-01-01", cells[1])
        self.assertEqual("2026-01-02", cells[2])
        self.assertEqual("--", cells[3], "the Deps cell was written from an absent section")
        self.assertEqual("Draft", cells[4])

    def test_a_row_SHORTER_than_the_header_is_left_alone(self) -> None:
        """A truncated row has no cell at the derived column's offset. Writing there would either
        raise or append a value into whatever cell happens to be last."""
        self._epic("EP0001")
        self._story("US0001", "EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft |")
        before = (self.epics / "_index.md").read_text(encoding="utf-8")
        self.assertEqual([], reconcile.epic_index_derivable_drift(self.root))
        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual(before, (self.epics / "_index.md").read_text(encoding="utf-8"),
                         "a short row was rewritten")

    def test_the_derivation_and_the_row_writer_read_one_column_definition(self) -> None:
        """AC4. One importable answer, so the sibling mint story has an API to agree with rather
        than a second copy of the same rules."""
        self.assertTrue(set(sdlc_md.EPIC_DERIVED_COLUMNS) <= set(sdlc_md.EPIC_INDEX_COLUMNS))
        # The detector iterates the shared definition, not a private list.
        self._epic("EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |")
        found = {d["column"] for d in reconcile.epic_index_derivable_drift(self.root)}
        self.assertTrue(found <= set(sdlc_md.EPIC_DERIVED_COLUMNS),
                        f"the detector reported a column outside the definition: {found}")
        # ...and the column is located by header, so a reordered index still resolves.
        text = (self.epics / "_index.md").read_text(encoding="utf-8")
        for name in sdlc_md.EPIC_DERIVED_COLUMNS:
            self.assertIsNotNone(reconcile._column_index(text, name), name)

    def test_a_STALE_LOW_count_is_filled_because_writing_it_loses_nothing(self) -> None:
        """The rule is LOSS, not placeholder-ness, and this is the case that forced the
        distinction: a minted epic's row carries a censused `0`, so a placeholder-only rule locked
        the derivation out of its own value and the first story wired to that epic could never move
        the cell.

        MUTANT: hold any non-placeholder value. Every epic ever minted freezes at 0 stories, and
        the wiring US0478 adds cannot work at all.
        """
        self._epic("EP0001")
        for s in ("US0001", "US0002"):
            self._story(s, "EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | 0 | -- | d | d |")
        self.assertTrue(reconcile._epic_cell_is_derivable("0", "2"))
        drift = reconcile.epic_index_derivable_drift(self.root)
        self.assertEqual([("EP0001", "Stories")], [(d["id"], d["column"]) for d in drift])
        self.assertEqual([], reconcile.epic_index_uncorroborated_advisory(self.root))
        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual("2", self._cells("EP0001")[3])

    def test_the_direction_of_the_disagreement_decides(self) -> None:
        """Both halves in one place, so a change to either shows up as a change to a rule.

        Up is staleness, down is a record. A row claiming MORE stories than the tree can show is
        counting files that are not there; writing the smaller number destroys the only trace of
        them. A row claiming fewer is simply behind.
        """
        self.assertTrue(reconcile._epic_cell_is_derivable("--", "0"), "a placeholder always fills")
        self.assertTrue(reconcile._epic_cell_is_derivable("6", "7"), "a stale-low count fills")
        self.assertFalse(reconcile._epic_cell_is_derivable("6", "0"), "a downward rewrite loses")
        self.assertFalse(reconcile._epic_cell_is_derivable("4", "1"), "a downward rewrite loses")
        self.assertFalse(reconcile._epic_cell_is_derivable("EP0002", "EP0003"),
                         "a non-numeric cell cannot be judged mechanically")

    def test_a_real_value_the_census_CONTRADICTS_is_advisory_not_drift(self) -> None:
        """The boundary the whole design rests on, in both directions.

        MUTANT: report a contradicted cell as drift. The blocking lane goes permanently red on a
        repository nobody broke, and the only way to clear it is to overwrite the value - which is
        the data loss this refuses. MUTANT 2: drop the advisory entirely, and the contradiction is
        never mentioned at all, which is worse than reporting it.
        """
        self._epic("EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | 6 | -- | d | d |")
        self.assertEqual([], [d for d in reconcile.epic_index_derivable_drift(self.root)
                              if d["column"] == "Stories"],
                         "a contradicted real value was reported as mechanical drift")
        advisory = reconcile.epic_index_uncorroborated_advisory(self.root)
        self.assertEqual(1, len(advisory))
        self.assertEqual(("EP0001", "6", "0"),
                         (advisory[0]["id"], advisory[0]["current"], advisory[0]["expected"]))
        with contextlib.redirect_stderr(io.StringIO()):   # the hold warning is asserted below
            reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual("6", self._cells("EP0001")[3], "apply overwrote a value it must hold")

    def test_apply_reports_what_it_HELD(self) -> None:
        """A hold nobody is told about is indistinguishable from a cell that matched."""
        self._epic("EP0001")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | 6 | -- | d | d |")
        with contextlib.redirect_stderr(io.StringIO()) as err:
            res = reconcile.apply_epic_index_derivable(self.root)
        # The line is DERIVED from the file, not hardcoded: pinning the number tests the
        # fixture's header length rather than the behaviour under test.
        lines = (self.epics / "_index.md").read_text(encoding="utf-8").splitlines()
        row_no = next(i for i, l in enumerate(lines, 1) if l.startswith("| [EP0001]"))
        self.assertEqual([f"EP0001.Stories@L{row_no}"], res["held"],
                         "the held key must name the ROW, not just the epic")
        self.assertIn("EP0001", err.getvalue())

    def test_an_index_with_no_derived_columns_is_a_noop(self) -> None:
        """A consuming project's index may not carry these columns at all. Locating by header
        returns None there, and the sweep must write nothing rather than guess an offset."""
        self._epic("EP0001")
        header = "# Epics\n\n| ID | Title | Status |\n| --- | --- | --- |\n"
        self._index("| [EP0001](EP0001-x.md) | A | Draft |", header=header)
        self.assertEqual([], reconcile.epic_index_derivable_drift(self.root))
        before = (self.epics / "_index.md").read_text(encoding="utf-8")
        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual(before, (self.epics / "_index.md").read_text(encoding="utf-8"))

    def test_the_census_reads_the_LINK_form_the_shipped_template_writes(self) -> None:
        """The defect that put a wrong number in the tracked index.

        `templates/core/story.md` writes `> **Epic:** [EP0008: Title](../epics/EP0008-x.md)`, and 34
        story files here carry it. A strict `field == epic_id` read counted NONE of them, so
        EP0008's row was written as 7 against a true count of 18 - and because the census also
        decided the hold, three rows were held as "uncorroborated" that simply had stories the
        reader could not see.

        MUTANT: compare the field whole instead of extracting the id. Every linked story becomes
        invisible and apply writes a confidently wrong number.
        """
        self._epic("EP0001")
        d = self.root / "sdlc-studio" / "stories"
        d.mkdir(parents=True, exist_ok=True)
        (d / "US0001-x.md").write_text(
            "# US0001\n\n> **Status:** Draft\n> **Epic:** EP0001\n", encoding="utf-8")
        (d / "US0002-x.md").write_text(
            "# US0002\n\n> **Status:** Draft\n"
            "> **Epic:** [EP0001: A Title](../epics/EP0001-x.md)\n", encoding="utf-8")
        (d / "US0003-x.md").write_text(
            "# US0003\n\n> **Status:** Draft\n> **Epic:** EP-0001\n", encoding="utf-8")
        self.assertEqual(3, sdlc_md.epic_story_count(self.root, "EP0001"),
                         "the bare, linked and hyphenated forms must all count as one epic")
        self._index("| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |")
        reconcile.apply_epic_index_derivable(self.root)
        self.assertEqual("3", self._cells("EP0001")[3])

    def test_a_HELD_row_is_not_overwritten_by_a_SIBLING_row_of_the_same_epic(self) -> None:
        """The decision is per row, so the write must be too.

        MUTANT: key the write by epic id. A multi-view index - which
        `_within_table_dup_counts` documents as legitimate - then let one row's fillable verdict act
        on another row's held cell, so apply printed "left alone" and wrote over that very cell,
        returning the same key in `synced` AND `held`.
        """
        self._epic("EP0001")
        for s in ("US0001", "US0002", "US0003"):
            self._story(s, "EP0001")
        # Two views of the same epic: the first row is held (claims more than the tree shows), the
        # second is a placeholder and fillable.
        self._index("| [EP0001](EP0001-x.md) | A | Draft | 9 | -- | d | d |",
                    "| [EP0001](EP0001-x.md) | A | Done  | -- | -- | d | d |")
        with contextlib.redirect_stderr(io.StringIO()):
            res = reconcile.apply_epic_index_derivable(self.root)
        rows = [l for l in (self.epics / "_index.md").read_text(encoding="utf-8").splitlines()
                if l.startswith("| [EP0001]")]
        self.assertEqual("9", reconcile._split_row_cells(rows[0])[3],
                         "the held row was overwritten by its sibling's verdict")
        self.assertEqual("3", reconcile._split_row_cells(rows[1])[3])
        self.assertEqual(set(), set(res["synced"]) & set(res["held"]),
                         "the same cell was reported both written and held")

    def test_the_column_is_resolved_per_TABLE_and_odd_headers_still_resolve(self) -> None:
        """`startswith("| ID |")` failed three ways at once, each a silent no-op on a drifted index.

        MUTANT: match the header by that literal. A padded header, a header with no spaces and an
        indented one all resolve to None - the sweep reports clean and writes nothing - and on a
        two-table index the first table's offsets get applied to the second table's rows.
        """
        for header in ("| ID     | Title | Status | Stories | Deps | Created | Updated |",
                       "|ID|Title|Status|Stories|Deps|Created|Updated|",
                       "   | ID | Title | Status | Stories | Deps | Created | Updated |"):
            with self.subTest(header=header.strip()[:24]):
                sep = "| " + " | ".join(["---"] * 7) + " |"
                self._epic("EP0001")
                self._story("US0001", "EP0001")
                (self.epics / "_index.md").write_text(
                    f"# Epics\n\n{header}\n{sep}\n"
                    "| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |\n", encoding="utf-8")
                drift = reconcile.epic_index_derivable_drift(self.root)
                self.assertEqual([("EP0001", "Stories")],
                                 [(d["id"], d["column"]) for d in drift],
                                 f"a drifted index read as clean under header {header!r}")

    def test_two_tables_with_DIFFERENT_columns_do_not_lend_each_other_offsets(self) -> None:
        self._epic("EP0001")
        self._story("US0001", "EP0001")
        body = ("# Epics\n\n"
                "| ID | Title | Status | Stories | Deps | Created | Updated |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| [EP0001](EP0001-x.md) | A | Draft | -- | -- | d | d |\n"
                "\n## Sign-off\n\n"
                "| ID | Title | Reviewer | Sign-off |\n"
                "| --- | --- | --- | --- |\n"
                "| [EP0001](EP0001-x.md) | A | Claude Opus 5 | 2026-07-09 |\n")
        (self.epics / "_index.md").write_text(body, encoding="utf-8")
        reconcile.apply_epic_index_derivable(self.root)
        out = (self.epics / "_index.md").read_text(encoding="utf-8")
        self.assertIn("| Claude Opus 5 | 2026-07-09 |", out,
                      "the second table's unrelated columns were overwritten")
        first = [l for l in out.splitlines() if l.startswith("| [EP0001]")][0]
        self.assertEqual("1", reconcile._split_row_cells(first)[3])

    def test_an_explicit_None_dependency_row_IS_a_declaration(self) -> None:
        """Four founding epics and EP0010 write `| None | -- | -- | -- |`, which is the author
        saying there are none. Reading it as unparseable turned five real declarations into
        "nobody has said"."""
        self._epic("EP0001", "| None | -- | -- | -- |")
        self.assertEqual([], sdlc_md.epic_declared_deps(self.root, "EP0001"))

    def test_an_UNPARSEABLE_dependency_row_is_not_a_declaration_of_none(self) -> None:
        """The fourth state. `artifact.py new --type epic --template full` emits the template's
        unrendered `| {{dependency}} | ... |`, so a minted epic declared "no dependencies" on the
        strength of a placeholder - AC2's own failure mode through a different door.

        MUTANT: return `[]` for a row this reader cannot resolve. `Deps` is then written as the
        declared-none value from a placeholder, an external dependency, or two ids in one cell.
        """
        for row in ("| {{dependency}} | {{type}} | -- | -- |",
                    "| Payment gateway contract | External | -- | -- |",
                    "| EP0002, EP0003 | Epic | -- | -- |"):
            with self.subTest(row=row[:32]):
                self._epic("EP0050", row)
                self.assertIsNone(sdlc_md.epic_declared_deps(self.root, "EP0050"),
                                  "an unresolvable dependency row read as a declaration of none")

    def test_a_second_table_in_the_Dependencies_section_is_not_read_as_dependencies(self) -> None:
        """EP0010 carries a `| Item | Type | Impact |` table of downstream effects after its
        Blocked By table. Reading the whole section judged rows that are not declarations."""
        self._epic("EP0060", "| EP0002 | Epic | Done | X |\n\n"
                             "### Downstream\n\n"
                             "| Item | Type | Impact |\n| --- | --- | --- |\n"
                             "| the release notes | Doc | rewrite |")
        self.assertEqual(["EP0002"], sdlc_md.epic_declared_deps(self.root, "EP0060"))

    def test_a_dangling_symlink_in_stories_does_not_abort_the_sweep(self) -> None:
        """The memo added an unguarded `stat()` where the previous reader used `read_text_safe`.
        A broken symlink aborted the whole `reconcile detect` with FileNotFoundError."""
        self._epic("EP0001")
        self._story("US0001", "EP0001")
        (self.root / "sdlc-studio" / "stories" / "US9999-gone.md").symlink_to(
            self.root / "sdlc-studio" / "stories" / "nothing-here.md")
        self.assertEqual(1, sdlc_md.epic_story_count(self.root, "EP0001"))

    def test_a_missing_index_is_a_noop(self) -> None:
        (self.epics / "_index.md").unlink(missing_ok=True)
        self.assertEqual([], reconcile.epic_index_derivable_drift(self.root))
        self.assertEqual([], reconcile.epic_index_uncorroborated_advisory(self.root))

    def test_the_census_memo_sees_a_story_REPARENTED_in_place(self) -> None:
        """The census is memoised - one pass instead of one per epic row, which took 3.3s off a
        lane that runs on every commit. The memo must not outlive the data it summarises.

        MUTANT: key the memo on the root alone. A story's `Epic` field changes without any file
        being added or removed, so a root-keyed memo serves the previous answer and the row is
        derived from a census that is no longer true. Caught here because the reparent happens in
        the SAME process, which is the only place a memo can be wrong.
        """
        self._epic("EP0001")
        self._epic("EP0002")
        self._story("US0001", "EP0001")
        self.assertEqual({"EP0001": 1}, sdlc_md.epic_story_census(self.root))
        story = self.root / "sdlc-studio" / "stories" / "US0001-x.md"
        story.write_text(story.read_text(encoding="utf-8").replace("EP0001", "EP0002"),
                         encoding="utf-8")
        self.assertEqual({"EP0002": 1}, sdlc_md.epic_story_census(self.root),
                         "the memo served a stale census after a story was reparented")
        self.assertEqual(0, sdlc_md.epic_story_count(self.root, "EP0001"))
        self.assertEqual(1, sdlc_md.epic_story_count(self.root, "EP0002"))

    def test_the_census_memo_is_still_a_memo(self) -> None:
        """The control on the test above: an implementation that simply never cached would pass it
        while costing the 3.3s the memo exists to remove."""
        self._epic("EP0001")
        self._story("US0001", "EP0001")
        first = sdlc_md.epic_story_census(self.root)
        self.assertIs(first, sdlc_md.epic_story_census(self.root),
                      "an unchanged tree recomputed the census instead of returning the memo")


class SupersessionLiveCorpusTests(unittest.TestCase):
    """The kind is introduced against a corpus that already carries eleven of them."""

    REPO = Path(__file__).resolve().parents[5]

    def test_the_existing_pairs_are_waived_or_repaired(self) -> None:
        """AC3. Introducing a blocking kind that reddens a repository nobody had broken is how a
        guard gets switched off in its first week, so every pre-existing pair is accounted for.

        The count is pinned: a twelfth pair appearing later must redden this rather than be
        absorbed, and a waiver removed by writing the missing declaration must lower it.
        """
        waivers = reconcile.read_supersession_waivers(self.REPO)
        self.assertEqual("ok", waivers["state"], waivers["detail"])
        self.assertEqual(10, len(waivers["pairs"]),
                         "the tolerated set changed - it may only SHRINK, and it shrinks by "
                         "writing the missing declaration, never by deleting the entry")
        # 11 -> 10: BG0174>CR0255 was a PHANTOM. `> **Superseded-by:** CR0256 (discoverability
        # shipped via BG0174; ...)` had its parenthetical scanned for ids, so a delivery mention
        # became a second superseder - and the entry asserted something untrue about a bug that
        # superseded nothing, clearable only by writing a false declaration. Found by an
        # independent review.
        for key, entry in waivers["pairs"].items():
            with self.subTest(pair=key):
                self.assertRegex(key, r"^[A-Z]+\d{4}>[A-Z]+\d{4}$")
                self.assertGreater(len(entry["reason"]), 40,
                                   "a waiver's reason must say why, not just that")

    def test_the_live_corpus_reports_no_unwaived_asymmetry(self) -> None:
        self.assertEqual([], reconcile.supersession_asymmetry_drift(self.REPO))

    def test_the_detector_actually_finds_the_waived_pairs_when_they_are_NOT_waived(self) -> None:
        """The control that makes the test above mean something. A clean result is otherwise
        equally consistent with a detector that scans nothing."""
        with unittest.mock.patch.object(
                reconcile, "read_supersession_waivers",
                return_value={"state": "absent", "pairs": {}, "detail": "patched"}):
            found = reconcile.supersession_asymmetry_drift(self.REPO)
        self.assertEqual(10, len(found),
                         f"the waived set and what the detector finds disagree: {len(found)}")
        # Set equality, not just a count: two counts that agree can still be about different
        # pairs, so a stale waiver for a repaired pair would survive behind a matching number.
        self.assertEqual(set(reconcile.read_supersession_waivers(self.REPO)["pairs"]),
                         {reconcile.supersession_key(*self._pair(f["fix"])) for f in found},
                         "the waived SET and the found set are not the same pairs")

    @staticmethod
    def _pair(fix: str) -> tuple:
        import re as _re
        ids = _re.findall(r"\b(?:US|BG|CR|RFC|EP)\d{4}\b", fix)
        return (ids[0], ids[1]) if "says it supersedes" in fix else (ids[1], ids[0])

    def test_the_kind_is_registered_in_the_vocabulary_and_the_remediation_registry(self) -> None:
        self.assertIn("supersession-asymmetry", reconcile.DRIFT_KINDS)
        hint = sdlc_md.REMEDIATION["reconcile"]["supersession-asymmetry"]
        self.assertIn("one side", hint)
        self.assertIn(".supersession-waivers.json", hint,
                      "the hint must name where a legitimate asymmetry is recorded")


class SpawnedColumnHeaderTests(unittest.TestCase):
    """The column header says what its cells hold, and the detector still finds it.

    The header read `Spawned CRs` while most cells held EPIC ids - a column whose name
    contradicts its contents, which a reader has to know the history of to interpret. Renaming
    it is only safe because the detector reads a SET of aliases: keyed to one spelling, the
    rename would have silently exempted the column it exists to check.
    """

    def test_the_shipped_template_names_the_column_for_what_it_holds(self) -> None:
        """MUTANT: rename only this repo's index and leave the template.

        The header is fixed BY the template, so a project generating a fresh index would get
        the old name back - the rename would drift out on the next project rather than this one.
        """
        skill = Path(__file__).resolve().parents[1].parent
        tpl = (skill / "templates" / "indexes" / "rfc.md").read_text(encoding="utf-8")
        self.assertIn("| Decomposed into |", tpl,
                      "the shipped index template still names the column `Spawned CRs`")
        self.assertNotIn("Spawned CRs", tpl,
                         "the old header survives in the template a fresh index is built from")

    def test_the_detector_still_finds_the_renamed_column(self) -> None:
        """MUTANT: key the detector to a single header spelling.

        A rename that silently exempted the column would be worse than the wrong name: the
        cells would go unchecked and read as correct.
        """
        mod = reconcile
        self.assertIn("decomposed into", mod.SPAWNED_COLUMN_ALIASES,
                      "the new header is not in the alias set, so the column is unchecked")
        self.assertIn("spawned crs", mod.SPAWNED_COLUMN_ALIASES,
                      "the old header was dropped, so a project that has not renamed is "
                      "silently exempt")


def _load_sibling(name: str):
    """A sibling script, loaded once beside the `reconcile` module this file already holds."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SCRIPT_PATH.parent / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_ARCHIVE_BUG_INDEX = (
    "# Bugs\n\n## Summary\n\n| Status | Count |\n| --- | --- |\n| Open | 1 |\n| Fixed | 1 |\n"
    "| Closed | 0 |\n| **Total** | **2** |\n\n## All Bugs\n\n"
    "| ID | Title | Severity | Status |\n| --- | --- | --- | --- |\n"
    "| [BG0001](BG0001-b.md) | b | Medium | Fixed |\n"
    "| [BG0002](BG0002-c.md) | c | Medium | Open |\n")


class ArchivedRowApplyTests(unittest.TestCase):
    """`reconcile apply` rewrites a stale row in an archive sub-index, where the census reads
    it, and leaves the archive alone wherever the live row is the one the census reads."""

    def _repo(self, root: Path) -> Path:
        """BG0001 Fixed and BG0002 Open; `archive.py` moves BG0001's row into
        `archive/v1.0.0/bug.md`, so the row is the shape the product writes."""
        bd = root / "sdlc-studio" / "bugs"
        bd.mkdir(parents=True, exist_ok=True)
        for bid, slug, status in (("BG0001", "b", "Fixed"), ("BG0002", "c", "Open")):
            (bd / f"{bid}-{slug}.md").write_text(
                f"# {bid}: {slug}\n\n> **Status:** {status}\n> **Severity:** Medium\n\n"
                "## Acceptance Criteria\n\n- [x] **AC1** it works\n", encoding="utf-8")
        (bd / "_index.md").write_text(_ARCHIVE_BUG_INDEX, encoding="utf-8")
        moved = _load_sibling("archive").archive(root, "bug", "v1.0.0")
        self.assertEqual(moved["archived"], ["BG0001"], moved)
        return root

    def _close_by_hand(self, root: Path) -> None:
        f = root / "sdlc-studio" / "bugs" / "BG0001-b.md"
        f.write_text(f.read_text(encoding="utf-8").replace("Status:** Fixed", "Status:** Closed"),
                     encoding="utf-8")

    def _archive(self, root: Path) -> Path:
        return root / "sdlc-studio" / "bugs" / "archive" / "v1.0.0" / "bug.md"

    def _apply(self, root: Path) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = reconcile.main(["apply", "--scope", "bugs", "--root", str(root)])
        return code, out.getvalue(), err.getvalue()

    def _row(self, path: Path, rid: str) -> str:
        return next(ln for ln in path.read_text(encoding="utf-8").splitlines() if rid in ln)

    def _drift_for(self, root: Path, rid: str) -> list:
        return [x for x in reconcile.detect_type("bug", root)["drift"]
                if (x.get("id") and sdlc_md.norm_id(x["id"]) == rid)
                or x["kind"] == "count-mismatch"]

    def test_apply_rewrites_a_stale_archived_row(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            self._close_by_hand(root)
            self.assertTrue(self._drift_for(root, "BG0001"), "the fixture is not out of step")
            before = self._archive(root).read_bytes()
            dry = io.StringIO()
            with contextlib.redirect_stdout(dry), contextlib.redirect_stderr(dry):
                reconcile.main(["apply", "--dry-run", "--scope", "bugs", "--root", str(root)])
            self.assertIn("WOULD set bug BG0001: Fixed -> Closed", dry.getvalue())
            self.assertEqual(self._archive(root).read_bytes(), before, "a dry run wrote")
            code, out, err = self._apply(root)
            self.assertEqual(code, 0, out + err)
            self.assertNotIn("rewritable layout", err)
            self.assertIn("set bug BG0001: Fixed -> Closed", out)
            self.assertNotIn("changed 0 row(s)", out)
            self.assertIn("| Closed |", self._row(self._archive(root), "BG0001"))
            self.assertEqual(self._drift_for(root, "BG0001"), [])

    def test_a_live_row_wins_and_the_archive_is_untouched(self) -> None:
        live_row = "| [BG0001](BG0001-b.md) | b | Medium | {} |\n"
        for live_status in ("Fixed", "Closed"):
            with self.subTest(live=live_status), tempfile.TemporaryDirectory() as d:
                root = self._repo(Path(d))
                index = root / "sdlc-studio" / "bugs" / "_index.md"
                text = index.read_text(encoding="utf-8")
                anchor = "| [BG0002](BG0002-c.md) | c | Medium | Open |\n"
                index.write_text(text.replace(anchor, live_row.format(live_status) + anchor),
                                 encoding="utf-8")
                self._close_by_hand(root)
                before = self._archive(root).read_bytes()
                code, out, err = self._apply(root)
                self.assertEqual(code, 0, out + err)
                self.assertEqual(self._archive(root).read_bytes(), before,
                                 "the archived row was rewritten beneath a live one")
                self.assertIn("| Closed |", self._row(index, "BG0001"))
                self.assertIn("| Fixed |", self._row(self._archive(root), "BG0001"))
                if live_status == "Fixed":
                    self.assertIn("set bug BG0001: Fixed -> Closed", out)
                else:
                    self.assertNotIn("BG0001", out, "an in-step live row was reported changed")
                self.assertEqual([x for x in self._drift_for(root, "BG0001")
                                  if x["kind"] != "count-mismatch"], [])

    def test_an_unplaceable_row_still_reports_unsynced(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            # The same row with its table header gone: the census still reads it by its
            # status token, and no writer can pin the column it would rewrite.
            arch = self._archive(root)
            arch.write_text("# bug archive - v1.0.0\n\n"
                            "| [BG0001](../../BG0001-b.md) | b | Medium | Fixed |\n",
                            encoding="utf-8")
            transition = _load_sibling("transition")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = transition.main(["--root", str(root), "set", "--id", "BG0001",
                                        "--status", "Closed"])
            self.assertEqual(code, 0, out.getvalue())
            self.assertIn("index synced=False", out.getvalue())
            self.assertIn("| Fixed |", self._row(arch, "BG0001"))
            code, aout, aerr = self._apply(root)
            self.assertNotEqual(code, 0, aout + aerr)
            self.assertIn("could not apply bug BG0001", aerr)
            self.assertIn("rewritable layout", aerr)

    def test_an_unplaceable_row_beside_a_placed_one_is_not_claimed(self) -> None:
        """One sub-index holds a header-less BG0003 row ahead of a headed table holding BG0001,
        both drifted to Closed with no live row: apply rewrites and counts BG0001 alone, and
        names BG0003, still Fixed, as unapplied with exit 1, never as a change."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            (root / "sdlc-studio" / "bugs" / "BG0003-d.md").write_text(
                "# BG0003: d\n\n> **Status:** Closed\n> **Severity:** Medium\n\n"
                "## Acceptance Criteria\n\n- [x] **AC1** it works\n", encoding="utf-8")
            arch = self._archive(root)
            arch.write_text("# bug archive - v1.0.0\n\n"
                            "| [BG0003](../../BG0003-d.md) | d | Medium | Fixed |\n\n"
                            "| ID | Title | Severity | Status |\n| --- | --- | --- | --- |\n"
                            "| [BG0001](../../BG0001-b.md) | b | Medium | Fixed |\n",
                            encoding="utf-8")
            self._close_by_hand(root)
            code, out, err = self._apply(root)
            self.assertEqual(code, 1, out + err)
            self.assertIn("set bug BG0001: Fixed -> Closed", out)
            self.assertNotIn("BG0003", out, f"the unplaceable row was claimed: {out}")
            self.assertIn("could not apply bug BG0003", err)
            self.assertIn("rewritable layout", err)
            self.assertIn("changed 1 row(s), 1 could not be applied", out + err)
            self.assertIn("| Closed |", self._row(arch, "[BG0001]"))
            self.assertIn("| Fixed |", self._row(arch, "[BG0003]"))

    def test_only_the_archived_row_the_census_reads_is_written(self) -> None:
        """Two sub-indexes hold the id: the census reads the first in sorted order, so that row
        is the one rewritten, and a sub-index's own summary counts are never restamped."""
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            early = self._archive(root).parent.parent / "v0.9.0" / "bug.md"
            early.parent.mkdir(parents=True)
            early.write_text("# bug archive - v0.9.0\n\n| Status | Count |\n| --- | --- |\n"
                             "| Fixed | 1 |\n\n| ID | Title | Severity | Status |\n"
                             "| --- | --- | --- | --- |\n"
                             "| [BG0001](../../BG0001-b.md) | b | Medium | Fixed |\n",
                             encoding="utf-8")
            later = self._archive(root).read_bytes()
            self._close_by_hand(root)
            code, out, err = self._apply(root)
            self.assertEqual(code, 0, out + err)
            self.assertIn("| Closed |", self._row(early, "[BG0001]"))
            self.assertIn("| Fixed | 1 |", early.read_text(encoding="utf-8"),
                          "an archive sub-index's own summary was restamped")
            self.assertEqual(self._archive(root).read_bytes(), later,
                             "a row the census does not read was rewritten")

    def test_the_archived_file_keeps_its_final_newline_or_its_lack_of_one(self) -> None:
        """The sub-index `archive.py` wrote ends in a newline and keeps it; one a hand left
        without a final newline gains none. Only the Status cell differs, byte for byte."""
        for ending in ("\n", ""):
            with self.subTest(ending=repr(ending)), tempfile.TemporaryDirectory() as d:
                root = self._repo(Path(d))
                arch = self._archive(root)
                written = arch.read_bytes()
                self.assertTrue(written.endswith(b"| Fixed |\n"), "archive.py's shape moved")
                arch.write_bytes(written[:-1] + ending.encode())
                before = arch.read_bytes()
                self._close_by_hand(root)
                code, out, err = self._apply(root)
                self.assertEqual(code, 0, out + err)
                self.assertEqual(arch.read_bytes(),
                                 before.replace(b"| Medium | Fixed |", b"| Medium | Closed |"))

    def test_a_hand_aligned_archive_table_stays_aligned(self) -> None:
        """An archive table a hand padded keeps its columns: the rewritten row lines up under
        the header (markdownlint's MD060) rather than collapsing to one space a cell."""
        aligned = ("# bug archive - v1.0.0\n\n"
                   "| ID                          | Title | Severity | Status   |\n"
                   "| --------------------------- | ----- | -------- | -------- |\n"
                   "| [BG0001](../../BG0001-b.md) | b     | Medium   | Fixed    |\n")
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(Path(d))
            arch = self._archive(root)
            arch.write_text(aligned, encoding="utf-8")
            transition = _load_sibling("transition")
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = transition.main(["--root", str(root), "set", "--id", "BG0001",
                                        "--status", "Closed"])
            self.assertEqual(code, 0, out.getvalue())
            self.assertIn("index synced=True", out.getvalue())
            self.assertEqual(arch.read_text(encoding="utf-8"),
                             aligned.replace("| Fixed    |", "| Closed   |"))


class DashlessSchema3LinkTests(unittest.TestCase):
    """A schema-3 link as `artifact.py new --parent` writes it carries no dash (`> **Parent:**
    CR01M8BRZ7`, `> **Decomposed-into:** US01M8BRH2`). Reconcile reads it as it reads a dashed
    one: correct links report no drift, a lost child is `link-asymmetry`, and a dashless `Epic:`
    still rolls points up and counts as wiring."""

    CR = "CR-01M8BRZ7"
    EPIC = "EP-01M8BRDV"
    STORIES = ("US-01M8BRH2", "US-01M8BRDN")

    def _project(self, root: Path, listed: list[str]) -> None:
        ss = root / "sdlc-studio"
        for sub in ("change-requests", "stories", "epics"):
            (ss / sub).mkdir(parents=True)
        (ss / ".config.yaml").write_text("schema_version: 3\n", encoding="utf-8")
        (ss / "change-requests" / f"{self.CR}-a-request.md").write_text(
            f"# {self.CR}: A request\n\n> **Status:** inbox\n"
            f"> **Decomposed-into:** {', '.join(listed)}\n", encoding="utf-8")
        (ss / "epics" / f"{self.EPIC}-an-epic.md").write_text(
            f"# {self.EPIC}: An epic\n\n> **Status:** Draft\n", encoding="utf-8")
        for n, sid in enumerate(self.STORIES):
            (ss / "stories" / f"{sid}-story-{n}.md").write_text(
                f"# {sid}: Story {n}\n\n> **Status:** Draft\n> **Parent:** {_norm(self.CR)}\n"
                f"> **Epic:** {_norm(self.EPIC)}\n> **Points:** 3\n", encoding="utf-8")

    def _links(self, listed: list[str]) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            self._project(Path(d), listed)
            return [_norm(x["id"]) for x in reconcile.link_asymmetry_drift(d)
                    if x["kind"] == "link-asymmetry"]

    def test_dashless_schema3_links_report_no_link_drift(self) -> None:
        self.assertEqual(self._links([_norm(s) for s in self.STORIES]), [])

    def test_a_lost_dashless_child_reports_link_asymmetry(self) -> None:
        # the first spawn's child lost from the request's list, as the old append left it
        self.assertEqual(self._links([_norm(self.STORIES[1])]), [_norm(self.STORIES[0])])

    def test_a_dashless_epic_rolls_story_points_up(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self._project(Path(d), [_norm(s) for s in self.STORIES])
            self.assertEqual(reconcile._epic_story_point_totals(d), {_norm(self.EPIC): 6})

    def test_a_dashless_epic_counts_as_a_units_wiring(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self._project(Path(d), [_norm(s) for s in self.STORIES])
            linked = {u["id"]: u["linked"] for u in reconcile.unit_corpus(d)}
            story = next(v for k, v in linked.items() if _norm(k) == _norm(self.STORIES[0]))
            self.assertIn(_norm(self.EPIC), story)


class MissingRowUlidDisplayIdTests(unittest.TestCase):
    """An index row apply adds for a ULID-id file shows the id as the file spells it, dash
    included, for every type; a sequential project's added cells stay as they were."""

    _ARTEFACTS = (("test-spec", "test-specs", "TS-01M98450", "ts-one"),
                  ("bug", "bugs", "BG-01M98451", "bug-one"))

    def _project(self, root: Path, schema: int, ids: dict) -> None:
        ss = root / "sdlc-studio"
        (ss / ".config.yaml").parent.mkdir(parents=True, exist_ok=True)
        (ss / ".config.yaml").write_text(f"schema_version: {schema}\n", encoding="utf-8")
        for type_, folder, _rid, slug in self._ARTEFACTS:
            rid = ids[type_]
            d = ss / folder
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{rid}-{slug}.md").write_text(
                f"# {rid}: {slug}\n\n> **Status:** Open\n> **Severity:** Low\n",
                encoding="utf-8")
            (d / "_index.md").write_text(
                "# Index\n\n| ID | Title | Status |\n|---|---|---|\n", encoding="utf-8")

    def _row(self, root: Path, type_: str, folder: str) -> str:
        reconcile.apply_type(type_, root)
        text = (root / "sdlc-studio" / folder / "_index.md").read_text(encoding="utf-8")
        return next(ln for ln in text.splitlines() if ln.startswith("| ["))

    def test_ulid_missing_row_keeps_the_dash_for_every_type(self) -> None:
        for type_, folder, rid, _slug in self._ARTEFACTS:
            with self.subTest(type=type_), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self._project(root, 3, {t[0]: t[2] for t in self._ARTEFACTS})
                row = self._row(root, type_, folder)
                self.assertTrue(row.startswith(f"| [{rid}]("), row)

    def test_sequential_missing_row_cells_are_unchanged(self) -> None:
        seq = {"test-spec": "TS0001", "bug": "BG0001"}
        for type_, folder, _rid, _slug in self._ARTEFACTS:
            with self.subTest(type=type_), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                self._project(root, 2, seq)
                row = self._row(root, type_, folder)
                self.assertTrue(row.startswith(f"| [{seq[type_]}]("), row)


class UlidTitleCellTests(unittest.TestCase):
    """An added row's Title cell holds the heading title, and `fields` reads that title, under
    both id schemes."""

    _CASES = (("sequential", 2, "BG0001"), ("ulid", 3, "BG-01M98451"))

    def _project(self, root: Path, schema: int, rid: str, heading: str) -> Path:
        ss = root / "sdlc-studio"
        ss.mkdir(parents=True, exist_ok=True)
        (ss / ".config.yaml").write_text(f"schema_version: {schema}\n", encoding="utf-8")
        d = ss / "bugs"
        d.mkdir(exist_ok=True)
        (d / f"{rid}-probe.md").write_text(
            f"# {rid}: {heading}\n\n> **Status:** Open\n> **Severity:** Low\n",
            encoding="utf-8")
        idx = d / "_index.md"
        idx.write_text("# Index\n\n| ID | Title | Status |\n|---|---|---|\n", encoding="utf-8")
        return idx

    def _row(self, idx: Path) -> str:
        return next(ln for ln in idx.read_text(encoding="utf-8").splitlines()
                    if ln.startswith("| ["))

    def test_added_v3_row_carries_the_title_and_fields_repairs_a_stale_one(self) -> None:
        for name, schema, rid in self._CASES:
            with self.subTest(scheme=name), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                idx = self._project(root, schema, rid, "Probe title here")
                reconcile.apply_type("bug", root)
                cells = [c.strip() for c in self._row(idx).strip("|").split("|")]
                self.assertEqual(cells[1], "Probe title here", cells)
                idx.write_text(idx.read_text(encoding="utf-8").replace(
                    "Probe title here", "Stale"), encoding="utf-8")
                found = reconcile.project_fields(root, "bug", dry_run=True)
                self.assertTrue(found["drift"], found)
                reconcile.project_fields(root, "bug", dry_run=False)
                self.assertIn("Probe title here", self._row(idx))

    def test_a_heading_that_is_not_an_id_gives_no_title(self) -> None:
        self.assertIsNone(reconcile._file_field_values("# Overview: notes\n")["title"])


class SpecColumnResyncTests(unittest.TestCase):
    """A test-spec index heads its title column `Spec`; `fields` and a retitle still reach it."""

    def _project(self, root: Path, header: str, dirname: str, rid: str, heading: str) -> Path:
        ss = root / "sdlc-studio"
        d = ss / dirname
        d.mkdir(parents=True)
        (ss / ".config.yaml").write_text("schema_version: 2\n", encoding="utf-8")
        (d / f"{rid}-old.md").write_text(
            f"# {rid}: {heading}\n\n> **Status:** Draft\n", encoding="utf-8")
        idx = d / "_index.md"
        idx.write_text(f"# Index\n\n| ID | {header} | Status |\n|---|---|---|\n"
                       f"| [{rid}]({rid}-old.md) | Old title | Draft |\n", encoding="utf-8")
        return idx

    def _cells(self, idx: Path) -> list:
        row = next(ln for ln in idx.read_text(encoding="utf-8").splitlines()
                   if ln.startswith("| ["))
        return [c.strip() for c in row.strip("|").split("|")]

    def test_fields_updates_the_spec_cell(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = self._project(root, "Spec", "test-specs", "TS0001", "Heading title")
            found = reconcile.project_fields(root, "test-spec", dry_run=True)
            self.assertEqual([x["index"] for x in found["drift"]], ["Old title"], found)
            self.assertEqual(self._cells(idx)[1], "Old title")  # dry run writes nothing
            reconcile.project_fields(root, "test-spec", dry_run=False)
            self.assertEqual(self._cells(idx)[1], "Heading title")
            self.assertEqual(reconcile.project_fields(root, "test-spec")["drift"], [])

    def test_retitle_updates_the_spec_cell(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = self._project(root, "Spec", "test-specs", "TS0001", "Heading title")
            self.assertTrue(reconcile.retitle_index_row(
                root, "test-spec", "TS0001", "new-slug", "Renamed spec", dry_run=True))
            self.assertEqual(self._cells(idx)[1], "Old title")  # dry run writes nothing
            self.assertTrue(reconcile.retitle_index_row(
                root, "test-spec", "TS0001", "new-slug", "Renamed spec"))
            cells = self._cells(idx)
            self.assertEqual(cells[1], "Renamed spec")
            self.assertIn("TS0001-new-slug.md", cells[0])
            self.assertEqual(cells[2], "Draft")

    def test_a_title_column_still_works_and_other_columns_are_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = self._project(root, "Title", "stories", "US0001", "Heading title")
            idx.write_text(idx.read_text(encoding="utf-8").replace(
                "| ID | Title | Status |", "| ID | Title | Owner | Status |").replace(
                "|---|---|---|", "|---|---|---|---|").replace(
                "| Old title |", "| Old title | Sam |"), encoding="utf-8")
            reconcile.project_fields(root, "story", dry_run=False)
            self.assertEqual(self._cells(idx)[1:3], ["Heading title", "Sam"])
            reconcile.retitle_index_row(root, "story", "US0001", "s", "Again")
            self.assertEqual(self._cells(idx)[1:], ["Again", "Sam", "Draft"])


class TitleColumnChoiceTests(unittest.TestCase):
    """`fields` and a retitle write the title into the ONE column the header names for it:
    `Title` when present, else the leftmost alias column, and nowhere else."""

    def _index(self, root: Path, header: list, row: list, extra: str = "") -> Path:
        ss = root / "sdlc-studio"
        d = ss / "stories"
        d.mkdir(parents=True)
        (ss / ".config.yaml").write_text("schema_version: 2\n", encoding="utf-8")
        (d / "US0001-old.md").write_text(
            f"# US0001: Heading title\n\n> **Status:** Draft\n{extra}", encoding="utf-8")
        idx = d / "_index.md"
        idx.write_text("# Index\n\n| " + " | ".join(header) + " |\n"
                       + "|" + "---|" * len(header) + "\n| " + " | ".join(row) + " |\n",
                       encoding="utf-8")
        return idx

    def _cells(self, idx: Path) -> list:
        row = next(ln for ln in idx.read_text(encoding="utf-8").splitlines()
                   if ln.startswith("| ["))
        return [c.strip() for c in row.strip("|").split("|")]

    def _run_both(self, header: list, row: list, extra: str = "") -> tuple:
        """The cells after project_fields apply, and after retitle, on identical indexes."""
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            a = self._index(Path(d1), header, row, extra)
            reconcile.project_fields(Path(d1), "story", dry_run=False)
            b = self._index(Path(d2), header, row, extra)
            reconcile.retitle_index_row(Path(d2), "story", "US0001", "s", "Retitled")
            return self._cells(a), self._cells(b)

    def test_a_title_column_keeps_a_sprint_column(self) -> None:
        fields, retitle = self._run_both(
            ["ID", "Title", "Sprint", "Status"], ["[US0001](US0001-old.md)", "Old", "S3", "Draft"])
        self.assertEqual(fields[1:], ["Heading title", "S3", "Draft"])
        self.assertEqual(retitle[1:], ["Retitled", "S3", "Draft"])

    def test_a_title_column_right_of_an_alias_column_still_wins(self) -> None:
        fields, retitle = self._run_both(
            ["ID", "Sprint", "Title", "Status"], ["[US0001](US0001-old.md)", "S3", "Old", "Draft"])
        self.assertEqual(fields[1:], ["S3", "Heading title", "Draft"])
        self.assertEqual(retitle[1:], ["S3", "Retitled", "Draft"])

    def test_a_title_column_keeps_a_description_column(self) -> None:
        fields, retitle = self._run_both(
            ["ID", "Title", "Description", "Status"],
            ["[US0001](US0001-old.md)", "Old", "One-line summary", "Draft"])
        self.assertEqual(fields[2], "One-line summary")
        self.assertEqual(retitle[2], "One-line summary")

    def test_two_aliases_and_no_title_write_the_leftmost_only(self) -> None:
        for header in (["Name", "Description"], ["Description", "Name"]):
            row = ["[US0001](US0001-old.md)", "Old name", "Summary", "Draft"]
            fields, retitle = self._run_both(["ID", *header, "Status"], row)
            self.assertEqual(fields[1:], ["Heading title", "Summary", "Draft"], header)
            self.assertEqual(retitle[1:], ["Retitled", "Summary", "Draft"], header)

    def test_the_files_own_field_beats_the_title_fallback(self) -> None:
        fields, _ = self._run_both(
            ["ID", "Description", "Status"], ["[US0001](US0001-old.md)", "Old", "Draft"],
            extra="> **Description:** Own summary\n")
        self.assertEqual(fields[1], "Own summary")


def _norm(rec_id: str) -> str:
    return sdlc_md.norm_id(rec_id)


class ReportIndexStaleStampTests(unittest.TestCase):
    """The report index's `Generated` column dates its rows, so its stamp is judged by it."""

    def _repo(self, d: str, stamp: str = "2026-09-18") -> Path:
        root = Path(d)
        rd = root / "sdlc-studio" / "reports"
        rd.mkdir(parents=True)
        (rd / "RPT0019.json").write_text("{}\n", encoding="utf-8")
        (rd / "RPT0019-r.md").write_text("# RPT0019\n", encoding="utf-8")
        (rd / "_index.md").write_text(
            "# Report Index\n\n" + f"**Last Updated:** {stamp}\n\n"
            "| ID | Run | Generated | Fingerprint | Signed |\n| --- | --- | --- | --- | --- |\n"
            "| [RPT0019](RPT0019-r.md) | RUN-X | 2026-10-05T08:30:00Z | abcd1234 | unsigned |\n",
            encoding="utf-8")
        return root

    def _kinds(self, root: Path) -> set:
        return {x["kind"] for x in reconcile.meta_index_drift(root) if x["type"] == "report"}

    def test_report_index_stale_stamp_is_detected_and_apply_clears_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            self.assertIn("stale-index-stamp", self._kinds(root))
            fix = next(x["fix"] for x in reconcile.meta_index_drift(root)
                       if x["type"] == "report" and x["kind"] == "stale-index-stamp")
            self.assertIn("2026-09-18", fix)
            self.assertIn("2026-10-05", fix)
            res = reconcile.apply_meta(root)
            self.assertEqual(res["appended"], [])
            idx = root / "sdlc-studio" / "reports" / "_index.md"
            self.assertIn("**Last Updated:** 2026-10-05", idx.read_text(encoding="utf-8"))
            self.assertNotIn("stale-index-stamp", self._kinds(root))

    def test_report_index_current_stamp_is_not_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, stamp="2026-10-05")
            self.assertNotIn("stale-index-stamp", self._kinds(root))


class MetaIndexStampTests(unittest.TestCase):
    """The retro and review indexes carry a dated column too, so their stamp is judged by it."""

    _CASES = {
        "retro": ("retros", "RETRO", "RETRO-0001-s.md",
                  "| ID | Sprint | Date | Delivered | Blocked |\n| --- | --- | --- | --- | --- |\n"
                  "| [RETRO-0001](RETRO-0001-s.md) | S1 | 2026-11-05 | 2 | 0 |\n"),
        "review": ("reviews", "RV", "RV0001-r.md",
                   "| ID | Title | Date |\n| --- | --- | --- |\n"
                   "| [RV-0001](RV0001-r.md) | R1 | 2026-11-05 |\n"),
    }

    def _repo(self, d: str, type_: str, stamp: str = "2026-06-27") -> Path:
        rel, _prefix, fname, table = self._CASES[type_]
        root = Path(d)
        md = root / "sdlc-studio" / rel
        md.mkdir(parents=True)
        (md / fname).write_text("# Doc\n\n> **Date:** 2026-11-05\n", encoding="utf-8")
        (md / "_index.md").write_text(
            f"# Index\n\n**Last Updated:** {stamp}\n\n{table}", encoding="utf-8")
        return root

    def _stale(self, root: Path, type_: str) -> list:
        return [x for x in reconcile.meta_index_drift(root)
                if x["type"] == type_ and x["kind"] == "stale-index-stamp"]

    def _check(self, type_: str) -> None:
        rel = self._CASES[type_][0]
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, type_)
            items = self._stale(root, type_)
            self.assertEqual(len(items), 1)
            self.assertIn("2026-06-27", items[0]["fix"])
            self.assertIn("2026-11-05", items[0]["fix"])
            reconcile.apply_meta(root)
            idx = root / "sdlc-studio" / rel / "_index.md"
            self.assertIn("**Last Updated:** 2026-11-05", idx.read_text(encoding="utf-8"))
            self.assertEqual(self._stale(root, type_), [])
            before = idx.read_text(encoding="utf-8")
            reconcile.apply_meta(root)  # steady state: a second apply rewrites nothing
            self.assertEqual(idx.read_text(encoding="utf-8"), before)

    def test_a_stale_retro_index_stamp_is_reported_and_restamped(self) -> None:
        self._check("retro")

    def test_a_stale_review_index_stamp_is_reported_and_restamped(self) -> None:
        self._check("review")

    def test_a_current_or_newer_stamp_is_not_flagged(self) -> None:
        for type_ in ("retro", "review"):
            for stamp in ("2026-11-05", "2026-12-01"):
                with tempfile.TemporaryDirectory() as d:
                    root = self._repo(d, type_, stamp=stamp)
                    self.assertEqual(self._stale(root, type_), [], (type_, stamp))

    def test_apply_does_not_move_a_stamp_backwards(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d, "review", stamp="2026-12-01")
            reconcile.apply_meta(root)
            idx = root / "sdlc-studio" / "reviews" / "_index.md"
            self.assertIn("**Last Updated:** 2026-12-01", idx.read_text(encoding="utf-8"))


class HandoffIndexStampTests(unittest.TestCase):
    """The handoff index's `Date` column dates its rows, so its stamp is judged by it."""

    REPO = Path(__file__).resolve().parents[5]

    def _repo(self, d: str, stamp: str = "2026-07-13") -> Path:
        root = Path(d)
        hd = root / "sdlc-studio" / "handoffs"
        hd.mkdir(parents=True)
        (hd / "HO0001-h.md").write_text("# HO0001\n", encoding="utf-8")
        (hd / "_index.md").write_text(
            f"# Handoff Index\n\n**Last Updated:** {stamp}\n\n"
            "| ID | Title | Date |\n| --- | --- | --- |\n"
            "| [HO-0001](HO0001-h.md) | First | 2026-10-01 |\n", encoding="utf-8")
        return root

    def _stale(self, root: Path) -> list:
        return [x for x in reconcile.meta_index_drift(root)
                if x["type"] == "handoff" and x["kind"] == "stale-index-stamp"]

    def test_a_stale_handoff_stamp_is_drift_and_apply_restamps_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            items = self._stale(root)
            self.assertEqual(len(items), 1)
            self.assertIn("2026-07-13", items[0]["fix"])
            self.assertIn("2026-10-01", items[0]["fix"])
            reconcile.apply_meta(root)
            idx = root / "sdlc-studio" / "handoffs" / "_index.md"
            self.assertIn("**Last Updated:** 2026-10-01", idx.read_text(encoding="utf-8"))
            self.assertEqual(self._stale(root), [])
            before = idx.read_text(encoding="utf-8")
            reconcile.apply_meta(root)
            self.assertEqual(idx.read_text(encoding="utf-8"), before)

    def test_a_current_handoff_stamp_is_not_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(self._stale(self._repo(d, stamp="2026-10-01")), [])

    def test_the_committed_handoff_index_is_current(self) -> None:
        text = (self.REPO / "sdlc-studio" / "handoffs" / "_index.md").read_text(encoding="utf-8")
        stamp = reconcile.index_stamp(text.splitlines())
        self.assertIsNotNone(stamp)
        self.assertEqual(stamp[1], reconcile.newest_row_date(text))
        self.assertEqual(self._stale(self.REPO), [])

    def test_the_docstring_names_every_index_it_judges(self) -> None:
        doc = reconcile.meta_index_drift.__doc__
        for rel in (v[0].rsplit("/", 1)[1] + "/" for v in reconcile._META_INDEX.values()):
            self.assertIn(rel, doc)


class EpicDepsSpellingTests(unittest.TestCase):
    """An epic Deps cell that differs from the derived cell only in id spelling is repaired.

    A cell an earlier apply wrote without a ULID id's dash differs from the derived dashed
    spelling, and holding it warned on every run with no repair. A cell naming another set of
    dependencies is still a judgement call and stays held.
    """

    HEADER = EPIC_INDEX_HEADER

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="epicdeps_spell_"))
        self.addCleanup(__import__("shutil").rmtree, self.root, ignore_errors=True)
        self.epics = self.root / "sdlc-studio" / "epics"
        self.epics.mkdir(parents=True)
        self.index = self.epics / "_index.md"

    def _row(self, cell: str, deps: str = "| EP-01ZZZZZZ | Epic | Done | X |") -> None:
        body = ["# EP-01M9B8WG: an epic", "", "> **Status:** Ready", "", "## Dependencies", "",
                "### Blocked By", "", "| Dependency | Type | Status | Owner |",
                "| --- | --- | --- | --- |", *deps.splitlines()]
        (self.epics / "EP-01M9B8WG-x.md").write_text("\n".join(body) + "\n", encoding="utf-8")
        self.index.write_text(
            f"{self.HEADER}| EP-01M9B8WG | An epic | Ready | 0 | {cell} | d | d |\n",
            encoding="utf-8")

    def _deps_cell(self) -> str:
        line = self.index.read_text(encoding="utf-8").splitlines()[-1]
        return reconcile._split_row_cells(line)[4]

    def _apply(self) -> tuple[dict, str]:
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            result = reconcile.apply_epic_index_derivable(self.root)
        return result, err.getvalue()

    def test_a_spelling_only_difference_is_rewritten(self) -> None:
        """AC1. The dashless cell is rewritten dashed, silently, and a second apply is a no-op.

        MUTANT: leave the spelling rule out of `_epic_cell_is_derivable`. The cell is held and
        warned about on every run, which is the defect.
        """
        self._row("EP01ZZZZZZ")
        drift = [d for d in reconcile.epic_index_derivable_drift(self.root)
                 if d["column"] == "Deps"]
        self.assertEqual([("EP01ZZZZZZ", "EP-01ZZZZZZ")],
                         [(d["current"], d["expected"]) for d in drift],
                         "a spelling-only Deps cell was not reported as derivable drift")
        result, err = self._apply()
        self.assertEqual("EP-01ZZZZZZ", self._deps_cell())
        self.assertEqual([], result["held"])
        self.assertEqual("", err, "a spelling repair printed a warning")
        again, err = self._apply()
        self.assertEqual(([], []), (again["synced"], again["held"]))
        self.assertEqual("", err)

    def test_a_spelling_only_difference_in_a_list_or_case_is_rewritten(self) -> None:
        """A list, differing in case and in order, is the same dependency set."""
        deps = "| EP-01JQK3G1 | Epic | Done | X |\n| EP-01ZZZZZZ | Epic | Done | X |"
        (self.epics / "EP-01JQK3G1-x.md").write_text(
            "# EP-01JQK3G1: dep\n\n> **Status:** Done\n", encoding="utf-8")
        self._row("ep01zzzzzz, EP01JQK3G1", deps)
        result, err = self._apply()
        self.assertEqual("EP-01JQK3G1, EP-01ZZZZZZ", self._deps_cell())
        self.assertEqual(([], ""), (result["held"], err))

    def test_a_different_dependency_set_is_held(self) -> None:
        """AC2. A subset, a superset or another id is not spelling: left alone and named.

        MUTANT: treat any non-numeric cell as derivable. A dependency the tree no longer sees,
        which may have been satisfied and removed, is overwritten.
        """
        for cell in ("EP-01YYYYYY", "EP01YYYYYY", "EP-01ZZZZZZ, EP-01YYYYYY", "EP9999"):
            with self.subTest(cell=cell):
                self._row(cell)
                result, err = self._apply()
                self.assertEqual(cell, self._deps_cell(), "a different set was rewritten")
                self.assertEqual(1, len(result["held"]))
                self.assertIn(f"`{cell}`", err)
        # Two dependencies derived, one named: still a different set.
        deps = "| EP-01JQK3G1 | Epic | Done | X |\n| EP-01ZZZZZZ | Epic | Done | X |"
        self._row("EP01ZZZZZZ", deps)
        result, _err = self._apply()
        self.assertEqual("EP01ZZZZZZ", self._deps_cell())
        self.assertEqual(1, len(result["held"]))

    def test_the_rule_does_not_reach_a_count_or_a_placeholder(self) -> None:
        """The spelling rule reads ids only: counts keep their direction rule."""
        self.assertTrue(reconcile._epic_cell_is_derivable("EP01ZZZZZZ", "EP-01ZZZZZZ"))
        self.assertFalse(reconcile._epic_cell_is_derivable("EP01ZZZZZZ", "EP-01YYYYYY"))
        self.assertFalse(reconcile._epic_cell_is_derivable("6", "0"))
        self.assertTrue(reconcile._epic_cell_is_derivable("--", "EP-01ZZZZZZ"))
        self.assertFalse(reconcile._epic_cell_is_derivable(",", ","),
                         "two cells naming no id are not the same dependency set")
        self.assertFalse(reconcile._epic_cell_is_derivable("03", "3"))

    def test_spell_dep_key_mutants_are_killed(self) -> None:
        """AC3. `_spell_dep_key` dashes a fileless ULID key and nothing else.

        MUTANT 1: drop the `is_v3_id` check, so any letter-then-digit key (a 7-char tail, a
        7-letter prefix) is dashed. MUTANT 2: skip the file lookup, so the file's spelling is lost.
        """
        spell = lambda key: reconcile._spell_dep_key(self.root, key)  # noqa: E731
        self.assertEqual("EP-01ZZZZZZ", spell("EP01ZZZZZZ"))
        self.assertEqual("BG-01JQK3F8", spell("BG01JQK3F8"))
        self.assertEqual("EP-01JQK3F8X", spell("EP01JQK3F8X"), "a longer tail is still a ULID id")
        self.assertEqual("EP-1ZZZZZZZ", spell("EP1ZZZZZZZ"), "an 8-char tail is the minimum")
        self.assertEqual("EP01ZZZZZ", spell("EP01ZZZZZ"), "a 7-char tail is not a ULID id")
        self.assertEqual("ABCDEF-01ZZZZZZ", spell("ABCDEF01ZZZZZZ"),
                         "a 6-letter prefix is accepted")
        self.assertEqual("ABCDEFG01ZZZZZZ", spell("ABCDEFG01ZZZZZZ"),
                         "a 7-letter prefix is not an id prefix")
        self.assertEqual("EP0009", spell("EP0009"), "a sequential key is unchanged")
        # The `is_v3_id` gate: a tail the id grammar refuses (U is not Crockford base32) is kept.
        self.assertFalse(sdlc_md.is_v3_id("EP-1UUUUUUU"))
        self.assertEqual("EP1UUUUUUU", spell("EP1UUUUUUU"))
        # A key with a file takes the file's spelling, not a dash from the rule.
        (self.epics / "EP-01JQK3G1-x.md").write_text(
            "# EP-01JQK3G1: dep\n\n> **Status:** Done\n", encoding="utf-8")
        self.assertEqual("EP-01JQK3G1", spell("EP01JQK3G1"))
        # A sequential id with a dashed file stem takes the file's spelling; a dashless ULID
        # file stem is still dashed.
        (self.epics / "EP-0009-x.md").write_text("# EP-0009: dep\n", encoding="utf-8")
        self.assertEqual("EP-0009", spell("EP0009"))
        (self.epics / "EP01ABCDEFGH-x.md").write_text("# EP01ABCDEFGH: dep\n", encoding="utf-8")
        self.assertEqual("EP-01ABCDEFGH", spell("EP01ABCDEFGH"))
        # Neither docstring claims every key returns to its file's spelling.
        for fn in (reconcile._spell_dep_key, reconcile._spell_epic_deps):
            doc = " ".join((fn.__doc__ or "").split())
            self.assertNotIn("back to the spelling of the dependency's own", doc)
            self.assertNotIn("in its file's spelling;", doc)
            self.assertNotIn("Each key goes", doc)
            self.assertNotIn("in its file's spelling", doc)
        self.assertIn("dash either way", " ".join(reconcile._spell_dep_key.__doc__.split()))
        self.assertIn("even where the file's own stem has none",
                      " ".join(reconcile._spell_epic_deps.__doc__.split()))


class EpicDepsCellTests(unittest.TestCase):
    """A Deps cell carrying a human mark or a repeated id is held, as the docstring says.

    The spelling repair rewrites a cell into the derived list, so it may only fire when the cell
    holds bare ids and nothing else: anything more would be dropped by the write.
    """

    HEADER = EpicDepsSpellingTests.HEADER
    setUp = EpicDepsSpellingTests.setUp
    _row = EpicDepsSpellingTests._row
    _deps_cell = EpicDepsSpellingTests._deps_cell
    _apply = EpicDepsSpellingTests._apply

    MARKED = ("~~EP-01ZZZZZZ~~", "~~EP01ZZZZZZ~~", "EP-01ZZZZZZ (?)", "EP01ZZZZZZ, (?)",
              "(EP-01ZZZZZZ)", "EP-01ZZZZZZ,", "EP-01ZZZZZZ.")
    DUPLICATED = ("EP-01ZZZZZZ, EP-01ZZZZZZ", "EP-01ZZZZZZ, ep01zzzzzz", "EP01ZZZZZZ, EP-01ZZZZZZ")

    def test_marks_and_duplicates_are_handled_as_documented(self) -> None:
        """AC1. A punctuation-only mark and a repeated id are preserved: held, not rewritten.

        MUTANT 1: drop the bare-id check, so `~~EP0001~~` or a lone `(?)` reads as the same set
        and is rewritten away. MUTANT 2: drop the repeat check, so a repeated id collapses.
        """
        for cell in self.MARKED + self.DUPLICATED:
            with self.subTest(cell=cell):
                self.assertFalse(reconcile._epic_cell_is_derivable(cell, "EP-01ZZZZZZ"))
                self._row(cell)
                result, err = self._apply()
                self.assertEqual(cell, self._deps_cell(), "a human mark was rewritten away")
                self.assertEqual(1, len(result["held"]))
                self.assertIn(f"`{cell}`", err)
        # The repair still fires on a bare spelling difference beside the held forms.
        self.assertTrue(reconcile._epic_cell_is_derivable(" ep01zzzzzz ", "EP-01ZZZZZZ"))
        self.assertTrue(reconcile._epic_cell_is_derivable("EP01YYYYYY, EP01ZZZZZZ",
                                                          "EP-01ZZZZZZ, EP-01YYYYYY"))
        self.assertTrue(reconcile._epic_cell_is_derivable("ep-01zzzzzz, EP-01YYYYYY",
                                                          "EP-01YYYYYY, EP-01ZZZZZZ"))
        # The docstring names both forms as held, and no longer says the rewrite loses nothing
        # for any cell naming the same set.
        doc = " ".join(reconcile._epic_cell_is_derivable.__doc__.split())
        self.assertIn("`~~EP0001~~`", doc)
        self.assertIn("names an id twice", doc)
        self.assertNotIn("however each is spelled", " ".join(
            reconcile._same_dep_set.__doc__.split()))

    def test_spell_epic_deps_docstring_names_which_ids_are_dashed(self) -> None:
        """AC2. The docstring states the dash rule by `is_v3_id`, not by a "sequential" label.

        A sequential id whose file stem is dashed (`EP-0009-x.md`) is written dashed, so the old
        sentence "A sequential id is never dashed" was false as well as ambiguous.
        """
        doc = " ".join(reconcile._spell_epic_deps.__doc__.split())
        self.assertNotIn("A sequential id is never dashed", doc)
        self.assertIn("Only a key whose dashed form `is_v3_id` accepts gains a dash", doc)
        (self.epics / "EP-0009-x.md").write_text("# EP-0009: dep\n", encoding="utf-8")
        spelled = reconcile._spell_epic_deps(self.root, "EP0001",
                                             {"Deps": "EP0009, EP0010, EP1UUUUUUU, EP01ZZZZZZ"})
        self.assertEqual("EP-0009, EP0010, EP1UUUUUUU, EP-01ZZZZZZ", spelled["Deps"])


class StatusAliasRowTests(unittest.TestCase):
    """A row `reconcile` adds goes to the table the project's status alias names, and the
    status lands in that aliased column rather than a dash."""

    def test_reconcile_fills_an_aliased_status_column(self) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir()
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column: [State]\n", encoding="utf-8")
            crs = root / "sdlc-studio" / "change-requests"
            crs.mkdir()
            (crs / "CR0001-t.md").write_text(
                "# CR-0001: t\n\n> **Status:** Proposed\n", encoding="utf-8")
            (crs / "_index.md").write_text(
                "# I\n\n| ID | Title | Owner | State |\n| --- | --- | --- | --- |\n",
                encoding="utf-8")
            self.assertEqual(reconcile.apply_type("cr", root)["appended"], ["CR0001"])
            row = next(ln for ln in (crs / "_index.md").read_text(encoding="utf-8").splitlines()
                       if "CR0001" in ln)
            self.assertEqual(["--", "Proposed"], sdlc_md.table_cells(row)[2:])
            # A meta index with an aliased Active table before a status-less Completed one: the
            # missing row goes to the aliased table, as `artifact new` files it.
            rv = root / "sdlc-studio" / "reviews"
            rv.mkdir()
            (rv / "RV0001-a.md").write_text("# RV0001: a\n\n**Date:** 2026-12-01\n",
                                            encoding="utf-8")
            (rv / "_index.md").write_text(
                "# Reviews\n\n## Active\n\n| ID | Title | State | Date |\n"
                "| --- | --- | --- | --- |\n\n## Completed\n\n| ID | Title | Closed |\n"
                "| --- | --- | --- |\n", encoding="utf-8")
            self.assertEqual(reconcile.apply_meta(root)["appended"], ["RV-0001"])
            text = (rv / "_index.md").read_text(encoding="utf-8")
            row = next(ln for ln in text.splitlines() if "RV-0001" in ln)
            self.assertLess(text.index(row), text.index("## Completed"))
            self.assertEqual(4, len(sdlc_md.table_cells(row)))


class StatusAliasColumnTests(unittest.TestCase):
    """BG2038: `_owned_columns` called a `conventions.status_column` that never existed, the
    error was swallowed, and a status alias column beside a literal Status was projected."""

    def _root(self, d: str) -> Path:
        root = Path(d)
        (root / "sdlc-studio").mkdir()
        (root / "sdlc-studio" / ".config.yaml").write_text(
            "conventions:\n  status_column: [State]\n", encoding="utf-8")
        crs = root / "sdlc-studio" / "change-requests"
        crs.mkdir()
        (crs / "CR0001-t.md").write_text(
            "# CR-0001: t\n\n> **Status:** Proposed\n> **State:** Hacked\n", encoding="utf-8")
        (crs / "_index.md").write_text(
            "# I\n\n| ID | Title | Status | State |\n| --- | --- | --- | --- |\n"
            "| [CR0001](CR0001-t.md) | t | Proposed | Keep |\n", encoding="utf-8")
        return root

    def test_a_status_alias_column_is_never_projected_into(self) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent")
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            self.assertIn("state", reconcile._owned_columns(root))
            self.assertIn("status", reconcile._owned_columns(root))
            reconcile.project_fields(root, dry_run=False)
            text = (root / "sdlc-studio" / "change-requests" / "_index.md").read_text(
                encoding="utf-8")
            self.assertIn("| Keep |", text)
            self.assertNotIn("Hacked", text)


class SameDepSetStrictSubsetTests(unittest.TestCase):
    """A held cell that names only part of the expected set, or more than it, is not the same
    set, so `apply` does not read it as a spelling difference."""

    def test_a_strict_subset_or_superset_is_not_the_same_set(self) -> None:
        self.assertFalse(reconcile._same_dep_set("EP0001", "EP0001, EP0002"))
        self.assertFalse(reconcile._same_dep_set("EP0001, EP0002", "EP0001"))
        self.assertTrue(reconcile._same_dep_set("ep0002, EP0001", "EP0001, EP0002"))


class SettleRequestCloseTests(unittest.TestCase):
    """US1383: what `close_derived`, the closer `settle` runs, leaves open."""

    _repo = DerivableRequestDriftTests._repo
    _cr = DerivableRequestDriftTests._cr
    _story = DerivableRequestDriftTests._story

    def test_a_request_with_an_open_child_is_not_closed(self) -> None:
        root = self._repo()
        self._cr(root, children=("US0001", "US0002"))
        self._story(root, "US0001", "Done")
        self._story(root, "US0002", "Draft")
        self.assertEqual(([], []), reconcile.close_derived(root, set(), root.resolve()))

    def test_a_project_that_closes_requests_by_assertion_keeps_its_request_open(self) -> None:
        root = self._repo(enforce=False)
        self._cr(root)
        self._story(root, "US0001", "Done")
        self.assertEqual(([], []), reconcile.close_derived(root, set(), root.resolve()))


if __name__ == "__main__":
    unittest.main()
