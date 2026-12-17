"""US1463: a story review routes each non-blocking gap, in the brief, in `lane accept` and in help.

Driven through `critic.main brief`, `sprint.main lane accept` and the shipped help page, against
`test_lane_accept`'s throwaway repository (a story, a bug).
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import contextlib
import io
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_lane_accept import AcceptFixture, BUG, GREEN, RED, SCRIPTS, _write, critic  # noqa: E402

GAPS = "[gap] the empty branch is unpinned; [gap] a docstring overstates"
RULES = ("A `[gap]` inside the unit's own criteria is repaired in-round.",
         "stays recorded once, on the verdict row, and is not filed as a bug.",
         "only for a real defect a user would hit (a regression, a wrong output, an over-claim "
         "in shipped docs), with its reach and an invariant criterion.",
         "A gap an open bug already records is `[pre-existing]` citing that bug's id and is not "
         "raised again.")
SEATS = ("engineering", "product", "qa")


def _brief(root: Path, unit: str, seat: str) -> str:
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        rc = critic.main(["brief", "--unit", unit, "--seat", seat, "--root", str(root)])
    assert rc == 0, (unit, seat)
    return out.getvalue()


class StoryBriefGapRouteTests(AcceptFixture, unittest.TestCase):
    def test_every_story_seat_brief_carries_the_four_rules_and_a_bug_brief_does_not(self):
        """MUTANTS: a rule dropped; the route printed for a bug; the route left out."""
        for seat in SEATS:
            out = _brief(self.root, GREEN, seat)
            self.assertIn("--- GAP ROUTE ---", out, seat)
            for rule in RULES:
                self.assertIn(rule, " ".join(out.split()), f"{seat}: {rule}")
            bug = _brief(self.root, BUG, seat)
            self.assertNotIn("--- GAP ROUTE ---", bug, seat)
        self.assertEqual("", critic.gap_route_block("bug"))


class LaneAcceptGapRouteTests(AcceptFixture, unittest.TestCase):
    def test_a_story_s_owed_gaps_print_the_route_under_either_hold_setting(self):
        """MUTANTS: route skipped when the hold is on; skipped when off; printed for a bug;
        printed before the gaps."""
        # a story the first accept moves is done, so each setting takes its own story
        for setting, story in (("off", GREEN), ("on", RED)):
            _write(self.root, "sdlc-studio/.config.yaml", f"review:\n  gap_hold: {setting}\n")
            for uid in (story, BUG) if setting == "off" else (story,):
                verdict = f"UNIT: {uid}\nVERDICT: APPROVE\nISSUES: {GAPS} ({setting})\nBLOCKING: none\n"
                rc, out, err = self._accept(uid, verdict, "--author", "bug-builder", at=Path(f"v/{uid}-{setting}.txt"))
                self.assertIn("[gap] a docstring overstates", out, (setting, uid, err))
                if uid == story:
                    self.assertIn("file_finding.py", out, setting)
                    self.assertIn("--reach", out)
                    self.assertIn("--invariant", out)
                    self.assertIn("do not file it", out)
                    self.assertGreater(out.index("Route for each gap"),
                                       out.rindex("[gap] a docstring"), setting)
                else:
                    self.assertNotIn("Route for each gap", out, setting)


class HelpGapRouteTests(unittest.TestCase):
    def test_help_sprint_states_the_four_rules(self):
        """MUTANTS: a rule dropped from the page; a default-file sentence added."""
        text = " ".join((SCRIPTS.parent / "help/sprint.md").read_text(encoding="utf-8").split())
        for frag in ("is repaired in-round", "stays recorded once, on the verdict row, and is "
                     "not filed as a bug", "a real defect a user would hit (a regression, a "
                     "wrong output, an over-claim in shipped docs) is filed, with its reach and "
                     "an invariant criterion", "records is `[pre-existing]` citing that bug's id "
                     "and is not raised again", "A bug unit's gaps follow its reach as before"):
            self.assertIn(frag, text)
        self.assertIsNone(re.search(r"gap[^.]*is filed as a bug by default", text))


if __name__ == "__main__":
    unittest.main()
