"""US1355: an APPROVE whose only findings are [gap] holds the unit until a commit naming it lands.

`test_lane_accept`'s fixture (`AcceptFixture`): a throwaway repository holding a story whose
criterion passes (US0101), one whose criterion fails (US0102) and a bug, each with its QA brief
and the note that dates it. This module adds a second green story (US0103) and a landed commit
naming US0101 that changes a file it declares, before any verdict, so a reader that ignores the
hold's bound finds a closing commit. Each verdict opens with its own `UNIT:` line, so no two
files share bytes and `critic.py record` refuses none as a replay. `lane accept` runs through
`sprint.main`, with or without `--verdict`; the spy on `lanes._script` names each script run.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import threading
import types
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
from test_lane_accept import (AcceptFixture, BUG, GREEN, RED, SCRIPTS, _status,  # noqa: E402
                              _unit, _write, critic, sprint)

from lib import drive, lanes  # noqa: E402

EXTRA = "US0103"
GAPS = ("[gap] the empty-input branch is unpinned (a.py:3); "
        "[gap] the docstring overstates the refusal")
GAP_TEXTS = ("the empty-input branch is unpinned (a.py:3)", "the docstring overstates the refusal")
BLOCKER = "[new] the gate lets a red unit through"


def _verdict(uid: str, issues: str, verdict: str = "APPROVE", blocking: str = "none") -> str:
    return f"UNIT: {uid}\nVERDICT: {verdict}\nISSUES: {issues}\nBLOCKING: {blocking}\n"


class GapsOwedTests(AcceptFixture, unittest.TestCase):

    def setUp(self) -> None:
        super().setUp()
        # US1363: the hold is opt-in, so this module, which pins it, switches it on
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  gap_hold: on\n")
        _unit(self.root, EXTRA, "true")
        self._briefed(EXTRA)
        _write(self.root, "src/a.py", "A = 2\n")
        self._commit(f"feat({GREEN}): the landed change")

    def _briefed(self, uid: str) -> None:
        """Save `uid`'s QA brief and the note that dates it at the `full` tier."""
        text = f"QA brief for {uid}\nreview the diff of {uid}\n"
        _write(self.root, f"sdlc-studio/.local/briefs/{uid}-qa.txt", text)
        notes = self.root / "sdlc-studio/.local/briefs.jsonl"
        notes.write_text(notes.read_text(encoding="utf-8") + (
            f'{{"fp": "{critic.brief_fingerprint(text)}", "unit": "{uid}", "seat": "qa", '
            f'"tier": "full"}}\n'), encoding="utf-8")

    def _head(self) -> str:
        return gitutil.git(["rev-parse", "HEAD"], self.root, text=True).stdout.strip()

    def _commit(self, message: str) -> str:
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", message], self.root)
        return self._head()

    def _close(self, uid: str, *extra: str) -> tuple[int, str, str]:
        real = lanes._script

        def spy(root, script, *args, **kw):
            self.calls.append((script, args))
            return real(root, script, *args, **kw)

        out, err = io.StringIO(), io.StringIO()
        with unittest.mock.patch.object(lanes, "_script", spy), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "accept", "--unit", uid, *extra, "--root", str(self.root)])
        return rc, out.getvalue(), err.getvalue()

    def _briefs(self) -> tuple:
        folder = self.root / "sdlc-studio/.local/briefs"
        return ((self.root / "sdlc-studio/.local/briefs.jsonl").read_text(encoding="utf-8"),
                sorted(p.name for p in folder.iterdir()))

    def _change(self, rel: str, body: str, message: str) -> str:
        _write(self.root, rel, body)
        return self._commit(message)

    def test_an_approve_with_only_gaps_holds_the_unit(self) -> None:
        head = self._head()
        rc, out, err = self._accept(GREEN, _verdict(GREEN, GAPS), "--agent", "agent-x")
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(self._scripts(), ["critic.py record", "transition.py annotate"])
        self.assertEqual(self._rows(GREEN)[-1][1], "APPROVE")
        self.assertEqual(_status(self.root, GREEN), "Review")
        for text in GAP_TEXTS:
            self.assertIn(f"  [gap] {text}\n", out)
        self.assertIn(f"\n  sprint.py lane accept --unit {GREEN} --agent agent-x\n", out)
        # the line drive reads to tell a gap hold apart, on the real output
        self.assertTrue(lanes.gap_hold_said(out, GREEN), out)
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_OPEN, head))
        # a gap beside a pre-existing finding is held too, and only the gap is listed
        self.calls.clear()
        rc, out, err = self._accept(BUG, _verdict(BUG, "[gap] x is unpinned; [pre-existing] "
                                                       "BG0900 y is slow"), "--author", "b")
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(_status(self.root, BUG), "In Progress")
        self.assertIn("  [gap] x is unpinned\n", out)
        self.assertNotIn("y is slow", out)

    def test_the_gaps_close_on_a_naming_commit_without_a_review_round(self) -> None:
        self.assertEqual(self._accept(GREEN, _verdict(GREEN, GAPS))[0], 1)
        self.assertEqual(self._accept(RED, _verdict(RED, "[gap] z is unpinned"),
                                      "--author", "r")[0], 1)
        hold = lanes.gap_hold(self.root, GREEN)[1]
        # (1) before any later commit: the gaps still owed, and no commit since the hold
        self.calls.clear()
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        self.assertIn(f"no commit names {GREEN} since the hold ({hold[:12]})", out)
        for text in GAP_TEXTS:
            self.assertIn(f"  [gap] {text}", out)
        # a story's owed gaps carry the route on this path too, after the gaps
        self.assertGreater(out.index("Route for each gap"), out.rindex("  [gap] "))
        self.assertEqual(self.calls, [])
        # (2) the review's paperwork commit names the unit and changes no declared file
        paper = self._commit(f"docs({GREEN}): record the review")
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        self.assertIn(f"{paper[:12]} names {GREEN} but changes no file its Affects declares", out)
        # (3) a declared change naming only US0102 does not close US0101's gaps
        self._change("src/a.py", "A = 3\n", f"fix: the other gap\n\nRefs: {RED}")
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        self.assertEqual(self.calls, [])
        # (4) two declared changes naming US0101 by a Refs: line: the newer closes it
        briefs, rows = self._briefs(), len(self._rows(GREEN))
        self._change("src/a.py", "A = 4\n", f"fix: close the gaps\n\nRefs: {GREEN}")
        newer = self._change("tests/test_a.py", "def test_a():\n    assert 1\n",
                             f"test: pin the gaps\n\nRefs: {GREEN}")
        rc, out, err = self._close(GREEN, "--agent", "agent-y")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._scripts(), ["verify_ac.py run", "transition.py annotate",
                                           "transition.py set", "sprint.py lane"])
        self.assertEqual(_status(self.root, GREEN), "Done")
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_CLOSED, newer))
        self.assertEqual(self._briefs(), briefs)              # no review brief written
        self.assertEqual(len(self._rows(GREEN)), rows)        # no verdict recorded
        back = self.calls[-1][1]
        self.assertIn(("--agent", "agent-y"), list(zip(back, back[1:])))
        # (5) a red criterion refuses, naming it
        self.calls.clear()
        rc, out, err = self._close(RED)
        self.assertEqual(rc, 1, out + err)
        self.assertIn("FAIL AC1: shell false", err)
        self.assertEqual(self._scripts(), ["verify_ac.py run"])
        self.assertEqual(_status(self.root, RED), "Review")
        # (6) run again once closed: refused, nothing run, nothing returned twice
        self.calls.clear()
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 2, out + err)
        self.assertEqual(self.calls, [])
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_CLOSED, newer))

    def test_an_approve_without_gaps_moves_as_before(self) -> None:
        for uid, issues, extra in ((GREEN, "none", ()),
                                   (EXTRA, "[pre-existing] BG0900 the lane is slow",
                                    ("--author", "b"))):
            with self.subTest(uid):
                self.calls.clear()
                rc, out, err = self._accept(uid, _verdict(uid, issues), *extra)
                self.assertEqual(rc, 0, out + err)
                self.assertEqual(self._scripts(), ["critic.py record", "verify_ac.py run",
                                                   "transition.py set", "sprint.py lane"])
                self.assertEqual(_status(self.root, uid), "Done")
                self.assertIsNone(lanes.gap_hold(self.root, uid))

    def test_a_reject_recorded_after_the_hold_stands(self) -> None:
        self._accept(GREEN, _verdict(GREEN, GAPS))
        rc, out, err = self._accept(GREEN, _verdict(GREEN, BLOCKER, "REJECT", BLOCKER))
        self.assertEqual(rc, 1, out + err)
        self._change("src/a.py", "A = 5\n", f"fix({GREEN}): the repair")
        self.calls.clear()
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        self.assertIn("REJECT stands", err)
        self.assertEqual(self.calls, [])
        self.assertEqual(_status(self.root, GREEN), "Review")
        # a wave goes on to the repair's review rather than stopping on the close
        wave = types.SimpleNamespace(root=self.root, again="sprint.py drive", say=lambda s: None)
        with unittest.mock.patch.object(drive, "_resume_at", side_effect=LookupError("resumed")):
            with self.assertRaisesRegex(LookupError, "resumed"):
                drive._walk_steps(wave, GREEN)
        # a unit with no hold is told to name --verdict, a REJECT standing or not; a REJECT's
        # [gap] finding is not owed, only an APPROVE's is
        self._accept(RED, _verdict(RED, f"{BLOCKER}; [gap] q is unpinned", "REJECT", BLOCKER),
                     "--author", "r")
        self.assertEqual(lanes.gaps_owed(self.root, RED), [])
        for uid in (EXTRA, RED):
            with self.subTest(uid):
                rc, out, err = self._close(uid)
                self.assertEqual(rc, 2, out + err)
                self.assertIn("name --verdict", err)
                self.assertNotIn("REJECT stands", err)

    def test_a_held_unit_moved_by_hand_still_owes_its_gaps(self) -> None:
        self._accept(GREEN, _verdict(GREEN, GAPS))
        self.assertFalse(sprint.awaits_only_signature(self.root, GREEN, "story", "Review"))
        state = {"batch": [GREEN, EXTRA]}

        def owes() -> tuple[bool, bool]:
            seal = any("[gap] finding(s) owed" in u and f"lane accept --unit {GREEN}" in u
                       for u in sprint.seal_bar_unmet(self.root, GREEN))
            row = any(GREEN in b["detail"] and "[gap]" in b["detail"]
                      and "lane accept --unit" in b["remedy"]
                      for b in sprint.coverage_blockers(self.root, state))
            return seal, row

        # still at Review, the held unit is the unanswered-unit hold's, not the gap row's
        self.assertFalse(owes()[1])
        root = str(self.root)
        for argv in (["verify_ac.py", "run", "--id", GREEN],
                     ["transition.py", "set", "--id", GREEN, "--status", "Done"]):
            done = subprocess.run([sys.executable, str(SCRIPTS / argv[0]), *argv[1:], "--root",
                                   root], capture_output=True, text=True, timeout=300,
                                  check=False)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(owes(), (True, True))
        sha = self._change("src/a.py", "A = 6\n", f"fix({GREEN}): close the gaps")
        self.calls.clear()
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(self._scripts(), ["verify_ac.py run", "transition.py annotate",
                                           "sprint.py lane"])
        self.assertEqual(lanes.gap_hold(self.root, GREEN), (lanes.GAP_CLOSED, sha))
        self.assertEqual(owes(), (False, False))
        # the gap term has its own guard and fails closed: an unreadable hold is a blocker
        with unittest.mock.patch.object(lanes, "gaps_unclosed", side_effect=OSError("torn")):
            said = sprint.coverage_blockers(self.root, state)
        self.assertTrue(any("could not be read (torn)" in b["detail"] for b in said), said)

    def test_a_first_seat_s_gaps_wait_for_the_second_seat(self) -> None:
        """A high-risk unit whose first seat approved with a gap still owes its second seat: a
        wave re-run goes on to brief that seat, and the close refuses while it is owed."""
        hr = "US0104"
        # a declared risk map, so the unit's `Risk-class: high` tag is read as the top class
        _write(self.root, "sdlc-studio/.config.yaml",
               "risk:\n  components:\n    src/pay: high\nreview:\n  gap_hold: on\n")
        _write(self.root, f"sdlc-studio/stories/{hr}-lane.md",
               f"# {hr}: lane\n\n> **Status:** Review\n> **Risk-class:** high\n"
               f"> **Points:** 2\n> **Epic:** EP0001\n> **Affects:** src/a.py, "
               f"tests/test_a.py, changelog.d/{hr}.md\n\n## Acceptance Criteria\n\n"
               f"### AC1: works\n- **Verify:** shell true\n")
        self._briefed(hr)
        self._commit(f"chore({hr}): the high-risk unit")
        rc, out, err = self._accept(hr, _verdict(hr, "[gap] w is unpinned"), "--author", "b")
        self.assertEqual(rc, 1, out + err)
        self.assertIn("a second seat is owed", out)
        self.assertIsNone(lanes.gap_hold(self.root, hr))
        self.assertEqual(lanes.gaps_unclosed(self.root, hr), ["w is unpinned"])
        self.assertIn("only the qa seat has approved", lanes.standing_reject(self.root, hr))
        wave = types.SimpleNamespace(root=self.root, again="sprint.py drive", say=lambda s: None)
        with unittest.mock.patch.object(drive, "_resume_at", side_effect=LookupError("resumed")):
            with self.assertRaisesRegex(LookupError, "resumed"):
                drive._walk_steps(wave, hr)
        # anchored by hand, as the close's no-field refusal says, it still waits for the seat
        done = subprocess.run([sys.executable, str(SCRIPTS / "transition.py"), "annotate",
                               "--id", hr, "--field", lanes.GAP_HOLD, "--value",
                               f"{lanes.GAP_OPEN} {self._head()}", "--root", str(self.root)],
                              capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self._change("src/a.py", "A = 8\n", f"fix({hr}): close the gap")
        self.calls.clear()
        rc, out, err = self._close(hr)
        self.assertEqual(rc, 1, out + err)
        self.assertIn("only the qa seat has approved", err)
        self.assertEqual(self.calls, [])

    def test_a_stale_hold_does_not_stop_the_wave(self) -> None:
        """A held unit re-reviewed with a clean APPROVE keeps `open since` (here its red criterion
        leaves it at Review); with no gap owed, a wave re-run goes on rather than stopping it."""
        self._accept(RED, _verdict(RED, GAPS), "--author", "r")
        rc, out, err = self._accept(RED, _verdict(RED, "none"), "--author", "r")
        self.assertEqual(rc, 1, out + err)
        self.assertIn("FAIL AC1: shell false", err)
        self.assertEqual(lanes.gap_hold(self.root, RED)[0], lanes.GAP_OPEN)
        self.assertEqual(lanes.gaps_unclosed(self.root, RED), [])
        wave = types.SimpleNamespace(root=self.root, again="sprint.py drive", say=lambda s: None)
        with unittest.mock.patch.object(drive, "_resume_at", side_effect=LookupError("resumed")):
            with self.assertRaisesRegex(LookupError, "resumed"):
                drive._walk_steps(wave, RED)

    def _edit(self, uid: str, old: str, new: str) -> None:
        path = next((self.root / "sdlc-studio").glob(f"*/{uid}-lane.md"))
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_a_unit_with_no_hold_field_is_refused_then_exempt_at_its_terminal_status(self) -> None:
        """A unit whose APPROVE holds gaps and no `Gap hold` field, as one moved before holds
        existed: the close refuses it, and once it is terminal it owes nothing. Mutants: the
        no-field refusal removed; `gaps_unclosed`'s terminal exemption removed."""
        self._accept(EXTRA, _verdict(EXTRA, GAPS), "--author", "b")
        field = f"> **{lanes.GAP_HOLD}:** {lanes.GAP_OPEN} {lanes.gap_hold(self.root, EXTRA)[1]}\n"
        self._edit(EXTRA, field, "")
        rc, out, err = self._close(EXTRA)
        self.assertEqual(rc, 2, out + err)
        self.assertIn(f"no `{lanes.GAP_HOLD}` field anchors them", err)
        self._edit(EXTRA, "**Status:** Review", "**Status:** Done")
        self.assertEqual(lanes.gaps_owed(self.root, EXTRA), list(GAP_TEXTS))
        self.assertEqual(lanes.gaps_unclosed(self.root, EXTRA), [])

    def test_the_close_refuses_a_missing_verify_line_and_a_closed_hold_short_of_done(self) -> None:
        """Mutants: the close's no-Verify-line refusal removed; its closed-but-not-terminal
        refusal removed."""
        self._accept(GREEN, _verdict(GREEN, GAPS))
        self._edit(GREEN, "- **Verify:** shell true\n", "- **Verify:** shell true\n\n"
                   "### AC2: also works\n")
        self._change("src/a.py", "A = 9\n", f"fix({GREEN}): close the gaps")
        self.calls.clear()
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 2, out + err)
        self.assertIn("has no Verify line", err)
        self.assertEqual(self.calls, [])
        self._edit(GREEN, f"{lanes.GAP_OPEN} ", f"{lanes.GAP_CLOSED} ")
        rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 2, out + err)
        self.assertIn(f"but {GREEN} is not Done and nothing was run", err)

    def test_a_failed_write_holds_nothing_and_moves_nothing(self) -> None:
        """Mutants: the hold's unreadable-HEAD refusal removed; the hold's `transition.py
        annotate` failure ignored; the close's own annotate failure ignored."""
        failed = subprocess.CompletedProcess(["transition.py"], 1, "", "torn")
        for name, value in (("_run_git", subprocess.CompletedProcess(["git"], 128, "", "bad")),
                            ("_script", failed)):
            with self.subTest(name):
                out, err = io.StringIO(), io.StringIO()
                with unittest.mock.patch.object(lanes, name, return_value=value), \
                        contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    rc = lanes._hold_gaps(self.root, EXTRA, "Done", list(GAP_TEXTS), [])
                self.assertEqual(rc, 1)
                self.assertIn("its gap hold was not written", err.getvalue())
                self.assertNotIn("Once a commit naming", out.getvalue())
        self._accept(GREEN, _verdict(GREEN, GAPS))
        self._change("src/a.py", "A = 9\n", f"fix({GREEN}): close the gaps")
        real = lanes._script

        def annotate_fails(root, script, *args, **kw):
            return failed if args[:1] == ("annotate",) else real(root, script, *args, **kw)

        with unittest.mock.patch.object(lanes, "_script", annotate_fails):
            rc, out, err = self._close(GREEN)
        self.assertEqual(rc, 1, out + err)
        self.assertIn("`transition.py annotate` exited 1", err)
        self.assertEqual(_status(self.root, GREEN), "Review")

    def test_drive_names_the_close_after_a_gap_hold(self) -> None:
        rc, held, err = self._accept(GREEN, _verdict(GREEN, GAPS))
        self.assertEqual(rc, 1, held + err)
        canned = subprocess.CompletedProcess(["sprint.py"], 1, held, "")
        close = f"  resume: sprint.py lane accept --unit {GREEN}\n"
        # the wave's accept step
        wave = types.SimpleNamespace(root=self.root, root_lock=threading.Lock(),
                                     halt=threading.Event(), held={}, harness="claude",
                                     again="sprint.py drive", own=set(), say=lambda s: None)
        with unittest.mock.patch.object(drive, "run_script", return_value=canned):
            with self.assertRaises(drive._Stop) as stop:
                drive._walk_accept(wave, GREEN, {"verdict": self.root / "v.txt"})
        self.assertIn(close, stop.exception.record + "\n")  # the record's last line
        self.assertNotIn("--verdict", stop.exception.record)
        # a wave re-run stops the held unit before its brief
        with unittest.mock.patch.object(drive, "_resume_at", side_effect=LookupError("resumed")):
            with self.assertRaises(drive._Stop) as stop:
                drive._walk_steps(wave, GREEN)
        self.assertIn(close, stop.exception.record + "\n")  # the record's last line
        # `drive step --after`: the stop, then a re-run with no second accept, then on once closed
        verdict = self.root / "verdicts" / f"{GREEN}.txt"
        record = {GREEN: {"unit": GREEN, "stage": "review", "verdict": str(verdict),
                          "builder": "b1"}}
        ran: list = []

        def run(root, script, *args, **kw):
            ran.append(args[:2])
            return canned

        with unittest.mock.patch.object(drive, "run_script", run), \
                unittest.mock.patch.object(drive, "_briefed", return_value=None), \
                unittest.mock.patch.object(drive, "_next_prompt", return_value=["NEXT"]):
            with self.assertRaises(drive._Stop) as stop:
                drive._after_reviewer(self.root, "rev1", GREEN, {}, record)
            self.assertIn(close, stop.exception.record + "\n")  # the record's last line
            self.assertEqual((record[GREEN]["stage"], record[GREEN]["reviewer"]),
                             (drive.GAPS_OWED, "rev1"))
            ran.clear()
            with self.assertRaises(drive._Stop) as stop:
                drive._after_reviewer(self.root, "rev1", None, {}, record)
            self.assertIn(close, stop.exception.record + "\n")  # the record's last line
            self.assertEqual(ran, [])
            self._change("src/a.py", "A = 7\n", f"fix({GREEN}): close the gaps")
            self.assertEqual(self._close(GREEN)[0], 0)
            # closed and moved, but the move is not committed: the stop holds
            with self.assertRaises(drive._Stop):
                drive._after_reviewer(self.root, "rev1", GREEN, {}, record)
            self.assertEqual(record[GREEN]["stage"], drive.GAPS_OWED)
            self._commit(f"docs({GREEN}): record the close")
            said = drive._after_reviewer(self.root, "rev1", GREEN, {}, record)
        self.assertEqual(record[GREEN]["stage"], "done")
        self.assertEqual(said[-1], "NEXT")
        self.assertEqual(ran, [])


if __name__ == "__main__":
    unittest.main()
