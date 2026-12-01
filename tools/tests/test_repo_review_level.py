"""US1364: this repository takes no solution review unless an operator asks for one (D0672).

D0670 returns the default review to v6.4's level, and D0672 sets this repository to the shipped
values: `review.solution_review` holds `min_points: 0`, `risk_classes: []` and `panel: []`. The
test copies the repository's own config into a fixture beside a 5-point high-risk story, a unit
the earlier settings named on both counts, and reads it through `critic.solution_review_reason`,
which `sprint.py lane brief` calls to decide whether a unit writes an approach note. This module
reads the repository's own config, so it lives here, where nothing installs.

Run from the repo root:
    python3 -m unittest discover -s tools/tests
"""
# test-census-subject: sdlc-studio/.config.yaml
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
CONFIG = REPO / "sdlc-studio" / ".config.yaml"

sys.path.insert(0, str(SCRIPTS))
import critic  # noqa: E402

_STORY = ("# US9999: a widget\n\n> **Status:** Ready\n> **Risk-class:** high\n> **Points:** 5\n"
          "> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py\n\n"
          "## Acceptance Criteria\n\n### AC1: works\n\n- **Verify:** shell true\n")


def _comment_above(text: str, key_line: str) -> str:
    """The run of comment lines directly above `key_line` in `text`, joined; "" when none."""
    lines = text.splitlines()
    at = lines.index(key_line)
    block = []
    for line in reversed(lines[:at]):
        if not line.lstrip().startswith("#"):
            break
        block.insert(0, line.lstrip().lstrip("#").strip())
    return " ".join(block)


class RepoReviewLevelTests(unittest.TestCase):

    def test_no_unit_here_takes_a_solution_review(self) -> None:
        """AC1. Mutants: any of the three settings left at the earlier value (`min_points: 3`,
        `risk_classes: [high]`, a seated panel); the comment above the setting not citing D0672
        or not saying an operator may still ask for one."""
        text = CONFIG.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(text, encoding="utf-8")
            (root / "sdlc-studio" / "stories" / "US9999-a-widget.md").write_text(
                _STORY, encoding="utf-8")
            self.assertEqual((0, []), critic.solution_review_settings(root),
                             "review.solution_review does not hold the shipped min_points and "
                             "risk_classes")
            self.assertEqual([], critic.solution_review_panel(root),
                             "review.solution_review.panel seats a panel")
            self.assertIsNone(critic.solution_review_reason(root, "US9999"),
                              "a 5-point high-risk unit still takes a solution review")
        note = _comment_above(text, "  solution_review:")
        self.assertIn("D0672", note, "the comment above solution_review does not cite D0672")
        self.assertIn("operator may still ask", note,
                      "the comment above solution_review does not say an operator may ask")


if __name__ == "__main__":
    unittest.main()
