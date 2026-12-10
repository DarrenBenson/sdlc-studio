"""`lessons revalidate --close` leaves the log clean under markdownlint MD032.

MD032 wants a blank line before a list, so the appended Status bullet stays tight only after an
unordered item it can continue. After an ordered item, an indented continuation line or a
paragraph it needs a blank line.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_PATH = Path(__file__).resolve().parent.parent / "lessons.py"
_spec = importlib.util.spec_from_file_location("lessons_close_ordered", SCRIPT_PATH)
assert _spec and _spec.loader
lessons = importlib.util.module_from_spec(_spec)
sys.modules["lessons_close_ordered"] = lessons
_spec.loader.exec_module(lessons)

STATUS = "- **Status:** Closed - x"


class CloseAfterOrderedItemTests(unittest.TestCase):
    def _close(self, body: str) -> list[str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        log = Path(tmp.name) / lessons.DEFAULT_PROJECT_FILE
        log.parent.mkdir(parents=True)
        log.write_text("# Project Lessons\n\n**Last Updated:** 2026-01-01\n\n"
                       f"## L-0001: Lesson one\n\n{body}\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = lessons.main(["revalidate", "--root", tmp.name, "--close", "L-0001",
                               "--reason", "x"])
        self.assertEqual(0, rc)
        return log.read_text(encoding="utf-8").splitlines()

    def _assert_blank_before_status(self, body: str, last: str) -> None:
        lines = self._close(body)
        i = lines.index(STATUS)
        self.assertEqual("", lines[i - 1], lines)
        self.assertEqual(last, lines[i - 2])

    def test_after_an_ordered_item_with_a_dot(self) -> None:
        self._assert_blank_before_status("1. step one\n2. step two", "2. step two")

    def test_after_an_ordered_item_with_a_bracket(self) -> None:
        self._assert_blank_before_status("1) step one", "1) step one")

    def test_after_an_indented_continuation(self) -> None:
        self._assert_blank_before_status("- **Added:** 2026-01-01\n  wrapped on", "  wrapped on")

    def test_after_a_tab_indented_continuation(self) -> None:
        self._assert_blank_before_status("- item\n\tcontinued", "\tcontinued")

    def test_after_a_paragraph(self) -> None:
        self._assert_blank_before_status("- **Added:** 2026-01-01\n\nProse.", "Prose.")

    def test_after_an_unordered_item_stays_tight(self) -> None:
        for marker in ("-", "*", "+"):
            with self.subTest(marker=marker):
                lines = self._close(f"{marker} item")
                i = lines.index(STATUS)
                self.assertEqual(f"{marker} item", lines[i - 1])

    def test_a_number_without_a_marker_gap_is_a_paragraph(self) -> None:
        self._assert_blank_before_status("2026-01-01 was the day", "2026-01-01 was the day")

    def test_a_paragraph_opening_with_emphasis_or_a_dash_is_not_a_list_item(self) -> None:
        for last in ("**Bold** opening", "-5 degrees overnight", "+1 for this"):
            with self.subTest(last=last):
                self._assert_blank_before_status(last, last)

    def test_close_is_idempotent(self) -> None:
        entry = {"body": "1. step", "fields": {}}
        self.assertTrue(lessons.close_entry(entry, "x"))
        once = entry["body"]
        self.assertFalse(lessons.close_entry(entry, "x"))
        self.assertEqual(once, entry["body"])
        self.assertEqual("1. step\n\n" + STATUS, once)

    def test_an_empty_body_is_just_the_bullet(self) -> None:
        entry = {"body": "", "fields": {}}
        lessons.close_entry(entry, "x")
        self.assertEqual(STATUS, entry["body"])


if __name__ == "__main__":
    unittest.main()
