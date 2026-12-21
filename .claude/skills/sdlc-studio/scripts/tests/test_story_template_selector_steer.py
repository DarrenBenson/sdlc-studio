"""The story template and testing references steer criteria to a named test or tag (US1467)."""
# test-census-subject: .claude/skills/sdlc-studio/templates/core/story.md
from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
TEMPLATE = SKILL / "templates" / "core" / "story.md"
BEST = SKILL / "reference-test-best-practices.md"
E2E = SKILL / "reference-test-e2e-guidelines.md"


def _flat(path: Path) -> str:
    return re.sub(r"\s+", " ", re.sub(r"(?m)^> ?", "", path.read_text(encoding="utf-8")))


def _section(path: Path, marker: str) -> str:
    text = _flat(path)
    assert text.count(marker) == 1, f"{path.name}: {marker!r} must occur once"
    start = text.index(marker)
    return text[start:start + 700]


class SelectorSteerTests(unittest.TestCase):
    def test_template_names_the_narrow_selector_forms(self) -> None:
        text = _section(TEMPLATE, "**Verify** names")
        for form in ("pytest path/to/test_file.py::Class::test_name",
                     "vitest run path/to/file.test.ts -t",
                     "playwright test --grep @tag"):
            self.assertIn(form.lower(), text.lower().replace("npx ", ""))
        self.assertIn("whole-suite command is the exception", text)

    def test_references_state_selector_and_journey_rules(self) -> None:
        best = _section(BEST, "### Select a named test")
        self.assertIn("Select a named test for each executable criterion", best)
        self.assertIn("pytest node", best)
        e2e = _section(E2E, "## One Spec Per User Flow")
        self.assertIn("one spec per user flow", e2e.lower())
        self.assertIn("tagged per criterion", e2e)
        self.assertIn("one spec per criterion", e2e)

    def test_guidance_is_forward_only(self) -> None:
        for path, marker in ((TEMPLATE, "**Verify** names"),
                             (BEST, "### Select a named test"),
                             (E2E, "## One Spec Per User Flow")):
            text = _section(path, marker)
            self.assertIn("applies to new criteria", text, path.name)
            self.assertIn("no rewrite of closed stories", text, path.name)


if __name__ == "__main__":
    unittest.main()
