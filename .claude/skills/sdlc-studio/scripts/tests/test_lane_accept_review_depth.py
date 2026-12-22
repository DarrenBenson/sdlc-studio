"""A repair round briefed at the light tier must not move a unit Done that conformance then refuses.

`lane accept` holds an independent APPROVE taken below the depth conformance demands, a repair
whose Affects widened since its full-tier REJECT is briefed full, and the full review a depth
hold asks for is not refused by the review cap. The accept tests reuse `test_lane_accept`'s
throwaway repository, with the unit's band fixed at `full`; the brief test uses a real git history.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import importlib
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
from test_lane_accept import AcceptFixture, GREEN, _status, _write, critic  # noqa: E402

conformance = loader.load_script("conformance")

FULL_BAND = next(b for b, tier in critic.BAND_TIER.items() if tier == "full")
SHELL = "sdlc-studio/.local/briefs.jsonl"


def _verdict(uid: str, text: str, mark: str) -> str:
    return (f"UNIT: {uid}\nVERDICT: {text}\nISSUES: none\nBLOCKING: none\n"
            f"RULINGS: take {mark}\n")


class LaneAcceptDepthTests(AcceptFixture, unittest.TestCase):

    def setUp(self) -> None:
        super().setUp()
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  max_rounds: 1\n")
        # the saved brief was noted at the light tier, as a repair's re-review brief was
        notes = [json.loads(ln) for ln in (self.root / SHELL).read_text().splitlines()]
        for note in notes:
            if note["fp"] == self.fp[GREEN]:
                note["tier"] = "light"
        (self.root / SHELL).write_text("".join(json.dumps(n) + "\n" for n in notes))
        # The band is set in `route`, which every copy of critic imports at call time: patching
        # one critic object misses the copy another test module left bound inside conformance.
        route = importlib.import_module("route")
        real = route.estimate
        patch = unittest.mock.patch.object(
            route, "estimate",
            side_effect=lambda *a, **k: {**real(*a, **k), "difficulty_band": FULL_BAND})
        patch.start()
        self.addCleanup(patch.stop)

    def _full_brief_noted(self) -> None:
        notes = [json.loads(ln) for ln in (self.root / SHELL).read_text().splitlines()]
        for note in notes:
            if note["fp"] == self.fp[GREEN]:
                note["tier"] = "full"
        (self.root / SHELL).write_text("".join(json.dumps(n) + "\n" for n in notes))

    def test_an_approval_too_shallow_for_conformance_does_not_move_the_unit(self) -> None:
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "a"))
        self.assertNotEqual(rc, 0, out + err)
        self.assertEqual("Review", _status(self.root, GREEN))
        self.assertEqual("light", self._rows(GREEN)[-1][6].split(" ")[0], "the APPROVE is recorded")
        self.assertIn("--tier full", out + err)
        self.assertNotIn("transition.py set", self._scripts())

    def test_the_full_review_a_depth_hold_asks_for_is_not_refused_by_the_cap(self) -> None:
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "a"))
        self.assertNotEqual(rc, 0, out + err)
        self._full_brief_noted()
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "b"))
        self.assertEqual(rc, 0, out + err)
        self.assertEqual("Done", _status(self.root, GREEN))
        self.assertEqual(conformance.critiqued_unmet(self.root, GREEN), [])
        self.assertEqual(critic.rounds_spent(critic.delivery_rounds(self.root, GREEN)), 1)

    def test_a_further_light_verdict_and_a_full_reject_are_held_to_the_cap(self) -> None:
        """The exception is narrow: a light verdict past the cap is refused, and a full-tier
        REJECT at the held round is recorded and stands, so the unit does not move."""
        self._accept(GREEN, _verdict(GREEN, "APPROVE", "a"))
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "b"))
        self.assertNotEqual(rc, 0)
        self.assertEqual(len(self._rows(GREEN)), 1, "a light verdict past the cap is refused")
        self._full_brief_noted()
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "REJECT", "c").replace(
            "BLOCKING: none", "BLOCKING: [new] the gate lets a red unit through"))
        self.assertNotEqual(rc, 0, out + err)
        self.assertEqual(self._rows(GREEN)[-1][1], "REJECT")
        self.assertEqual("Review", _status(self.root, GREEN))


class RepairBriefDepthTests(unittest.TestCase):

    def _repo(self, widen: bool) -> tuple[Path, str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        unit = root / "sdlc-studio/stories/US0101-x.md"

        def write(files: str) -> None:
            _write(root, "sdlc-studio/stories/US0101-x.md",
                   f"# US0101: x\n\n> **Status:** Review\n> **Affects:** {files}\n")

        write("src/a.py")
        gitutil.git(["init", "-q", "-b", "main"], root)
        gitutil.git(["add", "-A"], root)
        gitutil.git(["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"], root)
        since = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        if widen:
            write("src/a.py, src/b.py")
        self.assertTrue(unit.exists())
        return root, since

    def test_a_repair_that_widened_its_affects_is_briefed_full(self) -> None:
        for widen in (True, False):
            with self.subTest(widened=widen):
                root, since = self._repo(widen)
                row = {"reviewer": "qa-seat", "date": "2026-12-22", "tier": "full"}
                scope = {"row": row, "since": since, "round": 1, "regression": False}
                with unittest.mock.patch.object(critic, "tier_for", return_value="full"), \
                        unittest.mock.patch.object(critic, "seat_standing_reject",
                                                   return_value=row), \
                        unittest.mock.patch.object(critic, "repair_scope", return_value=scope):
                    tier, _how = critic.rejoinder_tier(root, "US0101", "qa")
                self.assertEqual(tier, "full" if widen else "light")


if __name__ == "__main__":
    unittest.main()
