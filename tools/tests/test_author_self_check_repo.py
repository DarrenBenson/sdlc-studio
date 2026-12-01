"""US1364: this repository reports a missing author self-check rather than refusing the brief.

US1089 set this repository's `review.author_self_check` to `block`; D0672 returns it to the
shipped `report`, so `critic.py brief` prints the missing record as a note after the self-check
section and writes the brief. AGENTS.md's rule to exercise every claim before asking for review
says so, its "What will refuse you" table no longer lists the brief, and CONTRIBUTING.md says
this repository reports the self-check. The test copies the repository's own config into a
fixture beside a story with no self-check and runs the gate `critic.py brief` applies. This
module reads the repository's own files, so it lives here, where nothing installs.

Run from the repo root:
    python3 -m unittest discover -s tools/tests
"""
# test-census-subject: AGENTS.md
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"

sys.path.insert(0, str(SCRIPTS))
import critic  # noqa: E402

LEAD = "**Exercise every claim through the shipped entry point before asking for review.**"
_STORY = ("# US9999: a widget\n\n> **Status:** Review\n> **Points:** 2\n"
          "> **Affects:** src/widget.py\n\n## Acceptance Criteria\n\n### AC1: works\n\n"
          "- **Verify:** shell true\n")


def _paragraph(text: str, lead: str) -> str:
    """The blank-line-delimited paragraph of `text` that starts with `lead`; "" when none does."""
    return next((p for p in re.split(r"\n[ \t]*\n", text) if p.strip().startswith(lead)), "")


class AuthorSelfCheckRepoTests(unittest.TestCase):

    def test_this_repository_reports_and_says_so(self) -> None:
        """AC2. Mutants: this repository's config left at `block`, which refuses the brief;
        AGENTS.md keeping "sets `review.author_self_check: block`" or the table row saying the
        brief refuses a unit with no self-check; CONTRIBUTING.md not saying this repository
        reports it; AGENTS.md over its 7,000-character budget; the rule naming the retired
        `CR0520` or `lane-check` again (US1089 AC5, re-stated under D0672)."""
        self.assertEqual("report", critic.author_self_check_mode(REPO),
                         "sdlc-studio/.config.yaml does not set review.author_self_check: report")
        config = (REPO / "sdlc-studio" / ".config.yaml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
            (root / "sdlc-studio" / "stories" / "US9999-a-widget.md").write_text(
                _STORY, encoding="utf-8")
            notice = critic._self_check_gate(root, "US9999")
        self.assertIn("US9999 has no author self-check recorded", notice or "")
        self.assertIn("(review.author_self_check: report;", notice or "")
        agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(agents), 7000, "AGENTS.md is over its 7,000-character budget")
        para = _paragraph(agents, LEAD)
        self.assertTrue(para, "AGENTS.md has no paragraph led by the exercise-every-claim rule")
        for name in ("critic.py self-check record", "`review.author_self_check: report`",
                     "D0672"):
            self.assertIn(name, para, f"the rule does not name {name}")
        for retired in ("CR0520", "lane-check"):  # US1089 AC5, which names this test
            self.assertNotIn(retired, para, f"the rule still names {retired}")
        for retired in ("author_self_check: block", "recorded no self-check"):
            self.assertNotIn(retired, agents, f"AGENTS.md still says {retired}")
        contributing = " ".join((REPO / "CONTRIBUTING.md").read_text(encoding="utf-8").split())
        self.assertRegex(contributing, r"This repository sets `review\.author_self_check: report`"
                                       r"[^.]*\(D0672\)",
                         "CONTRIBUTING.md does not say this repository reports the self-check")


if __name__ == "__main__":
    unittest.main()
