"""US1461: the sprint reference's `Orchestrator setup` table, and the doctrine's link to it.

Each test reads its own table row or section, not a phrase anywhere in the page (LC-051).
"""

import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
SPRINT = SKILL / "reference-sprint.md"
DOCTRINE = SKILL / "reference-doctrine.md"


def _section(text: str, heading: str) -> str:
    """The body of the `## ` section whose heading starts with `heading`."""
    match = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert match, f"no `## {heading}` section"
    return match.group(1)


def _row(label: str) -> str:
    """The `Orchestrator setup` table row whose first cell is `label`."""
    rows = [ln for ln in _section(SPRINT.read_text(), "Orchestrator setup").splitlines()
            if ln.startswith("|")]
    found = [ln for ln in rows if ln.split("|")[1].strip() == label]
    assert len(found) == 1, f"expected one `{label}` row, found {len(found)}"
    return found[0].lower()


class OrchestratorGuidanceTests(unittest.TestCase):
    def test_the_run_folder_row(self):
        row = _row("Run folder")
        self.assertIn("project's own folder", row)
        self.assertIn("neighbouring", row)
        for what in ("claude.md", "agent definitions", "hooks"):
            self.assertIn(what, row)

    def test_the_tools_to_turn_off_row(self):
        row = _row("Tools to turn off")
        for kind in ("mcp servers", "plugins", "skills"):
            self.assertIn(kind, row)
        self.assertIn("never calls", row)
        self.assertIn("paid on every call", row)

    def test_the_session_row(self):
        row = _row("Session")
        self.assertIn("fresh session per run", row)
        self.assertIn("250k tokens", row)

    def test_the_doctrine_links_the_guidance(self):
        habits = _section(DOCTRINE.read_text(), "Working habits")
        items = re.split(r"^(?=\d+\. )", habits, flags=re.M)
        linked = [i for i in items if "reference-sprint.md#orchestrator-setup" in i]
        self.assertEqual(len(linked), 1)
        self.assertTrue(re.match(r"\d+\. ", linked[0]))


if __name__ == "__main__":
    unittest.main()
