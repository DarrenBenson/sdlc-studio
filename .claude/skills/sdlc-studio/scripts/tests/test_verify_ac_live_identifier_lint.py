"""The testing reference and the agent checklists state load tolerance and no live identifiers,
and `verify_ac lint` refuses a test file naming a forbidden live identifier when armed.

The lint cases run the shipped `lint` verb on a throwaway story and test file and read its
output and exit code. Off by default: it needs a project pattern list and the arming key.
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(HERE.parent))
import verify_ac  # noqa: E402

PATTERN = r"dev-[0-9a-f]{8}"
LIVE_TEST = "def test_x():\n    device = 'dev-0a1b2c3d'\n    assert device\n"
FIXTURE_TEST = "def test_x():\n    device = 'dev-fixture'\n    assert device\n"
STORY = ("# US9001: fixture\n\n> **Status:** {status}\n\n## Acceptance Criteria\n\n"
         "### AC1: case\n\n- **Given** g\n- **Then** t\n"
         "- **Verify:** pytest tests/test_dev.py::C::test_x\n")


def _lint(test_src: str, config: str = "", status: str = "Ready") -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        (root / "tests").mkdir()
        (root / "tests" / "test_dev.py").write_text(test_src, encoding="utf-8")
        story = root / "sdlc-studio" / "stories" / "US9001-fixture.md"
        story.write_text(STORY.format(status=status), encoding="utf-8")
        if config:
            (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = verify_ac.main(["lint", "--root", str(root), "--story", str(story)])
        return code, out.getvalue(), err.getvalue()


ARMED = f"quality:\n  refuse_live_identifiers: true\n  live_identifier_patterns:\n    - '{PATTERN}'\n"
PATTERNS_ONLY = f"quality:\n  live_identifier_patterns:\n    - '{PATTERN}'\n"


class LiveIdentifierLintTests(unittest.TestCase):
    def test_reference_states_the_load_and_identifier_rules(self) -> None:
        text = " ".join((REPO / ".claude/skills/sdlc-studio/reference-test-best-practices.md")
                        .read_text(encoding="utf-8").split())
        for phrase in ("no fixed sleeps and no wall-clock assertions",
                       "fake timers, or poll with a generous deadline",
                       "scale every timeout by one environment factor",
                       "name fixture identifiers only, never live hostnames, device ids or account ids"):
            self.assertIn(phrase, text)

    def test_agent_checklists_carry_the_rules(self) -> None:
        for name in ("sdlc-builder.md", "sdlc-reviewer.md"):
            text = " ".join((REPO / ".claude/agents" / name).read_text(encoding="utf-8").split())
            self.assertIn("fixed sleeps or wall-clock assertions", text, name)
            self.assertIn("one environment factor", text, name)
            self.assertIn("fixture identifiers only", text, name)

    def test_armed_lint_refuses_a_forbidden_identifier(self) -> None:
        code, out, err = _lint(LIVE_TEST, ARMED)
        self.assertEqual(code, 1, (out, err))
        self.assertIn("REFUSED: live-identifier: tests/test_dev.py:2", out)
        self.assertIn(PATTERN, out)
        self.assertIn("refuse_live_identifiers", err)
        # A closed story is history and is never judged.
        self.assertEqual(_lint(LIVE_TEST, ARMED, status="Done")[0], 0)

    def test_lint_is_off_by_default_and_clean_files_pass(self) -> None:
        for config in ("", PATTERNS_ONLY):
            code, out, err = _lint(LIVE_TEST, config)
            self.assertEqual(code, 0, (config, out, err))
            self.assertNotIn("REFUSED", out + err)
        self.assertNotIn("live-identifier", _lint(LIVE_TEST)[1])
        # Patterns without the key only warn; the key without patterns judges nothing.
        self.assertIn("live-identifier", _lint(LIVE_TEST, PATTERNS_ONLY)[1])
        self.assertEqual(_lint(LIVE_TEST, "quality:\n  refuse_live_identifiers: true\n")[0], 0)
        code, out, err = _lint(FIXTURE_TEST, ARMED)
        self.assertEqual(code, 0, (out, err))
        self.assertNotIn("live-identifier", out + err)


if __name__ == "__main__":
    unittest.main()
