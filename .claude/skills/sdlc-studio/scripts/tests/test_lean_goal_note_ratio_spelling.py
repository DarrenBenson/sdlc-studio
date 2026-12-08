"""BG0922: the goal-note check reads only a ratio beside a measure name, in any spelling.

BG0911's check read every `Nx` token in the goal verdict's note as a ratio, so a note saying the
close ran "10x faster" was named as contradicting the page, and a ratio written 1.4X or with the
multiplication sign was not read at all. A ratio is now read only where it follows one of the
page's Estimates measure names (Tokens, Minutes, ...) within three words, written x, X or the
multiplication sign; the page's own ratios are still read off the page as before.

The spellings are read off the parser, `sprint._note_ratios`, which is a pure function of the
note and the measure names. One case runs the real `sprint.py close` with every chain step
stubbed green over a run whose Tokens ratio derives to 1.7x, to pin the wiring.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lean_close as lean  # noqa: E402 - the close fixture, shared
import test_lean_goal_note_ratio_numeric as numeric  # noqa: E402 - the module, not its class

TIMES = "×"
MEASURES = ["Tokens", "Minutes"]


class GoalNoteRatioSpellingTests(unittest.TestCase):
    setUp = numeric.GoalNoteRatioNumericTests.setUp
    _close = numeric.GoalNoteRatioNumericTests._close
    named = staticmethod(numeric.GoalNoteRatioNumericTests.named)

    @staticmethod
    def read(note: str) -> list[str]:
        return lean._live("sprint")._note_ratios(note, MEASURES)

    def test_only_measure_ratios_are_read(self) -> None:
        """AC1. MUTANT: HEAD's parser, which reads every `Nx` - the first note names 10x - and
        reads only a lower-case x, so the second note's 1.4X is never read. The close, run
        once, pins the wiring: the page derives 1.7x for Tokens, the note's correct 1.7X is
        left alone (MUTANT: a comparison that names a correct X or multiplication-sign ratio
        as wrong) and its 1.4× is named against it (MUTANT: never comparing a
        multiplication-sign ratio)."""
        self.assertEqual(["1.7x"], self.read("tokens at 1.7x, and the close ran 10x faster"))
        self.assertEqual([], self.read("the close ran 10x faster"))
        self.assertEqual(["1.4X"], self.read("tokens at 1.4X, every unit delivered"))

        note = f"tokens at 1.7X, minutes at 1.4{TIMES}"
        rc, lines, ratio = self._close("wrong", note)
        self.assertEqual("1.7x", ratio, "premise: the filed page derives 1.7x")
        self.assertEqual(0, rc, "\n".join(lines))
        named = self.named(lines)
        self.assertEqual(1, len(named), lines)
        self.assertIn(f"1.4{TIMES}", named[0])
        self.assertIn("1.7x", named[0])
        self.assertNotIn("1.7X", named[0])

    def test_each_spelling_of_a_ratio_is_read(self) -> None:
        """The QA seat's controls (D0328). MUTANT: accept X but not the multiplication sign, or
        read a spelling as another - each ratio is returned as written, in each spelling."""
        for mark in ("x", "X", TIMES):
            with self.subTest(mark=mark):
                self.assertEqual([f"1.7{mark}"], self.read(f"Tokens ratio 1.7{mark} as planned"))
                self.assertEqual([f"1.4{mark}"], self.read(f"Tokens ratio 1.4{mark} as planned"))

    def test_a_ratio_behind_punctuation_or_a_singular_name_is_read(self) -> None:
        """The engineering seat's regressions (D0331). MUTANT: 9ec3d18d's parser, which needs
        whitespace then a bare number after the name and the name exactly as the page writes
        it, so none of these is read. The control: a note with no ratio reads nothing."""
        for shape in ("Tokens ({r}) over plan", "Tokens: ~{r} over plan",
                      "tokens={r} over plan", "the token ratio was {r}"):
            with self.subTest(shape=shape):
                self.assertEqual(["1.4x"], self.read(shape.format(r="1.4x")))
                self.assertEqual([], self.read(shape.format(r="much")))

    def test_the_word_window_is_three(self) -> None:
        """The pin on the window. MUTANT: {0,3} made {0,1}, which no longer reads a ratio
        three words after the name, or {0,10}, which reads one four words after it."""
        self.assertEqual(["1.4x"], self.read("tokens came in at 1.4x"))
        self.assertEqual([], self.read("tokens came in well under, 1.4x faster"))


if __name__ == "__main__":
    unittest.main()
