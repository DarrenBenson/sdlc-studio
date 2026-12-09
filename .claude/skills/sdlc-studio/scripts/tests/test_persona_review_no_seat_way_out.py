"""BG1865: a card held by a blocking rule and a FAIL row, with every other seat card held too,
is told which seats are held and how to lift one, as the rule-free branch is."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import persona_review  # noqa: E402
import test_persona_review_block as blk  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/persona_review.py


class NoClearSeatWayOutTests(unittest.TestCase):
    def _line(self, root: Path) -> str:
        root.mkdir()
        blk._fixture(root, blk._seat("qa", "Ivy Cole", extra=" She is 42 years old."))
        with mock.patch.object(persona_review, "blocking", return_value=[]):
            blk._record(root, "fail", "Lena Marsh (product)", "2026-11-18", ["persona-evidence"])
        fluff = " They are 42 years old."
        blk._write(root, blk.ENGINEERING, blk._seat("engineering", "Cal Dorn", extra=fluff))
        blk._write(root, blk.PRODUCT, blk._seat("product", "Lena Marsh", extra=fluff))
        return persona_review.remedy(root, root / blk.QA)

    def test_rule_and_fail_hold_names_held_seats_and_how_to_lift_one(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            line = self._line(Path(d) / "proj")
        self.assertTrue(line.startswith("Run next: fix seat-demographic-fluff"), line)
        self.assertIn("engineering and product seat cards are each held", line)
        self.assertIn("held too: lift one first", line)
        self.assertIn("record", line)
        self.assertIn("brief that seat on " + blk.QA, line)
        self.assertEqual([], blk.REMEDY_RE.findall(line), line)

    def test_the_line_still_ends_by_saying_no_seat_is_clear(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            line = self._line(Path(d) / "proj")
        self.assertTrue(line.endswith("no other seat is clear to review it yet"), line)


class RuleFreeLineOpensWithCapitalTests(unittest.TestCase):
    def test_the_rule_free_no_clear_seat_line_starts_its_sentence_with_a_capital(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "proj"
            root.mkdir()
            blk._fixture(root, blk._seat("qa", "Ivy Cole"))
            fluff = " They are 42 years old."
            blk._write(root, blk.ENGINEERING, blk._seat("engineering", "Cal Dorn", extra=fluff))
            blk._write(root, blk.PRODUCT, blk._seat("product", "Lena Marsh", extra=fluff))
            line = persona_review.remedy(root, root / blk.QA)
        self.assertTrue(line.startswith("No other seat is clear to review it"), line)
        self.assertIn("are each held too. Lift one first (", line)
        self.assertNotIn(". lift one first", line)
        self.assertIn("record a PASS for it with `python3 ", line)


if __name__ == "__main__":
    unittest.main()
