"""A bug's builder and review briefs carry its reach, and a finding outside the reach never
blocks the unit.

The builder brief is driven through `sprint.py lane brief` and each seat's review brief through
`critic.py brief`, in-process against a throwaway project holding a bug with a `## Reach`
section and one without. The invariant reuses `test_lane_accept`'s fixture: a REJECT whose
only finding is `[pre-existing]` is recorded through `sprint.py lane accept` and through
`critic.py record`, and the bug moves to Fixed by either route; a `[new]` finding on the same
verdict holds it by both, and so does a carry: at the review cap the same `[pre-existing]`
REJECT carries the bug and neither route moves it.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/critic.py
from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
from test_lane_accept import (APPROVE, AcceptFixture, BUG, SCRIPTS, _status,  # noqa: E402
                              _write)

critic = loader.load_script("critic")
sprint = loader.load_script("sprint")
from lib import lanes, run_state, sdlc_md  # noqa: E402

REACHED, UNREACHED = "BG0201", "BG0202"
PATHS = ("src/app.py::load - the file loader", "src/cli.py::main - the `load` command",
         "src/api.py::post_load - the HTTP upload route")
SEATS = ("engineering", "product", "qa")


def _bug(root: Path, uid: str, reach: str) -> None:
    _write(root, f"sdlc-studio/bugs/{uid}-reach.md",
           f"# {uid}: the loader drops a field\n\n> **Status:** Open\n> **Severity:** Medium\n"
           f"> **Points:** 2\n> **Affects:** src/app.py, tests/test_app.py, "
           f"changelog.d/{uid}.md\n\n## Summary\n\nx\n\n{reach}"
           "## Acceptance Criteria\n\n### AC1: (invariant) no path drops the field\n\n"
           "- **Verify:** file src/app.py\n")


def _project(d: str) -> Path:
    root = Path(d) / "repo"
    _write(root, "src/app.py", "x = 1\n")
    _bug(root, REACHED, "## Reach\n\n" + "".join(f"- {p}\n" for p in PATHS) + "\n")
    _bug(root, UNREACHED, "")
    run_state.open_run(root, batch=[REACHED, UNREACHED], goal="g")
    return root


def _run(main, argv: list[str]) -> str:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = main(argv)
    if rc != 0:
        raise AssertionError(f"{argv} refused ({rc}): {err.getvalue()}")
    return out.getvalue()


class _BriefFixture:
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        transcripts = Path(self._tmp.name) / "transcripts"
        transcripts.mkdir()
        env = unittest.mock.patch.dict(os.environ,
                                       {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.root = _project(self._tmp.name)


class BuilderBriefReachTests(_BriefFixture, unittest.TestCase):
    def test_the_lane_brief_quotes_the_reach_and_scopes_every_path(self) -> None:
        """AC1. MUTANTS: the reach left out of the brief; one listed path dropped; the reach
        read for a story as well; the no-reach line printed for a bug that names one."""
        reached = _run(sprint.main, ["lane", "brief", "--units", REACHED,
                                     "--root", str(self.root)])
        for path in PATHS:
            self.assertIn(f"\n- {path}\n", reached, f"the brief omits the listed path {path}")
        self.assertIn("quoted verbatim from the bug", reached)
        self.assertIn("The fix and its tests must cover every path listed above", reached)
        self.assertNotIn("names no reach", reached)
        bare = _run(sprint.main, ["lane", "brief", "--units", UNREACHED,
                                  "--root", str(self.root)])
        self.assertIn("this bug names no reach", bare)
        self.assertIn("Name every code path and entry point the defect reaches in your "
                      "hand-back", bare)
        self.assertNotIn("must cover every path listed above", bare)
        for path in PATHS:
            self.assertNotIn(path, bare)
        # a story is not a bug: its brief says nothing of reach
        self.assertEqual([], critic.builder_reach_lines("story", "## Reach\n\n- a.py\n"))


class ReviewBriefReachTests(_BriefFixture, unittest.TestCase):
    def test_every_seat_brief_quotes_the_reach_and_the_outside_rule(self) -> None:
        """AC2. MUTANTS: the reach block left out of the review brief; the outside rule
        dropped; the `[new]` rule for an uncovered listed path dropped."""
        for seat in SEATS:
            with self.subTest(seat=seat):
                out = _run(critic.main, ["brief", "--unit", REACHED, "--seat", seat,
                                         "--root", str(self.root)])
                self.assertIn("--- REACH ---", out)
                for path in PATHS:
                    self.assertIn(f"- {path}\n", out, f"{seat} brief omits {path}")
                self.assertIn("A path in the Reach the fix or its tests do not cover is a "
                              "`[new]` finding on this unit, or `[gap]`", out)
                self.assertIn("An older defect on a path outside the Reach is "
                              "`[pre-existing]`: file it with its origin; it does not block "
                              "this unit.", out)
        bare = _run(critic.main, ["brief", "--unit", UNREACHED, "--seat", "qa",
                                  "--root", str(self.root)])
        self.assertIn("This bug names no reach", bare)

    def test_a_story_review_brief_carries_no_reach_block(self) -> None:
        """MUTANT: the bug-only guard dropped from the review brief's reach block."""
        reach = "## Reach\n\n- src/app.py::load - the file loader\n"
        self.assertEqual("", critic._reach_block("story", reach))
        self.assertIn("--- REACH ---", critic._reach_block("bug", reach))


class BlastRadiusBriefTests(_BriefFixture, unittest.TestCase):
    def _briefs(self) -> dict[str, str]:
        return {"lane": _run(sprint.main, ["lane", "brief", "--units", REACHED,
                                           "--root", str(self.root)]),
                "review": _run(critic.main, ["brief", "--unit", REACHED, "--seat", "qa",
                                             "--root", str(self.root)])}

    def test_both_briefs_carry_the_note_or_name_the_build(self) -> None:
        """AC2. MUTANTS: the note left out of either brief; the note placed before the Affects
        list or before the diff scope; a brief refused (exit not 0) when no map is built; the
        no-map line without `repo_map.py build`."""
        for name, text in self._briefs().items():
            with self.subTest(case="no map", brief=name):
                head = text.index("Blast radius\n")
                under = text[head:].split("\n")
                self.assertTrue(under[1].startswith("```external-text "), under[1])
                self.assertIn("repo_map.py build", under[2])
        repo_map = loader.load_script("repo_map")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(0, repo_map.main(["build", "--root", str(self.root)]))
        note = repo_map.blast_note(self.root, REACHED).rstrip()
        briefs = self._briefs()
        for name, text in briefs.items():
            with self.subTest(case="map", brief=name):
                fenced = "\n".join(sdlc_md.fence_external(note.split("\n"), [], of_project=True))
                self.assertIn(f"Blast radius\n{fenced}", text)
                self.assertNotIn("repo_map.py build", text.split("Blast radius\n", 1)[1]
                                 .split("\n\n", 1)[0])
        lane, review = briefs["lane"], briefs["review"]
        self.assertGreater(lane.index("Blast radius\n"), lane.index("Affects ("))
        self.assertLess(lane.index("Blast radius\n"), lane.index("quoted verbatim from the bug"))
        self.assertGreater(review.index("Blast radius\n"), review.index("Diff scope"))
        self.assertLess(review.index("Blast radius\n"), review.index("Acceptance criteria"))


class PlaceholderReachTests(unittest.TestCase):
    def test_a_reach_holding_a_placeholder_reads_as_no_reach(self) -> None:
        """MUTANT: the placeholder check dropped from `bug_reach`, which then quotes the slot as
        the bug's reach."""
        slot = "## Reach\n\n- {{code path and entry point}}\n\n## Acceptance Criteria\n"
        self.assertIsNone(critic.bug_reach(slot))
        self.assertIn("this bug names no reach", critic.builder_reach_lines("bug", slot)[0])
        self.assertIn("This bug names no reach", critic._reach_block("bug", slot))
        filled = "## Reach\n\n- src/app.py::load\n\n## Acceptance Criteria\n"
        self.assertEqual("- src/app.py::load", critic.bug_reach(filled))

    def test_an_empty_reject_never_counts_as_only_pre_existing(self) -> None:
        """MUTANT: `only_pre_existing` without its `bool(parsed) and`, so a REJECT with no
        findings reads as holding only pre-existing ones and covers the unit by both readers."""
        for issues in ("", "none"):
            with self.subTest(issues=issues):
                self.assertFalse(critic.only_pre_existing(issues))
                review = {"verdict": "REJECT", "issues": issues, "reviewer": "qa-seat",
                          "author": "bug-builder"}
                self.assertFalse(critic.sprint_covers_independently(Path("."), UNREACHED,
                                                                    review))
        # the positive control: one pre-existing finding does qualify, by both readers
        self.assertTrue(critic.only_pre_existing("[pre-existing] BG0900 the cache is slow"))
        self.assertTrue(critic.sprint_covers_independently(
            Path("."), UNREACHED, {"verdict": "REJECT", "reviewer": "qa-seat",
                                   "author": "bug-builder",
                                   "issues": "[pre-existing] BG0900 the cache is slow"}))


PRE_ONLY = ("VERDICT: REJECT\nISSUES: [pre-existing] BG0900 the loader's cache is slow on a "
            "path outside the reach\nBLOCKING: none\n")
WITH_NEW = ("VERDICT: REJECT\nISSUES: [pre-existing] BG0900 the loader's cache is slow on a "
            "path outside the reach; [new] the upload route still drops the field\n"
            "BLOCKING: [new] the upload route still drops the field\n")


class OutsideReachTests(AcceptFixture, unittest.TestCase):
    def _record(self, verdict: str) -> subprocess.CompletedProcess:
        path = _write(self.root, f"verdicts/{BUG}-direct.txt", verdict)
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "critic.py"), "record", "--unit", BUG,
             "--from-verdict", str(path), "--reviewer", "qa-seat", "--author", "bug-builder",
             "--brief", self.fp[BUG], "--tier", "full", "--root", str(self.root)],
            capture_output=True, text=True, timeout=300, check=False)

    def _set_fixed(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / "transition.py"), "set", "--id", BUG, "--status",
             "Fixed", "--root", str(self.root)],
            capture_output=True, text=True, timeout=300, check=False)

    def test_a_pre_existing_finding_blocks_by_neither_route_and_a_new_one_does(self) -> None:
        """AC3. MUTANTS: coverage_state reading every REJECT as unreviewed; only_pre_existing
        true of a verdict with a [new] finding beside the pre-existing one; lane accept
        returning the REJECT's status without finishing the unit."""
        with self.subTest(route="critic.py record"):
            self._by_record()
        self.tearDown()
        self.setUp()
        with self.subTest(route="sprint.py lane accept"):
            self._by_lane_accept()

    def _by_lane_accept(self) -> None:
        rc, out, err = self._accept(BUG, WITH_NEW, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        self.assertEqual("In Progress", _status(self.root, BUG))
        self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))
        self.assertNotIn("to file:", out)
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Fixed", _status(self.root, BUG))
        self.assertIn("to file: [pre-existing] BG0900 the loader's cache is slow", out)
        self.assertEqual(critic.COVERAGE_APPROVED, critic.coverage_state(self.root, BUG))

    def _by_record(self) -> None:
        done = self._record(WITH_NEW)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))
        self.assertNotEqual(0, self._set_fixed().returncode, "a [new] finding did not hold it")
        self.assertEqual("In Progress", _status(self.root, BUG))
        done = self._record(PRE_ONLY)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(critic.COVERAGE_APPROVED, critic.coverage_state(self.root, BUG))
        moved = self._set_fixed()
        self.assertEqual(0, moved.returncode, moved.stderr + moved.stdout)
        self.assertEqual("Fixed", _status(self.root, BUG))

    def test_lane_accept_holds_an_outside_reach_bug_whose_criterion_is_red(self) -> None:
        """MUTANT: the outside-reach route moving the bug whatever `verify_ac.py run` returned."""
        path = next((self.root / "sdlc-studio" / "bugs").glob(f"{BUG}-*.md"))
        path.write_text(path.read_text(encoding="utf-8").replace(
            "- **Verify:** shell true", "- **Verify:** shell false"), encoding="utf-8")
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"{BUG}: NOT moved to Fixed: `verify_ac.py run` exited", err)
        self.assertEqual("In Progress", _status(self.root, BUG))
        self.assertNotIn("transition.py set", self._scripts())


class CarriedAtCapTests(AcceptFixture, unittest.TestCase):
    """A REJECT holding only `[pre-existing]` findings, recorded at the review cap while the open
    run holds the bug, carries it (`REJECT_EXITS`): neither route may then move it to Fixed.
    Below the cap the same REJECT, in the same open run, still lets it through."""

    _record = OutsideReachTests._record
    _set_fixed = OutsideReachTests._set_fixed

    def _open(self, cap: int) -> None:
        transcripts = self.root / "transcripts"
        transcripts.mkdir(exist_ok=True)
        env = unittest.mock.patch.dict(os.environ,
                                       {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)
        _write(self.root, "sdlc-studio/.config.yaml", f"review:\n  max_rounds: {cap}\n")
        run_state.open_run(self.root, batch=[BUG], goal="g")

    def test_a_carried_bug_moves_by_neither_route_and_below_the_cap_it_moves(self) -> None:
        """MUTANTS: coverage_state reading a carried unit's all-pre-existing REJECT as approved
        (the record route and lane accept both move it); the carry check made true of every
        unit (the controls below the cap hold)."""
        for cap, carried in ((1, True), (2, False)):
            for route in ("critic.py record", "sprint.py lane accept"):
                with self.subTest(cap=cap, route=route):
                    self._open(cap)
                    if route == "critic.py record":
                        self._by_record(carried)
                    else:
                        self._by_lane_accept(carried)
                self.tearDown()
                self.setUp()

    def _by_record(self, carried: bool) -> None:
        done = self._record(PRE_ONLY)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(carried, critic.carried_by(self.root, BUG) is not None, done.stdout)
        moved = self._set_fixed()
        if carried:
            self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))
            self.assertNotEqual(0, moved.returncode, "a carried bug moved to Fixed")
            self.assertEqual("In Progress", _status(self.root, BUG))
        else:
            self.assertEqual(0, moved.returncode, moved.stderr + moved.stdout)
            self.assertEqual("Fixed", _status(self.root, BUG))

    def _by_lane_accept(self, carried: bool) -> None:
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(carried, critic.carried_by(self.root, BUG) is not None, out + err)
        if carried:
            self.assertEqual(1, rc, out + err)
            self.assertNotIn("to file:", out)
            self.assertEqual("In Progress", _status(self.root, BUG))
        else:
            self.assertEqual(0, rc, out + err)
            self.assertEqual("Fixed", _status(self.root, BUG))

    def _failing_carry(self, root, script, *args, **kw):
        """`lanes._script` with `critic.py record` run so its carry at the cap fails: the REJECT
        row is written and `CarryFailed` is raised, which exits 1 (`carried_by` then finds none)."""
        if script != "critic.py":
            return lanes._script(root, script, *args, **kw)
        code = ("import sys, critic\n"
                "def boom(*a, **k):\n    raise RuntimeError('the filer is down')\n"
                "critic.carry_at_cap = boom\n"
                "sys.argv = ['critic.py'] + sys.argv[1:]\n"
                "sys.exit(critic.main())\n")
        return subprocess.run([sys.executable, "-c", code, *args, "--root", str(root)],
                              cwd=str(SCRIPTS), capture_output=True, text=True, timeout=300,
                              check=False)

    def test_carry_failed_cap_reject_leaves_the_unit_in_progress(self) -> None:
        """AC2. MUTANTS: `critic.carry_owed_unmet` always False (the unit moves to Fixed
        after the failed carry); true below the cap (the control moves nothing); the batch
        check dropped, so a cap REJECT with no run holding the unit stops moving it; the
        `sprint batch drop` hint deleted from the sprint line itself."""
        self._open(1)
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder",
                                    stub=lambda *a, **k: self._failing_carry(*a, **k))
        self.assertEqual(1, rc, out + err)
        self.assertEqual("In Progress", _status(self.root, BUG))
        self.assertIsNone(critic.carried_by(self.root, BUG), "premise: the carry failed")
        self.assertEqual(1, len(self._rows(BUG)), "premise: the REJECT row was written")
        # critic's own CarryFailed text also says `sprint batch drop`: pin the sprint line itself
        line = next((ln for ln in err.splitlines() if "NOT moved to Fixed" in ln), "")
        self.assertIn("sprint.py batch drop BG0001 --reason", line)
        self.assertIn("the carry failed", line)
        self.assertNotIn("to file:", out)
        self.assertNotIn("transition.py set", self._scripts())

    def test_a_cap_reject_with_no_run_holding_the_unit_still_covers_it(self) -> None:
        """The control: no carry is owed when the open run does not hold the unit, so the
        outside-reach route is unchanged there."""
        _write(self.root, "sdlc-studio/.config.yaml", "review:\n  max_rounds: 1\n")
        self.assertFalse(critic.carry_owed_unmet(self.root, BUG))
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(0, rc, out + err)
        self.assertEqual("Fixed", _status(self.root, BUG))

    def test_a_carry_failed_cap_reject_moves_the_unit_by_no_route(self) -> None:
        """AC1, AC3. MUTANTS: `carry_owed_unmet` always False (coverage_state reads the failed
        carry as approved, so `transition.py set Fixed` moves the unit); `_carried_or_unreadable`
        not consulting it; the cap test dropped (a cap-1 control below the cap would hold)."""
        self._open(1)
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder",
                                    stub=lambda *a, **k: self._failing_carry(*a, **k))
        self.assertEqual(1, rc, out + err)
        self.assertIsNone(critic.carried_by(self.root, BUG), "premise: the carry failed")
        self.assertTrue(critic.carry_owed_unmet(self.root, BUG))
        self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))
        moved = self._set_fixed()
        self.assertNotEqual(0, moved.returncode, moved.stdout + moved.stderr)
        self.assertEqual("In Progress", _status(self.root, BUG))

    def test_an_unreadable_run_record_holds_the_unit(self) -> None:
        """MUTANT: the unreadable branch of `_carried_or_unreadable` returning False, so a
        REJECT is read as covering the unit on a guess while the run record cannot say whether
        the unit was carried."""
        done = self._record(PRE_ONLY)
        self.assertEqual(0, done.returncode, done.stderr)
        self.assertEqual(critic.COVERAGE_APPROVED, critic.coverage_state(self.root, BUG),
                         "premise: with a readable record the REJECT covers the unit")
        _write(self.root, str(run_state.REL), "{ not json")
        with self.assertRaises(run_state.RunStateError):
            critic.carried_by(self.root, BUG)
        self.assertTrue(critic._carried_or_unreadable(self.root, BUG))
        self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))


class CapRejectInvariantTests(AcceptFixture, unittest.TestCase):
    """BG2031's invariant after a `CarryFailed` cap REJECT: the unit moves by no route, the
    carry instruction names the one drop reason that carries it, and the close's stop-ship
    predicate (`sprint.unanswered_units`) holds it."""

    _record = OutsideReachTests._record
    _set_fixed = OutsideReachTests._set_fixed
    _open = CarriedAtCapTests._open
    _failing_carry = CarriedAtCapTests._failing_carry

    def _failed_carry(self) -> str:
        """Run a cap REJECT whose carry fails; the sprint line's stderr, the unit In Progress."""
        self._open(1)
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder",
                                    stub=lambda *a, **k: self._failing_carry(*a, **k))
        self.assertEqual(1, rc, out + err)
        self.assertIsNone(critic.carried_by(self.root, BUG), "premise: the carry failed")
        self.assertEqual("In Progress", _status(self.root, BUG))
        return err

    def test_the_printed_carry_instruction_carries_and_the_unit_still_does_not_move(self) -> None:
        """MUTANTS: the instruction naming no reason, or a reason other than
        `critic.CARRIED_REASON` (the hand drop leaves `carried_by` None and the unit reads
        approved); the reason placeholder left unfilled."""
        err = self._failed_carry()
        line = next(ln for ln in err.splitlines() if "NOT moved to Fixed" in ln)
        found = re.search(r"--reason '([^']+)'", line)
        self.assertIsNotNone(found, line)
        reason = found.group(1).replace("<bug id>", "BG0999")
        self.assertTrue(reason.startswith(f"{critic.CARRIED_REASON}: "), reason)
        _bug(self.root, "BG0999", "")
        out, errs = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(errs):
            rc = sprint.main(["batch", "drop", BUG, "--reason", reason,
                              "--root", str(self.root)])
        self.assertEqual(0, rc, out.getvalue() + errs.getvalue())
        self.assertEqual("BG0999", critic.carried_by(self.root, BUG))
        self.assertEqual(critic.COVERAGE_UNREVIEWED, critic.coverage_state(self.root, BUG))
        moved = self._set_fixed()
        self.assertNotEqual(0, moved.returncode, moved.stdout + moved.stderr)
        self.assertEqual("In Progress", _status(self.root, BUG))

    def test_critics_carry_failed_text_names_the_same_reason(self) -> None:
        """MUTANT: `critic._carry_if_capped`'s CarryFailed text back to the bare
        `sprint batch drop` wording."""
        text = critic.carry_by_hand(BUG)
        self.assertIn(f"--reason '{critic.CARRIED_REASON}: ", text)
        with unittest.mock.patch.object(critic, "carry_at_cap",
                                        side_effect=RuntimeError("down")):
            self._open(1)
            self._record(PRE_ONLY)
        rounds = critic.delivery_rounds(self.root, BUG)
        with unittest.mock.patch.object(critic, "carry_at_cap",
                                        side_effect=RuntimeError("down")):
            with self.assertRaises(critic.CarryFailed) as caught:
                critic._carry_if_capped(self.root, BUG, "REJECT", Path("v.txt"), rounds)
        self.assertIn(f"--reason '{critic.CARRIED_REASON}: ", str(caught.exception))

    def test_the_close_stop_ship_predicate_holds_a_carry_failed_unit(self) -> None:
        """AC3. MUTANT: `carry_owed_unmet` always False (the predicate reads the unit
        answered, so the close would let it ship)."""
        self._failed_carry()
        state = run_state.read(self.root)
        held = sprint.unanswered_units(self.root, state)["unanswered"]
        self.assertIn(BUG, [u["unit"] for u in held], held)


ENGINEER = "agent-x (engineering)"


class TopClassOutsideReachTests(AcceptFixture, unittest.TestCase):
    """A top-risk-class bug takes two independent seats. The qa seat's REJECT holding only
    `[pre-existing]` findings passes that seat: `lane accept` holds the bug, saying the second
    seat is owed, that seat's APPROVE records in the same round, and the next `lane accept`
    moves the bug to Fixed. A `[new]` finding still holds the bug and binds the next round to
    the qa reviewer."""

    _record = OutsideReachTests._record

    def setUp(self) -> None:
        super().setUp()
        _write(self.root, "sdlc-studio/personas/seats/engineering.md",
               "<!-- role: engineering -->\n# Dani\n\ncharter\n\n## Lens\n\nx\n\n"
               "## Pushes Back When\n\nx\n\n## Shadow\n\nx\n")
        _write(self.root, "sdlc-studio/.config.yaml",
               "risk:\n  components:\n    src/: high\nreview:\n  max_rounds: 2\n")
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "chore: src is high risk"], self.root)
        self.assertTrue(critic._top_class(self.root, BUG), "premise: the bug is top class")

    def _engineering(self, verdict: str) -> tuple[int, str, str]:
        """Brief the engineering seat through `critic.py brief` and accept its verdict."""
        done = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "critic.py"), "brief", "--unit", BUG, "--seat",
             "engineering", "--root", str(self.root)], capture_output=True, text=True,
            timeout=300, cwd=str(self.root), env=gitutil.git_env(), check=False)
        self.assertEqual(0, done.returncode, done.stderr)
        path = Path(re.search(r"^(/\S+\.txt)\nUNIT: ", done.stdout, re.M).group(1))
        return self._accept(BUG, f"UNIT: {BUG}\nBRIEF: {path.stem}\n{verdict}", "--author",
                            "bug-builder", at=path, reviewer=ENGINEER)

    def test_the_second_seat_records_after_a_pre_existing_reject_and_moves_the_bug(self) -> None:
        """MUTANTS: `second_seat_owed` reading an all-pre-existing REJECT as standing (the hold
        never lifts); `round_refusal` binding the second seat to the qa reviewer; lane accept
        moving the bug with the second seat still owed, or holding it with no reason."""
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        self.assertEqual("In Progress", _status(self.root, BUG))
        self.assertEqual(critic.COVERAGE_APPROVED, critic.coverage_state(self.root, BUG))
        said = " ".join(out.split())
        self.assertIn(f"{BUG}: NOT moved to Fixed: its risk class is high, so it takes two "
                      "independent seats and a second seat is owed (only the qa seat has "
                      "approved)", said)
        self.assertIn("to file: [pre-existing] BG0900 the loader's cache is slow", said)
        self.assertNotIn("transition.py set", self._scripts())
        rc, out, err = self._engineering(APPROVE)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{BUG}: APPROVE recorded, round 1", out)
        self.assertEqual("", critic.second_seat_owed(self.root, BUG))
        self.assertEqual("Fixed", _status(self.root, BUG))

    def test_a_new_finding_still_holds_the_bug_for_the_qa_reviewer(self) -> None:
        """The positive control. MUTANT: every REJECT passing its seat."""
        rc, out, err = self._accept(BUG, WITH_NEW, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        self.assertNotIn("second seat is owed", out)
        self.assertIn("REJECT stands", critic.second_seat_owed(self.root, BUG))
        rc, out, err = self._engineering(APPROVE)
        self.assertNotEqual(0, rc, out + err)
        self.assertIn("must be recorded by qa-seat", " ".join((out + err).split()))
        self.assertEqual("In Progress", _status(self.root, BUG))

    def test_a_repair_round_passing_the_qa_seat_lets_the_second_seat_move_the_bug(self) -> None:
        """A `[new]` REJECT, then the qa reviewer's round-2 REJECT holding only `[pre-existing]`
        findings: that REJECT answers the first, so the second seat records and moves the bug.
        MUTANT: `round_refusal` answering a REJECT only by a later APPROVE (the deadlock)."""
        rc, out, err = self._accept(BUG, WITH_NEW, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        self.assertIn("a second seat is owed (only the qa seat has approved)",
                      " ".join(out.split()))
        self.assertEqual("In Progress", _status(self.root, BUG))
        rc, out, err = self._engineering(APPROVE)
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"{BUG}: APPROVE recorded, round 2", out)
        self.assertEqual("", critic.second_seat_owed(self.root, BUG))
        self.assertEqual("Fixed", _status(self.root, BUG))

    def test_a_new_reject_beside_a_passed_one_binds_the_next_round_to_its_reviewer(self) -> None:
        """A qa REJECT holding only `[pre-existing]` findings, then an engineering `[new]` REJECT
        sharing its round: round 2 re-checks the engineering findings, so only the engineering
        reviewer records it. MUTANT: a passed REJECT still counting as a rejector."""
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertEqual(1, rc, out + err)
        rc, out, err = self._engineering(WITH_NEW)
        self.assertEqual(1, rc, out + err)
        self.assertIn("the engineering seat's REJECT stands", critic.second_seat_owed(self.root, BUG))
        said = critic.round_refusal(self.root, BUG, "qa-seat (qa)", "APPROVE")
        self.assertIn(f"must be recorded by {ENGINEER}, not qa-seat (qa)", said or "")
        rc, out, err = self._accept(BUG, PRE_ONLY, "--author", "bug-builder")
        self.assertNotEqual(0, rc, out + err)
        self.assertIn(f"must be recorded by {ENGINEER}", " ".join((out + err).split()))
        self.assertIsNone(critic.round_refusal(self.root, BUG, ENGINEER, "APPROVE"))
        self.assertEqual("In Progress", _status(self.root, BUG))

    def test_a_carried_pre_existing_reject_passes_no_seat(self) -> None:
        """Carried at the review cap, a REJECT holding only `[pre-existing]` findings still
        stands for its seat; below the cap the same REJECT passes it. MUTANT: the carry guard
        in `seat_passed` replaced with True."""
        for cap, carried in ((1, True), (2, False)):
            with self.subTest(cap=cap):
                transcripts = self.root / "transcripts"
                transcripts.mkdir(exist_ok=True)
                with unittest.mock.patch.dict(os.environ,
                                              {run_state.TRANSCRIPTS_ENV: str(transcripts)}):
                    _write(self.root, "sdlc-studio/.config.yaml",
                           f"risk:\n  components:\n    src/: high\nreview:\n  max_rounds: {cap}\n")
                    run_state.open_run(self.root, batch=[BUG], goal="g")
                    done = self._record(PRE_ONLY)
                    self.assertEqual(0, done.returncode, done.stderr)
                    self.assertEqual(carried, critic.carried_by(self.root, BUG) is not None)
                    row = critic.delivery_rounds(self.root, BUG)[-1]
                    self.assertEqual(not carried, critic.seat_passed(self.root, BUG, row))
                    owed = critic.second_seat_owed(self.root, BUG)
                    self.assertEqual(carried, "the qa seat's REJECT stands" in owed, owed)
            self.tearDown()
            self.setUp()


def test_a_carry_failed_cap_reject_moves_the_unit_by_no_route() -> None:
    """AC1, AC3: the pytest-addressable entry; it drives every exit route after a `CarryFailed`
    cap REJECT: lane accept, `transition.py set Fixed` and `critic.coverage_state`."""
    case = CarriedAtCapTests("test_a_carry_failed_cap_reject_moves_the_unit_by_no_route")
    case.setUp()
    try:
        case.test_a_carry_failed_cap_reject_moves_the_unit_by_no_route()
    finally:
        case.tearDown()


def test_carry_failed_cap_reject_does_not_move_the_unit() -> None:
    """AC1, AC2: the pytest-addressable entry the criteria name; it runs the unittest case that
    drives `sprint lane accept` after a `CarryFailed` cap REJECT."""
    case = CarriedAtCapTests("test_carry_failed_cap_reject_leaves_the_unit_in_progress")
    case.setUp()
    try:
        case.test_carry_failed_cap_reject_leaves_the_unit_in_progress()
    finally:
        case.tearDown()


if __name__ == "__main__":
    unittest.main()
