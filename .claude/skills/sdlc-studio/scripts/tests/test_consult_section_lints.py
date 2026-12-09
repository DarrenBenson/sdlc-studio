"""A request refined with a question ends with exactly one newline (BG1018)."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/persona_resolve.py
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_SCRIPTS))
_spec = importlib.util.spec_from_file_location("persona_resolve", _SCRIPTS / "persona_resolve.py")
assert _spec and _spec.loader
persona_resolve = importlib.util.module_from_spec(_spec)
sys.modules["persona_resolve"] = persona_resolve
_spec.loader.exec_module(persona_resolve)

REPO = _SCRIPTS.parents[3]
BODY = "# CR-0009: X\n\n> **Status:** Approved\n\n## Summary\n\ns\n"


def _record(path: Path, questions: list[str], today: str) -> None:
    c = persona_resolve.consult(REPO, persona_resolve.REFINE_PANEL, questions)
    assert persona_resolve.record_consult(path, c, today)


class ConsultSectionTests(unittest.TestCase):
    def _assert_one_newline(self, text: str) -> None:
        self.assertTrue(text.endswith("\n"))
        self.assertFalse(text.endswith("\n\n"), "trailing blank line (MD012)")
        self.assertNotIn("\n\n\n", text)

    def test_a_consulted_request_ends_with_one_newline(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "CR0009-x.md"
            path.write_text(BODY, encoding="utf-8")
            _record(path, ["one question"], "2026-07-15")        # append path
            self._assert_one_newline(path.read_text(encoding="utf-8"))
            _record(path, ["a", "b"], "2026-07-16")              # replace path, section last
            text = path.read_text(encoding="utf-8")
            self._assert_one_newline(text)
            self.assertEqual(text.count("## Amigo Consult"), 1)
            # replace path with a section after it keeps one blank line between sections
            path.write_text(text + "\n## Notes\n\nn\n", encoding="utf-8")
            _record(path, ["c"], "2026-07-17")
            text = path.read_text(encoding="utf-8")
            self._assert_one_newline(text)
            self.assertIn("- c\n\n## Notes\n", text)


if __name__ == "__main__":
    unittest.main()
