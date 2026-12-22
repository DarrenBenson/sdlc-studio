"""A repair round briefed at the light tier must not move a unit Done that conformance then refuses.

`lane accept` holds an independent APPROVE taken below the depth conformance demands, a repair
whose Affects widened since its full-tier REJECT is briefed full, and the full review a depth
hold asks for is not refused by the review cap. The accept tests reuse `test_lane_accept`'s
throwaway repository, with the unit's band fixed at `full`; the brief test uses a real git history.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import contextlib
import importlib
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
from test_lane_accept import AUTHOR, AcceptFixture, GREEN, _status, _write, critic, sprint  # noqa: E402

conformance = loader.load_script("conformance")

FULL_BAND = next(b for b, tier in critic.BAND_TIER.items() if tier == "full")
SHELL = "sdlc-studio/.local/briefs.jsonl"


def _verdict(uid: str, text: str, mark: str) -> str:
    return (f"UNIT: {uid}\nVERDICT: {text}\nISSUES: none\nBLOCKING: none\n"
            f"RULINGS: take {mark}\n")


class FullBandFixture(AcceptFixture):
    """The accept repository with the unit's risk band fixed at `full`. The band is set in
    `route`, which every copy of critic imports at call time: patching one critic object misses
    the copy another test module left bound inside conformance."""

    def setUp(self) -> None:
        super().setUp()
        self.band_full = True    # a test may lower the band, and raise it again mid-way
        route = importlib.import_module("route")
        real = route.estimate
        patch = unittest.mock.patch.object(
            route, "estimate",
            side_effect=lambda *a, **k: ({**real(*a, **k), "difficulty_band": FULL_BAND}
                                         if self.band_full else real(*a, **k)))
        patch.start()
        self.addCleanup(patch.stop)

    def _note_tier(self, tier: str) -> None:
        """Note the saved brief at `tier`, as the brief verb notes the one it cut."""
        notes = [json.loads(ln) for ln in (self.root / SHELL).read_text().splitlines()]
        for note in notes:
            if note["fp"] == self.fp[GREEN]:
                note["tier"] = tier
        (self.root / SHELL).write_text("".join(json.dumps(n) + "\n" for n in notes))


class LaneAcceptDepthTests(FullBandFixture, unittest.TestCase):

    def setUp(self) -> None:
        super().setUp()
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  max_rounds: 1\n")
        self._note_tier("light")   # a repair's re-review brief was noted at the light tier

    def _full_brief_noted(self) -> None:
        self._note_tier("full")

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
        rounds = critic.delivery_rounds(self.root, GREEN)
        self.assertEqual([r["round"] for r in rounds], [1, 1], "the held APPROVE and the full "
                         "review that answers it are one round, and the held row stays in it")
        self.assertEqual(critic.rounds_spent(rounds), 1)

    def test_the_depth_hold_is_its_own_ledger_and_a_dry_run_reads_it(self) -> None:
        """`record --dry-run` answers as the write would: a full verdict at the held round is not
        refused by the cap, a light one is, and a depth hold is not a second-seat hold."""
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "a"))
        self.assertNotEqual(rc, 0, out + err)
        self.assertEqual(critic.held_rows(self.root, GREEN), set())
        self.assertEqual(len(critic.depth_held_rows(self.root, GREEN)), 1)
        path = _write(self.root, "verdicts/dry.txt", _verdict(GREEN, "APPROVE", "b"))

        def dry(tier: str) -> tuple[int, str]:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                rc = critic.main(["record", "--unit", GREEN, "--from-verdict", str(path),
                                  "--reviewer", "qa-seat", "--author", AUTHOR, "--tier", tier,
                                  "--dry-run", "--root", str(self.root)])
            return rc, out.getvalue() + err.getvalue()

        rc, said = dry("light")
        self.assertNotEqual(rc, 0, said)
        rc, said = dry("full")
        self.assertEqual(rc, 0, said)
        self.assertIn("would be recorded", said)
        self.assertEqual(len(self._rows(GREEN)), 1, "a dry run writes nothing")

    def test_only_a_held_approve_is_answered_by_a_full_review(self) -> None:
        held = {"depth_held": True, "verdict": "APPROVE"}
        self.assertTrue(critic._answers_depth_hold(held, "full"))
        self.assertFalse(critic._answers_depth_hold(held, "light"))
        self.assertFalse(critic._answers_depth_hold({**held, "verdict": "REJECT"}, "full"))
        self.assertFalse(critic._answers_depth_hold({"verdict": "APPROVE"}, "full"))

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


class RepairLightReReviewTests(FullBandFixture, unittest.TestCase):
    """A repair's light re-review whose full REJECT's row is not yet committed, as in drive's
    order, is not held: `conformance.repair_count_pending` says it counts once the paperwork
    commit is made, as `critic.under_depth_notice` says too. Nothing of `critic` is patched: the
    repair adds no file, so only the ledger's rows and git decide."""

    def _reject_then_light_repair(self) -> tuple[int, str, str]:
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  max_rounds: 3\n")
        self._note_tier("full")
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "REJECT", "a").replace(
            "BLOCKING: none", "BLOCKING: [new] the gate lets a red unit through"))
        self.assertNotEqual(rc, 0, out + err)
        self._note_tier("light")
        return self._accept(GREEN, _verdict(GREEN, "APPROVE", "b"))

    def test_a_repair_light_re_review_moves_the_unit_while_the_reject_row_is_uncommitted(self) -> None:
        rc, out, err = self._reject_then_light_repair()
        self.assertEqual(rc, 0, out + err)
        self.assertEqual("Done", _status(self.root, GREEN))
        self.assertEqual([r[1] for r in self._rows(GREEN)], ["REJECT", "APPROVE"])
        # the same APPROVE the notice judges, so the two readings agree
        self.assertIsNotNone(conformance.repair_count_pending(
            self.root, GREEN, critic.verdict_for(self.root, GREEN)))
        self.assertIn("no deeper review is owed", critic.under_depth_notice(self.root, GREEN) or "")

    def _widened_light_repair(self, widen: bool) -> tuple[int, str, str]:
        """The steps of `_reject_then_light_repair`, with a file added to the unit's Affects and
        left uncommitted before the light APPROVE when `widen`."""
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  max_rounds: 3\n")
        self._note_tier("full")
        self._accept(GREEN, _verdict(GREEN, "REJECT", "a").replace(
            "BLOCKING: none", "BLOCKING: [new] the gate lets a red unit through"))
        self._note_tier("light")
        if widen:
            path = next((self.root / "sdlc-studio").glob(f"*/{GREEN}-lane.md"))
            path.write_text(path.read_text().replace("> **Affects:** ",
                                                     "> **Affects:** src/b.py, ", 1))
            _write(self.root, "src/b.py", "B = 1\n")
        return self._accept(GREEN, _verdict(GREEN, "APPROVE", "b"))

    def test_a_repair_that_added_an_uncommitted_file_to_its_affects_is_held_for_depth(self) -> None:
        """BG2128. The control is the existing case above: no file added, the unit moves."""
        for widen in (False, True):
            with self.subTest(widen=widen):
                self.setUp()
                rc, out, err = self._widened_light_repair(widen)
                self.assertEqual(0 if not widen else 1, rc, out + err)
                self.assertEqual("Done" if not widen else "Review", _status(self.root, GREEN))
                if widen:
                    self.assertIn("--tier full", out + err)
                    self.assertNotIn("no deeper review is owed",
                                     critic.under_depth_notice(self.root, GREEN) or "")
                # after the paperwork commit conformance agrees with what accept did
                gitutil.git(["add", "-A"], self.root)
                gitutil.git(["commit", "-q", "-m", f"docs({GREEN}): record the review"], self.root)
                owed = conformance.critiqued_unmet(self.root, GREEN)
                self.assertEqual([conformance.HALF_TIER] if widen else [], owed)
                self.tearDown()


class GapCloseDepthTests(FullBandFixture, unittest.TestCase):
    """`lane accept --unit` with no verdict closes a held APPROVE's gaps and moves the unit, so it
    asks the depth question `lane accept --verdict` asks: the commit that closed the gaps may have
    widened the unit's Affects into a band that demands the full tier."""

    def _close(self) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "accept", "--unit", GREEN, "--root", str(self.root)])
        return rc, out.getvalue(), err.getvalue()

    def _commit(self, message: str) -> None:
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", message], self.root)

    def _gap_held_light_approve(self) -> None:
        self.band_full = False
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  gap_hold: on\n")
        self._note_tier("light")
        rc, out, err = self._accept(GREEN, _verdict(GREEN, "APPROVE", "a").replace(
            "ISSUES: none", "ISSUES: [gap] the empty input is unpinned"))
        self.assertEqual(rc, 1, out + err)
        self.assertEqual("Review", _status(self.root, GREEN))

    def _closing_commit(self, widen: bool) -> None:
        path = next((self.root / "sdlc-studio").glob(f"*/{GREEN}-lane.md"))
        if widen:
            path.write_text(path.read_text().replace("> **Affects:** ",
                                                     "> **Affects:** src/b.py, ", 1))
            _write(self.root, "src/b.py", "B = 1\n")
            self.band_full = True
        _write(self.root, "src/a.py", "A = 2\n")
        self._commit(f"fix({GREEN}): close the gap\n\nRefs: {GREEN}")

    def test_a_gap_close_that_widened_the_unit_into_a_full_band_is_held_for_depth(self) -> None:
        self._gap_held_light_approve()
        self._closing_commit(widen=True)
        rc, out, err = self._close()
        self.assertEqual(rc, 1, out + err)
        self.assertEqual("Review", _status(self.root, GREEN))
        self.assertIn("--tier full", out + err)
        self.assertEqual(len(critic.depth_held_rows(self.root, GREEN)), 1)

    def test_a_gap_close_that_widened_nothing_moves_the_unit(self) -> None:
        self._gap_held_light_approve()
        self._closing_commit(widen=False)
        rc, out, err = self._close()
        self.assertEqual(rc, 0, out + err)
        self.assertEqual("Done", _status(self.root, GREEN))
        self.assertEqual(conformance.critiqued_unmet(self.root, GREEN), [])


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
