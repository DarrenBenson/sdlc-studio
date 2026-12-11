"""A shipped lesson, and a lesson `lessons.py add --global` writes, carry no unfilled template section.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the shared gitutil helper
import gitutil  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent.parent
LESSONS_DIR = SKILL_DIR / "lessons"
SCRIPT_PATH = SKILL_DIR / "scripts" / "lessons.py"
_spec = importlib.util.spec_from_file_location("lessons_placeholders_subject", SCRIPT_PATH)
assert _spec and _spec.loader
lessons = importlib.util.module_from_spec(_spec)
sys.modules["lessons_placeholders_subject"] = lessons
_spec.loader.exec_module(lessons)

PLACEHOLDER = re.compile(r"\{\{.*?\}\}", re.DOTALL)
TEMPLATE_TEXT = (LESSONS_DIR / "_template.md").read_text(encoding="utf-8")


def _lint(text: str) -> list[str]:
    """The shipped-lesson lint's placeholder check on one lesson's text: the writer's own rule."""
    return lessons.unfilled_placeholders(text, TEMPLATE_TEXT)


def _run(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = lessons.main(argv)
    return rc, out.getvalue(), err.getvalue()


class LessonPlaceholderTests(unittest.TestCase):
    def test_no_shipped_lesson_carries_a_placeholder_or_a_doubled_label(self) -> None:
        files = sorted(LESSONS_DIR.glob("LL*.md"))
        self.assertTrue(files, "no shipped lessons found")
        bad: list[str] = []
        for path in files:
            text = path.read_text(encoding="utf-8")
            if _lint(text):
                bad.append(f"{path.name}: unfilled placeholder")
            if re.search(r"\*\*Lesson\.\*\*\s*\*\*Lesson\.\*\*", text) or text.count("**Lesson.**") != 1:
                bad.append(f"{path.name}: **Lesson.** label is not exactly once")
        self.assertEqual(bad, [])

    def test_add_global_leaves_no_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ldir = root / "lessons"
            ldir.mkdir()
            (ldir / "_template.md").write_text(
                (LESSONS_DIR / "_template.md").read_text(encoding="utf-8"), encoding="utf-8")
            (ldir / "_index.md").write_text(
                "# Registry\n\n| ID | Title | Tags |\n| --- | --- | --- |\n\n## Notes\n",
                encoding="utf-8")
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["add", "-A"], cwd=root)
            rc, out, err = _run(["add", "--global", "--title", "Fill what you know",
                                 "--body", "State the rule once.", "--tags", "process",
                                 "--origin", "demo", "--lessons-dir", str(ldir)])
            self.assertEqual(rc, 0, err)
            written = ldir / "LL0001-fill-what-you-know.md"
            text = written.read_text(encoding="utf-8")
            self.assertIsNone(PLACEHOLDER.search(text), text)
            self.assertEqual(text.count("**Lesson.**"), 1)
            self.assertIn("**Lesson.** State the rule once.", text)
            self.assertNotIn("<!--", text)
            for label in ("**Incident.**", "**Runbook.**", "**Decay.**", "**Guard.**"):
                self.assertNotIn(label, text)

    def test_add_global_refuses_a_body_that_is_itself_a_placeholder(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ldir = root / "lessons"
            ldir.mkdir()
            (ldir / "_template.md").write_text(
                (LESSONS_DIR / "_template.md").read_text(encoding="utf-8"), encoding="utf-8")
            (ldir / "_index.md").write_text(
                "# Registry\n\n| ID | Title | Tags |\n| --- | --- | --- |\n\n## Notes\n",
                encoding="utf-8")
            gitutil.git(["init", "-q"], cwd=root)
            gitutil.git(["add", "-A"], cwd=root)
            rc, _, err = _run(["add", "--global", "--title", "T", "--body", "{{the rule}}",
                               "--lessons-dir", str(ldir)])
            self.assertEqual(rc, 2)
            self.assertIn("placeholder", err)
            self.assertEqual(list(ldir.glob("LL*.md")), [])


class QuotedTemplateSyntaxTests(unittest.TestCase):
    """A lesson may quote template syntax in a code span; an unfilled template placeholder is refused."""

    def _add(self, title: str, body: str) -> tuple[int, str, Path]:
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        root = Path(d.name)
        ldir = root / "lessons"
        ldir.mkdir()
        (ldir / "_template.md").write_text(
            (LESSONS_DIR / "_template.md").read_text(encoding="utf-8"), encoding="utf-8")
        (ldir / "_index.md").write_text(
            "# Registry\n\n| ID | Title | Tags |\n| --- | --- | --- |\n\n## Notes\n",
            encoding="utf-8")
        gitutil.git(["init", "-q"], cwd=root)
        gitutil.git(["add", "-A"], cwd=root)
        rc, _, err = _run(["add", "--global", "--title", title, "--body", body,
                           "--lessons-dir", str(ldir)])
        return rc, err, ldir

    def test_add_global_accepts_quoted_template_syntax(self) -> None:
        for body in ("Quote `{{name}}` in the template",
                     "Fenced:\n```\n{{ user.name }}\n```\nand `{{a}}` with `{{config.x}}`",
                     "Double ``{{`tick`}}`` span"):
            with self.subTest(body=body):
                rc, err, ldir = self._add("Quoting templates", body)
                self.assertEqual(rc, 0, err)
                text = next(ldir.glob("LL*.md")).read_text(encoding="utf-8")
                self.assertIn(body, text)

    def test_add_global_refuses_a_template_section_placeholder(self) -> None:
        for body in ("{{the generalisable rule, one or two sentences}}",
                     "Keep `{{the failure or friction that taught it}}` as is",
                     "Unfilled {{name}} outside a span",
                     "Unbalanced `tick then {{name}}",
                     "Span `ok` then {{name}}",
                     "Mismatched ``{{name}}` ticks"):
            with self.subTest(body=body):
                rc, err, ldir = self._add("T", body)
                self.assertEqual(rc, 2)
                self.assertIn("placeholder", err)
                self.assertEqual(list(ldir.glob("LL*.md")), [])

    def test_add_global_refuses_a_placeholder_in_the_title(self) -> None:
        rc, err, ldir = self._add("{{short title}}", "State the rule once.")
        self.assertEqual(rc, 2)
        self.assertEqual(list(ldir.glob("LL*.md")), [])

    def test_add_global_accepts_a_quoted_placeholder_in_the_title(self) -> None:
        rc, err, ldir = self._add("Quote `{{name}}` safely", "State the rule once.")
        self.assertEqual(rc, 0, err)

    def test_the_message_for_a_bare_placeholder_says_to_quote_it(self) -> None:
        rc, err, _ = self._add("T", "Unfilled {{name}} outside a span")
        self.assertEqual(rc, 2)
        self.assertIn("quote template syntax inside a code span", err)

    def test_the_message_for_a_quoted_template_placeholder_says_it_is_refused_in_a_span(self) -> None:
        rc, err, _ = self._add("T", "Keep `{{the failure or friction that taught it}}` as is")
        self.assertEqual(rc, 2)
        self.assertIn("refused even inside a code span", err)
        self.assertNotIn("quote template syntax inside a code span", err)


class WriterAndLintAgreeTests(unittest.TestCase):
    """The writer and the shipped-lesson lint apply one rule: what `add --global` writes passes the lint."""

    ACCEPTED = ("Quote `{{name}}` in the template",
                "Fenced:\n```\n{{ user.name }}\n```\nend",
                "Double ``{{`tick`}}`` span")
    REFUSED = ("{{the generalisable rule, one or two sentences}}",
               "Keep `{{the failure or friction that taught it}}` as is",
               "Unfilled {{name}} outside a span",
               "`one\n\n{{x}}\n\ntwo`",
               "Escaped \\`{{x}}\\` ticks")

    def _render(self, body: str) -> str:
        return lessons.render_global_lesson(TEMPLATE_TEXT, "LL9999", "T", ["process"], body,
                                            "demo", "2026-01-01")

    def test_a_lesson_the_writer_accepts_passes_the_lint(self) -> None:
        for body in self.ACCEPTED:
            with self.subTest(body=body):
                self.assertEqual(lessons.unfilled_placeholders(self._render(body), TEMPLATE_TEXT), [])
                self.assertEqual(_lint(self._render(body)), [])

    def test_a_lesson_the_writer_refuses_fails_the_lint(self) -> None:
        for body in self.REFUSED:
            with self.subTest(body=body):
                self.assertTrue(lessons.unfilled_placeholders(self._render(body), TEMPLATE_TEXT))
                self.assertTrue(_lint(self._render(body)))


class UnfilledPlaceholderRuleTests(unittest.TestCase):
    """Pins of `unfilled_placeholders` itself: whitespace, paragraph breaks and escapes."""

    def _refused(self, content: str) -> list[str]:
        return lessons.unfilled_placeholders(content, TEMPLATE_TEXT)

    def test_a_template_placeholder_is_refused_in_a_span_whatever_its_whitespace(self) -> None:
        for quoted in ("{{the  failure or friction that taught it}}",
                       "{{the failure or\nfriction that taught it}}",
                       "{{the\tfailure   or friction that taught it}}"):
            with self.subTest(quoted=quoted):
                self.assertEqual(self._refused(f"see `{quoted}` here"), [quoted])

    def test_a_backtick_pair_across_a_blank_line_is_not_a_code_span(self) -> None:
        for gap in ("\n\n", "\n  \n", "\n\t\n"):
            with self.subTest(gap=repr(gap)):
                self.assertEqual(self._refused(f"`one{gap}{{{{x}}}}{gap}two`"), ["{{x}}"])

    def test_an_escaped_backtick_does_not_open_a_code_span(self) -> None:
        self.assertEqual(self._refused("a \\`{{x}}\\` b"), ["{{x}}"])

    def test_a_quoted_placeholder_in_a_one_paragraph_span_still_passes(self) -> None:
        self.assertEqual(self._refused("a `{{x}}` and `two\nlines {{y}}` b"), [])


if __name__ == "__main__":
    unittest.main()
