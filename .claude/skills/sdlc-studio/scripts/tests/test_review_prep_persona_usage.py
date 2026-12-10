"""Persona usage counts references from stories, epics and CRs, not only the PRD.

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests
"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("review_prep", _SCRIPTS / "review_prep.py")
review_prep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(review_prep)

DECORATED = "Cora Wells (Generic AI-Agent Persona – represents the fleet)"


def _workspace(root: Path) -> Path:
    base = root / "sdlc-studio"
    (base / "personas").mkdir(parents=True)
    (base / "personas" / "index.md").write_text("# Persona Index\n", encoding="utf-8")
    (base / "personas" / "cora-wells.md").write_text(f"# {DECORATED}\n", encoding="utf-8")
    (base / "personas" / "tom-bradley.md").write_text("# Tom Bradley\n", encoding="utf-8")
    (base / "prd.md").write_text("# PRD\n\nNobody is named here.\n", encoding="utf-8")
    return base


def _put(base: Path, rel: str, text: str) -> None:
    path = base / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class PersonaUsageReferenceTests(unittest.TestCase):
    def _usage(self, setup) -> dict:
        with tempfile.TemporaryDirectory() as d:
            base = _workspace(Path(d))
            setup(base)
            return review_prep.persona_usage(Path(d))

    def test_path_link_counts(self) -> None:
        def setup(base: Path) -> None:
            _put(base, "stories/US0001-x.md",
                 "# X\n\nSee [Cora](../personas/cora-wells.md) for the user.\n")
        pu = self._usage(setup)
        self.assertNotIn(DECORATED, pu["unused"])
        self.assertEqual(1, pu["reference_counts"][DECORATED])
        self.assertIn(DECORATED, pu["referenced"])

    def test_display_name_counts(self) -> None:
        def setup(base: Path) -> None:
            _put(base, "change-requests/CR0001-x.md", "# CR\n\nAsked for by cora wells.\n")
        pu = self._usage(setup)
        self.assertNotIn(DECORATED, pu["unused"])
        self.assertEqual(1, pu["reference_counts"][DECORATED])

    def test_unreferenced_still_unused(self) -> None:
        def setup(base: Path) -> None:
            _put(base, "stories/US0001-x.md", "# X\n\nMentions Cora Wells only.\n")
            _put(base, "epics/EP0001-x.md", "# E\n\nTom Bradleys, Tom-Bradley-ish and mega-tom-bradley.md are not him\n")
        pu = self._usage(setup)
        self.assertEqual(["Tom Bradley"], pu["unused"])
        self.assertEqual(0, pu["reference_counts"]["Tom Bradley"])

    def test_persona_own_file_and_index_do_not_count(self) -> None:
        def setup(base: Path) -> None:
            _put(base, "personas/index.md", "# Persona Index\n\n- cora-wells.md Tom Bradley\n")
        pu = self._usage(setup)
        self.assertEqual(["Cora Wells (Generic AI-Agent Persona – represents the fleet)",
                          "Tom Bradley"], pu["unused"])

    def test_counts_sum_across_files_and_kinds(self) -> None:
        def setup(base: Path) -> None:
            _put(base, "stories/US0001-x.md", "Tom Bradley, and personas/tom-bradley.md\n")
            _put(base, "epics/EP0001-x.md", "Tom Bradley\n")
            _put(base, "prd.md", "Tom Bradley\n")
            _put(base, "stories/US0002-y.md", "Cora Wells\n")
        pu = self._usage(setup)
        self.assertEqual(3, pu["reference_counts"]["Tom Bradley"])
        self.assertEqual(["Tom Bradley"], pu["referenced_in_prd"])
        self.assertEqual(1, pu["reference_counts"][DECORATED])


if __name__ == "__main__":
    unittest.main()
