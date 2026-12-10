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
            if PLACEHOLDER.search(text):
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


if __name__ == "__main__":
    unittest.main()
