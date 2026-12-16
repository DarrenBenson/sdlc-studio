"""A shipped lesson, and a lesson `lessons.py add --global` writes, carry no unfilled template section.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lessons.py
from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import sys
import tempfile
import time
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the shared gitutil helper
import gitutil  # noqa: E402

try:
    import pytest
    #: A bound on a wall-clock duration measures the machine's load beside the parallel pass, so
    #: it runs in the serial phase at push and is left out of a commit's pytest run.
    serial = pytest.mark.serial_only
    boundary = pytest.mark.boundary_only
except ImportError:     # the unittest runner deselects nothing, so there is no marker to set
    def serial(test):
        return test
    boundary = serial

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


def _lint_lessons_dir(lessons_dir: Path) -> list[str]:
    """The shipped-lesson lint over every `LL*.md` file in `lessons_dir`: one problem per line."""
    bad: list[str] = []
    for path in sorted(lessons_dir.glob("LL*.md")):
        text = path.read_text(encoding="utf-8")
        if _lint(text):
            bad.append(f"{path.name}: unfilled placeholder")
        if re.search(r"\*\*Lesson\.\*\*\s*\*\*Lesson\.\*\*", text) or text.count("**Lesson.**") != 1:
            bad.append(f"{path.name}: **Lesson.** label is not exactly once")
    return bad


def _run(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = lessons.main(argv)
    return rc, out.getvalue(), err.getvalue()


class LessonPlaceholderTests(unittest.TestCase):
    def test_no_shipped_lesson_carries_a_placeholder_or_a_doubled_label(self) -> None:
        self.assertTrue(sorted(LESSONS_DIR.glob("LL*.md")), "no shipped lessons found")
        self.assertEqual(_lint_lessons_dir(LESSONS_DIR), [])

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
                     "Double ``{{`tick`}}`` span",
                     "Fenced:\n```\n{{ user.name }}\n\nmore\n```\nend",
                     "Jinja:\n```jinja\n{% if x %}\n{{ a.b }}\n\n{{ c.d }}\n{% endif %}\n```\nend",
                     "Long fence:\n````\n```\n{{ x.y }}\n\n```\n````\nend",):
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
                     "Mismatched ``{{name}}` ticks",
                     "Unclosed fence:\n```\n{{ user.name }}\n\nmore",
                     "Short close:\n````\n{{ user.name }}\n```\nend",
                     "Tilde fence:\n~~~\n{{ user.name }}\n~~~\nend",
                     "Fence then:\n```\n`ok`\n```\nand {{ user.name }} outside",
                     "Fence keeps own:\n```\n\n{{the failure or friction that taught it}}\n```\nend"):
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
    """What `add --global` writes, the shipped-lesson lint passes, read from the written file.

    Each body goes through the CLI writer into a lessons directory, and the lint scans that
    directory as it scans the shipped registry, so a lint that drifts from the writer's rule
    (a bare `{{...}}` search, say) fails here even while no shipped lesson quotes a placeholder.
    """

    ACCEPTED = ("Quote `{{name}}` in the template",
                "Fenced:\n```\n{{ user.name }}\n```\nend",
                "Fenced:\n```\n{{ user.name }}\n\nmore\n```\nend",
                "Double ``{{`tick`}}`` span")
    REFUSED = (("{{the generalisable rule, one or two sentences}}",
                ["{{the generalisable rule, one or two sentences}}"]),
               ("Keep `{{the failure or friction that taught it}}` as is",
                ["{{the failure or friction that taught it}}"]),
               ("Unfilled {{name}} outside a span", ["{{name}}"]),
               ("`one\n\n{{x}}\n\ntwo`", ["{{x}}"]),
               ("Escaped \\`{{x}}\\` ticks", ["{{x}}"]))

    def _add(self, body: str) -> tuple[int, Path]:
        return QuotedTemplateSyntaxTests._add(self, "Quoting templates", body)[0::2]

    def test_a_lesson_the_writer_accepts_passes_the_lint(self) -> None:
        for body in self.ACCEPTED:
            with self.subTest(body=body):
                rc, ldir = self._add(body)
                self.assertEqual(rc, 0)
                self.assertEqual(len(list(ldir.glob("LL*.md"))), 1)
                self.assertEqual(_lint_lessons_dir(ldir), [])

    def test_a_lesson_the_writer_refuses_fails_the_lint(self) -> None:
        for body, expected in self.REFUSED:
            with self.subTest(body=body):
                rc, ldir = self._add(body)
                self.assertEqual(rc, 2)
                self.assertEqual(list(ldir.glob("LL*.md")), [])
                rendered = lessons.render_global_lesson(TEMPLATE_TEXT, "LL0001", "T", ["process"],
                                                        body, "demo", "2026-01-01")
                (ldir / "LL0001-t.md").write_text(rendered, encoding="utf-8")
                self.assertEqual(_lint(rendered), expected)
                self.assertEqual(_lint_lessons_dir(ldir), ["LL0001-t.md: unfilled placeholder"])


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

    def test_a_backtick_fence_holding_a_blank_line_is_one_code_block(self) -> None:
        self.assertEqual(self._refused("Fenced:\n```\n{{ user.name }}\n\nmore\n```\n"), [])
        self.assertEqual(self._refused("```py\n{{ a }}\n\n\n{{ b }}\n```"), [])
        self.assertEqual(self._refused("```\n{{ a }}\n\n```\nthen {{ b }}"), ["{{ b }}"])

    def test_a_quoted_placeholder_in_a_one_paragraph_span_still_passes(self) -> None:
        self.assertEqual(self._refused("a `{{x}}` and `two\nlines {{y}}` b"), [])

    def test_a_fence_closes_only_on_a_bare_line_of_as_many_backticks_indented_at_most_three(self) -> None:
        # Each body holds a blank line, so no inline span can stand in for the fence.
        for body in ("```\n\n{{ x }}\n``````\nend", "```\n\n{{ x }}\n   ```\nend",
                     "   ```\n\n{{ x }}\n```\nend"):
            with self.subTest(body=body):
                self.assertEqual(self._refused(body), [])
        for body in ("```\n\n{{ x }}\n    ```\nend", "```\n\n{{ x }}\n```py\nend",
                     "    ```\n\n{{ x }}\n```\nend", "`\n\n{{ x }}\n`",
                     "``\n\n{{ x }}\n``"):
            with self.subTest(body=body):
                self.assertEqual(self._refused(body), ["{{ x }}"])


class EmptyFenceTests(unittest.TestCase):
    """An empty backtick fence closes on its own closing line, not on the next fence line."""

    def _add(self, body: str) -> tuple[int, str, Path]:
        return QuotedTemplateSyntaxTests._add(self, "Empty fences", body)

    def test_an_empty_fence_does_not_exempt_later_prose(self) -> None:
        body = "Empty:\n```\n```\n{{ a.b }} in prose\n```\nmore\n```\nend"
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 2, err)
        self.assertIn("quote template syntax inside a code span", err)
        self.assertEqual(list(ldir.glob("LL*.md")), [])
        self.assertEqual(_lint(body), ["{{ a.b }}"])

    def test_an_empty_fence_keeps_a_later_fence_exempt(self) -> None:
        body = "Empty:\n```\n```\nprose\n\n```\ncode {{ c.d }}\n```\nend"
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 0, err)
        self.assertIn(body, next(ldir.glob("LL*.md")).read_text(encoding="utf-8"))
        self.assertEqual(_lint(body), [])

    def test_a_placeholder_between_two_closed_fences_is_refused(self) -> None:
        body = "Fenced:\n```\na\n```\n{{ x.y }} in prose\n```\nb\n```\nend"
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 2, err)
        self.assertIn("quote template syntax inside a code span", err)
        self.assertEqual(list(ldir.glob("LL*.md")), [])
        self.assertEqual(_lint(body), ["{{ x.y }}"])


class FenceCloserTrailingSpaceTests(unittest.TestCase):
    """A closing fence line may end in spaces and tabs and still closes its fence."""

    def _add(self, body: str) -> tuple[int, str, Path]:
        return QuotedTemplateSyntaxTests._add(self, "Closer trailing space", body)

    def test_a_closer_with_trailing_space_and_tab_closes_the_fence(self) -> None:
        body = "Fenced:\n```\n\n{{ a.b }}\n``` \t\nend"
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 0, err)
        self.assertEqual(_lint(body), [])


class RefusalNamesPlaceholderTests(unittest.TestCase):
    """The refusal names what it refuses, a fence's info string is prose, and the scan is linear."""

    def _add(self, body: str) -> tuple[int, str, Path]:
        return QuotedTemplateSyntaxTests._add(self, "Named refusals", body)

    def test_refusal_message_names_the_placeholder(self) -> None:
        for body, named in (("Unfilled {{name}} and {{ other.x }} here", ["{{name}}", "{{ other.x }}"]),
                            ("Keep `{{the failure or friction that taught it}}` as is",
                             ["{{the failure or friction that taught it}}"])):
            with self.subTest(body=body):
                rc, err, ldir = self._add(body)
                self.assertEqual(rc, 2, err)
                self.assertEqual(list(ldir.glob("LL*.md")), [])
                self.assertTrue(err.rstrip().endswith(": " + ", ".join(named)), err)

    def test_placeholder_in_fence_info_string_is_refused(self) -> None:
        body = "Fenced:\n```{{ lang }}\n{{ user.name }}\n```\nend"
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 2, err)
        self.assertIn("quote template syntax inside a code span", err)
        self.assertIn("{{ lang }}", err)
        self.assertNotIn("{{ user.name }}", err)
        self.assertEqual(list(ldir.glob("LL*.md")), [])
        self.assertEqual(_lint(body), ["{{ lang }}"])
        # A template placeholder in the info string is named once, not once as prose and once
        # as code; a plain info string still exempts the body.
        self.assertEqual(_lint("```{{step}}\nx\n```"), ["{{step}}"])
        self.assertEqual(_lint("```py {{ a }} b\n{{ c }}\n```"), ["{{ a }}"])
        self.assertEqual(_lint("```py\n{{ c }}\n```"), [])

    def test_a_fence_runs_past_a_shorter_closing_line(self) -> None:
        self.assertEqual(_lint("````\n{{ a }}\n```\n{{ b }}\n````\nend {{ c }}"), ["{{ c }}"])

    def test_a_backtick_in_the_info_string_opens_no_fence(self) -> None:
        """A backtick fence's info string may not hold a backtick (CommonMark), so a line of
        three backticks followed by `a`b` opens no fence and the bare placeholder below it is
        refused by the writer and the lint alike. The control differs only in that backtick: it
        opens a fence, so the same placeholder is quoted and passes, and the case is held by the
        info string's exclusion rather than by the blank line or the closer."""
        body = "Text:\n```a`b\n\n{{ x.y }}\n```\nend"
        self.assertEqual(lessons._code_spans(body), [])
        rc, err, ldir = self._add(body)
        self.assertEqual(rc, 2, err)
        self.assertIn("quote template syntax inside a code span", err)
        self.assertTrue(err.rstrip().endswith(": {{ x.y }}"), err)
        self.assertEqual(list(ldir.glob("LL*.md")), [])
        self.assertEqual(_lint(body), ["{{ x.y }}"])

        control = body.replace("```a`b", "```ab")
        self.assertEqual([info for _, _, info, _ in lessons._code_spans(control)], ["ab"])
        rc, err, ldir = self._add(control)
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(list(ldir.glob("LL*.md"))), 1)
        self.assertEqual(_lint(control), [])

    @serial
    @boundary
    def test_unclosed_fence_scan_is_linear(self) -> None:
        """The fence scan used to retry every unclosed opener to the end of the text, so the
        time grew with the square of the openers; one pass doubles at most with them. Each
        shape ends in prose holding a placeholder, so a scan that exempts everything after an
        unclosed opener fails too."""
        def best(content: str) -> float:
            spent = []
            for _ in range(3):
                t = time.perf_counter()
                self.assertEqual(_lint(content), ["{{ tail }}"])
                spent.append(time.perf_counter() - t)
            return min(spent)

        for shape in ("```py\n\n", "```py\n"):
            with self.subTest(shape=shape):
                small = best(shape * 3000 + "then {{ tail }}")
                self.assertLess(small, 0.25, f"3,000 openers took {small:.2f}s")
                large = best(shape * 6000 + "then {{ tail }}")
                self.assertLess(large, 3 * small + 0.01,
                                f"6,000 openers took {large:.3f}s against {small:.3f}s for 3,000")


class CensusSubjectSelectionTests(unittest.TestCase):
    """A lessons.py change selects this module at commit time (BG1987). It loads lessons.py
    under the spec name `lessons_placeholders_subject`, which the gate's loader pattern does
    not map to the script, so the `test-census-subject` marker in its head is the only route
    by which `gate.select_tests` reaches it from lessons.py."""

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
