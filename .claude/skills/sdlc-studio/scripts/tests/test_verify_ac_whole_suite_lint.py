"""`verify_ac lint` judges a Verify line that runs a whole suite.

A new line that runs `npm test`, a bare `npx vitest run`, a bare `npx playwright test` or a whole
pytest module is warned, naming the narrower form. A config key arms a refusal, and a recorded
escape line naming why the subject is the whole suite lets a genuine one through. Only a story
still being authored is judged: a closed story is history and is never rewritten or refused.

Every case runs the shipped `lint` verb on a throwaway story and reads its output and exit code.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import verify_ac  # noqa: E402

WHOLE = [
    "shell npm test",
    "shell npx vitest run",
    "shell npx playwright test",
    "pytest tests/test_x.py",
]
NARROW = [
    "pytest tests/test_x.py::C::test_y",
    'shell npx vitest run src/a.test.ts -t "name"',
    "shell npx playwright test --grep @tag",
    "shell npx playwright test --grep=@tag",
    "pytest -k name tests/test_x.py",
    "shell npx playwright test e2e/a.spec.ts",
]


def _story(lines: list[str], status: str = "Ready", escape: str | None = None) -> str:
    out = [f"# US9001: fixture\n\n> **Status:** {status}\n\n## Acceptance Criteria\n"]
    for n, line in enumerate(lines, 1):
        out.append(f"### AC{n}: case {n}\n\n- **Given** g\n- **Then** t\n- **Verify:** {line}\n")
        if escape is not None:
            out.append(f"- **Whole-suite:** {escape}\n")
    return "\n".join(out)


def _lint(text: str, armed: bool = False) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        story = root / "sdlc-studio" / "stories" / "US9001-fixture.md"
        story.write_text(text, encoding="utf-8")
        if armed:
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "quality:\n  refuse_whole_suite_verify: true\n", encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = verify_ac.main(["lint", "--root", str(root), "--story", str(story)])
        return code, out.getvalue(), err.getvalue()


class WholeSuiteLintTests(unittest.TestCase):
    def test_whole_suite_lines_warn_and_name_the_narrower_form(self) -> None:
        code, out, _ = _lint(_story(WHOLE))
        self.assertEqual(code, 0, out)
        for line in WHOLE:
            self.assertIn(f"{line!r}\n    -> whole-suite", out)
        self.assertIn("pytest node id", out)
        self.assertIn("`vitest <file> -t \"name\"`", out)
        self.assertIn("`shell npx playwright test --grep @tag`", out)
        self.assertNotIn("REFUSED", out)

    def test_the_npm_advice_reads_exactly(self) -> None:
        npm = ("run one file and one test directly (`vitest <file> -t \"name\"`, "
               "or a pytest node id)")
        self.assertEqual(verify_ac._WHOLE_SUITE_NARROWER["npm"], npm)
        self.assertEqual(
            verify_ac.lint_whole_suite("shell npm test"),
            "this line runs a whole suite, so any failure anywhere fails the criterion and a run "
            f"costs the whole suite: {npm}. If the whole suite really is the subject, add "
            "`- **Whole-suite:** <why>` under the Verify line")

    def test_narrowed_lines_are_not_flagged(self) -> None:
        for armed in (False, True):
            code, out, err = _lint(_story(NARROW), armed=armed)
            self.assertEqual(code, 0, (out, err))
            self.assertNotIn("whole-suite", out + err)

    def test_armed_key_refuses_whole_suite_lines(self) -> None:
        code, out, err = _lint(_story(WHOLE), armed=True)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.count("REFUSED: whole-suite"), len(WHOLE), out)
        self.assertIn("refuse_whole_suite_verify", err)
        # The positive control: the same story, unarmed, is only a warning.
        self.assertEqual(_lint(_story(WHOLE))[0], 0)

    def test_a_named_escape_passes_and_an_empty_one_does_not(self) -> None:
        code, out, err = _lint(_story(WHOLE[:1], escape="the subject is the whole suite: a smoke run"),
                               armed=True)
        self.assertEqual(code, 0, (out, err))
        self.assertNotIn("whole-suite", out + err)
        for empty in ("", "   "):
            code, out, _ = _lint(_story(WHOLE[:1], escape=empty), armed=True)
            self.assertEqual(code, 1, out)
            self.assertIn("names no reason", out)

    def test_closed_stories_are_not_judged(self) -> None:
        for status in ("Done", "Won't Implement"):
            for armed in (False, True):
                code, out, err = _lint(_story(WHOLE, status=status), armed=armed)
                self.assertEqual(code, 0, (status, out, err))
                self.assertNotIn("whole-suite", out + err)
        # The positive control: the same lines on a story still being authored are judged.
        self.assertEqual(_lint(_story(WHOLE, status="In Progress"), armed=True)[0], 1)


if __name__ == "__main__":
    unittest.main()
