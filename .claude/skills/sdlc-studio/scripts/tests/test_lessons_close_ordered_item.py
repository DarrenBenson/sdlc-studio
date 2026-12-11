"""`lessons revalidate --close` leaves the log clean under markdownlint MD032.

MD032 wants a blank line before a list, so the appended Status bullet stays tight only after a
top-level unordered item it can continue. After an ordered item, an indented continuation line, a
nested item or a paragraph it needs a blank line. After a star or plus item the bullet takes that
marker, because markdownlint MD004 holds a document to the marker its first list used.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import shutil
import subprocess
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


class _CloseHelper(unittest.TestCase):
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



class CloseAfterOrderedItemTests(_CloseHelper):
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

    def test_after_a_dash_item_stays_tight(self) -> None:
        lines = self._close("- item")
        i = lines.index(STATUS)
        self.assertEqual("- item", lines[i - 1])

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


def _lint_problems(lines: list[str]) -> list[str]:
    """A stand-in for markdownlint MD004 (consistent) and MD032 over plain top-level lists."""
    problems: list[str] = []
    first = ""
    prev = ""
    for n, line in enumerate(lines, 1):
        m = re.match(r"([-*+])\s", line)
        if m:
            first = first or m.group(1)
            if m.group(1) != first:
                problems.append(f"{n}: MD004 {m.group(1)} after {first}")
            if prev.strip() and not re.match(r"\s*[-*+]\s|\s+\S", prev) and not prev.startswith("#"):
                problems.append(f"{n}: MD032 list not preceded by a blank line")
        elif line.strip() and not line.startswith(("  ", "\t", "#")) and re.match(r"[-*+]\s", prev):
            problems.append(f"{n}: MD032 list not followed by a blank line")
        prev = line
    return problems


class CloseStatusBulletTests(_CloseHelper):
    """The Status bullet follows the body's own list marker, and never joins a nested list."""

    def _status_line(self, lines: list[str]) -> int:
        return next(i for i, ln in enumerate(lines) if re.match(r"[-*+]\s+\*\*Status:\*\*", ln))

    def test_after_a_star_or_plus_item_the_log_lints_clean(self) -> None:
        for marker in ("*", "+"):
            with self.subTest(marker=marker):
                lines = self._close(f"{marker} first\n{marker} item")
                self.assertEqual([], _lint_problems(lines), lines)
                i = self._status_line(lines)
                self.assertEqual(f"{marker} item", lines[i - 1])
                self.assertEqual(f"{marker} **Status:** Closed - x", lines[i])

    def test_a_star_log_passes_the_real_markdownlint(self) -> None:
        root = Path(__file__).resolve().parents[5]
        exe = root / "node_modules" / ".bin" / "markdownlint"
        found = str(exe) if exe.exists() else shutil.which("markdownlint")
        if not found:
            self.skipTest("markdownlint is not installed")
        lines = self._close("* first\n* item")
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "log.md"
            md.write_text("\n".join(lines) + "\n", encoding="utf-8")
            done = subprocess.run([found, "-c", str(root / ".markdownlint.json"), str(md)],
                                  capture_output=True, text=True)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def test_a_star_close_is_recognised_and_idempotent(self) -> None:
        entry = {"body": "* item", "fields": {}}
        self.assertTrue(lessons.close_entry(entry, "x"))
        once = entry["body"]
        self.assertEqual("* item\n* **Status:** Closed - x", once)
        reread = {"body": once, "fields": {}}
        self.assertTrue(lessons.is_closed(reread))
        self.assertFalse(lessons.close_entry(reread, "x"))
        self.assertEqual(once, reread["body"])

    def test_after_a_nested_item_the_bullet_is_top_level(self) -> None:
        for last in ("  - nested", "    * deeper", "\t- tabbed"):
            with self.subTest(last=last):
                lines = self._close(f"- parent\n{last}")
                i = lines.index(STATUS)
                self.assertEqual("", lines[i - 1], lines)
                self.assertEqual(last, lines[i - 2])
                self.assertTrue(STATUS.startswith("- "))

    def test_a_dash_body_is_unchanged(self) -> None:
        lines = self._close("- a\n- b")
        i = lines.index(STATUS)
        self.assertEqual("- b", lines[i - 1])


if __name__ == "__main__":
    unittest.main()
