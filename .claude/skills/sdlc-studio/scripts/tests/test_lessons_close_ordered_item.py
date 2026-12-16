"""`lessons revalidate --close` leaves the log clean under markdownlint MD032.

MD032 wants a blank line before a list, so the appended Status bullet stays tight only after a
top-level unordered item it can continue. After an ordered item, an indented continuation line, a
nested item or a paragraph it needs a blank line. After a star or plus item the bullet takes that
marker, because markdownlint MD004 holds a document to the marker its first list used.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lessons.py
from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
    """A stand-in for markdownlint MD004 (consistent) and MD032 over plain top-level lists. It
    passes over a backtick or tilde fence, an HTML comment and a raw HTML block opened at column
    zero (`<pre>` to its closing tag, any other tag line to the next blank line), which hold no
    list items."""
    problems: list[str] = []
    first = ""
    prev = ""
    fence = ""
    in_comment = False
    html = ""  # the closing text of an open raw HTML block, or "\n" for one a blank line ends
    for n, line in enumerate(lines, 1):
        if fence:
            fence = "" if re.match(rf"{re.escape(fence)}{fence[0]}*\s*$", line) else fence
            continue
        if html:
            html = "" if (not line.strip() if html == "\n" else html in line) else html
            prev = line
            continue
        if re.match(r"<[A-Za-z/]", line):
            html = "\n" if not line.startswith("<pre") or "</pre>" in line else "</pre>"
            prev = line
            continue
        if in_comment or line.startswith("<!--"):
            in_comment = "-->" not in line
            prev = line
            continue
        opener = re.match(r"(`{3,}|~{3,})", line)
        if opener:
            fence = opener.group(1)
            prev = line
            continue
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


def _markdownlint() -> str | None:
    """`MARKDOWNLINT_BIN`, else PATH, else this checkout's node_modules; None when absent."""
    mdl = (os.environ.get("MARKDOWNLINT_BIN") or shutil.which("markdownlint")
           or str(Path(__file__).resolve().parents[5] / "node_modules/.bin/markdownlint"))
    return mdl if Path(mdl).exists() else None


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
        found = _markdownlint()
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

    def test_a_dash_body_is_unchanged(self) -> None:
        lines = self._close("- a\n- b")
        i = lines.index(STATUS)
        self.assertEqual("- b", lines[i - 1])


class NestedItemCloseTests(_CloseHelper):
    """After a nested item the Status bullet is written top-level, under a blank line."""

    def test_the_bullet_asserted_is_the_one_written(self) -> None:
        for last in ("  - nested", "    * deeper", "\t- tabbed"):
            with self.subTest(last=last):
                lines = self._close(f"- parent\n{last}")
                written = [ln for ln in lines if re.match(r"\s*[-*+]?\s*\*\*Status:\*\*", ln)]
                self.assertEqual([STATUS], written, lines)
                i = lines.index(written[0])
                self.assertEqual(["", last], [lines[i - 1], lines[i - 2]], lines)


class StarLogEdgeTests(_CloseHelper):
    """A nested item keeps its list's marker, and a thematic break is not an item to continue."""

    def _written(self, lines: list[str]) -> list[str]:
        return [ln for ln in lines if re.match(r"\s*[-*+]?\s*\*\*Status:\*\*", ln)]

    def _real_lint(self, lines: list[str]) -> None:
        """Run the real markdownlint over the closed log when it is installed. Every caller
        asserts `_lint_problems` first, which reads fences and comments, so the MD004 and MD032
        check runs either way; a skip here would leave a criterion's Verify line partly run."""
        found = _markdownlint()
        if not found:
            return
        root = Path(__file__).resolve().parents[5]
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "log.md"
            md.write_text("\n".join(lines) + "\n", encoding="utf-8")
            done = subprocess.run([found, "-c", str(root / ".markdownlint.json"), str(md)],
                                  capture_output=True, text=True)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)

    def test_a_nested_star_item_keeps_the_star_marker(self) -> None:
        # (marker, tail, lint with the real markdownlint): four-space and tab indents trip
        # MD007 and MD010 on their own, so only the two-space shapes go to the real linter.
        cases = [("*", "    * nested", False), ("*", "  * nested", True),
                 ("*", "\t* tabbed", False), ("+", "  + nested", True),
                 ("*", "    - dash nested", False), ("*", "\n  more text", True)]
        for marker, tail, real in cases:
            with self.subTest(marker=marker, tail=tail):
                lines = self._close(f"{marker} first\n{marker} parent\n{tail}")
                written = self._written(lines)
                self.assertEqual([f"{marker} **Status:** Closed - x"], written, lines)
                i = lines.index(written[0])
                self.assertEqual(["", tail.lstrip("\n")], [lines[i - 1], lines[i - 2]], lines)
                self.assertEqual([], _lint_problems(lines), lines)
                if real:
                    self._real_lint(lines)

    def test_a_paragraph_after_a_star_list_keeps_the_star(self) -> None:
        lines = self._close("* item\n\nProse.\n\n    code")
        self.assertEqual(["* **Status:** Closed - x"], self._written(lines), lines)

    def test_a_thematic_break_is_not_a_list_item(self) -> None:
        for brk in ("* * *", "- - -", "*  *  *", "* * * *", "-\t-\t-"):
            with self.subTest(brk=brk):
                lines = self._close(f"Prose.\n\n{brk}")
                self.assertEqual([STATUS], self._written(lines), lines)
                i = lines.index(STATUS)
                self.assertEqual(["", brk], [lines[i - 1], lines[i - 2]], lines)
                if "\t" not in brk:
                    self._real_lint(lines)

    def test_a_star_item_opening_with_bold_is_still_an_item(self) -> None:
        for last in ("* **Added:** 2026-01-01", "- --flag is gone", "* * item"):
            with self.subTest(last=last):
                lines = self._close(last)
                i = next(n for n, ln in enumerate(lines) if "**Status:**" in ln)
                self.assertEqual([last, f"{last[0]} **Status:** Closed - x"],
                                 [lines[i - 1], lines[i]], lines)

    def test_a_star_item_before_a_thematic_break_is_not_continued(self) -> None:
        lines = self._close("* item\n\n* * *")
        i = lines.index("* **Status:** Closed - x")
        self.assertEqual(["", "* * *"], [lines[i - 1], lines[i - 2]], lines)


class StarLogMarkerTests(_CloseHelper):
    """The Status bullet takes the log's own list marker however the body ends."""

    def test_star_log_after_paragraph_or_break_gets_a_star_bullet(self) -> None:
        cases = {
            "a paragraph": "* first\n* item\n\nProse.",
            "a thematic break": "* first\n* item\n\n---",
            "a starred break": "* item\n\n* * *",
            "a paragraph then a break": "+ item\n\nProse.\n\n___",
            "an ordered item after a paragraph": "* item\n\nProse.\n\n1. step",
            "a fence holding a dash line": "* a\n\n```text\n- b\n```\n\nProse.",
            "a comment holding a dash line": "* a\n\n<!--\n- b\n-->\n\nProse.",
        }
        for name, body in cases.items():
            with self.subTest(name):
                lines = self._close(body)
                marker = body[0]
                written = [ln for ln in lines if "**Status:**" in ln]
                self.assertEqual([f"{marker} **Status:** Closed - x"], written, lines)
                i = lines.index(written[0])
                self.assertEqual(["", body.splitlines()[-1]], [lines[i - 1], lines[i - 2]],
                                 lines)
                self.assertEqual([], _lint_problems(lines), lines)
                StarLogEdgeTests._real_lint(self, lines)

    def test_a_log_with_no_unordered_item_still_takes_a_dash(self) -> None:
        for body in ("Prose.", "Prose.\n\n* * *", "1. step\n\nProse.", "Prose.\n\n    * code"):
            with self.subTest(body=body):
                lines = self._close(body)
                self.assertEqual([STATUS], [ln for ln in lines if "**Status:**" in ln], lines)

    def test_the_nearest_item_above_sets_the_marker(self) -> None:
        lines = self._close("- first\n\nProse.\n\n* second\n\nMore prose.")
        self.assertEqual(["* **Status:** Closed - x"],
                         [ln for ln in lines if "**Status:**" in ln], lines)


class FencedBodyMarkerTests(_CloseHelper):
    """A list-looking line inside a fence or an HTML comment is not an item: it neither sets
    the Status bullet's marker nor keeps the bullet tight. An unclosed fence runs to the end of
    the body, so the bullet written after it, under a blank line, still falls inside the fence."""

    def test_an_unclosed_fence_keeps_no_bullet_tight(self) -> None:
        entry = {"body": "* a\n\n```\n- b", "fields": {}}
        lessons.close_entry(entry, "x")
        self.assertEqual("* a\n\n```\n- b\n\n* **Status:** Closed - x", entry["body"])

    def test_an_indented_comment_opener_is_code_not_a_comment(self) -> None:
        # Four columns past its container a `<!--` is indented code (or paragraph text), so the
        # item after it is real: the bullet takes its marker and follows it tight. Inside the
        # `* a` item the opener is a comment, but the column-zero `- b` ends the item and it.
        cases = {
            "four spaces after a paragraph": ("Prose.\n\n    <!--\n* b", "*"),
            "a tab after a paragraph": ("Prose.\n\n\t<!--\n* b", "*"),
            "four spaces inside a star item": ("* a\n\n    <!--\n- b", "-"),
            "four spaces under a paragraph line": ("Prose.\n    <!--\n+ b", "+"),
        }
        for name, (body, marker) in cases.items():
            with self.subTest(name):
                lines = self._close(body)
                written = [ln for ln in lines if "**Status:**" in ln]
                self.assertEqual([f"{marker} **Status:** Closed - x"], written, lines)
                i = lines.index(written[0])
                self.assertEqual(body.splitlines()[-1], lines[i - 1], lines)
                if body.startswith("Prose."):
                    self.assertEqual([], _lint_problems(lines), lines)
        # The control: three spaces in, the opener is a comment, so `* b` is no item.
        lines = self._close("Prose.\n\n   <!--\n* b")
        i = lines.index(STATUS)
        self.assertEqual(["", "* b"], [lines[i - 1], lines[i - 2]], lines)

    def test_a_fence_in_a_list_item_ends_with_the_item(self) -> None:
        lines = self._close("* a\n\n  ```text\n  - x\n* b")
        i = lines.index("* **Status:** Closed - x")
        self.assertEqual("* b", lines[i - 1], lines)
        self.assertEqual([], _lint_problems(lines), lines)

    def test_a_fenced_or_commented_line_does_not_set_the_marker(self) -> None:
        cases = {
            "a backtick fence holding a plus line": "- item\n\n```text\n+ y\n```\n\nProse.",
            "a tilde fence holding a star line": "- item\n\n~~~text\n* y\n~~~\n\nProse.",
            "a comment holding a star line": "- item\n\n<!--\n* x\n-->",
            "a one-line comment holding a star": "- item\n\n<!-- * x -->\n\nProse.",
            "a tilde line inside a backtick fence": "- item\n\n```text\n~~~\n+ y\n```",
            "a shorter closer inside a longer fence": "- item\n\n````text\n```\n* y\n````",
            "a closer with an info string": "- item\n\n```text\n```md\n* y\n```",
        }
        for name, body in cases.items():
            with self.subTest(name):
                lines = self._close(body)
                self.assertEqual([STATUS], [ln for ln in lines if ln.startswith(
                    ("- **Status:**", "* **Status:**", "+ **Status:**"))], lines)
                i = lines.index(STATUS)
                self.assertEqual(["", body.splitlines()[-1]], [lines[i - 1], lines[i - 2]],
                                 lines)
                self.assertEqual([], _lint_problems(lines), lines)
                StarLogEdgeTests._real_lint(self, lines)

    def test_an_inline_span_opens_no_fence(self) -> None:
        lines = self._close("```x``` inline\n\n* b\n\nProse.")
        self.assertEqual(["* **Status:** Closed - x"],
                         [ln for ln in lines if "**Status:**" in ln], lines)

    def test_the_in_house_check_reads_fences_and_comments(self) -> None:
        self.assertEqual([], _lint_problems(["- a", "", "```", "+ b", "```"]))
        self.assertEqual([], _lint_problems(["- a", "", "<!--", "* b", "-->"]))
        self.assertEqual([], _lint_problems(["- a", "", "<div>", "* b", "</div>"]))
        self.assertEqual([], _lint_problems(["- a", "", "<pre>", "", "* b", "</pre>"]))
        self.assertTrue(_lint_problems(["- a", "", "<div>", "", "* b"]))
        self.assertTrue(_lint_problems(["- a", "", "+ b"]))


class RawHtmlBodyMarkerTests(_CloseHelper):
    """A list-looking line inside a raw HTML block (`<details>`, `<pre>`, `<div>` and the rest
    of CommonMark's kinds) is not an item, so it sets no Status marker and keeps no bullet
    tight; a block that ends, at its blank line or with its list item, hands both back."""

    def test_a_line_in_a_raw_html_block_does_not_set_the_marker(self) -> None:
        # (body, the line the bullet follows, whether a blank line comes between)
        cases = {
            "details": ("* a\n\n<details><summary>More</summary>\n- b\n</details>",
                        "</details>", True),
            "pre": ("* a\n\n<pre>\n- b\n</pre>", "</pre>", True),
            "div": ("* a\n\n<div>\n- b\n</div>", "</div>", True),
            "pre holding a blank line": ("* a\n\n<pre>\n\n- b\n</pre>", "</pre>", True),
            "a tag with attributes": ('* a\n\n<DIV class="x">\n- b\n</DIV>', "</DIV>", True),
            "a lone inline tag": ("* a\n\n<span>\n- b\n</span>", "</span>", True),
            "a block left open at the end": ("* a\n\n<details>\n- b", "- b", True),
            "a block that ends at its blank line": (
                "* a\n\n<div>\n- b\n</div>\n\n* c", "* c", False),
            "a block in a list item ends with the item": (
                "* a\n\n  <div>\n  - x\n* c", "* c", False),
            "a lone tag inside a paragraph opens no block": ("* a\n<span>\n* c", "* c", False),
            "a one-line comment closes on its own line": (
                "* a\n\n<!-- note -->\n\n* c", "* c", False),
            "a block tag interrupts a paragraph": (
                "* a\n\nProse.\n<div>\n- b\n</div>", "</div>", True),
        }
        for name, (body, before, blank) in cases.items():
            with self.subTest(name):
                lines = self._close(body)
                written = [ln for ln in lines if "**Status:**" in ln]
                self.assertEqual(["* **Status:** Closed - x"], written, lines)
                i = lines.index(written[0])
                self.assertEqual([before, ""] if blank else [before],
                                 lines[i - 2:i] if blank else lines[i - 1:i], lines)
                self.assertEqual([], _lint_problems(lines), lines)
                StarLogEdgeTests._real_lint(self, lines)


class RealMarkdownlintTests(unittest.TestCase):
    """The real-linter test resolves markdownlint as the sibling tests do."""

    def _fake_linter(self, tmp: str, name: str) -> tuple[Path, Path]:
        calls = Path(tmp) / f"{name}.calls"
        exe = Path(tmp) / name / "markdownlint"
        exe.parent.mkdir()
        exe.write_text(f"#!/bin/sh\necho \"$@\" >> '{calls}'\nexit 0\n", encoding="utf-8")
        exe.chmod(0o755)
        return exe, calls

    def test_the_linter_is_found_through_markdownlint_bin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            chosen, chosen_calls = self._fake_linter(tmp, "bin")
            on_path, path_calls = self._fake_linter(tmp, "path")
            env = {"MARKDOWNLINT_BIN": str(chosen), "PATH": str(on_path.parent)}
            with mock.patch.dict(os.environ, env):
                self.assertEqual(str(chosen), _markdownlint())
                result = unittest.TestResult()
                CloseStatusBulletTests("test_a_star_log_passes_the_real_markdownlint").run(result)
            self.assertEqual(([], [], []), (result.skipped, result.failures, result.errors))
            self.assertTrue(chosen_calls.exists())
            self.assertFalse(path_calls.exists())
            with mock.patch.dict(os.environ, {"PATH": str(on_path.parent)}):
                os.environ.pop("MARKDOWNLINT_BIN", None)
                self.assertEqual(str(on_path), _markdownlint())


class ThematicBreakEdgeTests(_CloseHelper):
    """A thematic break takes three markers, may end in spaces or a tab, and is never an item."""

    def test_the_break_pattern_is_pinned(self) -> None:
        for line, item in (("* *", True), ("* * *", False), ("* * * ", False), ("- - -\t", False),
                           ("***", False), ("* a", True), ("- -", True)):
            with self.subTest(line=line):
                self.assertEqual(lessons._top_level_item(line), item)

    def test_a_break_after_a_star_list_takes_the_star_marker_after_a_blank(self) -> None:
        lines = self._close("* first\n* * *")
        i = lines.index("* **Status:** Closed - x")
        self.assertEqual(["", "* * *", "* first"], [lines[i - 1], lines[i - 2], lines[i - 3]], lines)


class CensusSubjectSelectionTests(unittest.TestCase):
    """A lessons.py change selects this module at commit time (BG1987). It loads lessons.py
    under the spec name `lessons_close_ordered`, which the gate's loader pattern does not map
    to the script, so the `test-census-subject` marker in its head is the only route by which
    `gate.select_tests` reaches it from lessons.py."""

    def test_a_lessons_change_selects_this_module(self):
        scripts = Path(__file__).resolve().parents[1]
        root = scripts.parents[3]
        with mock.patch.object(sys, "path", [str(scripts)] + sys.path):
            import gate
        # The path as a plain string: `scripts / "x.py"` is itself a load the gate reads,
        # which would select this module whatever its marker said.
        changed = ".claude/skills/sdlc-studio/scripts/lessons.py"
        r = gate.select_tests(str(root), [changed])
        self.assertTrue(r["resolved"], r["reason"])
        self.assertIn(Path(__file__).resolve().relative_to(root).as_posix(), r["selectors"])


if __name__ == "__main__":
    unittest.main()
