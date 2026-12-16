"""A waiver that answered a checklist row is listed in Waivers in force, whatever its date.

`_resolve_item` honours an accepted waiver of any date, while the section's window keeps out
waivers recorded before the run, so a standing waiver from an earlier month could turn a row
WAIVED while the section told the signer that no gate stood down.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import decisions  # noqa: E402
import test_lean_report as lean  # noqa: E402 - the one-page report's fixture run

sr = lean.sr
ITEM = "lessons"     # not-run on the fixture run, so a waiver is what answers it


class WaiversInForceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        lean.lean_run(self.root)

    def _waive(self, date: str, item: str = ITEM) -> str:
        return decisions.record_waiver(
            self.root, f"{sr.WAIVER_SUBJECT}:{item}", "the lessons store is out of scope",
            today=date, authorised_by="the operator")["id"]

    def _waivers(self, report: dict) -> dict:
        return next(s for s in report["sections"] if s["key"] == "waivers")

    def _ids(self, report: dict) -> list[str]:
        return [r["waiver_id"]["value"] for r in self._waivers(report)["rows"]]

    def _row_state(self) -> str:
        ck = sr.checklist(self.root, lean.RETRO)
        return next(r["state"] for r in ck["items"] if r["id"] == ITEM)

    def test_a_waiver_that_answered_a_row_is_listed_whatever_its_date(self) -> None:
        old = self._waive("2026-01-05")                 # months before the run's window
        self.assertEqual("waived", self._row_state(), "the fixture must make the row WAIVED")
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        section = self._waivers(report)
        self.assertEqual([old], self._ids(report))
        self.assertEqual("2026-01-05", section["rows"][0]["waiver_date"]["value"])
        self.assertEqual(1, section["figures"]["waivers_count"]["value"])
        self.assertNotIn("no gate stood down", section["figures"]["waivers_note"]["value"])
        self.assertIn(old, sr.render_markdown(report))

    def test_a_waiver_recorded_with_its_moment_is_listed_the_same_way(self) -> None:
        old = self._waive("2026-01-05T10:00:00Z")
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        self.assertEqual([old], self._ids(report))

    def test_a_waiver_after_the_window_stays_out_though_it_answers_a_row(self) -> None:
        self._waive("2026-12-01")
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        self.assertEqual([], self._ids(report))

    def test_an_old_waiver_that_answered_no_row_stays_out(self) -> None:
        # `planned-vs-delivered` is answered on the fixture, so its waiver answers nothing.
        self._waive("2026-01-05", item="planned-vs-delivered")
        self.assertNotEqual("waived", self._row_state())
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        self.assertEqual([], self._ids(report))
        self.assertIn("no gate stood down", self._waivers(report)["figures"]["waivers_note"]["value"])

    def test_a_filed_page_re_derives_with_the_old_waiver_it_listed(self) -> None:
        old = self._waive("2026-01-05")
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        rid = sr.file_report(self.root, report)
        filed = sr.read_report(self.root, rid)
        again = sr.build_report(self.root, lean.RETRO, as_of=filed["generated_at"],
                                window_end=filed["window_end"], filed=filed)
        self.assertEqual([old], self._ids(again))
        self.assertEqual(json.dumps(self._waivers(filed), sort_keys=True),
                         json.dumps(self._waivers(again), sort_keys=True))

    def test_a_page_filed_before_the_waiver_does_not_gain_it(self) -> None:
        report = sr.build_report(self.root, lean.RETRO, as_of="2026-09-21T09:00:00Z")
        rid = sr.file_report(self.root, report)
        self._waive("2026-01-05")
        filed = sr.read_report(self.root, rid)
        again = sr.build_report(self.root, lean.RETRO, as_of=filed["generated_at"],
                                window_end=filed["window_end"], filed=filed)
        self.assertEqual([], self._ids(again))


class CensusSubjectSelectionTests(unittest.TestCase):
    """A sprint_report.py change selects this module at commit time (BG1987). It imports only
    `decisions` and the `test_lean_report` fixture, whose reach as the gate reads it does not
    include sprint_report.py, so the `test-census-subject` marker in its head is the only route
    by which `gate.select_tests` reaches it from sprint_report.py."""

    def test_a_sprint_report_change_selects_this_module(self):
        scripts = Path(__file__).resolve().parents[1]
        root = scripts.parents[3]
        with mock.patch.object(sys, "path", [str(scripts)] + sys.path):
            import gate
        # The path as a plain string: `scripts / "x.py"` is itself a load the gate reads,
        # which would select this module whatever its marker said.
        changed = ".claude/skills/sdlc-studio/scripts/sprint_report.py"
        r = gate.select_tests(str(root), [changed])
        self.assertTrue(r["resolved"], r["reason"])
        self.assertIn(Path(__file__).resolve().relative_to(root).as_posix(), r["selectors"])


if __name__ == "__main__":
    unittest.main()
