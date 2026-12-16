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
            _put(base, "change-requests/CR0001-x.md", "# CR\n\nAsked for by Cora Wells.\n")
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


class RoleWordPersonaTests(unittest.TestCase):
    def _usage(self, files: dict[str, str]) -> dict:
        with tempfile.TemporaryDirectory() as d:
            base = _workspace(Path(d))
            (base / "personas" / "operator.md").write_text("# Operator\n", encoding="utf-8")
            for rel, text in files.items():
                _put(base, rel, text)
            return review_prep.persona_usage(Path(d))

    def test_a_role_word_in_prose_is_not_a_reference(self) -> None:
        pu = self._usage({
            "stories/US0001-x.md": "# X\n\nThe operator runs it; OPERATOR-only, an operator's call.\n",
            "prd.md": "# PRD\n\nEach operator decides.\n",
        })
        self.assertIn("Operator", pu["unused"])
        self.assertEqual(0, pu["reference_counts"]["Operator"])
        self.assertNotIn("Operator", pu["referenced"])

    def test_the_name_as_written_or_a_stem_link_is_a_reference(self) -> None:
        written = self._usage({"stories/US0001-x.md": "Persona: Operator.\n"})
        self.assertEqual(1, written["reference_counts"]["Operator"])
        self.assertNotIn("Operator", written["unused"])
        link = self._usage({"epics/EP0001-x.md": "See [o](../personas/operator.md).\n"})
        self.assertEqual(1, link["reference_counts"]["Operator"])
        self.assertNotIn("Operator", link["unused"])

    def test_a_single_word_bare_stem_or_a_longer_path_is_not_a_reference(self) -> None:
        pu = self._usage({
            "stories/US0001-x.md": "see operator.md and old-personas/operator.md and personas/operator.mdx\n",
        })
        self.assertEqual(0, pu["reference_counts"]["Operator"])

    def test_a_hyphenated_bare_stem_is_a_reference_but_a_longer_stem_is_not(self) -> None:
        story = "# X\n\nPersona: (tom-bradley.md:65-66)\n"
        flag = "Run with --persona tom-bradley today.\n"
        for text in (story, flag, "see personas/tom-bradley.md\n", "tom-bradley\n"):
            pu = self._usage({"stories/US0001-x.md": text})
            self.assertEqual(1, pu["reference_counts"]["Tom Bradley"], text)
        for text in ("tom-bradley-v2\n", "tom-bradley-v2.md\n", "mega-tom-bradley.md\n",
                     "tom-bradleys.md\n", "personas/tom-bradley-v2.md\n"):
            pu = self._usage({"stories/US0001-x.md": text})
            self.assertEqual(0, pu["reference_counts"]["Tom Bradley"], text)

    def test_a_needle_with_no_name_and_no_stem_matches_nothing(self) -> None:
        needle = review_prep._persona_needle("", "")
        self.assertIsNone(needle.search("anything at all"))
        self.assertIsNone(needle.search(""))

    def test_a_decorated_name_matches_its_plain_name_only_as_written(self) -> None:
        pu = self._usage({"stories/US0001-x.md": "cora wells and CORA WELLS\n"})
        self.assertEqual(0, pu["reference_counts"][DECORATED])
        pu = self._usage({"stories/US0001-x.md": "Cora Wells\n"})
        self.assertEqual(1, pu["reference_counts"][DECORATED])

    def test_the_personas_md_fallback_matches_names_as_written(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base = Path(d) / "sdlc-studio"
            base.mkdir()
            (base / "personas.md").write_text("# Personas\n\n## Operator\n", encoding="utf-8")
            _put(base, "stories/US0001-x.md", "the operator\n")
            self.assertEqual(["Operator"], review_prep.persona_usage(Path(d))["unused"])
            _put(base, "stories/US0002-y.md", "Operator\n")
            self.assertEqual([], review_prep.persona_usage(Path(d))["unused"])


class PersonaUsageTests(unittest.TestCase):
    """BG1991: a display name hard-wrapped across a line, or with its words parted by more than
    one space, is still the name; a paragraph break between its words is not."""

    def _usage(self, files: dict[str, str]) -> dict:
        with tempfile.TemporaryDirectory() as d:
            base = _workspace(Path(d))
            for rel, text in files.items():
                _put(base, rel, text)
            return review_prep.persona_usage(Path(d))

    WRAPPED = (
        "# PRD\n\nThe fleet is run by Tom\nBradley today.\n",
        "# PRD\n\nThe fleet is run by Tom \n  Bradley today.\n",
        "# PRD\r\n\r\nThe fleet is run by Tom\r\nBradley today.\r\n",
        "# PRD\n\nThe fleet is run by Tom  Bradley today.\n",
        "# PRD\n\nThe fleet is run by Tom\tBradley today.\n",
    )

    def test_a_wrapped_display_name_counts(self) -> None:
        for prd in self.WRAPPED:
            pu = self._usage({"prd.md": prd})
            self.assertNotIn("Tom Bradley", pu["unused"], repr(prd))
            self.assertIn("Tom Bradley", pu["referenced"], repr(prd))
            self.assertEqual(1, pu["reference_counts"]["Tom Bradley"], repr(prd))
            self.assertEqual(["Tom Bradley"], pu["referenced_in_prd"], repr(prd))
        decorated = self._usage({"stories/US0001-x.md": "Asked for by Cora\n   Wells.\n"})
        self.assertEqual(1, decorated["reference_counts"][DECORATED])
        self.assertNotIn(DECORATED, decorated["unused"])

    def test_a_paragraph_break_or_no_gap_is_not_the_name(self) -> None:
        for prd in ("# PRD\n\nTom\n\nBradley\n", "# PRD\n\nTom \n \n Bradley\n",
                    "# PRD\n\nTomBradley\n", "# PRD\n\nTom-Bradley\n",
                    "# PRD\n\nTom\nBradleys\n", "# PRD\n\natom Bradley\n"):
            pu = self._usage({"prd.md": prd})
            self.assertEqual(0, pu["reference_counts"]["Tom Bradley"], repr(prd))
            self.assertIn("Tom Bradley", pu["unused"], repr(prd))
            self.assertEqual([], pu["referenced_in_prd"], repr(prd))

    def test_the_prd_subset_reads_the_name_as_the_counts_do(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            base = _workspace(Path(d))
            (base / "personas" / "operator.md").write_text("# Operator\n", encoding="utf-8")
            _put(base, "prd.md", "# PRD\n\nOperators and Cora Wells decide.\n")
            pu = review_prep.persona_usage(Path(d))
        self.assertEqual([DECORATED], pu["referenced_in_prd"])
        self.assertEqual(0, pu["reference_counts"]["Operator"])


if __name__ == "__main__":
    unittest.main()
