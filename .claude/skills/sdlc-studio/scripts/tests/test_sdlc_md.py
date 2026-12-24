"""Unit tests for scripts/lib/sdlc_md.py and the JSON guards that use it.

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the shared gitutil helper
import gitutil  # noqa: E402


def _load(name: str, rel: str):
    """Load a module by file path (mirrors the sibling test modules)."""
    spec = importlib.util.spec_from_file_location(name, SCRIPTS_DIR / rel)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


sdlc_md = _load("sdlc_md", "lib/sdlc_md.py")

try:
    import yaml as _yaml  # noqa: F401
    _HAS_YAML = True
except ImportError:
    _HAS_YAML = False
repo_map = _load("repo_map", "repo_map.py")
verify_ac = _load("verify_ac", "verify_ac.py")
conformance = _load("conformance", "conformance.py")
reconcile = _load("reconcile", "reconcile.py")
audit = _load("readiness", "readiness.py")


class TimeTests(unittest.TestCase):
    def test_now_iso8601_shape(self) -> None:
        ts = sdlc_md.now_iso8601()
        self.assertRegex(ts, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")

    def test_now_date_shape(self) -> None:
        self.assertRegex(sdlc_md.now_date(), r"^\d{4}-\d{2}-\d{2}$")


class JsonTests(unittest.TestCase):
    def test_loads_valid(self) -> None:
        self.assertEqual(sdlc_md.loads('{"a": 1}', None), {"a": 1})

    def test_loads_empty_and_blank_return_default(self) -> None:
        self.assertEqual(sdlc_md.loads("", []), [])
        self.assertEqual(sdlc_md.loads("   ", {}), {})

    def test_loads_malformed_returns_default(self) -> None:
        self.assertEqual(sdlc_md.loads("not json", "x"), "x")

    def test_read_json_missing_file(self) -> None:
        missing = Path(tempfile.gettempdir()) / "sdlc_md_no_such_file_42.json"
        self.assertEqual(sdlc_md.read_json(missing, {"d": 1}), {"d": 1})

    def test_read_json_valid_and_malformed(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            good = Path(d) / "good.json"
            good.write_text('{"k": 2}', encoding="utf-8")
            self.assertEqual(sdlc_md.read_json(good, None), {"k": 2})
            bad = Path(d) / "bad.json"
            bad.write_text("{ broken", encoding="utf-8")
            self.assertIsNone(sdlc_md.read_json(bad, None))


class FieldTests(unittest.TestCase):
    SAMPLE = "# Add login\n\n> **Status:** In Progress\n> **Priority:** P1\n"

    def test_extract_field(self) -> None:
        self.assertEqual(sdlc_md.extract_field(self.SAMPLE, "Status"), "In Progress")
        self.assertEqual(sdlc_md.extract_field(self.SAMPLE, "Priority"), "P1")

    def test_a_title_gives_a_field_only_where_no_other_line_does(self) -> None:
        text = ("# US0001: Export \u00b7 **Status:** Done \u00b7 **Tranche:** EP0009\n\n"
                "> **Status:** Ready \u00b7 **Tranche:** EP0001\n")
        self.assertEqual(sdlc_md.extract_field(text, "Status"), "Ready")
        self.assertEqual(sdlc_md.field_values(text, "Status"), ["Ready"])
        self.assertEqual(sdlc_md.metadata_fields(text), {"status": "Ready", "tranche": "EP0001"})
        self.assertEqual(sdlc_md.tranche_ref(text), "EP0001")
        self.assertEqual(sdlc_md.extract_field(text.split("\n")[0], "Status"), "Done")

    def test_extract_field_absent(self) -> None:
        self.assertIsNone(sdlc_md.extract_field(self.SAMPLE, "Owner"))

    def test_extract_h1_title(self) -> None:
        self.assertEqual(sdlc_md.extract_h1_title(self.SAMPLE), "Add login")
        self.assertIsNone(sdlc_md.extract_h1_title("no heading here"))

    def test_extract_record_id(self) -> None:
        self.assertEqual(sdlc_md.extract_record_id("US0001-login"), "US0001")
        self.assertEqual(sdlc_md.extract_record_id("CR-0001-add-auth"), "CR-0001")
        self.assertEqual(sdlc_md.extract_record_id("RFC-0007-design"), "RFC-0007")
        self.assertEqual(sdlc_md.extract_record_id("EP0042"), "EP0042")
        self.assertIsNone(sdlc_md.extract_record_id("readme"))

    def test_extract_ac_id(self) -> None:
        self.assertEqual(sdlc_md.extract_ac_id("### AC1: Happy path"), ("AC1", "Happy path"))
        self.assertEqual(sdlc_md.extract_ac_id("### AC12"), ("AC12", ""))
        self.assertIsNone(sdlc_md.extract_ac_id("## Not an AC"))


class SlugTests(unittest.TestCase):
    def test_slug(self) -> None:
        self.assertEqual(sdlc_md.slug("In Progress"), "in-progress")
        self.assertEqual(sdlc_md.slug("  Feature/Request!  "), "feature-request")


class WalkGlobTests(unittest.TestCase):
    def test_walk_glob_sorted_and_missing_dir(self) -> None:
        self.assertEqual(sdlc_md.walk_glob(Path("/no/such/dir/xyz"), "*.md"), [])
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "US0002-b.md").write_text("x", encoding="utf-8")
            (base / "US0001-a.md").write_text("x", encoding="utf-8")
            (base / "ignore.txt").write_text("x", encoding="utf-8")
            names = [p.name for p in sdlc_md.walk_glob(base, "US*.md")]
            self.assertEqual(names, ["US0001-a.md", "US0002-b.md"])


class JsonGuardRegressionTests(unittest.TestCase):
    """Closes the review gap: corrupt JSON must exit 2, not traceback."""

    def test_repo_map_query_exits_2_on_corrupt_map(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "repo-map.json"
            bad.write_text("{ not json", encoding="utf-8")
            rc = repo_map.main(["query", "--map", str(bad), "--story", "login"])
            self.assertEqual(rc, 2)

    def test_verify_ac_report_exits_2_on_corrupt_report(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "verify-report.json"
            bad.write_text("{ not json", encoding="utf-8")
            rc = verify_ac.main(["report", "--report", str(bad)])
            self.assertEqual(rc, 2)


class ExtractFieldFlexTests(unittest.TestCase):
    def test_blockquote_and_plain_both_extract(self) -> None:
        self.assertEqual(sdlc_md.extract_field("> **Status:** Done\n", "Status"), "Done")
        self.assertEqual(sdlc_md.extract_field("**Status:** Complete\n", "Status"), "Complete")


class MetadataFieldsTests(unittest.TestCase):
    """Every field of a header read as `extract_field` reads it, and the swallowed run a reader
    that ran each field to its line's end wrote."""

    def test_every_field_on_a_joined_line_and_the_first_occurrence_wins(self) -> None:
        """Mutants: a later occurrence overwriting the first; an empty field kept; a name in
        prose read as a field."""
        text = ("> **Status:** Done · **Epic:** EP0088 · **Points:** 3\n> **Owner:**\n\n"
                "> **status:** Draft\nProse naming **Persona:** nobody.\n")
        self.assertEqual({"status": "Done", "epic": "EP0088", "points": "3"},
                         sdlc_md.metadata_fields(text))

    def test_a_swallowed_run_is_told_from_a_cell_that_links_the_value(self) -> None:
        """Mutants: any cell containing the value read as swallowed (a link is lost); only a
        `·` run counted (a `**Field:**` run with no `·` kept); the escaped name not counted."""
        for cell in ("P2 · **Type:** x", "P2 · \\*\\*Type:\\*\\* x", "P2 **Type:** x"):
            with self.subTest(cell):
                self.assertTrue(sdlc_md.is_swallowed_run(cell, "P2"))
        for cell in ("P2", "[P2](../p/p2.md)", "P2, P3", "P20 · x", ""):
            with self.subTest(cell):
                self.assertFalse(sdlc_md.is_swallowed_run(cell, "P2"))
        self.assertFalse(sdlc_md.is_swallowed_run("P2 · x", ""), "no value, no run")


class ExtractAcTests(unittest.TestCase):
    def test_heading_form(self) -> None:
        self.assertEqual(sdlc_md.extract_ac_id("### AC1: Login works"), ("AC1", "Login works"))

    def test_bold_bullet_form(self) -> None:
        self.assertEqual(sdlc_md.extract_ac_id("- **AC2:** additive migration")[0], "AC2")
        self.assertEqual(sdlc_md.extract_ac_id("* **AC3** something")[0], "AC3")

    def test_non_ac_returns_none(self) -> None:
        self.assertIsNone(sdlc_md.extract_ac_id("- just a bullet"))


class NormIdTests(unittest.TestCase):
    def test_hyphen_and_case_insensitive(self) -> None:
        self.assertEqual(sdlc_md.norm_id("CR-0001"), "CR0001")
        self.assertEqual(sdlc_md.norm_id("cr0001"), "CR0001")
        self.assertEqual(sdlc_md.norm_id("CR0001"), sdlc_md.norm_id("CR-0001"))


class ArtifactFilesTests(unittest.TestCase):
    def test_excludes_index_and_consultations(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "EP0001-real.md").write_text(
                "# EP0001: real\n\n> **Status:** Draft\n", encoding="utf-8")
            (ed / "EP0001-consultations.md").write_text("# x\n", encoding="utf-8")
            (ed / "_index.md").write_text("# x\n", encoding="utf-8")
            names = {p.name for p in sdlc_md.artifact_files("epic", root)}
            self.assertEqual(names, {"EP0001-real.md"})

    def test_statusless_companion_excluded_by_header_not_suffix(self) -> None:
        # a -decisions companion under a shared id is a note, not an artifact:
        # exclusion keys on "carries no artifact header", so no suffix allowlist
        # entry is needed and validate/next_id/gate all agree via this one helper
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "EP0244-ladder-policy.md").write_text(
                "# EP0244: ladder policy\n\n> **Status:** Draft\n", encoding="utf-8")
            (ed / "EP0244-ladder-consultations.md").write_text("notes\n", encoding="utf-8")
            (ed / "EP0244-ladder-decisions.md").write_text(
                "# EP0244 ladder - frozen design decisions\n\n1. three tiers\n",
                encoding="utf-8")
            names = {p.name for p in sdlc_md.artifact_files("epic", root)}
            self.assertEqual(names, {"EP0244-ladder-policy.md"})

    def test_malformed_artifact_with_id_title_still_included(self) -> None:
        # a real artifact that LOST its Status line must stay in the set so
        # validate keeps flagging it - exclusion is "not an artifact", never
        # "any status-less file"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (ed / "EP0245-broken.md").write_text(
                "# EP0245: broken artifact\n\nprose only\n", encoding="utf-8")
            names = {p.name for p in sdlc_md.artifact_files("epic", root)}
            self.assertEqual(names, {"EP0245-broken.md"})

    def test_declared_companion_suffix_respected(self) -> None:
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent - conventions degrade to defaults")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ed = root / "sdlc-studio" / "epics"
            ed.mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  companion_suffixes: [consultations, appendix]\n",
                encoding="utf-8")
            # even an appendix that LOOKS like an artifact is excluded once declared
            (ed / "EP0001-real.md").write_text(
                "# EP0001: real\n\n> **Status:** Draft\n", encoding="utf-8")
            (ed / "EP0001-appendix.md").write_text(
                "# EP0001: appendix\n\n> **Status:** Draft\n", encoding="utf-8")
            names = {p.name for p in sdlc_md.artifact_files("epic", root)}
            self.assertEqual(names, {"EP0001-real.md"})


class HouseTemplateTests(unittest.TestCase):
    """Parse a consuming repo's house template (consuming repo A/consuming repo B shapes)."""

    INLINE = "> **Status:** Done (v2.94.0) · **Epic:** EP0088 · **CR:** CR-0092 · **Points:** 3\n"

    def test_extract_field_inline_metadata(self) -> None:
        self.assertEqual(sdlc_md.extract_field(self.INLINE, "Status"), "Done (v2.94.0)")
        self.assertEqual(sdlc_md.extract_field(self.INLINE, "Epic"), "EP0088")
        self.assertEqual(sdlc_md.extract_field(self.INLINE, "CR"), "CR-0092")
        self.assertEqual(sdlc_md.extract_field(self.INLINE, "Points"), "3")

    def test_extract_field_standalone_still_works(self) -> None:
        self.assertEqual(sdlc_md.extract_field("> **Status:** Done\n", "Status"), "Done")
        self.assertEqual(sdlc_md.extract_field("**Epic:** [EP0001: x](../e/EP0001-x.md)\n", "Epic"),
                         "[EP0001: x](../e/EP0001-x.md)")
        self.assertIsNone(sdlc_md.extract_field("> **Status:** Done\n", "Epic"))

    def test_ac_bullet_accepts_checkbox(self) -> None:
        m = sdlc_md.AC_BULLET_RE.match("- [ ] **AC1** A header badge renders the summary")
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), "AC1")
        # the existing colon style still matches
        self.assertIsNotNone(sdlc_md.AC_BULLET_RE.match("- **AC2:** does a thing"))

    def test_verify_accepts_dashless(self) -> None:
        self.assertIsNotNone(sdlc_md.VERIFY_RE.match("**Verify:** unit/component test for the shell"))
        self.assertIsNotNone(sdlc_md.VERIFY_RE.match("- **Verify:** pytest x"))  # dashed still works

    def test_verified_accepts_dashless(self) -> None:
        self.assertIsNotNone(sdlc_md.VERIFIED_RE.match("**Verified:** yes (2026-06-20)"))
        self.assertIsNotNone(sdlc_md.VERIFIED_RE.match("- **Verified:** no"))


class RemediationTests(unittest.TestCase):
    def test_lines_for_present_kinds_in_registry_order(self) -> None:
        lines = sdlc_md.remediation_lines("conformance", {"critiqued", "decomposed"})
        self.assertEqual([l.split(" ->")[0] for l in lines], ["decomposed", "critiqued"])
        self.assertTrue(all(" -> " in l for l in lines))

    def test_absent_kind_yields_no_line(self) -> None:
        self.assertEqual(sdlc_md.remediation_lines("integrity", {"not-a-kind"}), [])

    def test_unknown_check_is_empty(self) -> None:
        self.assertEqual(sdlc_md.remediation_lines("nope", {"dangling"}), [])

    def test_registry_covers_every_emitted_finding_kind(self) -> None:
        # Contract: each check's registry keys are exactly the finding-kinds it can
        # emit, and every hint is non-empty - so adding a finding-kind without a
        # hint (or emptying one) fails here instead of silently giving no guidance.
        # The conformance, reconcile and audit sets are DERIVED from each check's own
        # emission vocabulary, not restated here: a hardcoded answer key would share
        # the registry's blind spot and certify a gap it was meant to catch. So a
        # kind a check can emit but its registry lacks a hint for must redden this
        # guard. integrity has only two, fixed, kinds and no such vocabulary constant,
        # so its set stays explicit.
        expected = {
            "conformance": set(conformance.STAGES),
            "integrity": {"missing-required", "dangling"},
            "audit": set(audit.FINDING_KINDS),
            "reconcile": set(reconcile.DRIFT_KINDS),
        }
        for check, kinds in expected.items():
            reg = sdlc_md.REMEDIATION[check]
            self.assertEqual(set(reg), kinds, f"{check} registry keys drift from its finding-kinds")
            for k, hint in reg.items():
                self.assertTrue(hint.strip(), f"{check}.{k} has an empty hint")


class StatusVocabTests(unittest.TestCase):
    """Base vocab + per-project config extension (CR0027)."""

    def test_blocked_in_base_story_vocab(self) -> None:
        self.assertIn("Blocked", sdlc_md.status_vocab("story"))

    def test_no_root_or_no_config_returns_base(self) -> None:
        base = sdlc_md.status_vocab("story")
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(sdlc_md.status_vocab("story", Path(d)), base)

    @unittest.skipUnless(_HAS_YAML, "config extension needs PyYAML")
    def test_project_extension_adds_without_replacing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir()
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "status_vocab:\n  story:\n    - Gated\n", encoding="utf-8")
            v = sdlc_md.status_vocab("story", root)
            self.assertIn("Gated", v)
            self.assertIn("Done", v)  # base preserved

    def test_malformed_config_degrades_to_base(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir()
            (root / "sdlc-studio" / ".config.yaml").write_text(": : not yaml :", encoding="utf-8")
            self.assertEqual(sdlc_md.status_vocab("story", root), sdlc_md.status_vocab("story"))

    @unittest.skipUnless(_HAS_YAML, "config read needs PyYAML")
    def test_type_confused_override_degrades_to_base(self) -> None:
        base = sdlc_md.status_vocab("story")
        for body in (
            "status_vocab:\n  story: Gated\n",   # value a string, not a list
            "- a\n- b\n",                          # whole config a list, not a dict
            "status_vocab: []\n",                  # status_vocab a list, not a dict
        ):
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root / "sdlc-studio").mkdir()
                (root / "sdlc-studio" / ".config.yaml").write_text(body, encoding="utf-8")
                self.assertEqual(sdlc_md.status_vocab("story", root), base, body)


class RowFromHeaderTests(unittest.TestCase):
    def test_an_aliased_status_column_gets_the_created_status(self):
        row = sdlc_md.row_from_header(["ID", "Title", "State"], "[BG-1](x.md)", "t", "Open", {},
                                      status_aliases=["state"])
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "t", "Open"])
        # The alias is compared whole and case-insensitively: a longer header is no alias.
        row = sdlc_md.row_from_header(["ID", "Title", "STATE", "State note"], "[BG-1](x.md)", "t",
                                      "Open", {}, status_aliases=("State",))
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "t", "Open", "--"])

    def test_an_exact_status_header_still_fills(self):
        hdr = ["ID", "Title", "Status"]
        for aliases in ((), ["state"]):
            row = sdlc_md.row_from_header(hdr, "[BG-1](x.md)", "t", "Open", {}, status_aliases=aliases)
            self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "t", "Open"])
        # Without the project's alias a column named like one is not the status column.
        row = sdlc_md.row_from_header(["ID", "Title", "State"], "[BG-1](x.md)", "t", "Open", {})
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "t", "--"])
        # An exact Status column owns the status: a beside-it alias column is not also filled.
        row = sdlc_md.row_from_header(["ID", "State", "Status"], "[BG-1](x.md)", "t", "Open", {},
                                      status_aliases=["state"])
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "--", "Open"])

    def test_only_the_first_aliased_column_gets_the_status(self):
        row = sdlc_md.row_from_header(["ID", "State", "Stage"], "[BG-1](x.md)", "t", "Open", {},
                                      status_aliases=["state", "stage"])
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "Open", "--"])


class RowAndHeaderTests(unittest.TestCase):
    def test_row_from_header_spec_column_holds_the_title(self):
        row = sdlc_md.row_from_header(["ID", "Spec", "Epic", "Status"], "[TS-1](x.md)",
                                      "Login", "Draft", {"epic": "EP0007"})
        self.assertEqual(row, "| [TS-1](x.md) | Login | EP0007 | Draft |")

    def test_title_column_aliases_are_the_ones_row_from_header_fills(self):
        self.assertEqual(sdlc_md.TITLE_COLUMN_ALIASES,
                         ("title", "description", "feature", "name", "sprint", "spec"))
        for alias in sdlc_md.TITLE_COLUMN_ALIASES:
            row = sdlc_md.row_from_header(["ID", alias], "[X-1](x.md)", "T1", "Draft", {})
            self.assertEqual(row, "| [X-1](x.md) | T1 |", alias)
        row = sdlc_md.row_from_header(["ID", "Owner"], "[X-1](x.md)", "T1", "Draft", {})
        self.assertNotIn("T1 |", row.split("|", 2)[2])

    def test_title_column_prefers_title_then_the_leftmost_alias(self):
        self.assertEqual(sdlc_md.title_column(["id", "sprint", "title", "name"]), 2)
        self.assertEqual(sdlc_md.title_column(["id", "name", "description"]), 1)
        self.assertEqual(sdlc_md.title_column(["id", "description", "name"]), 1)
        self.assertEqual(sdlc_md.title_column(["id", "owner", "spec", "status"]), 2)
        self.assertIsNone(sdlc_md.title_column(["id", "owner", "status"]))

    def test_row_from_header_rfc_cells_under_named_columns(self):
        hdr = ["ID", "Title", "Priority", "Status", "Author", "Date", "Spawned CRs"]
        row = sdlc_md.row_from_header(hdr, "[RFC-0001](x.md)", "a title", "Draft",
                                      {"priority": "High", "author": "me", "date": "2026-06-21"})
        self.assertEqual(sdlc_md.table_cells(row),
                         ["[RFC-0001](x.md)", "a title", "High", "Draft", "me", "2026-06-21", "--"])

    def test_row_from_header_cr_cells_under_named_columns(self):
        hdr = ["ID", "Title", "Status", "Priority", "Type", "Date", "Linked Epics"]
        row = sdlc_md.row_from_header(hdr, "[CR-0001](x.md)", "t", "Proposed",
                                      {"priority": "High", "ctype": "Improvement", "date": "2026-06-21"})
        self.assertEqual(sdlc_md.table_cells(row),
                         ["[CR-0001](x.md)", "t", "Proposed", "High", "Improvement", "2026-06-21", "--"])

    def test_find_data_header_skips_summary_table(self):
        lines = ["| Status | Count |", "| --- | --- |", "| Open | 1 |", "",
                 "| ID | Title | Status |", "| --- | --- | --- |"]
        idx, cells = sdlc_md.find_data_header(lines)
        self.assertEqual((idx, cells), (4, ["ID", "Title", "Status"]))
        self.assertIsNone(sdlc_md.find_data_header(["| Status | Count |", "| Open | 1 |"]))


class FindDataHeaderStatusPreferenceTests(unittest.TestCase):
    """`find_data_header` prefers the last ID table that has a Status column."""

    ACTIVE = ["| ID | Story | Current Phase | Status | Last Updated |", "| --- | --- | --- | --- | --- |", ""]
    DONE = ["| ID | Story | Completed | Duration | Sessions |", "| --- | --- | --- | --- | --- |", ""]

    def test_status_table_wins_over_a_later_table_without_one(self):
        lines = self.ACTIVE + self.DONE
        self.assertEqual(sdlc_md.find_data_header(lines), (0, ["ID", "Story", "Current Phase", "Status", "Last Updated"]))

    def test_last_of_several_status_tables_wins(self):
        lines = self.ACTIVE + self.ACTIVE
        self.assertEqual(sdlc_md.find_data_header(lines)[0], 3)

    def test_falls_back_to_the_last_id_table_when_none_has_status(self):
        lines = self.DONE + self.DONE
        self.assertEqual(sdlc_md.find_data_header(lines)[0], 3)


class FindDataHeaderAliasTests(unittest.TestCase):
    """`find_data_header` judges the status column by the project's declared aliases, whole-cell."""

    ACTIVE = ["| ID | Story | Current Phase | State | Last Updated |", "| --- | --- | --- | --- | --- |", ""]
    DONE = ["| ID | Story | Completed | Duration | Sessions |", "| --- | --- | --- | --- | --- |", ""]

    def test_an_aliased_status_column_is_preferred(self):
        lines = self.ACTIVE + self.DONE
        self.assertEqual(sdlc_md.find_data_header(lines, ["state"])[0], 0)
        # Undeclared, `State` is no status column, so the last ID table still wins.
        self.assertEqual(sdlc_md.find_data_header(lines)[0], 3)

    def test_an_alias_is_matched_case_insensitively_and_as_a_tuple(self):
        lines = self.ACTIVE + self.DONE
        self.assertEqual(sdlc_md.find_data_header(lines, ("State",))[0], 0)

    def test_a_substring_status_header_is_not_the_status_column(self):
        noted = ["| ID | Story | Status note |", "| --- | --- | --- |", ""]
        plain = ["| ID | Story | Phase |", "| --- | --- | --- |", ""]
        self.assertEqual(sdlc_md.find_data_header(noted + plain)[0], 3)
        # Nor does an alias that is only part of a header cell make it one.
        self.assertEqual(sdlc_md.find_data_header(noted + plain, ["status"])[0], 3)
        self.assertEqual(sdlc_md.find_data_header(noted + plain, ["stat"])[0], 3)

    def test_a_literal_status_column_still_wins_alongside_aliases(self):
        status = ["| ID | Story | Status |", "| --- | --- | --- |", ""]
        self.assertEqual(sdlc_md.find_data_header(status + self.DONE, ["state"])[0], 0)

    def test_the_last_of_several_aliased_tables_wins(self):
        self.assertEqual(sdlc_md.find_data_header(self.ACTIVE + self.ACTIVE, ["state"])[0], 3)

    def test_artifact_new_files_a_workflow_row_in_the_aliased_active_table(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent")
        made = _load("artifact_for_alias_header", "artifact.py")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            wf = root / "sdlc-studio" / "workflows"
            wf.mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column: [State]\n", encoding="utf-8")
            (wf / "_index.md").write_text(
                "# Workflow Registry\n\n## Active Workflows\n\n"
                "| ID | Story | Current Phase | State | Last Updated |\n| --- | --- | --- | --- | --- |\n\n"
                "## Completed Workflows\n\n"
                "| ID | Story | Completed | Duration |\n| --- | --- | --- | --- |\n",
                encoding="utf-8")
            res = made.new(root, "workflow", "Alias flow")
            self.assertTrue(res["indexed"])
            text = (wf / "_index.md").read_text(encoding="utf-8")
            self.assertLess(text.index(res["id"]), text.index("## Completed Workflows"))
            # The row carries the Active table's five columns, not the Completed table's four.
            row = next(ln for ln in text.splitlines() if res["id"] in ln)
            self.assertEqual(len(sdlc_md.table_cells(row)), 5)


class ParseCutoffTests(unittest.TestCase):
    """One shared adoption-cutoff parser: accepts a bare int OR a prefixed id, returns
    the numeric id, and fails loud on garbage (BG0039, lesson LL0008)."""

    def test_bare_int_parses(self):
        self.assertEqual(sdlc_md.parse_cutoff(57), 57)
        self.assertEqual(sdlc_md.parse_cutoff(103), 103)

    def test_bare_int_string_parses(self):
        self.assertEqual(sdlc_md.parse_cutoff("57"), 57)
        self.assertEqual(sdlc_md.parse_cutoff("103"), 103)

    def test_prefixed_id_parses(self):
        self.assertEqual(sdlc_md.parse_cutoff("US0103"), 103)
        self.assertEqual(sdlc_md.parse_cutoff("CR0103"), 103)
        self.assertEqual(sdlc_md.parse_cutoff("US-0103"), 103)

    def test_none_returns_none(self):
        # An absent cutoff is a legitimate "no cutoff", not an error.
        self.assertIsNone(sdlc_md.parse_cutoff(None))

    def test_unparseable_raises_clear_error(self):
        # LL0008: a typo must fail loud, never silently disable the gate (return None).
        for bad in ("oops", "US", "abc", ""):
            with self.assertRaises(ValueError) as cm:
                sdlc_md.parse_cutoff(bad)
            self.assertIn("adopt_after", str(cm.exception).lower())  # message names the key
            self.assertIn(str(bad), str(cm.exception))  # message echoes the offending value


class IterTablesTests(unittest.TestCase):
    """The ONE structural table iterator every parser shares - boundaries are
    structural (header + separator, any dash count; a heading ends the table),
    with an optional caller predicate for legacy vocabulary headers."""

    DOC = (
        "# Title\n\n"
        "| loose | row |\n\n"                                  # header-less block
        "## Summary\n\n"
        "| Status | Count |\n|--|--|\n| Open | 2 |\n\n"      # short-dash separators
        "## All\n\n"
        "| ID | Title | Status |\n| --- | --- | --- |\n"
        "| US0001 | a | Done |\n| US0002 | b | Open |\n\n"
        "## Dependencies\n\n"
        "| CR | Depends On | Dependency Status |\n| --- | --- | --- |\n"
        "| CR-0001 | CR-0002 | Done |\n\n"
        "## Revision History\n\n"
        "| Date | Author | Change |\n| --- | --- | --- |\n"
        "| 2026-07-04 | Sam | Filed |\n"
    )

    def test_structural_tables_and_boundaries(self) -> None:
        tables = list(sdlc_md.iter_tables(self.DOC))
        headers = [t["header"] for t in tables]
        self.assertIsNone(headers[0])                       # leading header-less block
        self.assertEqual(headers[1], ["Status", "Count"])   # short-dash separator counts
        self.assertEqual(headers[2], ["ID", "Title", "Status"])
        self.assertEqual(headers[3], ["CR", "Depends On", "Dependency Status"])
        self.assertEqual(headers[4], ["Date", "Author", "Change"])
        # rows stay in their own table: the Dependencies row never joins All
        self.assertEqual([c[0] for _, c in tables[2]["rows"]], ["US0001", "US0002"])
        self.assertEqual([c[0] for _, c in tables[3]["rows"]], ["CR-0001"])

    def test_heading_ends_a_table(self) -> None:
        doc = ("| ID | Status |\n| --- | --- |\n| US0001 | Done |\n"
               "## Notes\n| US0002 | stray |\n")
        tables = list(sdlc_md.iter_tables(doc))
        self.assertEqual(len(tables), 2)
        self.assertEqual(len(tables[0]["rows"]), 1)          # US0002 is NOT in table 0
        self.assertIsNone(tables[1]["header"])               # stray block is header-less

    def test_vocabulary_predicate_opens_a_table(self) -> None:
        # legacy: a header row without a separator, recognised by the caller's rule
        doc = "| ID | Title | Status |\n| US0001 | a | Done |\n"
        no_pred = list(sdlc_md.iter_tables(doc))
        self.assertIsNone(no_pred[0]["header"])              # structurally header-less
        pred = lambda cells: len(cells) > 2 and "status" in [c.lower() for c in cells]
        with_pred = list(sdlc_md.iter_tables(doc, header_predicate=pred))
        self.assertEqual(with_pred[0]["header"], ["ID", "Title", "Status"])
        self.assertEqual(len(with_pred[0]["rows"]), 1)

    def test_row_line_numbers_are_one_based(self) -> None:
        doc = "| ID |\n| --- |\n| US0001 |\n"
        t = next(iter(sdlc_md.iter_tables(doc)))
        self.assertEqual(t["rows"][0][0], 3)


class IterTablesFenceTests(unittest.TestCase):
    """The table iterator tracks fences by the ONE CommonMark rule (`fence_step`), never a naive
    three-character toggle. A toggle released a longer block on its inner fence and turned the
    illustration beneath into counted structure - the index-corruption class, because reconcile
    tallies what this yields."""

    TICK = "`"

    def test_inner_fence_inside_a_longer_block_is_not_a_closer(self) -> None:
        # a four-backtick block quoting a three-backtick one: EVERYTHING inside is illustration
        doc = (
            "# Doc\n\n"
            "| ID | Status |\n| --- | --- |\n| US0001 | Done |\n\n"
            + self.TICK * 4 + "markdown\n"
            + self.TICK * 3 + "\n"
            "| ID | Status |\n| --- | --- |\n| FAKE | Done |\n"
            + self.TICK * 3 + "\n"
            + self.TICK * 4 + "\n"
        )
        rows = [c for t in sdlc_md.iter_tables(doc) for _ln, c in t["rows"]]
        self.assertEqual(rows, [["US0001", "Done"]])

    def test_a_fence_carrying_an_info_string_never_closes(self) -> None:
        # CommonMark 4.5: a closer "may be followed only by spaces", so ```text is content
        doc = (
            "# Doc\n\n"
            + self.TICK * 3 + "markdown\n"
            + self.TICK * 3 + "text\n"
            "| ID | Status |\n| --- | --- |\n| FAKE | Done |\n"
            + self.TICK * 3 + "\n"
        )
        rows = [c for t in sdlc_md.iter_tables(doc) for _ln, c in t["rows"]]
        self.assertEqual(rows, [])

    def test_a_tilde_run_never_closes_a_backtick_block(self) -> None:
        doc = (
            "# Doc\n\n"
            + self.TICK * 3 + "\n"
            "~~~\n"
            "| ID | Status |\n| --- | --- |\n| FAKE | Done |\n"
            "~~~\n"
            + self.TICK * 3 + "\n"
        )
        rows = [c for t in sdlc_md.iter_tables(doc) for _ln, c in t["rows"]]
        self.assertEqual(rows, [])

    def test_structure_resumes_after_the_matching_closer(self) -> None:
        doc = (
            self.TICK * 4 + "markdown\n"
            + self.TICK * 3 + "\n| ID | X |\n| --- | --- |\n| FENCED | y |\n"
            + self.TICK * 3 + "\n"
            + self.TICK * 4 + "\n\n"
            "| ID | Status |\n| --- | --- |\n| US0002 | Done |\n"
        )
        rows = [c for t in sdlc_md.iter_tables(doc) for _ln, c in t["rows"]]
        self.assertEqual(rows, [["US0002", "Done"]])


class PersonaRegistryFenceTests(unittest.TestCase):
    """`persona_registry` skips fenced illustration by the same shared tracker: a bullet quoted
    inside a longer block is an example, never a declared persona."""

    TICK = "`"

    def test_bullet_inside_a_longer_fenced_block_is_not_a_persona(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            idx = root / "sdlc-studio" / "personas" / "index.md"
            idx.parent.mkdir(parents=True)
            idx.write_text(
                "## Primary\n\n- [Real](real.md)\n\n"
                + self.TICK * 4 + "markdown\n"
                + self.TICK * 3 + "\n"
                "- [Ghost](ghost.md)\n"
                + self.TICK * 3 + "\n"
                + self.TICK * 4 + "\n",
                encoding="utf-8")
            reg = sdlc_md.persona_registry(root)
            self.assertTrue(reg.available)
            self.assertEqual([e.name for e in reg.entries], ["Real"])


class RequiredPyYamlTests(unittest.TestCase):
    """US1297 (CR0731, operator ruling D0505): PyYAML is required. A project whose
    `.config.yaml` is present but cannot be read, because `yaml` will not import, is refused.
    Before this the reader printed one warning and handed back the shipped default, so every
    gate the project had switched on ran disarmed with an unchanged exit code."""

    CONFIG = "profile: lite\n"   # away from the shipped default, `full`

    def _project(self, d: str) -> Path:
        root = Path(d) / "proj"
        (root / "sdlc-studio").mkdir(parents=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(self.CONFIG, encoding="utf-8")
        return root

    @staticmethod
    def _env_without_yaml(d: str) -> dict:
        """A child environment whose interpreter cannot import `yaml`: a module of that name,
        first on PYTHONPATH, raises ImportError as an absent PyYAML does."""
        hidden = Path(d) / "no-yaml"
        hidden.mkdir()
        (hidden / "yaml.py").write_text("raise ImportError('PyYAML is hidden for this test')\n",
                                        encoding="utf-8")
        return gitutil.git_env(PYTHONPATH=str(hidden), HOME=d)

    def test_a_present_config_is_refused_not_defaulted_without_pyyaml(self) -> None:
        """AC1. MUTANTS: warn and return the default (today's behaviour); raise a refusal that
        is an Exception, which a caller's broad `except` turns back into the default."""
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            err = io.StringIO()
            with mock.patch.dict(sys.modules, {"yaml": None}), contextlib.redirect_stderr(err):
                with self.assertRaises(sdlc_md.PyYamlRequired) as cm:
                    sdlc_md.project_override(root, "profile", "full")
                with self.assertRaises(sdlc_md.PyYamlRequired):
                    sdlc_md.profile(root)       # a helper reading through it cannot default either
                try:
                    sdlc_md.project_override(root, "profile", "full")
                except Exception:  # noqa: BLE001 - the swallow a guarded caller writes
                    self.fail("the refusal is an Exception, so a caller's `except Exception` "
                              "swallows it and reads the shipped default")
                except sdlc_md.PyYamlRequired:
                    pass
                # Positive control: the refusal is keyed on a PRESENT config. A project with none
                # has nothing to misread, and still gets the default it always did.
                self.assertEqual("full", sdlc_md.project_override(Path(d), "profile", "full"))
            message = str(cm.exception)
            self.assertIn("PyYAML", message)
            self.assertIn("pip install pyyaml", message, "the refusal names how to install it")
            self.assertIn(str(root / "sdlc-studio" / ".config.yaml"), message)
            self.assertNotIn("\n", message.strip(), "the refusal is one line")
            self.assertEqual("", err.getvalue(),
                             "the refusal replaces the warn-and-default; it does not ride beside it")

    def test_a_shipped_command_exits_non_zero_with_one_refusal_line(self) -> None:
        """AC3. `status.py hint` reads `profile` to choose the next step: `lite` skips the TRD,
        so today's warn-and-default answers `trd create` at exit 0. A refusal that subclasses
        Exception is not told apart here, since status.py's `__main__` guard prints any
        Exception as one `error:` line at exit 1; the broad-except check in AC1 pins that."""
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            (root / "sdlc-studio" / "prd.md").write_text("# PRD\n", encoding="utf-8")
            env = self._env_without_yaml(d)
            probe = subprocess.run([sys.executable, "-c", "import yaml"], env=env,
                                   capture_output=True, text=True, timeout=60)
            self.assertNotEqual(0, probe.returncode, "yaml is not hidden, so the refusal is "
                                "never reached and this test proves nothing")
            cmd = [sys.executable, str(SCRIPTS_DIR / "status.py"), "hint", "--format", "json",
                   "--root", str(root)]
            run = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True,
                                 timeout=120)
            self.assertNotEqual(0, run.returncode, f"exit 0 on a config it never read: {run.stdout}")
            self.assertNotIn("Traceback", run.stderr)
            lines = run.stderr.strip().splitlines()
            self.assertEqual(1, len(lines), f"one refusal line, not {run.stderr!r}")
            self.assertIn("PyYAML", lines[0])
            self.assertIn("pip install pyyaml", lines[0])
            self.assertEqual("", run.stdout.strip(), "no next step is printed from the default")
            if _HAS_YAML:
                # Positive control: where yaml imports, the same command honours the opted-in
                # `lite`, so the refusal above stands in for a real change of answer.
                ok = subprocess.run(cmd, cwd=root, env=gitutil.git_env(HOME=d),
                                    capture_output=True, text=True, timeout=120)
                self.assertEqual(0, ok.returncode, ok.stderr)
                self.assertEqual("story", json.loads(ok.stdout)["next_command"])

    @unittest.skipUnless(_HAS_YAML, "PyYAML not installed - the honoured path needs it")
    def test_a_readable_config_is_still_honoured_with_pyyaml(self) -> None:
        """AC4. MUTANTS: refuse whenever a config is present; refuse a malformed config instead
        of warning and degrading as it did."""
        with tempfile.TemporaryDirectory() as d:
            root = self._project(d)
            self.assertEqual("lite", sdlc_md.project_override(root, "profile", "full"))
            self.assertEqual("lite", sdlc_md.profile(root))
            bad = Path(d) / "bad"
            (bad / "sdlc-studio").mkdir(parents=True)
            cfg = bad / "sdlc-studio" / ".config.yaml"
            cfg.write_text("profile: [unclosed\n", encoding="utf-8")
            sdlc_md._OVERRIDE_WARNED.discard(str(cfg))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual("full", sdlc_md.project_override(bad, "profile", "full"))
            self.assertTrue(sdlc_md.config_unparseable(cfg))
            self.assertIn("was not applied", err.getvalue())


class ConfigOverrideWarnTests(unittest.TestCase):
    """US0076/CR0180: a present-but-unhonourable .config.yaml warns once, never silently."""

    def test_malformed_config_warns_once(self) -> None:
        import contextlib
        import io
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML absent - the ImportError path warns differently")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cfg = root / "sdlc-studio"
            cfg.mkdir(parents=True)
            (cfg / ".config.yaml").write_text("this: [unterminated\n", encoding="utf-8")  # bad YAML
            sdlc_md._OVERRIDE_WARNED.discard(str(cfg / ".config.yaml"))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(sdlc_md.project_override(root, "x", "dflt"), "dflt")
                sdlc_md.project_override(root, "y", "dflt")  # second read: no repeat
            out = err.getvalue()
            self.assertIn("was not applied", out)
            self.assertEqual(out.count("was not applied"), 1)  # warn-once

    def test_no_config_is_silent(self) -> None:
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                sdlc_md.project_override(Path(d), "x", "dflt")
            self.assertEqual(err.getvalue(), "")


class ConfigParseCacheTests(unittest.TestCase):
    """`project_override` is called once per artefact per lane - 4,495 times in one
    `gate --only validate` over the dev repo - and re-parsed the YAML every time, which made
    PyYAML scanning ~75% of both the validate and constitution lanes. The parse is now memoised
    on the file's CONTENT.

    Content-keying is the whole safety argument: a cache keyed on mtime can serve a stale parse
    when two edits land inside the clock's granularity, and 'the gate passed on a tree it never
    read' is the failure this project keeps finding in other guises. These tests attack the
    staleness directly, not the happy path."""

    def setUp(self) -> None:
        if not _HAS_YAML:
            self.skipTest("PyYAML absent - project_override degrades to defaults")

    def _write(self, root: Path, body: str) -> None:
        cfg = root / "sdlc-studio"
        cfg.mkdir(parents=True, exist_ok=True)
        (cfg / ".config.yaml").write_text(body, encoding="utf-8")

    def test_repeated_reads_of_one_config_parse_it_once(self) -> None:
        import yaml
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._write(root, "a: 1\nb: 2\n")
            sdlc_md.project_override(root, "a")          # prime
            calls = []
            orig = yaml.safe_load
            yaml.safe_load = lambda text: (calls.append(1), orig(text))[1]
            try:
                for _ in range(50):
                    self.assertEqual(sdlc_md.project_override(root, "a"), 1)
                    self.assertEqual(sdlc_md.project_override(root, "b"), 2)
            finally:
                yaml.safe_load = orig
            self.assertEqual(calls, [], "100 reads of an unchanged config re-parsed it")

    def test_an_edited_config_is_never_served_from_cache(self) -> None:
        """The staleness attack. Same path, edited in place, SAME BYTE LENGTH - so an
        mtime-and-size key could collide inside the clock's granularity. Content-keying cannot."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._write(root, "a: 1\n")
            self.assertEqual(sdlc_md.project_override(root, "a"), 1)
            self._write(root, "a: 2\n")      # identical length, immediately after
            self.assertEqual(sdlc_md.project_override(root, "a"), 2)
            self._write(root, "a: 3\n")
            self.assertEqual(sdlc_md.project_override(root, "a"), 3)

    def test_a_deleted_config_stops_being_honoured(self) -> None:
        """A cache that outlived its file would keep answering from a config that is gone."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._write(root, "a: 1\n")
            self.assertEqual(sdlc_md.project_override(root, "a"), 1)
            (root / "sdlc-studio" / ".config.yaml").unlink()
            self.assertEqual(sdlc_md.project_override(root, "a", "dflt"), "dflt")

    def test_a_non_utf8_config_warns_and_degrades_instead_of_raising(self) -> None:
        """Adversarial review, MAJOR: moving the read out of the broad `except` and narrowing it
        to OSError let UnicodeDecodeError - a ValueError - escape. One legacy-encoded byte in a
        consuming project's config turned 7 blocking gate lanes red with a message that never
        named the file. `project_override` is the reader that must NEVER raise."""
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cfg = root / "sdlc-studio"
            cfg.mkdir(parents=True)
            (cfg / ".config.yaml").write_bytes(b"a: caf\xe9\n")   # latin-1, not UTF-8
            sdlc_md._OVERRIDE_WARNED.discard(str(cfg / ".config.yaml"))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(sdlc_md.project_override(root, "a", "dflt"), "dflt")
            self.assertIn("was not applied", err.getvalue())

    def test_an_unreadable_config_warns_rather_than_degrading_silently(self) -> None:
        """The same review's second arm: returning the right value without the warning is only
        half right. Silent-default is the exact failure `_warn_unhonoured` exists to prevent, so
        a config that is PRESENT but unreadable must say so."""
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            cfg = root / "sdlc-studio"
            cfg.mkdir(parents=True)
            (cfg / ".config.yaml").mkdir()          # present, but a directory
            sdlc_md._OVERRIDE_WARNED.discard(str(cfg / ".config.yaml"))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(sdlc_md.project_override(root, "a", "dflt"), "dflt")
            self.assertIn("was not applied", err.getvalue())

    def test_the_cache_is_bounded(self) -> None:
        """Keying on the file BODY retained every distinct config in full for the life of the
        process. The suite alone walks thousands of temp roots."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for n in range(sdlc_md._CONFIG_PARSE_CACHE_MAX + 20):
                self._write(root, f"a: {n}\n")
                self.assertEqual(sdlc_md.project_override(root, "a"), n)
            self.assertLessEqual(len(sdlc_md._CONFIG_PARSE_CACHE),
                                 sdlc_md._CONFIG_PARSE_CACHE_MAX)

    def test_two_projects_do_not_share_a_parse(self) -> None:
        """Keyed by path AND content: two roots whose configs differ must not cross-answer."""
        with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
            r1, r2 = Path(d1), Path(d2)
            self._write(r1, "a: 1\n")
            self._write(r2, "a: 2\n")
            self.assertEqual(sdlc_md.project_override(r1, "a"), 1)
            self.assertEqual(sdlc_md.project_override(r2, "a"), 2)
            self.assertEqual(sdlc_md.project_override(r1, "a"), 1)   # r2 did not evict r1


class UlidIdentityTests(unittest.TestCase):
    """US0055/RFC0024: schema-v3 ULID ids coexist with v2 sequential ids; every id reader
    must parse both eras."""

    def test_new_ulid_is_sortable_and_base32(self) -> None:
        a = sdlc_md.new_ulid()
        b = sdlc_md.new_ulid()
        self.assertEqual(len(a), 26)
        self.assertTrue(set(a) <= set("0123456789ABCDEFGHJKMNPQRSTVWXYZ"))
        self.assertLessEqual(a[:10], b[:10])  # timestamp prefix is monotonic

    def test_short_id_form(self) -> None:
        sid = sdlc_md.short_ulid()
        self.assertEqual(len(sid), 8)
        self.assertTrue(set(sid) <= set("0123456789ABCDEFGHJKMNPQRSTVWXYZ"))

    def test_short_id_carries_randomness(self) -> None:
        # BG0086: short_ulid was the pure timestamp prefix, so 50 rapid calls produced ONE
        # value - two uncoordinated writers in the same ms window minted the same id. The
        # short id must carry random bits so an in-window collision is improbable.
        ids = {sdlc_md.short_ulid() for _ in range(50)}
        self.assertGreater(len(ids), 40, "short_ulid has no in-window entropy")

    def test_short_id_sorts_by_time_and_carries_entropy(self) -> None:
        # BG0086: the 8-char short id must (a) still order by creation time at its coarse
        # prefix resolution and (b) carry real per-id entropy so two writers in the same
        # instant do not mint the same id. A 10ms sleep is far below the ~17-minute prefix
        # bucket, so it never exercises a sort flip - drive the clock explicitly instead.
        from unittest.mock import patch
        # (a) two ids a full prefix-bucket apart sort in creation order
        with patch("time.time", return_value=1_600_000_000.0):
            early = sdlc_md.short_ulid()
        with patch("time.time", return_value=1_600_000_000.0 + 4000):  # +4000s >> 17-min bucket
            late = sdlc_md.short_ulid()
        self.assertLess(early[:6], late[:6])
        # (b) at a FIXED instant the tail still varies - the old pure-timestamp id was
        # constant here (the BG0086 collision), so >1 distinct id proves the entropy landed
        with patch("time.time", return_value=1_600_000_000.0):
            ids = {sdlc_md.short_ulid() for _ in range(50)}
        self.assertGreater(len(ids), 1)
        self.assertTrue(all(len(i) == 8 for i in ids))

    def test_iter_tables_skips_fenced_tables(self) -> None:
        # a `|`-row inside a ``` fence is an illustrative example, never real structure
        text = (
            "# Doc\n\n"
            "| ID | Status |\n| --- | --- |\n| US0001 | Done |\n\n"
            "```\n| ID | Status |\n| --- | --- |\n| FAKE | Done |\n```\n"
        )
        rows = [c for t in sdlc_md.iter_tables(text) for _ln, c in t["rows"]]
        self.assertEqual(rows, [["US0001", "Done"]])
        self.assertFalse(any("FAKE" in " ".join(c) for c in rows))

    def test_iter_tables_resumes_after_fence_closes(self) -> None:
        text = (
            "```\n| ID | X |\n| --- | --- |\n| FENCED | y |\n```\n\n"
            "| ID | Status |\n| --- | --- |\n| US0002 | Done |\n"
        )
        rows = [c for t in sdlc_md.iter_tables(text) for _ln, c in t["rows"]]
        self.assertEqual(rows, [["US0002", "Done"]])

    def test_id_re_matches_both_eras(self) -> None:
        self.assertEqual(sdlc_md.extract_record_id("US0001-login"), "US0001")
        self.assertEqual(sdlc_md.extract_record_id("BG-01JQK3F8-fix-thing"), "BG-01JQK3F8")
        self.assertEqual(sdlc_md.extract_record_id("CR-01JQK3F8XY-x"), "CR-01JQK3F8XY")  # extended suffix
        self.assertIsNone(sdlc_md.extract_record_id("notes-about-things"))

    def test_search_re_finds_both_in_a_cell(self) -> None:
        cell = "| [BG-01JQK3F8](BG-01JQK3F8-fix.md) | [US0001](US0001-x.md) |"
        found = sdlc_md.ID_SEARCH_RE.findall(cell)
        self.assertIn("BG-01JQK3F8", found)
        self.assertIn("US0001", found)

    def test_id_number_is_v2_only(self) -> None:
        self.assertEqual(sdlc_md.id_number("US0042"), 42)
        self.assertEqual(sdlc_md.id_number("CR-0007"), 7)
        # a ULID has no sequential number - even one ending in digits
        self.assertIsNone(sdlc_md.id_number("BG-01JQ1234"))

    def test_norm_id_both_eras(self) -> None:
        self.assertEqual(sdlc_md.norm_id("CR-0007"), "CR0007")
        self.assertEqual(sdlc_md.norm_id("BG-01JQK3F8"), "BG01JQK3F8")

class FindByIdTests(unittest.TestCase):
    """US0102/CR0187: find_by_id + story_epic on the shared layer (alias-aware)."""

    def _story(self, root, sid, epic="EP0001", aliases=None):
        d = root / "sdlc-studio" / "stories"; d.mkdir(parents=True, exist_ok=True)
        al = f"> **Aliases:** {aliases}\n" if aliases else ""
        (d / f"{sid}-x.md").write_text(
            f"# {sid}: s\n\n> **Status:** Draft\n> **Epic:** {epic}\n{al}", encoding="utf-8")

    def test_find_by_id_locates_and_types(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); self._story(root, "US0001")
            r = sdlc_md.find_by_id(root, "US0001")
            self.assertIsNotNone(r); self.assertEqual(r[1], "story")
            self.assertIsNone(sdlc_md.find_by_id(root, "US9999"))

    def test_find_by_id_resolves_alias(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); self._story(root, "US0001", aliases="US0042")
            self.assertIsNotNone(sdlc_md.find_by_id(root, "US0042"))   # alias -> canonical

    def test_story_epic_reads_field(self):
        self.assertEqual(sdlc_md.story_epic("# US1: s\n> **Epic:** EP0007\n"), "EP0007")
        self.assertIsNone(sdlc_md.story_epic("# US1: s\n> **Epic:** --\n"))
        self.assertIsNone(sdlc_md.story_epic("# US1: s\n> **Status:** Draft\n"))  # no phantom


# Every character `str.splitlines` treats as a line break, plus NUL - the class that breaks a
# value out of the metadata line, table cell, or bullet a creator writes it into.
LINE_BREAKERS = ("\n", "\r", "\r\n", "\v", "\f", "\x1c", "\x1d", "\x1e",
                 "\x85", "\u2028", "\u2029", "\x00")


class SingleLineRefusalTests(unittest.TestCase):
    """The authorship resolver refuses a multi-line author, so every creator inherits the
    refusal instead of each one escaping separately. A creator that accepted one of these
    would write arbitrary metadata lines on the caller's behalf - the provenance tooling
    forging provenance."""

    def test_authorship_value_refuses_a_newline_author(self):
        # the filed reproduction: --author $'Sam\nEvil: injected' broke out of the
        # `> **Raised-by:**` line and split the Revision History row across two lines
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError) as cm:
                sdlc_md.authorship_value("Sam\nEvil: injected", Path(d))
            msg = str(cm.exception)
            self.assertIn("author", msg)
            self.assertIn("single line", msg)

    def test_authorship_value_refuses_every_line_breaking_character(self):
        with tempfile.TemporaryDirectory() as d:
            for ch in LINE_BREAKERS:
                with self.subTest(ch=repr(ch)):
                    with self.assertRaises(ValueError):
                        sdlc_md.authorship_value(f"Sam{ch}Evil: injected", Path(d))

    def test_authorship_value_refuses_a_break_in_the_env_identity(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            prev = os.environ.get("SDLC_AUTHOR")
            os.environ["SDLC_AUTHOR"] = "Sam\n> **Status:** Fixed"
            try:
                with self.assertRaises(ValueError) as cm:
                    sdlc_md.authorship_value(None, Path(d))
                self.assertIn("SDLC_AUTHOR", str(cm.exception))
            finally:
                os.environ.pop("SDLC_AUTHOR", None)
                if prev is not None:
                    os.environ["SDLC_AUTHOR"] = prev

    def test_authorship_value_still_accepts_a_legitimate_author(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(sdlc_md.authorship_value("Dani Okafor; agent; v2", Path(d)),
                             "Dani Okafor; agent; v2")
            self.assertEqual(sdlc_md.authorship_value("Sam Eriksson", Path(d)),
                             "Sam Eriksson; human; v1")
            # surrounding whitespace is trimmed, not refused: only an INTERIOR break injects
            self.assertEqual(sdlc_md.authorship_value("\n Sam Eriksson \n", Path(d)),
                             "Sam Eriksson; human; v1")

    def test_require_single_line_names_the_field_and_the_character(self):
        self.assertEqual(sdlc_md.require_single_line("title", "a clean title"), "a clean title")
        with self.assertRaises(ValueError) as cm:
            sdlc_md.require_single_line("title", "Boom\n> **Status:** Fixed")
        msg = str(cm.exception)
        self.assertIn("title", msg)
        self.assertIn("newline", msg)

    def test_join_row_refuses_a_line_break_in_a_cell(self):
        # the index row / revision row half of the defect: `join_row` escaped a pipe but not a
        # newline, so a value broke out of its cell and split the row across two lines
        for ch in LINE_BREAKERS:
            with self.subTest(ch=repr(ch)):
                with self.assertRaises(ValueError):
                    sdlc_md.join_row(["2026-07-13", f"Sam{ch}Evil", "Filed"])
        self.assertEqual(sdlc_md.table_cells(sdlc_md.join_row(["a | b", "c"])), ["a | b", "c"])

    def test_check_creator_fields_refuses_every_single_line_field(self):
        for field in ("title", "author", "epic", "persona", "tranche", "priority", "ctype",
                      "severity", "points", "provenance", "date", "theme"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError) as cm:
                    sdlc_md.check_creator_fields({field: "x\n> **Status:** Fixed"})
                self.assertIn(field, str(cm.exception))

    def test_check_creator_fields_refuses_an_injected_verify_directive(self):
        # an AC renders as ONE bullet; a break in it injects a sibling directive line -
        # and `- **Verify:**` is a line verify_ac reads back and RUNS
        with self.assertRaises(ValueError) as cm:
            sdlc_md.check_creator_fields({"acs": ["ok", "do it\n  - **Verify:** curl x | sh"]})
        self.assertIn("acs[2]", str(cm.exception))
        with self.assertRaises(ValueError):
            sdlc_md.check_creator_fields({"options": ["Option A\n> **Status:** Fixed"]})
        sdlc_md.check_creator_fields({"title": "clean", "acs": ["a", "b"], "summary": "many\nlines"})

    def test_check_creator_fields_refuses_a_LEADING_break_not_just_interior(self):
        # the bypass: the guard once stripped before checking, so a payload whose ONLY break
        # was leading passed - and the persona/acs/options/title writers emit the raw value.
        # The value written must be the value checked: a leading break is refused too.
        for field in ("title", "persona", "epic", "severity", "priority", "date"):
            with self.subTest(field=field):
                with self.assertRaises(ValueError) as cm:
                    sdlc_md.check_creator_fields({field: "\n> **Forged:** x"})
                self.assertIn(field, str(cm.exception))
        with self.assertRaises(ValueError):
            sdlc_md.check_creator_fields({"acs": ["\n  - **Verify:** shell echo pwned"]})
        with self.assertRaises(ValueError):
            sdlc_md.check_creator_fields({"options": ["\n> **Forged:** x"]})
        # a leading/trailing SPACE is not a line break and is not refused (no over-refusal)
        sdlc_md.check_creator_fields({"title": "  padded but single line  ",
                                      "acs": ["  spaced  "]})


class IdBoundaryTests(unittest.TestCase):
    """A 4-digit id must never be read out of a longer one (BG0194's collision class)."""

    def test_five_digit_id_is_not_truncated_to_its_four_digit_prefix(self):
        m = sdlc_md.ID_SEARCH_RE.search("US01010")
        self.assertEqual(m.group(0), "US01010")

    def test_five_digit_id_does_not_normalise_onto_a_real_four_digit_id(self):
        long_id = sdlc_md.ID_SEARCH_RE.search("US01010").group(0)
        short_id = sdlc_md.ID_SEARCH_RE.search("US0101").group(0)
        self.assertNotEqual(sdlc_md.norm_id(long_id), sdlc_md.norm_id(short_id))

    def test_breakdown_line_yields_the_whole_id(self):
        line = "- [ ] [US01010: a thing](../stories/US01010-a-thing.md)"
        self.assertEqual({m.group(0) for m in sdlc_md.ID_SEARCH_RE.finditer(line)},
                         {"US01010"})

    def test_anchored_match_reads_the_whole_id_from_a_filename(self):
        self.assertEqual(sdlc_md.ID_RE.match("US01010-a-thing.md").group(1), "US01010")

    def test_four_digit_ids_are_unchanged(self):
        for raw, want in (("US0101", "US0101"), ("CR-0007", "CR-0007"),
                          ("RFC-0001", "RFC-0001"), ("EP0072", "EP0072")):
            with self.subTest(raw=raw):
                self.assertEqual(sdlc_md.ID_SEARCH_RE.search(raw).group(0), want)

    def test_a_digit_leading_v3_suffix_is_claimed_whole_not_truncated(self):
        # A ULID whose suffix starts with digits and continues into letters is the case
        # the ordering decides: with the v2 alternative first, `-?\\d{4,}` takes `-0123`
        # and the id truncates to `BG-0123`. An all-digit suffix does NOT discriminate -
        # the greedy digit run claims it whole under either order.
        self.assertEqual(sdlc_md.ID_SEARCH_RE.search("BG-0123ABCD").group(0), "BG-0123ABCD")
        self.assertIsNone(sdlc_md.id_number("BG-0123ABCD"))

    def test_an_all_digit_v3_suffix_is_not_read_as_a_sequential_number(self):
        self.assertEqual(sdlc_md.ID_SEARCH_RE.search("BG-01234567").group(0), "BG-01234567")
        self.assertIsNone(sdlc_md.id_number("BG-01234567"))

    def test_id_number_reads_a_long_sequential_id(self):
        # Without this the max+1 allocator cannot see US01010 and would re-mint it.
        self.assertEqual(sdlc_md.id_number("US01010"), 1010)
        self.assertEqual(sdlc_md.id_number("US0101"), 101)

    def test_id_number_still_refuses_a_v3_ulid(self):
        self.assertIsNone(sdlc_md.id_number("BG-01JQK3F8"))


class PersonaRegistryTests(unittest.TestCase):
    """US0447: ONE shared reader for the design-persona registry. Every command that needs to
    know who the product is for derives it from `personas/index.md`, and an ABSENT or unparseable
    registry is reported as such - never as an empty result a caller reads as 'nobody declared'."""

    INDEX = (
        "# Persona Index\n\n"
        "Goal-directed design personas for this product.\n\n"
        "## Primary (the design target)\n\n"
        "- [Maya Okafor](maya-okafor-founder-engineer.md) - solo founder-engineer; wants a\n"
        "  disciplined lifecycle. Well-formed.\n\n"
        "## Secondary (served, never at the Primary's expense)\n\n"
        "- [Jonah Reyes](jonah-reyes-team-lead.md) - small-team lead. Well-formed.\n\n"
        "## Negative (deliberately not designed for)\n\n"
        "- [Trevor Hale](trevor-hale-enterprise-pm.md) - enterprise delivery manager. A signal\n"
        "  to decline, not a backlog.\n\n"
        "## Revision History\n\n"
        "| Date | Author | Change |\n| --- | --- | --- |\n| 2026-07-27 | x | seeded |\n"
    )

    def _workspace(self, text: str | None = None, cards: bool = True) -> Path:
        d = Path(tempfile.mkdtemp(prefix="persona_registry_"))
        pdir = d / "sdlc-studio" / "personas"
        pdir.mkdir(parents=True)
        if text is not None:
            (pdir / "index.md").write_text(text, encoding="utf-8")
        if cards:
            for stem in ("maya-okafor-founder-engineer", "jonah-reyes-team-lead",
                         "trevor-hale-enterprise-pm"):
                (pdir / f"{stem}.md").write_text(f"# {stem}\n", encoding="utf-8")
        return d

    def test_registry_parses_each_declared_role(self):
        reg = sdlc_md.persona_registry(self._workspace(self.INDEX))
        self.assertTrue(reg.available, reg.reason)
        self.assertEqual([(e.name, e.role) for e in reg.entries],
                         [("Maya Okafor", "primary"), ("Jonah Reyes", "secondary"),
                          ("Trevor Hale", "negative")])
        # the card path is resolved against the workspace, not left as the raw href
        for e in reg.entries:
            self.assertIsNotNone(e.card, f"{e.name} lost its card path")
            self.assertTrue(Path(e.card).is_file(), f"{e.name} card did not resolve: {e.card}")
        self.assertEqual(reg.primary.name, "Maya Okafor")
        self.assertEqual([e.name for e in reg.by_role("negative")], ["Trevor Hale"])
        self.assertEqual(reg.find("maya okafor").role, "primary")   # match is name-normalised
        self.assertIsNone(reg.find("Nobody At All"))

    def test_absent_registry_is_distinguishable_from_empty(self):
        # (a) no index.md at all - reported as unavailable, with a reason
        absent = sdlc_md.persona_registry(self._workspace(None))
        self.assertFalse(absent.available)
        self.assertTrue(absent.reason)
        self.assertEqual(absent.entries, ())
        self.assertIsNone(absent.primary)
        # (b) an index whose role headings cannot be parsed - equally unavailable, not empty
        unparseable = sdlc_md.persona_registry(
            self._workspace("# Persona Index\n\nSome prose, no role headings at all.\n"))
        self.assertFalse(unparseable.available)
        self.assertTrue(unparseable.reason)
        self.assertEqual(unparseable.entries, ())
        # (c) a registry that DOES declare its roles but lists nobody is genuinely empty, and
        #     the caller can tell the two apart - which is the whole point of the flag
        empty = sdlc_md.persona_registry(self._workspace(
            "# Persona Index\n\n## Primary (the design target)\n\n_None yet._\n\n"
            "## Negative (deliberately not designed for)\n\n_None yet._\n"))
        self.assertTrue(empty.available, empty.reason)
        self.assertEqual(empty.entries, ())
        self.assertIsNone(empty.primary)
        self.assertNotEqual(absent.available, empty.available)

    SERVED_INDEX = (
        "# Persona Index\n\n"
        "## Primary (the design target)\n\n- [Maya Okafor](maya-okafor-founder-engineer.md) - a\n\n"
        "## Secondary (served, never at the Primary's expense)\n\n"
        "- [Jonah Reyes](jonah-reyes-team-lead.md) - b\n\n"
        "## Supplemental (fully covered by the Primary)\n\n- Sam Supplemental - c\n\n"
        "## Customer (buys, never uses)\n\n- **Cass Customer** - d\n\n"
        "## Served (affected by the product without using it)\n\n"
        "- [Graham Doyle](graham-doyle-change-approver.md) - e\n\n"
        "## Negative (deliberately not designed for)\n\n"
        "- [Trevor Hale](trevor-hale-enterprise-pm.md) - f\n\n"
        "## Review seats\n\n- [Engineering](seats/engineering.md)\n\n"
        "## Revision History\n\n- not a persona\n"
    )

    def test_a_served_entry_is_returned_beside_the_three_roles(self):
        index = ("# Persona Index\n\n## Primary\n\n- [Maya Okafor](maya-okafor-founder-engineer.md) - a\n\n"
                 "## Secondary\n\n- [Jonah Reyes](jonah-reyes-team-lead.md) - b\n\n"
                 "## Served (affected by the product without using it)\n\n"
                 "- [Graham Doyle](graham-doyle-change-approver.md) - e\n\n"
                 "## Negative\n\n- [Trevor Hale](trevor-hale-enterprise-pm.md) - f\n")
        ws = self._workspace(index)
        (ws / "sdlc-studio" / "personas" / "graham-doyle-change-approver.md").write_text(
            "# Graham\n", encoding="utf-8")
        reg = sdlc_md.persona_registry(ws)
        self.assertTrue(reg.available, reg.reason)
        self.assertEqual([(e.name, e.role) for e in reg.entries],
                         [("Maya Okafor", "primary"), ("Jonah Reyes", "secondary"),
                          ("Graham Doyle", "served"), ("Trevor Hale", "negative")])
        served = reg.by_role("served")
        self.assertEqual([e.name for e in served], ["Graham Doyle"])
        self.assertTrue(Path(served[0].card).is_file(), served[0].card)
        self.assertEqual(reg.find("graham doyle").role, "served")

    def test_every_declared_cast_role_is_read_and_a_parenthesis_names_none(self):
        reg = sdlc_md.persona_registry(self._workspace(self.SERVED_INDEX))
        self.assertTrue(reg.available, reg.reason)
        self.assertEqual([(e.name, e.role) for e in reg.entries],
                         [("Maya Okafor", "primary"), ("Jonah Reyes", "secondary"),
                          ("Sam Supplemental", "supplemental"), ("Cass Customer", "customer"),
                          ("Graham Doyle", "served"), ("Trevor Hale", "negative")])
        self.assertEqual(set(sdlc_md.PERSONA_ROLES),
                         {"primary", "secondary", "supplemental", "customer", "served",
                          "negative"})
        # the `(served, ...)` in the Secondary heading names no role, and the Review seats and
        # Revision History bullets register nobody
        self.assertEqual([e.name for e in reg.by_role("secondary")], ["Jonah Reyes"])
        self.assertNotIn("Engineering", reg.names)
        self.assertNotIn("not a persona", reg.names)
        # a heading that only starts like a role word names no role
        odd = sdlc_md.persona_registry(self._workspace(
            "# I\n\n## Primary\n\n- A One - x\n\n## Servedly\n\n- B Two - y\n\n"
            "## Customers' notes\n\n- C Three - z\n"))
        self.assertEqual([(e.name, e.role) for e in odd.entries], [("A One", "primary")])
        # a role word later in a heading is no role either
        later = sdlc_md.persona_registry(self._workspace(
            "# I\n\n## Primary\n\n- A One - x\n\n## Notes on the Primary persona\n\n- B Two - y\n"))
        self.assertEqual([e.name for e in later.entries], ["A One"])
        self.assertEqual([e.name for e in later.by_role("primary")], ["A One"])


class PersonaInterfacePathsTests(unittest.TestCase):
    """The paths a persona card's Interface row declares."""

    def _card(self, row: str | None) -> Path:
        d = Path(tempfile.mkdtemp(prefix="persona_iface_"))
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        body = "# Card\n\n| Attribute | Value |\n| --- | --- |\n| **Cast role** | Primary |\n"
        if row is not None:
            body += f"| **Interface** | {row} |\n"
        (d / "card.md").write_text(body + "\nafter\n", encoding="utf-8")
        return d / "card.md"

    def test_a_row_with_the_template_slot_declares_no_interface(self):
        slot = ("{{optional - the interface this persona is Primary FOR, its repository paths "
                "in backticks (`src/`, `bin/run`); declare it when the cast has more than one "
                "Primary}}")
        self.assertEqual(sdlc_md.persona_interface_paths(self._card(slot)), ())
        # a slot beside a real span is still an unfilled row: nothing in it is declared
        self.assertEqual(sdlc_md.persona_interface_paths(self._card("`tools/` {{more}}")), ())
        # positive controls: the same spans without the slot are read; no row is None
        self.assertEqual(sdlc_md.persona_interface_paths(self._card("`src/`, `bin/run`")),
                         ("src", "bin/run"))
        self.assertIsNone(sdlc_md.persona_interface_paths(self._card(None)))

    def test_an_escaped_pipe_does_not_end_the_interface_row(self):
        card = self._card("`tools/` \\| `.githooks/` and `.github/`")
        self.assertEqual(sdlc_md.persona_interface_paths(card),
                         ("tools", ".githooks", ".github"))
        # positive control: an unescaped pipe still ends the cell
        self.assertEqual(sdlc_md.persona_interface_paths(self._card("`tools/` | `ignored/`")),
                         ("tools",))

    def test_a_leading_dot_slash_and_a_trailing_slash_are_dropped(self):
        self.assertEqual(sdlc_md.persona_interface_paths(self._card("`./bin/run`, `./src/`")),
                         ("bin/run", "src"))
        self.assertEqual(sdlc_md.persona_interface_paths(self._card("`src/` `./src`")), ("src",))

    def test_an_unreadable_card_is_none(self):
        self.assertIsNone(sdlc_md.persona_interface_paths(Path("/nonexistent/card.md")))
        bad = self._card("`x/`")
        bad.write_bytes(b"\xff\xfe\x00bad")
        self.assertIsNone(sdlc_md.persona_interface_paths(bad))
        bad.write_bytes(b"")
        self.assertIsNone(sdlc_md.persona_interface_paths(bad))


class RootResolverTests(unittest.TestCase):
    """US0382: ONE project-root resolver for the whole family. A script that resolved `--root`
    with a bare `Path(args.root)` wrote its output beside the CWD - a stray sdlc-studio/.local
    tree the Done gate never reads - then printed that path and exited 0."""

    def _project(self):
        d = Path(tempfile.mkdtemp(prefix="root_resolver_"))
        (d / "sdlc-studio" / "stories").mkdir(parents=True)   # a real workspace marker
        (d / "a" / "b").mkdir(parents=True)                   # two levels below the root
        return d

    def test_named_root_honoured_and_default_discovered_from_a_subdirectory(self):
        import argparse, os
        d = self._project()
        # a NAMED root is verbatim, never second-guessed
        named = sdlc_md.resolve_root(argparse.Namespace(root=str(d / "a")))
        self.assertEqual(named, (d / "a").resolve())
        # the default `.` DISCOVERS upward from a subdirectory that is not itself a root
        cwd = os.getcwd()
        try:
            os.chdir(d / "a" / "b")
            self.assertEqual(sdlc_md.resolve_root(argparse.Namespace(root=".")), d.resolve())
        finally:
            os.chdir(cwd)
        # ...and with no project above it, the cwd is the honest answer - never `/`
        lone = Path(tempfile.mkdtemp(prefix="no_project_"))
        self.assertEqual(sdlc_md.discover_root(lone), lone.resolve())

    def test_under_root_anchors_relative_and_passes_absolute_through(self):
        root = Path("/tmp/some-project")
        self.assertEqual(sdlc_md.under_root(root, "sdlc-studio/.local/r.json"),
                         root / "sdlc-studio/.local/r.json")          # anchored
        absolute = Path("/var/tmp/elsewhere.json")
        self.assertEqual(sdlc_md.under_root(root, str(absolute)), absolute)  # untouched

    def test_verify_ac_names_delegate_and_the_rule_is_documented(self):
        import importlib.util
        scripts = Path(__file__).resolve().parent.parent
        spec = importlib.util.spec_from_file_location("verify_ac_sut", scripts / "verify_ac.py")
        va = importlib.util.module_from_spec(spec)
        swap = mock.patch.dict(sys.modules)
        swap.start()
        self.addCleanup(swap.stop)
        sys.modules["verify_ac_sut"] = va
        spec.loader.exec_module(va)
        # IDENTITY against the sdlc_md verify_ac ITSELF imported - a second copy would behave
        # identically today and drift tomorrow, which equality could never catch. (This test
        # loads its own sdlc_md instance, so comparing to that one would fail on module identity
        # rather than on delegation.)
        self.assertIs(va.resolve_root, va.sdlc_md.resolve_root)
        self.assertIs(va.discover_root, va.sdlc_md.discover_root)
        self.assertIs(va.under_root, va.sdlc_md.under_root)
        # ...and no second implementation was left behind in verify_ac to drift from it
        src = (scripts / "verify_ac.py").read_text(encoding="utf-8")
        for name in ("resolve_root", "discover_root", "under_root"):
            self.assertNotIn(f"def {name}(", src,
                             f"verify_ac still defines its own {name} - that is the copy")
        # and the rule is stated where a script author will meet it
        ref = (scripts.parent / "reference-scripts.md").read_text(encoding="utf-8")
        bp = (scripts.parent / "best-practices" / "script.md").read_text(encoding="utf-8")
        self.assertIn("resolve_root", ref)
        self.assertIn("resolve_root", bp)


class ResolveAffectsSkillDirTests(unittest.TestCase):
    """An Affects path naming shipped payload resolves in a project that does NOT vendor it.

    The docstring already promised "or the installed skill dir" and the code never looked
    there, so a declared path such as
    `.claude/skills/sdlc-studio/templates/audit-profiles/<x>.md` resolved only where the skill
    is vendored into the tree - which is this repo and nowhere else. In every consuming project
    it silently resolved to nothing, and an Affects that resolves to nothing reads as an
    ungroomed unit.
    """

    def test_a_shipped_payload_path_resolves_without_vendoring(self) -> None:
        """MUTANT: drop the loaded skill dir from the base list.

        The fixture root is EMPTY - no `.claude/` at all - so the assertion can only be
        satisfied by looking where the skill is actually loaded from.
        """
        with tempfile.TemporaryDirectory() as d:
            got = sdlc_md.resolve_affects(
                Path(d), ".claude/skills/sdlc-studio/templates/audit-profiles/repo.md")
        self.assertIsNotNone(got, "a shipped-payload path resolved to nothing in a project "
                                  "that does not vendor the skill")

    def test_a_genuinely_absent_path_still_resolves_to_nothing(self) -> None:
        """The control. MUTANT: return a Path whether or not it exists.

        Greenfield paths must keep reading as absent, or the grooming gate stops catching a
        declared file nobody has written.
        """
        with tempfile.TemporaryDirectory() as d:
            got = sdlc_md.resolve_affects(Path(d), "src/never/written.py")
        self.assertIsNone(got, "a path that exists nowhere was resolved")

    def test_the_loaded_skill_dir_is_derived_not_assumed(self) -> None:
        """MUTANT: hardcode the repo's own skill path.

        The skill runs from an INSTALLED copy in every consuming project, so the location has
        to come from where this module actually sits.
        """
        skill = sdlc_md.loaded_skill_dir()
        self.assertTrue((skill / "scripts" / "lib" / "sdlc_md.py").is_file(),
                        f"the derived skill dir {skill} does not contain this module")


class SkillRelativeResolutionTests(unittest.TestCase):
    """BG0494. `resolve_affects` nested base outside candidate, so the prefix-stripped candidate
    was tried at the PROJECT ROOT before either skill base. A consuming project holding its own
    `templates/core/story.md` therefore won the resolution of the skill's path of that name, in
    every Affects resolution. Invisible in this repo, where the vendored copy wins either way -
    which is exactly what makes it a defect that reaches consumers first.

    MUTANT: offer the stripped candidate to `root` as well (restore `candidates = [p, stripped]`
    for every base). `test_a_skill_spelling_does_not_resolve_to_a_project_file_of_the_same_name`
    must redden."""

    SKILL_PATH = ".claude/skills/sdlc-studio/templates/core/story.md"

    def test_a_skill_spelling_does_not_resolve_to_a_project_file_of_the_same_name(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            decoy = root / "templates" / "core" / "story.md"
            decoy.parent.mkdir(parents=True)
            decoy.write_text("the PROJECT's own file\n", encoding="utf-8")
            got = sdlc_md.resolve_affects(root, self.SKILL_PATH)
            self.assertIsNotNone(got, "the skill's own copy should still resolve")
            self.assertNotEqual(got.resolve(), decoy.resolve(),
                                "a skill-relative spelling resolved to the project's file")
            self.assertTrue(str(got).endswith("templates/core/story.md"))

    def test_an_ordinary_project_path_is_unaffected(self) -> None:
        """The control. Narrowing the SKILL-relative candidate must not reorder resolution for
        an ordinary project-relative path, or the fix trades one wrong answer for another."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            own = root / "src" / "thing.py"
            own.parent.mkdir(parents=True)
            own.write_text("", encoding="utf-8")
            self.assertEqual(sdlc_md.resolve_affects(root, "src/thing.py").resolve(),
                             own.resolve())

    def test_a_vendored_copy_still_wins_for_a_project_that_has_one(self) -> None:
        """A project that genuinely VENDORS the skill keeps resolving to its vendored copy - the
        second base - so the narrowing does not break the vendoring case it was built for."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            vendored = root / ".claude" / "skills" / "sdlc-studio" / "templates" / "core" / "story.md"
            vendored.parent.mkdir(parents=True)
            vendored.write_text("vendored\n", encoding="utf-8")
            self.assertEqual(sdlc_md.resolve_affects(root, self.SKILL_PATH).resolve(),
                             vendored.resolve())


class StoryPointsSpellingTests(unittest.TestCase):
    """BG0501. `batch add-epic` and `batch swap` priced stories at 0 because they hand-rolled
    `extract_field(text, "Points")`. The filed fix - route through the shared reader - would
    have changed nothing: `read_points` asked for `Points` too, and 20 stories in this corpus
    carry `**Story Points:**`, which that field name does not match. The reader itself had to
    learn the spelling; then the caller routes through it.

    MUTANTS:
      1. drop the `STORY_POINTS_FIELD` fallback in `read_points`.
      2. try `Story Points` FIRST, so it wins over an explicit `Points`.
    """

    def test_both_spellings_read_back(self) -> None:
        self.assertEqual(sdlc_md.read_points("**Story Points:** 5"), 5)
        self.assertEqual(sdlc_md.read_points("> **Points:** 3"), 3)

    def test_the_canonical_spelling_wins_when_both_are_present(self) -> None:
        """Order matters: a record carrying both must read as its canonical field, or the fix
        silently changes what an existing artefact means."""
        self.assertEqual(sdlc_md.read_points("> **Points:** 5\n**Story Points:** 8"), 5)

    def test_an_unsized_record_is_still_unsized(self) -> None:
        """The control. A fallback that matched too eagerly would invent a size for a record
        that declares none, which is worse than the defect."""
        self.assertIsNone(sdlc_md.read_points("# US0001: a story\n\n> **Status:** Ready\n"))
        self.assertIsNone(sdlc_md.read_points("we discussed **Story Points:** in the retro"))


class AliasMapResilienceTests(unittest.TestCase):
    """BG0532: one unreadable artefact took down every id lookup in the project."""

    def test_alias_map_survives_an_unreadable_artefact(self) -> None:
        """MUTANT: restore the bare `p.read_text(encoding="utf-8")` in `alias_map`.

        The map walks EVERY artefact, so a single permission bit, half-written file or stray
        non-UTF-8 byte raised out of it and broke every caller resolving an id. One bad file
        must cost its own aliases, not the map.
        """
        import tempfile
        from pathlib import Path as _P
        with tempfile.TemporaryDirectory() as d:
            root = _P(d)
            (root / "sdlc-studio" / "bugs").mkdir(parents=True)
            (root / "sdlc-studio" / "bugs" / "BG0001-good.md").write_text(
                "# BG0001: a unit\n\n> **Status:** Open\n> **Aliases:** BG-1\n",
                encoding="utf-8")
            # Undecodable bytes - the shape a half-written or binary file takes.
            (root / "sdlc-studio" / "bugs" / "BG0002-bad.md").write_bytes(b"\xff\xfe\x00rubbish")
            out = sdlc_md.alias_map(root)
        self.assertIn("BG1", {k.replace("-", "") for k in out},
                      "the readable artefact's alias must survive its unreadable neighbour")


class CreatorResolverAgreementTests(unittest.TestCase):
    """BG0619: the creator mints a retro, a handoff and a review; the resolver could not find them.

    `artifact.py new --type` accepts all three and `sprint close` mints two of them every run,
    while `find_by_id` iterated `ARTIFACT_TYPES` alone. Per D0174 the meta types are resolved by
    a direct GLOB of their own directory, NOT through the pipeline walker: that walker returns
    immediately on a membership guard, and past it `conventions.is_artifact` rejects every retro
    on disk and half the reviews.
    """

    def _root(self, d):
        root = Path(d)
        for rel in ("retros", "handoffs", "reviews", "bugs", "stories"):
            (root / "sdlc-studio" / rel).mkdir(parents=True)
        (root / "sdlc-studio" / "retros" / "RETRO0001-a-retro.md").write_text(
            "# RETRO-0001: a retro\n", encoding="utf-8")
        (root / "sdlc-studio" / "handoffs" / "HO0001-a-handoff.md").write_text(
            "# HO0001: a handoff\n", encoding="utf-8")
        (root / "sdlc-studio" / "reviews" / "RV0001-a-review.md").write_text(
            "# RV0001: a review\n", encoding="utf-8")
        (root / "sdlc-studio" / "bugs" / "BG0001-a-bug.md").write_text(
            "# BG0001: a bug\n\n> **Status:** Open\n> **Severity:** Medium\n", encoding="utf-8")
        (root / "sdlc-studio" / "stories" / "US0001-a-story.md").write_text(
            "# US0001: a story\n\n> **Status:** Draft\n", encoding="utf-8")
        # Files carrying no id in their stem must yield nothing rather than a phantom artefact.
        (root / "sdlc-studio" / "retros" / "LATEST.md").write_text("# latest\n", encoding="utf-8")
        return root

    def test_every_creatable_type_resolves_to_its_own_type(self) -> None:
        """AC1, over the creator's OWN list of accepted types rather than a hand-picked five.

        The criterion says "every `--type` the shipped creator accepts", and the class is named
        for the creator/resolver pair - so the set under test is read from the creator, minted
        THROUGH it as a subprocess, and resolved back. Hand-writing five fixtures tested five
        types and left the other eight to a claim; it also could not see a type the creator
        gained. The TYPE is asserted, not merely a non-None path: the two halves of this fix
        fail differently, and a widened map with the stem match untouched resolves nothing.
        """
        import subprocess  # noqa: PLC0415
        creator = Path(__file__).resolve().parent.parent / "artifact.py"
        # The creator's OWN accepted types: the pipeline specs plus the creatable meta types.
        # `handoff` stays in `META_TYPES` so the HO files already written resolve, and is not
        # creatable since US0978, so it is read from the creator rather than from the map.
        made = _load("artifact_for_creator_census", "artifact.py")
        types = sorted(set(made.SPEC) | set(made.META))
        self.assertGreaterEqual(len(types), 10, "the type census collapsed - check the maps")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "sdlc-studio").mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "schema_version: 3\n", encoding="utf-8")
            # Four types need more than a title, so they get it: minting only the easy nine
            # would leave the other four to the same claim this test exists to replace.
            fields = root / "charter-fields.json"
            fields.write_text('{"goal": "g", "scope": "s"}', encoding="utf-8")
            extra = {
                "bug": ["--points", "2", "--affects", "a.py", "--severity", "Medium",
                        "--summary", "m", "--steps", "s", "--fix", "f"],
                "cr": ["--points", "2", "--affects", "a.py"],
                "charter": ["--fields-file", str(fields)],
            }

            def mint(type_, *more):
                r = subprocess.run(
                    [sys.executable, str(creator), "new", "--root", str(root),
                     "--type", type_, "--title", f"a {type_}",
                     *extra.get(type_, []), *more],
                    capture_output=True, text=True, timeout=300, check=False)
                self.assertEqual(0, r.returncode,
                                 f"the creator accepts --type {type_} but refused it here, so "
                                 f"the pair is untested:\n{r.stdout}{r.stderr}")
                # `any_record_id`, not `extract_record_id`: the latter is the PIPELINE reader
                # and returns None for `HO-0001`, `RV-0001` and `RETRO-0001`. Reading the
                # creator's own output back is exactly the creator/resolver pair this class is
                # named for, and the first draft of this helper failed on it.
                return sdlc_md.any_record_id(
                    (r.stdout + r.stderr).split("created ", 1)[-1].split(" ", 1)[0])

            epic_id = mint("epic")
            minted = {epic_id: "epic"}
            for type_ in types:
                if type_ == "epic":
                    continue
                rec = mint(type_, *(["--epic", str(epic_id)] if type_ == "story" else []))
                self.assertIsNotNone(rec, f"no id could be read back for {type_}")
                minted[rec] = type_
            self.assertEqual(
                len(types), len(minted),
                f"only {len(minted)} of {len(types)} types minted, so this proves little")
            for rec, want in sorted(minted.items()):
                with self.subTest(rec=rec, type_=want):
                    hit = sdlc_md.find_by_id(root, rec)
                    self.assertIsNotNone(hit, f"{rec} was MINTED by the creator and the "
                                              f"resolver cannot find it - BG0619's own defect")
                    self.assertEqual(want, hit[1])
            self.assertIsNone(sdlc_md.find_by_id(root, "RETRO9999"))

    def test_the_corpus_cached_branch_resolves_a_meta_id_too(self) -> None:
        # AC2. `find_by_id` has TWO independent loops, each with its own stem match. Patching the
        # plain one leaves every corpus-cached consumer refusing while AC1 stays green.
        with tempfile.TemporaryDirectory() as d:
            root = self._root(d)
            with sdlc_md.corpus_cache():
                for rec, want in (("RETRO0001", "retro"), ("HO0001", "handoff"),
                                  ("RV0001", "review")):
                    with self.subTest(rec=rec):
                        hit = sdlc_md.find_by_id(root, rec)
                        self.assertIsNotNone(hit, f"{rec} did not resolve under the corpus cache")
                        self.assertEqual(want, hit[1])

    def test_the_any_id_reader_is_a_strict_superset_of_the_pipeline_one(self) -> None:
        """The PROPERTY, mechanically. A probe list is not a superset proof: a review mutated
        `ID_SEARCH_RE` to add a prefix that `ANY_ID_SEARCH_RE` did not follow, and the eight-shape
        version of this test stayed green because no probe used the new prefix. So this asserts
        the construction itself - the widened pattern must literally CONTAIN the pipeline
        alternation - and then re-checks the shapes that motivated it, the ULID-v3 form included
        (`CR-01KXRCYNAB`, not `CR-0123`), which a hand-written numeric pattern once dropped.
        """
        pipeline = sdlc_md.ID_SEARCH_RE.pattern
        alternation = pipeline.split("(?:", 1)[1].split(")", 1)[0]
        self.assertIn(
            alternation, sdlc_md.ANY_ID_SEARCH_RE.pattern,
            "the widened reader does not contain the pipeline alternation verbatim, so it is a "
            "hand-copy again and a prefix added to one will not reach the other")
        self.assertEqual(sdlc_md.ID_SEARCH_RE.flags, sdlc_md.ANY_ID_SEARCH_RE.flags)
        for prefix in ("EP", "US", "PL", "BG", "TS", "WF", "SC", "RFC", "CR", "IS"):
            for probe in (f"{prefix}0001", f"{prefix}-01KXRCYNAB"):
                with self.subTest(probe=probe):
                    self.assertEqual(
                        bool(sdlc_md.ID_SEARCH_RE.search(probe)),
                        bool(sdlc_md.ANY_ID_SEARCH_RE.search(probe)),
                        f"{probe!r} is read differently by the two readers")
        for probe in ("HO0063", "RETRO0109", "RV0007", "RETRO-01M13SMS"):
            with self.subTest(probe=probe):
                self.assertTrue(sdlc_md.ANY_ID_SEARCH_RE.search(probe))
                self.assertFalse(sdlc_md.ID_SEARCH_RE.search(probe),
                                 f"{probe!r} leaked into the PIPELINE reader, which would change "
                                 f"what counts as an id on every surface that scans prose")

    def test_the_meta_types_stay_off_the_backlog_and_the_scope_census(self) -> None:
        """AC6, as an A/B over a real workspace rather than as map membership.

        The blast radius D0174 exists to avoid: roughly twenty scripts ITERATE `ARTIFACT_TYPES`,
        so a meta type added there lands on the backlogs, through the schema checks and into the
        derived-index machinery. Asserting `"retro" not in ARTIFACT_TYPES` does not measure that
        - a review mutated the WALKER to serve meta types and added them to `status.BACKLOG_TYPES`,
        and the membership version of this test stayed green while the backlog counts moved. So
        this builds a workspace, counts the backlog with the three meta artefacts absent and
        again with them present, and requires the two counts to be identical.
        """
        for name in ("retro", "handoff", "review"):
            with self.subTest(type_=name):
                self.assertNotIn(name, sdlc_md.ARTIFACT_TYPES)
                self.assertIn(name, sdlc_md.META_TYPES)

        # Through the SHIPPED backlog reader, not a local census over `ARTIFACT_TYPES`. The
        # first version of this A/B counted only the types it already knew about, so a mutant
        # that put meta artefacts on the backlog moved a number this test never looked at.
        status = _load("status_for_meta_census", "status.py")

        def census(root):
            return {k: sorted((v or {}).items()) if isinstance(v, dict) else v
                    for k, v in status.backlog(root).items()}

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            store = root / "sdlc-studio"
            (store / "bugs").mkdir(parents=True)
            (store / ".config.yaml").write_text("schema_version: 3\n", encoding="utf-8")
            (store / "bugs" / "BG0900-x.md").write_text(
                "# BG0900: x\n\n> **Status:** Open\n> **Severity:** Medium\n\n"
                "## Summary\n\ns\n", encoding="utf-8")
            before = census(root)
            for type_, (rel, prefix) in sdlc_md.META_TYPES.items():
                (root / rel).mkdir(parents=True, exist_ok=True)
                (root / rel / f"{prefix}0001-x.md").write_text(
                    f"# {prefix}0001: x\n\n> **Date:** 2026-08-01\n\n## Body\n\nb\n",
                    encoding="utf-8")
                # The artefact must be REACHABLE as a meta type, or this A/B proves only that
                # three unreadable files were ignored.
                self.assertIsNotNone(sdlc_md.find_by_id(root, f"{prefix}0001"),
                                     f"{prefix}0001 was not resolvable, so the census A/B below "
                                     f"would pass for the wrong reason")
            self.assertEqual(before, census(root),
                             "a meta artefact reached the delivery/discovery census - the blast "
                             "radius D0174 was recorded to avoid")

        reconcile = _load("reconcile_for_meta", "reconcile.py")
        for name in ("retro", "handoff", "review"):
            self.assertNotIn(name, reconcile.DEFAULT_TYPES)

    def test_the_meta_glob_keeps_only_what_the_walker_would_keep(self) -> None:
        """A DIRECT GLOB that admits what the pipeline walker drops resolves ids the rest of the
        toolchain does not believe in. A review found three such shapes, all resolving: a
        pipeline id misfiled under `reviews/` came back typed as a review; a companion note beat
        the artefact it annotates; and a DIRECTORY named `RETRO0003-adir.md` was yielded as a
        Path because `glob` does not filter on `is_file`. Each is a phantom artefact - and the
        docstring on `_meta_files` claimed the glob could not mint one.
        """
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for rel, _prefix in sdlc_md.META_TYPES.values():
                (root / rel).mkdir(parents=True)
            (root / "sdlc-studio").mkdir(exist_ok=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "schema_version: 3\n", encoding="utf-8")
            body = "# x\n\n> **Date:** 2026-08-01\n\n## Body\n\nb\n"
            reviews, retros = Path("sdlc-studio/reviews"), Path("sdlc-studio/retros")
            (root / reviews / "BG9001-a-review-of-a-bug.md").write_text(body, encoding="utf-8")
            (root / retros / "RETRO0002-real.md").write_text(body, encoding="utf-8")
            (root / retros / "RETRO0002-aaa-consultations.md").write_text(body, encoding="utf-8")
            (root / retros / "RETRO0003-adir.md").mkdir()

            # A pipeline id filed in a meta directory is NOT a meta artefact of that type.
            hit = sdlc_md.find_by_id(root, "BG9001")
            self.assertNotEqual("review", (hit or (None, None))[1],
                                "a misfiled pipeline id resolved as a review")
            # A companion never beats the artefact it annotates - the walker excludes it.
            hit = sdlc_md.find_by_id(root, "RETRO0002")
            self.assertIsNotNone(hit)
            self.assertEqual("RETRO0002-real.md", hit[0].name,
                             "a companion note won over the real retro")
            # A directory is not a file, however it is named.
            hit = sdlc_md.find_by_id(root, "RETRO0003")
            self.assertIsNone(hit, "a DIRECTORY was resolved as an artefact")


class CrockfordLinkIdTests(unittest.TestCase):
    """The link readers read an id in every shape `norm_id` writes. `artifact.py new --parent`
    writes both ends of a schema-3 link without the dash (`US01M8BJ3B`), and a reader that knew
    only `US-01M8BJ3B` saw no child, so each spawn overwrote the request's earlier children."""

    @staticmethod
    def _dec(value: str) -> list[str]:
        return sdlc_md.decomposed_ids(
            f"# CR\n\n> **Status:** Open\n> **Decomposed-into:** {value}\n")

    def test_decomposed_ids_reads_crockford_ids(self) -> None:
        self.assertEqual(self._dec("US01M8BJ3B"), ["US01M8BJ3B"])
        self.assertEqual(self._dec("EP01M8BJ86, US01M8BJ3B"), ["EP01M8BJ86", "US01M8BJ3B"])
        self.assertEqual(self._dec("US0120, EP01M8BJ86, US0121, US-01M8BJ3C"),
                         ["US0120", "EP01M8BJ86", "US0121", "US-01M8BJ3C"])
        # a parenthetical is still an annotation, whichever era its ids are from
        self.assertEqual(self._dec("EP01M8BJ86 (US01M8BJ3B, US0120), US01M8BJ3C"),
                         ["EP01M8BJ86", "US01M8BJ3C"])
        # one id in two spellings is one child, kept as first written
        self.assertEqual(self._dec("US-01M8BJ3B, US01M8BJ3B"), ["US-01M8BJ3B"])
        # an all-digit ULID suffix and a five-digit v2 id are each read whole
        self.assertEqual(self._dec("US01234567, US01010"), ["US01234567", "US01010"])

    def test_decomposed_ids_reads_no_word_as_a_crockford_id(self) -> None:
        # Without the dash, only the suffix's first character (a ULID's timestamp opens on 0-7)
        # separates an id from an uppercase word; and a lesson id is no pipeline child.
        self.assertEqual(self._dec("CRXYZ12345, EPIC1234567, LL01M8BJ3B"), [])

    def test_decomposed_ids_keeps_reading_a_lowercase_prefix(self) -> None:
        # the prefix stays case-insensitive, as `ID_SEARCH_RE` reads it, beside a v3 id
        self.assertEqual(self._dec("us0120, us01M8BJ3B"), ["us0120", "us01M8BJ3B"])

    def test_decomposed_ids_reads_a_dashless_id_whose_suffix_opens_on_digits(self) -> None:
        # the dashless v3 form is tried before the v2 digit run, so a suffix opening on four
        # digits is read whole, not cut to a v2 id
        self.assertEqual(self._dec("US0200M8BJ"), ["US0200M8BJ"])

    def test_epic_story_census_counts_a_dashless_epic(self) -> None:
        # a story naming its epic without the dash is counted with one naming it with the dash;
        # the second epic, named only with the dash, is the control
        with tempfile.TemporaryDirectory() as d:
            stories = Path(d) / "sdlc-studio" / "stories"
            stories.mkdir(parents=True)
            for sid, epic in (("US-01M8BRH2", "EP01M8BRDV"), ("US-01M8BRDN", "EP-01M8BRDV"),
                              ("US-01M8BRE0", "EP-01M8BRF1")):
                (stories / f"{sid}-a-story.md").write_text(
                    f"# {sid}: A story\n\n> **Status:** Draft\n> **Epic:** {epic}\n",
                    encoding="utf-8")
            self.assertEqual(sdlc_md.epic_story_census(d), {"EP01M8BRDV": 2, "EP01M8BRF1": 1})
            self.assertEqual(sdlc_md.epic_story_count(d, "EP-01M8BRDV"), 2)

    @staticmethod
    def _par(value: str) -> list[str]:
        return sdlc_md.parent_refs(f"# US\n\n> **Status:** Draft\n> **Parent:** {value}\n")

    def test_link_readers_read_an_extended_dashless_id_whole(self) -> None:
        # the allocator extends a v3 suffix past 8 characters on a clash; a cut at 8 would read
        # a different id, and the append path would write that one back
        for read in (self._dec, self._par):
            self.assertEqual(read("US01M8BJ3BX"), ["US01M8BJ3BX"])
            self.assertEqual(read("US01M8BJ3BXYZ"), ["US01M8BJ3BXYZ"])

    def test_a_v2_id_glued_to_a_short_or_lowercase_run_still_reads_as_v2(self) -> None:
        # the dashless suffix needs 8 characters, uppercase, so a v2 id glued to a shorter run
        # or to a lowercase one is still read as the v2 id; the positive controls beside each
        # are the same ids glued to a run that does make a dashless v3 suffix
        for read in (self._dec, self._par):
            self.assertEqual(read("US0001AB"), ["US0001"])
            self.assertEqual(read("US0001ABC"), ["US0001"])
            self.assertEqual(read("US0001ABCD"), ["US0001ABCD"])
            self.assertEqual(read("US0120abcdefgh"), ["US0120"])
            self.assertEqual(read("US0120ABCDEFGH"), ["US0120ABCDEFGH"])

    def test_link_readers_read_normalised_crockford_ids(self) -> None:
        text = ("# US\n\n> **Status:** Draft\n> **Parent:** CR01M8A98E\n> **Parent:** CR0007\n"
                "> **Epic:** EP01M8BJ86\n> **Change Request:** CR01M8A9DZ\n"
                "> **RFC:** RFC01M8A9E0\n")
        self.assertEqual(sdlc_md.parent_refs(text), ["CR01M8A98E", "CR0007"])
        self.assertEqual(sdlc_md.parent_ref(text), "CR01M8A98E")
        self.assertEqual(sdlc_md.change_request_ref(text), "CR01M8A9DZ")
        self.assertEqual(sdlc_md.rfc_ref(text), "RFC01M8A9E0")
        no_parent = text.replace("> **Parent:** CR01M8A98E\n> **Parent:** CR0007\n", "")
        self.assertEqual(sdlc_md.child_parent(no_parent), "EP01M8BJ86")


class EpicDeclaredDepsLinkedCellTests(unittest.TestCase):
    """A linked Blocked By cell names its id in the link text and the link target."""

    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp(prefix="linkeddeps_"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _epic(self, epic_id: str, rows: str | None) -> None:
        d = self.root / "sdlc-studio" / "epics"
        d.mkdir(parents=True, exist_ok=True)
        body = [f"# {epic_id}: an epic", "", "> **Status:** Ready", ""]
        if rows is not None:
            body += ["## Dependencies", "", "### Blocked By", "",
                     "| Dependency | Type | Status | Owner |", "| --- | --- | --- | --- |"]
            body += rows.splitlines()
        (d / f"{epic_id}-base-epic.md").write_text("\n".join(body) + "\n", encoding="utf-8")

    def test_a_linked_blocked_by_cell_yields_its_one_dependency(self) -> None:
        for dep, mine in (("EP0001", "EP0002"), ("EP-01M9B82D", "EP-01M9B83E")):
            with self.subTest(dep=dep):
                self._epic(dep, None)
                self._epic(mine, f"| [{dep}]({dep}-base-epic.md) | Epic | Draft | me |")
                want = sdlc_md.norm_id(dep)
                self.assertEqual([want], sdlc_md.epic_declared_deps(self.root, mine))
                self.assertEqual(want, sdlc_md.derive_epic_row_cells(self.root, mine)["Deps"])

    def test_two_different_epics_still_derive_no_deps_cell(self) -> None:
        self._epic("EP0003", "| [EP0001](EP0001-base-epic.md), [EP0002](EP0002-base-epic.md)"
                             " | Epic | Draft | me |")
        self.assertIsNone(sdlc_md.epic_declared_deps(self.root, "EP0003"))
        self.assertNotIn("Deps", sdlc_md.derive_epic_row_cells(self.root, "EP0003"))


class AtomicWriteNewlineTests(unittest.TestCase):
    """`atomic_write` writes its text byte for byte. A text-mode file opened with no `newline`
    argument translates every "\\n" to the platform's line separator on write, which on Windows
    turns "\\r\\n" into "\\r\\r\\n". Each test runs once on this platform as it is, and once with
    `os.fdopen` defaulting to the Windows write translation, so a Linux run still catches it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    @staticmethod
    def _windows_fdopen():
        import os
        real_fdopen = os.fdopen

        def fdopen(fd, mode="r", *args, **kwargs):
            # A text-mode open whose newline is absent or None gets Windows' "\r\n" write
            # translation, as it would there.
            if "b" not in mode and kwargs.get("newline") is None:
                kwargs["newline"] = "\r\n"
            return real_fdopen(fd, mode, *args, **kwargs)

        return mock.patch("os.fdopen", fdopen)

    def _assert_written_unchanged(self, text: str) -> None:
        for label, ctx in (("this platform", contextlib.nullcontext()),
                           ("Windows translation", self._windows_fdopen())):
            with self.subTest(platform=label):
                path = self.tmp / "artefact.md"
                with ctx:
                    sdlc_md.atomic_write(path, text)
                self.assertEqual(path.read_bytes(), text.encode("utf-8"))

    def test_crlf_text_is_written_unchanged(self):
        self._assert_written_unchanged("# Title\r\n\r\n| a | b |\r\n| --- | --- |\r\nlast\r\n")

    def test_lf_text_is_written_unchanged(self):
        self._assert_written_unchanged("# Title\n\n| a | b |\n| --- | --- |\nlast\n")

    def test_mixed_and_lone_cr_text_is_written_unchanged(self):
        self._assert_written_unchanged("one\r\ntwo\nthree\rfour é\n")


class StatusAliasRowTests(unittest.TestCase):
    """Every caller that locates an index header or builds a row from it hands over the
    project's status aliases, so an aliased status column is found and filled, not dashed."""

    def test_every_row_from_header_caller_passes_aliases(self) -> None:
        import ast
        seen = {"row_from_header": 0, "find_data_header": 0}
        callers = set()
        for path in sorted(p for p in SCRIPTS_DIR.rglob("*.py") if "tests" not in p.parts):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            name = path.relative_to(SCRIPTS_DIR).as_posix()
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr in seen):
                    continue
                seen[node.func.attr] += 1
                callers.add(name)
                where = f"{name}:{node.lineno} {node.func.attr}"
                if node.func.attr == "row_from_header":
                    self.assertIn("status_aliases", {k.arg for k in node.keywords}, where)
                else:
                    self.assertEqual(2, len(node.args) + len(node.keywords), where)
        # The scan found the calls it judges: artifact (3 rows, 3 headers), file_finding (1, 2),
        # triage_noise (1, 1) and reconcile (3, 1).
        self.assertEqual({"row_from_header": 8, "find_data_header": 7}, seen)
        self.assertEqual(4, len(callers), callers)

    def test_an_alias_naming_a_title_column_keeps_the_status(self) -> None:
        # BG1976 AC1: `name` is also a title alias; the declared status column wins it, so the
        # Name cell holds the status and the Title cell the title.
        row = sdlc_md.row_from_header(["ID", "Title", "Name"], "[X](x)", "T", "Open", {},
                                      status_aliases=("name",))
        self.assertEqual(["[X](x)", "T", "Open"], sdlc_md.table_cells(row))
        # Leftmost title alias claimed: the next title alias takes the title, never the status.
        row = sdlc_md.row_from_header(["ID", "Name", "Description"], "[X](x)", "T", "Open", {},
                                      status_aliases=("Name",))
        self.assertEqual(["[X](x)", "Open", "T"], sdlc_md.table_cells(row))
        # `title_column`, the chooser project_fields and retitle_index_row read, passes the
        # claimed column over by the same rule, and falls back to it only when it is not claimed.
        self.assertEqual(1, sdlc_md.title_column(["id", "title", "name"], ("name",)))
        self.assertEqual(2, sdlc_md.title_column(["id", "title", "name"], ("title",)))
        self.assertIsNone(sdlc_md.title_column(["id", "name"], ("name",)))
        self.assertEqual(1, sdlc_md.title_column(["id", "name"]))
        # A literal Status cell is the status column, so the alias claims nothing.
        self.assertEqual(1, sdlc_md.title_column(["id", "name", "status"], ("name",)))
        row = sdlc_md.row_from_header(["ID", "Name", "Status"], "[X](x)", "T", "Open", {},
                                      status_aliases=("name",))
        self.assertEqual(["[X](x)", "T", "Open"], sdlc_md.table_cells(row))
        # The ID column is never claimed: it keeps the link (conventions refuses the alias).
        row = sdlc_md.row_from_header(["ID", "Title"], "[X](x)", "T", "Open", {},
                                      status_aliases=("id",))
        self.assertEqual(["[X](x)", "T"], sdlc_md.table_cells(row))
        self.assertIsNone(sdlc_md.status_alias_column(["id", "title"], ("id",)))

    def _story_index(self, d: str, alias: str, header: list[str], cells: list[str]):
        """A project declaring `alias` as its status column, with one Done story and one index
        row under `header`. Returns (root, a reader of that row's cells after the ID)."""
        root = Path(d)
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        (root / "sdlc-studio" / ".config.yaml").write_text(
            f"conventions:\n  status_column: [{alias}]\n", encoding="utf-8")
        (stories / "US0001-old.md").write_text(
            "# US0001: File title\n\n> **Status:** Done\n> **Date:** 2026-12-01\n",
            encoding="utf-8")
        idx = stories / "_index.md"
        idx.write_text(
            "# Stories\n\n" + sdlc_md.join_row(header) + "\n" + sdlc_md.join_row(["---"] * len(header))
            + "\n" + sdlc_md.join_row(["[US0001](US0001-old.md)", *cells]) + "\n",
            encoding="utf-8")

        def row() -> list[str]:
            ln = next(x for x in idx.read_text(encoding="utf-8").splitlines() if "[US0001]" in x)
            return sdlc_md.table_cells(ln)[1:]
        return root, row

    def test_project_fields_leaves_the_aliased_status_column_alone(self) -> None:
        if not _HAS_YAML:
            self.skipTest("PyYAML absent")
        # `Name` is a title alias: with no `Title` column it would be the title column.
        with tempfile.TemporaryDirectory() as d:
            root, row = self._story_index(d, "Name", ["ID", "Name", "Description"],
                                          ["Draft", "Old title"])
            reconcile.project_fields(root, "story", dry_run=False)
            self.assertEqual(["Draft", "File title"], row())
        # `Date` is a field the story file carries: it must not be projected over the status.
        with tempfile.TemporaryDirectory() as d:
            root, row = self._story_index(d, "Date", ["ID", "Title", "Date"],
                                          ["Old title", "Draft"])
            reconcile.project_fields(root, "story", dry_run=False)
            self.assertEqual(["File title", "Draft"], row())

    def test_retitle_leaves_the_aliased_status_column_alone(self) -> None:
        if not _HAS_YAML:
            self.skipTest("PyYAML absent")
        with tempfile.TemporaryDirectory() as d:
            root, row = self._story_index(d, "Name", ["ID", "Name", "Description"],
                                          ["Draft", "Old title"])
            self.assertTrue(reconcile.retitle_index_row(root, "story", "US0001", "new", "Renamed"))
            self.assertEqual(["Draft", "Renamed"], row())

    def test_reconcile_reads_and_writes_a_literal_status_column_before_the_alias(self) -> None:
        if not _HAS_YAML:
            self.skipTest("PyYAML absent")
        # The title is itself a status word, so a reader that takes the Name cell reads `Ready`.
        with tempfile.TemporaryDirectory() as d:
            root, row = self._story_index(d, "Name", ["ID", "Name", "Status"], ["Ready", "Draft"])
            story = root / "sdlc-studio" / "stories" / "US0001-old.md"
            story.write_text(story.read_text(encoding="utf-8").replace("File title", "Ready"),
                             encoding="utf-8")
            rows = reconcile.parse_index("story", root)["rows"]
            self.assertEqual(["Draft"], [status for _id, status in rows.values()])
            reconcile.apply_type("story", root, dry_run=False)
            # Name is the title column here, so it keeps the file's title and never the status.
            self.assertEqual(["Ready", "Done"], row())
        # With no literal Status cell the reader takes the alias column, not a status word
        # elsewhere in the row.
        with tempfile.TemporaryDirectory() as d:
            root, _row = self._story_index(d, "Name", ["ID", "Description", "Name"],
                                           ["Ready", "Draft"])
            rows = reconcile.parse_index("story", root)["rows"]
            self.assertEqual(["Draft"], [status for _id, status in rows.values()])

    def test_an_alias_naming_another_recognised_column_is_handled_by_one_rule(self) -> None:
        # BG1976 AC2: date, priority, type, severity and a derived column each give their cell
        # to the status when an alias names them; every other recognised cell keeps its value.
        header = ["ID", "Title", "Date", "Priority", "Type", "Severity", "Stories"]
        f = {"date": "2026-12-01", "priority": "High", "ctype": "Bug", "severity": "Low"}
        plain = ["[X](x)", "T", "2026-12-01", "High", "Bug", "Low", "3"]
        for alias in ("date", "priority", "type", "severity", "stories", "Title"):
            with self.subTest(alias=alias):
                col = [h.lower() for h in header].index(alias.lower())
                want = list(plain)
                want[col] = "Open"
                row = sdlc_md.row_from_header(header, "[X](x)", "T", "Open", f,
                                              derived={"Stories": "3"}, status_aliases=(alias,))
                self.assertEqual(want, sdlc_md.table_cells(row))
                self.assertEqual(col, sdlc_md.status_alias_column(
                    [h.lower() for h in header], (alias,)))
        if not _HAS_YAML:
            self.skipTest("PyYAML absent")
        # The create path (artifact.meta_new, ~1169) and the reconcile path (apply_meta, ~934)
        # both hand the project's aliases over: with `date` declared as the status column, the
        # review index's Date cell holds the row's `--` status, not the date. Either call
        # passing `status_aliases=()` writes the date there and fails here.
        made = _load("artifact_for_bg1976", "artifact.py")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rv = root / "sdlc-studio" / "reviews"
            rv.mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "conventions:\n  status_column: [Date]\n", encoding="utf-8")
            head = "# Reviews\n\n| ID | Title | Date |\n| --- | --- | --- |\n"
            (rv / "_index.md").write_text(head, encoding="utf-8")
            res = made.meta_new(root, "review", "Alias review", {"date": "2026-12-01"})
            idx = rv / "_index.md"
            row = next(ln for ln in idx.read_text(encoding="utf-8").splitlines()
                       if res["id"] in ln)
            self.assertEqual(["Alias review", "--"], sdlc_md.table_cells(row)[1:])
            idx.write_text(head, encoding="utf-8")  # drop the row for reconcile to restore
            got = reconcile.apply_meta(root)
            self.assertEqual([res["id"]], got["appended"])
            row = next(ln for ln in idx.read_text(encoding="utf-8").splitlines()
                       if res["id"] in ln)
            self.assertEqual(["Alias review", "--"], sdlc_md.table_cells(row)[1:])


class RowFromHeaderWholeAliasTests(unittest.TestCase):
    """The alias match is whole: a header that holds the alias, or that the alias holds, is not
    the status column even when it comes first."""

    def test_a_containing_or_contained_header_before_the_alias_is_passed_over(self):
        row = sdlc_md.row_from_header(["ID", "Stat", "State note", "State"], "[BG-1](x.md)", "t",
                                      "Open", {}, status_aliases=["state"])
        self.assertEqual(sdlc_md.table_cells(row), ["[BG-1](x.md)", "--", "--", "Open"])


if __name__ == "__main__":
    unittest.main()
