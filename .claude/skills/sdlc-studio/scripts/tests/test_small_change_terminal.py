"""A unit that took the small-change path reaches a delivered terminal only reviewed and still
fitting the path, and `close_owed` excuses it only then. Each test drives the shipped CLIs in a
real git fixture, with a positive control beside each refusal."""
from __future__ import annotations

import contextlib
import io
import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
from brief_text import AFFECTS  # noqa: E402 - a diff line names no path

# test-census-subject: .claude/skills/sdlc-studio/scripts/transition.py
SCRIPTS = Path(__file__).resolve().parent.parent

_BUG = ("# BG0001: a small fix\n\n> **Status:** Open\n> **Severity:** Low\n"
        "> **Affects:** src/app.py\n\n## Summary\n\nsmall\n\n## Acceptance Criteria\n\n"
        "- **AC1:** the app says fixed\n  - **Verify:** grep -q fixed src/app.py\n")


class _Fixture(unittest.TestCase):
    """BG0001 taken down the path, its fix committed and its criterion run green."""

    author = "builder (engineering)"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = gitutil.committed_repo(tmp.name, {"src/app.py": "broken\n",
                                                      "src/other.py": "x = 1\n"})
        bugs = self.root / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        self.bug = bugs / "BG0001-a-small-fix.md"
        self.bug.write_text(_BUG, encoding="utf-8")
        self._commit("a bug is filed")
        self._run("small_change.py", "start", "--unit", "BG0001")
        (self.root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
        self._commit("fix it")
        self._verify()

    def _verify(self, uid: str = "BG0001") -> None:
        proc = self._run("verify_ac.py", "run", "--id", uid)
        self.assertEqual(0, proc.returncode, self._out(proc))

    def _commit(self, message: str) -> None:
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", message], self.root)

    def _run(self, script: str, *args: str) -> subprocess.CompletedProcess:
        argv = (["--root", str(self.root), *args] if script in ("close_owed.py", "status.py")
                else [*args, "--root", str(self.root)])
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *argv],
                              capture_output=True, text=True, check=False, timeout=300)

    def _cut_brief(self, reviewer: str) -> subprocess.CompletedProcess:
        """The shipped brief at the reviewer's seat: its note is the code a verdict judged."""
        seat = next((s for s in ("product", "engineering") if s in reviewer), "qa")
        proc = self._run("critic.py", "brief", "--unit", "BG0001", "--seat", seat)
        self.assertEqual(0, proc.returncode, self._out(proc))
        return proc

    def _verdict(self, verdict: str, reviewer: str, author: str, tier: str) -> None:
        self._cut_brief(reviewer)
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import critic; "
                "critic.record_verdict(sys.argv[2], 'BG0001', sys.argv[3], reviewer=sys.argv[4], "
                "author=sys.argv[5], tier=sys.argv[6])")
        subprocess.run([sys.executable, "-B", "-c", code, str(SCRIPTS), str(self.root), verdict,
                        reviewer, author, tier], check=True, capture_output=True, timeout=120)

    def _set(self, status: str = "Fixed") -> subprocess.CompletedProcess:
        return self._run("transition.py", "set", "BG0001", status)

    def _field(self, name: str) -> str:
        for line in self.bug.read_text(encoding="utf-8").splitlines():
            if line.startswith(f"> **{name}:**"):
                return line.split(":**")[1].strip()
        return ""

    def _status(self) -> str:
        return self._field("Status")

    def _full_band(self) -> None:
        """Every unit's risk band tiers `full`: the thresholds put even a small fix in `medium`."""
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "routing:\n  thresholds:\n    tiny: 0\n    small: 0\n    medium: 100\n",
            encoding="utf-8")

    def _out(self, proc: subprocess.CompletedProcess) -> str:
        return proc.stdout + proc.stderr


class SmallChangeTerminalTests(_Fixture):

    def _base(self) -> str:
        return self._field("Small-change")

    def test_an_unreviewed_small_change_is_refused_its_terminal_status(self) -> None:
        """AC1. MUTANT: the transition keeps today's rule, refusing only an unanswered REJECT, so
        a small change nobody reviewed reaches Fixed. Controls: an independent approval lets the
        same unit through; a bug without the field and a Won't Fix close need no review."""
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("critic.py brief", self._out(proc))
        self.assertEqual("In Progress", self._status())
        plain = self.root / "sdlc-studio" / "bugs" / "BG0002-plain.md"
        plain.write_text(_BUG.replace("BG0001", "BG0002").replace("Open", "In Progress"),
                         encoding="utf-8")
        proc = self._run("transition.py", "set", "BG0002", "Fixed")
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._set("Won't Fix")
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertEqual("Won't Fix", self._status())

    def test_an_independent_approval_lets_it_through(self) -> None:
        """The positive control of the refusals: reviewed by another seat at the derived depth,
        the same unit reaches Fixed."""
        self._verdict("APPROVE", "qa", "dev", "light")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertEqual("Fixed", self._status())

    def test_an_approval_that_does_not_cover_the_unit_is_refused(self) -> None:
        """AC2. MUTANTS: the gate asks `critic.coverage_state`, which discounts a self-review but
        not a shallow tier, so the light APPROVE passes; or it counts any APPROVE row. Each arm is
        asserted, then a full-depth independent APPROVE passes."""
        self._verdict("APPROVE", "dev", "dev", "light")
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("self-review", self._out(proc))
        self.assertEqual("In Progress", self._status())
        self._full_band()
        self._verdict("APPROVE", "qa", "dev", "light")
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("risk band demands", self._out(proc))
        self.assertEqual("In Progress", self._status())
        self._verdict("APPROVE", "qa", "dev", "full")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_change_that_no_longer_qualifies_is_refused_its_terminal_status(self) -> None:
        """AC3. MUTANT: the transition reads the review only, so a change that grew past the
        path's limits reaches Fixed. Also refused: a base that cannot be read, and an empty field.
        Control: with the growth reverted, the same unit reaches Fixed."""
        self._verdict("APPROVE", "qa", "dev", "light")
        self._commit("the review is recorded")
        (self.root / "src" / "other.py").write_text("x = 2\n", encoding="utf-8")
        self._commit("a second production file")
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("src/other.py", self._out(proc))
        self.assertIn("sprint plan", self._out(proc))
        self.assertEqual("In Progress", self._status())
        gitutil.git(["revert", "--no-edit", "HEAD"], self.root)
        field = next(ln for ln in self.bug.read_text(encoding="utf-8").splitlines()
                     if ln.startswith("> **Small-change:**"))
        original = self.bug.read_text(encoding="utf-8")
        for broken in ("> **Small-change:** deadbeef00000000", "> **Small-change:**"):
            self.bug.write_text(original.replace(field, broken), encoding="utf-8")
            proc = self._set()
            self.assertEqual(1, proc.returncode, broken + self._out(proc))
            self.assertEqual("In Progress", self._status())
        self.bug.write_text(original, encoding="utf-8")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_reviewed_small_change_owes_no_sprint_close(self) -> None:
        """AC4. MUTANT: close_owed ignores the field, so the fix is owed a retro forever."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(0, self._set().returncode)
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))
        status = self._run("status.py", "hint")
        self.assertNotIn("close is owed", self._out(status))

    def _epic(self, *children: str) -> None:
        """EP0100, Done, whose Story Breakdown names `children`."""
        path = self.root / "sdlc-studio" / "epics" / "EP0100-an-epic.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text("# EP0100: an epic\n\n> **Status:** Done\n\n## Story Breakdown\n\n"
                        + "".join(f"- [x] {c}: a child\n" for c in children), encoding="utf-8")

    def _child(self, uid: str, status: str, field: str = "") -> None:
        text = _BUG.replace("BG0001", uid).replace("> **Status:** Open", f"> **Status:** {status}")
        self.assertIn(status, text)
        if field:
            text = text.replace("> **Severity:**", f"> **Small-change:** {field}\n> **Severity:**")
        (self.root / "sdlc-studio" / "bugs" / f"{uid}-x.md").write_text(text, encoding="utf-8")

    def _owed(self) -> list[str]:
        proc = self._run("close_owed.py", "detect", "--format", "json")
        return sorted(cid for cid, _type in json.loads(proc.stdout)["owed"])

    def test_an_epic_closed_by_a_small_change_owes_no_close(self) -> None:
        """BG2133 AC1 to AC3, by the bug's own steps: the epic's last open child closes on the
        path. Beside it a child the baseline forgives and one ruled out owe nothing either.
        MUTANTS: the epic is owed; any child on the path excuses the epic, whatever the others
        owe; a child still open, or on the path and unreviewed, is passed over. An epic none of
        whose children took the path is judged by the same rule (BG2199)."""
        self._child("BG0002", "Fixed")
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._child("BG0003", "Won't Fix")
        self._epic("BG0001")
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(["EP0100"], self._owed(), "its only child is approved and still open")
        self.assertEqual(0, self._set().returncode)
        self.assertEqual([], self._owed())
        self._epic("BG0001", "BG0002", "BG0003")
        self.assertEqual([], self._owed())
        self._child("BG0004", "In Progress")
        self._epic("BG0001", "BG0004")
        self.assertEqual(["EP0100"], self._owed())
        self._child("BG0004", "Fixed", self._base())
        self.assertEqual(["BG0004", "EP0100"], self._owed())
        (self.root / "sdlc-studio" / "bugs" / "BG0004-x.md").unlink()
        self._epic("BG0002", "BG0003")
        self.assertEqual([], self._owed())

    def test_a_reopened_child_leaves_its_epic_owed_whatever_accounted_for_it(self) -> None:
        """BG2133 AC2. Beside a child the path excuses, one a retro covers and one the baseline
        forgives leave the epic excused while they are delivered, and owed once either is open
        again. MUTANTS: a covered or a forgiven child is not asked whether it is open; a covered
        one is not counted as accounted for. A CR that names the epic holds nothing, whatever its
        status (BG2197). MUTANT: it is asked for a close."""
        self._child("BG0002", "Fixed")
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        retro = self.root / "sdlc-studio" / "retros" / "RETRO0001-a-run.md"
        retro.parent.mkdir()
        retro.write_text("# RETRO0001: a run\n\n> **Date:** 2026-01-01\n> **Batch:** BG0005\n",
                         encoding="utf-8")
        self._child("BG0005", "Fixed")
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(0, self._set().returncode)
        self._epic("BG0001", "BG0002", "BG0005")
        self.assertEqual([], self._owed())
        for child in ("BG0002", "BG0005"):
            for status in ("Open", "In Progress"):
                with self.subTest(child=child, status=status):
                    self._child(child, status)
                    self.assertEqual(["EP0100"], self._owed())
            self._child(child, "Fixed")
        self.assertEqual([], self._owed())
        request = self.root / "sdlc-studio" / "change-requests" / "CR0001-x.md"
        request.parent.mkdir()
        for status in ("Rejected", "Complete", "Proposed"):
            with self.subTest(request=status):
                request.write_text(f"# CR0001: x\n\n> **Status:** {status}\n> **Epic:** EP0100\n",
                                   encoding="utf-8")
                self.assertEqual([], self._owed())

    def test_a_runless_fix_off_the_path_still_owes_a_close(self) -> None:
        """AC5. MUTANT: close_owed excuses every unit no run held, forgiving the skipped close it
        exists to detect. Also owed: a unit carrying the field that was forced closed unreviewed,
        and one that no longer qualifies, since the field alone accounts for nothing."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        plain = self.root / "sdlc-studio" / "bugs" / "BG0002-plain.md"
        plain.write_text(_BUG.replace("BG0001", "BG0002").replace("Open", "In Progress"),
                         encoding="utf-8")
        self.assertEqual(0, self._run("transition.py", "set", "BG0002", "Fixed").returncode)
        proc = self._run("close_owed.py", "detect")
        self.assertNotEqual(0, proc.returncode, self._out(proc))
        self.assertIn("BG0002", self._out(proc))
        self.assertNotIn("BG0001", self._out(proc))
        self.assertIn("close is owed", self._out(self._run("status.py", "hint")))
        forced = self._run("transition.py", "set", "BG0001", "Fixed", "--force")
        self.assertEqual(0, forced.returncode, self._out(forced))
        proc = self._run("close_owed.py", "detect")
        self.assertIn("BG0001", self._out(proc))

    def test_a_closed_small_change_stays_accounted_after_unrelated_work(self) -> None:
        """A closed fix is judged by what the transition enforced at its close: a later
        unrelated production commit must not make it owe a sprint close. MUTANT: the
        after-the-fact reader keeps the outgrew-declaration reason. Control: a closed unit
        with no review stays owed after the same commit."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(0, self._set().returncode)
        self._commit("close and record the review")
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))
        (self.root / "src" / "other.py").write_text("x = 3\n", encoding="utf-8")
        self._commit("unrelated production work")
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))
        # control: an unreviewed closed unit is still owed after that commit
        plain = self.root / "sdlc-studio" / "bugs" / "BG0002-forced.md"
        plain.write_text(_BUG.replace("BG0001", "BG0002").replace("Open", "In Progress")
                         .replace("> **Severity:** Low\n",
                                  f"> **Severity:** Low\n> **Small-change:** {self._base()}\n"),
                         encoding="utf-8")
        forced = self._run("transition.py", "set", "BG0002", "Fixed", "--force")
        self.assertEqual(0, forced.returncode, self._out(forced))
        proc = self._run("close_owed.py", "detect")
        self.assertNotEqual(0, proc.returncode, self._out(proc))
        self.assertIn("BG0002", self._out(proc))

    def _open_run(self, batch: list[str]) -> None:
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps({"schema": 1, "run_id": "RUN-A", "outcome": "running",
                                     "started_at": "2026-10-01T08:00:00Z", "batch": batch,
                                     "base_ref": self._base()}), encoding="utf-8")

    def _outgrow(self) -> None:
        (self.root / "src" / "other.py").write_text("x = 9\n", encoding="utf-8")
        self._commit("unrelated production work")

    def test_a_fixed_unit_moves_on_after_unrelated_commits(self) -> None:
        """A unit already at a delivered terminal moves to Verified or Closed without --force
        after an unrelated production commit. MUTANT: the move is judged as a first close.
        Control: an unreviewed unit forced to Fixed is still refused Verified."""
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(0, self._set().returncode)
        self._commit("close and record the review")
        self._outgrow()
        proc = self._set("Verified")
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertEqual("Verified", self._status())
        proc = self._set("Closed")
        self.assertEqual(0, proc.returncode, self._out(proc))
        forced = self.root / "sdlc-studio" / "bugs" / "BG0002-forced.md"
        forced.write_text(_BUG.replace("BG0001", "BG0002").replace("Open", "Fixed")
                          .replace("> **Severity:** Low\n",
                                   f"> **Severity:** Low\n> **Small-change:** {self._base()}\n"),
                          encoding="utf-8")
        proc = self._run("transition.py", "set", "BG0002", "Verified")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("critic.py brief", self._out(proc))

    def test_a_unit_delivered_through_a_run_moves_on_after_the_run_closes(self) -> None:
        """It outgrew the path, a run held it to Fixed and ended: Verified and Closed ask for the
        review only. MUTANT: the move is held to the path's limits. Control: the same unit forced
        to Fixed with no review is refused Verified."""
        self._outgrow()
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "> **Affects:** src/app.py", "> **Affects:** src/app.py, src/other.py"),
            encoding="utf-8")
        self._open_run(["BG0001"])
        self._verdict("APPROVE", "qa", "dev", "full")
        self.assertEqual(0, self._set().returncode)
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.write_text(state.read_text(encoding="utf-8").replace('"running"', '"goal-reached"'),
                         encoding="utf-8")
        for status in ("Verified", "Closed"):
            proc = self._set(status)
            self.assertEqual(0, proc.returncode, self._out(proc))
            self.assertEqual(status, self._status())
        forced = self.root / "sdlc-studio" / "bugs" / "BG0002-forced.md"
        forced.write_text(_BUG.replace("BG0001", "BG0002").replace("Open", "In Progress")
                          .replace("> **Severity:** Low\n",
                                   f"> **Severity:** Low\n> **Small-change:** {self._base()}\n"),
                          encoding="utf-8")
        proc = self._run("transition.py", "set", "BG0002", "Fixed", "--force")
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._run("transition.py", "set", "BG0002", "Verified")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("critic.py brief", self._out(proc))

    def test_a_unit_an_open_run_holds_closes_as_ordinary_work(self) -> None:
        """The refusal's remedy works: a unit that outgrew the path, once an open run holds it,
        is not held to the small-change gate. MUTANT: the gate ignores the run. Control: the same
        unit with no run is refused, and the refusal says an open run's unit closes as ordinary."""
        self._outgrow()
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("open run holds is closed as ordinary work", self._out(proc))
        self._open_run(["BG0001"])
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertEqual("Fixed", self._status())

    def test_an_unreadable_run_record_holds_no_unit(self) -> None:
        """BG2154. MUTANT: a run record that cannot be read answers yes, so a unit that outgrew the
        path closes as ordinary work. Control: the same record, readable, does let it close."""
        transition = loader.load_script("transition")
        self._outgrow()
        self._open_run(["BG0001"])
        self.assertIs(True, transition._open_run_holds(self.root, "BG0001"))
        record = self.root / "sdlc-studio" / ".local" / "run-state.json"
        kept = record.read_text(encoding="utf-8")
        record.write_text("{not json", encoding="utf-8")
        self.assertIs(False, transition._open_run_holds(self.root, "BG0001"))
        proc = self._set()
        self.assertNotEqual(0, proc.returncode, self._out(proc))
        self.assertNotEqual("Fixed", self._status())
        record.write_text(kept, encoding="utf-8")
        self.assertEqual(0, self._set().returncode)

    def test_a_review_that_cannot_be_read_is_a_refusal(self) -> None:
        """BG2154. MUTANTS: a review, or a second seat's, that cannot be read counts as given.
        Control: the same unit, read, has nothing against it."""
        transition = loader.load_script("transition")
        import conformance
        self._verdict("APPROVE", "qa", "dev", "light")
        text = self.bug.read_text(encoding="utf-8")
        self.assertEqual([], transition.small_change_standing(self.root, "BG0001", text))
        for owner, name, said in ((conformance, "critiqued_unmet", "review could not be read (torn)"),
                                  (transition, "_small_change_seat_owed", "could not be read (torn)")):
            with self.subTest(name), unittest.mock.patch.object(owner, name, side_effect=OSError("torn")):
                reasons = transition.small_change_standing(self.root, "BG0001", text)
                self.assertEqual(1, len(reasons), reasons)
                self.assertIn(said, reasons[0])

    def test_a_story_is_held_to_the_gate_too(self) -> None:
        """MUTANT: the gate narrowed to bugs. A story at the path is refused Done unreviewed."""
        stories = self.root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        (stories / "US0001-a-fix.md").write_text(
            "# US0001: a fix\n\n> **Status:** In Progress\n"
            f"> **Small-change:** {self._base()}\n> **Affects:** src/app.py\n\n"
            "## Acceptance Criteria\n\n- **AC1:** fixed\n  - **Verify:** grep -q fixed "
            "src/app.py\n", encoding="utf-8")
        proc = self._run("transition.py", "set", "US0001", "Done")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("critic.py brief --unit US0001", self._out(proc))

    def test_a_run_holding_other_work_does_not_refuse_this_unit(self) -> None:
        """The run arms of the predicate are skipped at the transition. MUTANT: they are kept, so
        a run holding another unit that declares the same file refuses this one. Control: the
        unit is refused without a review in the same state."""
        other = self.root / "sdlc-studio" / "bugs" / "BG0002-other.md"
        other.write_text(_BUG.replace("BG0001", "BG0002"), encoding="utf-8")
        self._commit("another bug declares the same file")
        self._open_run(["BG0002"])
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("critic.py brief", self._out(proc))
        self._verdict("APPROVE", "qa", "dev", "light")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_base_off_the_line_of_history_is_refused(self) -> None:
        """A recorded commit that is not an ancestor of HEAD is refused naming that, though the
        diff against it reads. MUTANT: the ancestor check is dropped."""
        self._verdict("APPROVE", "qa", "dev", "light")
        self._commit("the review is recorded")
        gitutil.git(["checkout", "-q", "--detach", self._base()], self.root)
        (self.root / "side.txt").write_text("side\n", encoding="utf-8")
        self._commit("a side commit")
        side = gitutil.git(["rev-parse", "HEAD"], self.root).stdout.decode().strip()
        gitutil.git(["checkout", "-q", "-"], self.root)
        original = self.bug.read_text(encoding="utf-8")
        self.bug.write_text(original.replace(self._base(), side), encoding="utf-8")
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("not an ancestor", self._out(proc))
        self.bug.write_text(original, encoding="utf-8")
        self.assertEqual(0, self._set().returncode)


class ApprovedCodeTests(_Fixture):
    """The move to a delivered terminal stands on the code the approving reviewer read and on a
    recorded green run over it."""

    APP, SPARE, TEST = "src/app.py", "tests/test_app.py", "tests/new dir/test_\u00e9_[x].py"

    def setUp(self) -> None:
        super().setUp()
        for rel in (self.SPARE, self.TEST):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.root / rel).write_text("a test\n", encoding="utf-8")
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "> **Affects:** src/app.py", "> **Affects:** src/app.py, tests/"), encoding="utf-8")
        self._commit("test: the app")
        self._verify()

    def _approve(self) -> None:
        self._verdict("APPROVE", "qa", "dev", "light")

    def _write(self, rel: str, text: str) -> None:
        (self.root / rel).write_text(text, encoding="utf-8")

    def _git(self, *args: str) -> None:
        gitutil.git(list(args), self.root)

    def _refused(self, *needles: str) -> str:
        proc = self._run("transition.py", "set", "BG0001", "Fixed")
        said = self._out(proc)
        self.assertEqual(1, proc.returncode, said)
        self.assertEqual("In Progress", self._status())
        for needle in needles:
            self.assertIn(needle, said)
        return said

    def _closes(self) -> None:
        proc = self._run("transition.py", "set", "BG0001", "Fixed", "--dry-run")
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_every_way_a_declared_file_moves_after_approval_is_refused(self) -> None:
        """AC1. Each way leaves the criterion green, so only the approval stands in the way.
        MUTANTS: the working tree alone compared (a staged or a committed change restored on
        disk passes); HEAD alone compared; the recorded files alone compared, so a new file in a
        declared directory passes. Control after each: the approved content back closes."""
        self._approve()
        self._commit("the review is recorded")
        self._closes()
        after = gitutil.git(["rev-parse", "HEAD"], self.root).stdout.decode().strip()
        app, moved = self.root / self.APP, "fixed, then moved\n"

        def restored_on_disk() -> None:
            self._write(self.APP, "fixed\n")

        def committed() -> None:
            self._write(self.APP, moved)
            self._commit("fix(BG0001): again")

        def staged() -> None:
            self._write(self.APP, moved)
            self._git("add", self.APP)

        ways = {
            "committed": (committed, self.APP),
            "committed, the old content on disk": (
                lambda: (committed(), restored_on_disk()), self.APP),
            "edited": (lambda: self._write(self.APP, moved), self.APP),
            "staged": (staged, self.APP),
            "staged, the old content on disk": (
                lambda: (staged(), restored_on_disk()), self.APP),
            "deleted": ((self.root / self.SPARE).unlink, self.SPARE),
            "deleted and committed": (
                lambda: ((self.root / self.SPARE).unlink(), self._commit("chore: drop")),
                self.SPARE),
            "an odd name edited": (lambda: self._write(self.TEST, "other\n"), self.TEST),
            "untracked in a declared directory": (
                lambda: self._write("tests/test_more.py", "more\n"), "tests/test_more.py"),
        }
        for way, (move, named) in ways.items():
            with self.subTest(way=way):
                move()
                self._refused("did not read the code", named)
                self._git("reset", "-q", "--hard", after)
                self._git("clean", "-fdq", "tests")
                self.assertEqual("fixed\n", app.read_text(encoding="utf-8"))
                self._closes()

    def test_a_file_changed_after_approval_is_named(self) -> None:
        """AC2, by the bug's own steps: approved, then broken again and committed. MUTANT: the
        refusal names no file. Control: a second approval of the code as it stands closes it."""
        self._approve()
        self._write(self.APP, "fixed but not as approved\n")
        self._commit("broken again")
        said = self._refused("would close on: src/app.py changed since the approval",
                             "critic.py brief")
        self.assertNotIn(self.SPARE, said)
        self._verify()
        self._approve()
        self.assertEqual(0, self._set().returncode)
        self.assertEqual("Fixed", self._status())

    def test_an_edit_between_the_brief_and_the_record_is_refused(self) -> None:
        """The code judged is the code briefed. MUTANT: the row holds the files as they stand
        when the verdict is recorded, so an edit made while the reviewer read passes."""
        brief = self._brief()
        self._write(self.APP, "fixed while the reviewer read\n")
        self._verify()
        self._record(brief)
        self._refused("did not read the code", self.APP)
        self._write(self.APP, "fixed\n")
        self._verify()
        self.assertEqual(0, self._set().returncode)

    def _brief(self) -> list[str]:
        proc = self._cut_brief("qa")
        line = next(ln for ln in proc.stderr.splitlines() if "record the verdict with:" in ln)
        return shlex.split(line.split("critic.py", 1)[1])

    def _record(self, argv: list[str], more: str = "") -> None:
        path = Path(argv[argv.index("--from-verdict") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"VERDICT: APPROVE\nISSUES: none\nBLOCKING: none\n{more}", encoding="utf-8")
        proc = self._run("critic.py", *argv)
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_an_approval_with_no_record_of_its_code_is_refused(self) -> None:
        """A row written before the code was kept says how to clear it. MUTANT: a row with no
        record passes."""
        self._approve()
        ledger = self.root / "sdlc-studio" / "reviews" / "critic-verdicts.md"
        ledger.write_text(re.sub(r"code:\S+", "", ledger.read_text(encoding="utf-8")),
                          encoding="utf-8")
        self._refused("holds no record of the code it judged", "critic.py brief --unit BG0001")
        self._approve()
        self._closes()

    def _transcribe(self) -> None:
        proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", "APPROVE",
                         "--reviewer", "sam (qa)", "--author", "dev", "--tier", "full")
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_brief_cut_before_the_start_records_no_code(self) -> None:
        """AC1, by the reviewer's steps: briefed before the unit took the path, then edited,
        started and recorded from the issued file. MUTANT: a note holding no code falls back to
        the files as they stand at the record. Control: a brief cut again closes it."""
        base = self._field("Small-change")
        text = self.bug.read_text(encoding="utf-8")
        self.bug.write_text(text.replace(f"> **Small-change:** {base}\n", ""), encoding="utf-8")
        brief = self._brief()
        self._write(self.APP, "fixed, unread\n")
        self._commit("fix(BG0001): an edit nobody read")
        proc = self._run("small_change.py", "start", "--unit", "BG0001", "--base", base)
        self.assertEqual(0, proc.returncode, self._out(proc))
        self._verify()
        self._record(brief)
        self._refused("holds no record of the code it judged",
                      "one cut before the start must be cut again", "critic.py brief --unit BG0001")
        self._record(self._brief(), "RULINGS: read again\n")
        self._closes()

    def test_a_transcribed_verdict_is_held_to_the_brief_cut_for_its_seat(self) -> None:
        """AC1, a verdict recorded with no `--brief`. MUTANTS: the files as they stand are taken
        as read, with a brief here or with none; another seat's later brief answers. Control: a
        brief cut over the files as they stand closes it."""
        self._transcribe()
        self._refused("holds no record of the code it judged")
        self._cut_brief("qa")
        self._write(self.APP, "fixed while the reviewer read\n")
        self._verify()
        self._cut_brief("product")
        self._transcribe()
        self._refused("did not read the code", self.APP)
        self._cut_brief("qa")
        self._transcribe()
        self._closes()

    def _mode_unit(self) -> Path:
        """BG0001 declares an executable script its criterion runs, committed as 100755."""
        tool = self.root / "src" / "run"
        tool.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        tool.chmod(0o755)
        self._write(self.APP, "broken\n")
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "> **Affects:** src/app.py, tests/", "> **Affects:** src/run").replace(
            "grep -q fixed src/app.py", "shell ./src/run"), encoding="utf-8")
        self._commit("fix(BG0001): a script")
        self._verify()
        self._approve()
        self._commit("the review is recorded")
        self._closes()
        return tool

    def test_a_file_mode_changed_after_approval_is_refused(self) -> None:
        """AC1, by the reviewer's steps: the mode alone is committed, edited or staged. MUTANTS:
        the approval, or the green run, compares content only. Control after each: the approved
        mode back closes."""
        tool = self._mode_unit()
        after = gitutil.git(["rev-parse", "HEAD"], self.root).stdout.decode().strip()

        def committed() -> None:
            tool.chmod(0o644)
            self._commit("fix(BG0001): the mode")

        ways = {"committed": committed, "edited": lambda: tool.chmod(0o644),
                "staged, the old mode on disk":
                    lambda: self._git("update-index", "--chmod=-x", "src/run")}
        for way, move in ways.items():
            with self.subTest(way=way):
                move()
                self._refused("did not read the code", "src/run")
                self._git("reset", "-q", "--hard", after)
                self.assertTrue(tool.stat().st_mode & 0o100)
                self._closes()
        # a fresh approval of the new mode does not stand in for a green run over it
        tool.chmod(0o644)
        self._approve()
        said = self._refused("green run was over other code", "src/run")
        self.assertNotIn("did not read", said)

    def test_an_untrusted_file_mode_is_the_index_s(self) -> None:
        """Under `core.fileMode` false git ignores the disk's mode, so the check does too, and a
        mode changed in the index is still refused. MUTANT: the setting is not read."""
        tool = self._mode_unit()
        self._git("config", "core.fileMode", "false")
        tool.chmod(0o644)
        self._closes()
        self._git("update-index", "--chmod=-x", "src/run")
        self._refused("did not read the code", "src/run")

    def test_a_record_kept_without_modes_is_refused_with_its_remedy(self) -> None:
        """An approval or a green run written before modes were kept cannot say whether one
        changed. MUTANT: it is read as a change to every file. Control: the kept record closes."""
        self._approve()
        self._closes()
        ledger = self.root / "sdlc-studio" / "reviews" / "critic-verdicts.md"
        report = self.root / "sdlc-studio" / ".local" / "verify-report.json"
        for path, says in ((ledger, "recorded without the file modes"),
                           (report, "does not say what code, file modes included")):
            kept = path.read_text(encoding="utf-8")
            self.assertIn(".100644", kept)
            path.write_text(kept.replace(".100644", ""), encoding="utf-8")
            said = self._refused(says)
            self.assertNotIn("did not read", said)
            self.assertNotIn("over other code", said)
            path.write_text(kept, encoding="utf-8")
            self._closes()

    def test_no_recorded_green_run_is_refused(self) -> None:
        """AC3. Refused with no run, with a run over other code, and with a red one. MUTANTS:
        only a recorded red refuses, as for an ordinary bug; the run's own code is not read."""
        self._approve()
        report = self.root / "sdlc-studio" / ".local" / "verify-report.json"
        kept = report.read_text(encoding="utf-8")
        self._closes()
        report.unlink()
        self._refused("no recorded green run", "verify_ac.py run --id BG0001")
        report.write_text(kept.replace(self.bug.stem, "BG0009-another"), encoding="utf-8")
        self._refused("no recorded green run", "not in the verify-report")
        report.write_text(kept.replace('"passed": [\n        "AC1"\n      ]', '"passed": []'),
                          encoding="utf-8")
        self._refused("no recorded green run of AC1")
        report.write_text(kept, encoding="utf-8")
        self._write(self.APP, "fixed another way\n")
        self._approve()
        self._refused("green run was over other code", self.APP)
        self._verify()
        self._closes()
        self._write(self.APP, "broken\n")
        self._run("verify_ac.py", "run", "--id", "BG0001")
        self._approve()
        self._refused("AC verification is red")

    def test_an_unchanged_approved_fix_closes_and_stays_accounted(self) -> None:
        """AC4. Approved before its commit, then committed as it was read, it closes; later work
        on the same file leaves it accounted, and free to move on. MUTANTS: commits compared
        rather than content; the reader of closed units keeps the code reason."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._write(self.APP, "fixed better\n")
        self._verify()
        self._approve()
        self._closes()
        self._commit("fix: as it was approved")
        self.assertEqual(0, self._set().returncode)
        self.assertEqual("Fixed", self._status())
        self._commit("close it")
        self._write(self.APP, "later work\n")
        self._commit("feat: later work on the same file")
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._set("Verified")
        self.assertEqual(0, proc.returncode, self._out(proc))


class ApprovedCriteriaTests(_Fixture):
    """The move to a delivered terminal stands on the criteria the approving reviewer read."""

    _refused, _closes = ApprovedCodeTests._refused, ApprovedCodeTests._closes
    MOVED = "did not read the criteria it would close on"

    def _approve(self) -> None:
        self._verdict("APPROVE", "qa", "dev", "light")

    def _page(self, old: str = "", new: str = "") -> str:
        text = self.bug.read_text(encoding="utf-8")
        if old:
            self.assertIn(old, text)
            self.bug.write_text(text.replace(old, new, 1), encoding="utf-8")
        return text

    def _ledger(self, pattern: str, new: str) -> None:
        ledger = self.root / "sdlc-studio" / "reviews" / "critic-verdicts.md"
        text = ledger.read_text(encoding="utf-8")
        self.assertRegex(text, pattern)
        ledger.write_text(re.sub(pattern, new, text), encoding="utf-8")

    def test_a_criterion_weakened_after_approval_is_refused(self) -> None:
        """By the bug's own steps: approved, then reworded and pointed at a check that passes, and
        run again. MUTANTS: the criteria are not compared; they are compared with nothing kept.
        Controls: the approved wording back closes, and so does a second approval."""
        self._approve()
        approved = self._page("the app says fixed", "the app exists")
        self._page("grep -q fixed src/app.py", "grep -q . src/app.py")
        self._verify()
        weakened = self._page()
        said = self._refused(self.MOVED, "critic.py brief --unit BG0001")
        self.assertNotIn("did not read the code", said)
        self.bug.write_text(approved, encoding="utf-8")
        self._verify()
        self._closes()
        self.bug.write_text(weakened, encoding="utf-8")
        self._verify()
        self._approve()
        self.assertEqual(0, self._set().returncode)
        self.assertEqual("Fixed", self._status())

    def test_every_way_the_criteria_change_is_refused(self) -> None:
        """Each leaves the run green. MUTANTS: only the title is read, or only the `Verify:`
        line; the first criteria heading alone; a fenced heading ends the section."""
        end = "src/app.py\n"
        self._page(f"grep -q fixed {end}", f"grep -q fixed {end}  - when it starts\n\n```text\n"
                   "## a heading in a fence\n**Verified:** yes\n```\n\nIt never stops.\n\n"
                   "## Notes\n\nnone\n\n## Acceptance Criteria, continued\n\n"
                   "- **AC2:** it ends\n  - **Verify:** grep -q fixed src/app.py\n"
                   "  - when asked\n")
        self._verify()
        self._approve()
        self._closes()
        ways = {
            "the title": ("the app says fixed", "the app is there"),
            "the check": ("grep -q fixed", "grep -q ."),
            "a clause under it": ("  - when it starts\n", ""),
            "a line in a fence": ("**Verified:** yes\n```", "**Verified:** no\n```"),
            "a line after a fenced heading": ("It never stops.", "It stops."),
            "a second criteria section": ("  - when asked\n", ""),
            "a criterion dropped": ("- **AC2:** it ends\n  - **Verify:** grep -q fixed "
                                    "src/app.py\n", ""),
        }
        for way, (old, new) in ways.items():
            with self.subTest(way=way):
                kept = self._page(old, new)
                self._verify()
                self._refused(self.MOVED)
                self.bug.write_text(kept, encoding="utf-8")
                self._verify()
                self._closes()

    def test_what_a_run_and_a_close_write_is_no_change(self) -> None:
        """A run's stamp, its evidence, a tick, a blank line and another section leave the
        criteria as they were read. MUTANTS: any one of them counts as a change."""
        self._page("- **AC1:**", "- [ ] **AC1:**")
        self._verify()
        stamp = next(ln for ln in self._page().splitlines() if "**Verified:**" in ln)
        self._approve()
        for way, (old, new) in {
                "no stamp": (f"{stamp}\n", ""),
                "another stamp": (stamp, "  - **Verified:** no (2020-01-01)"),
                "evidence": (stamp, f"{stamp}\n  - **Evidence:** a run\n    of two lines\n\n"
                                    "    and a third"),
                "a tick": ("- [ ] **AC1:**", "- [x] **AC1:**"),
                "a blank line": ("- [ ] **AC1:**", "\n- [ ] **AC1:**"),
                "another section": ("\nsmall\n", "\nsmall, and told better\n")}.items():
            with self.subTest(way=way):
                kept = self._page(old, new)
                self.assertNotIn(self.MOVED, self._out(
                    self._run("transition.py", "set", "BG0001", "Fixed", "--dry-run")))
                self.bug.write_text(kept, encoding="utf-8")
        self._closes()

    def test_the_digest_reads_what_the_runner_reads(self) -> None:
        """MUTANTS: an artefact with no criteria heading keeps a digest of nothing; a check under
        an `Evidence:` bullet is dropped with the text there, though the runner runs it; a heading
        with a tab ends the section; the indentation is dropped."""
        token = loader.load_script("small_change").criteria_token
        bare = _BUG.replace("## Acceptance Criteria\n\n", "") + "  - at the start\n"
        self.assertNotEqual(token(bare), token(bare.replace("  - at the start\n", "")))
        self.assertEqual(token(bare), token(bare.replace("**Severity:** Low", "**Severity:** High")))
        # a heading the brief and the runner read past ends nothing; where a line is indented counts
        tabbed = _BUG + "\n##\tLimits\n\nIt never stops.\n"
        self.assertNotEqual(token(tabbed), token(tabbed.replace("never stops", "stops")))
        self.assertNotEqual(token(bare), token(bare.replace("  - at", "- at")))
        seen = _BUG.replace("  - **Verify:**", "  - **Evidence:** seen\n    here\n  - **Verify:**")
        self.assertEqual(token(_BUG), token(seen))
        self.assertNotEqual(token(_BUG), token(seen.replace(
            "    here\n", "    - **Verify:** grep -q . src/app.py\n")))

    def test_a_clause_the_brief_showed_is_compared_whatever_the_headings(self) -> None:
        """BG2208, by its own steps: the only criteria heading sits in a code fence, so the runner
        reads no criterion and the brief shows what follows. MUTANTS: what the brief shows is left
        out; a criteria heading in a later fence opens a section; one written with a tab does not.
        Control: the clause put back closes, and a note under a later heading is no criterion."""
        token = loader.load_script("small_change").criteria_token
        self._page("## Acceptance Criteria\n\n", "```text\n## Acceptance Criteria\n```\n\n")
        self._page("- **AC1:**", "- [x] **AC1:**")
        self._page("  - **Verify:** grep -q fixed src/app.py\n", "  - at the start\n")
        self._run("verify_ac.py", "run", "--id", "BG0001")
        self._approve()
        self._closes()
        shown = self._page("  - at the start\n", "")
        self._run("verify_ac.py", "run", "--id", "BG0001")
        self._refused(self.MOVED)
        self.bug.write_text(shown, encoding="utf-8")
        self._run("verify_ac.py", "run", "--id", "BG0001")
        self._closes()
        # a clause beside an `Evidence:` bullet that opens the section, and the heading's own words
        opened = _BUG.replace("- **AC1:**", "  - **Evidence:** seen\n  - under load too\n\n- **AC1:**")
        self.assertNotEqual(token(opened), token(opened.replace("  - under load too\n", "")))
        self.assertNotEqual(token(_BUG), token(_BUG.replace("Criteria\n", "Criteria (none binding)\n")))
        noted = _BUG + "\n## Notes\n\n```\n## Acceptance Criteria\n```\n\na note\n"
        self.assertEqual(token(noted), token(noted.replace("a note", "another")))
        tabbed = _BUG + "\n## Notes\n\nx\n\n##\tAcceptance Criteria, more\n\nIt ends.\n"
        self.assertNotEqual(token(tabbed), token(tabbed.replace("It ends", "It may end")))

    def test_a_run_leaves_a_break_only_unicode_knows_as_it_stands(self) -> None:
        """BG2211, by its own steps. MUTANTS: the break is written as a new line; the stamp goes in
        the middle of the line the check stands on, where nothing reads it, or of the page's last;
        a stamp written over loses the break after it; a page with no newline at its end is given
        one; evidence that goes leaves what stood after a break in it; the rest of the criterion's
        own first line is taken for a bullet. Control: a clause after the
        break taken out is refused."""
        self._page("grep -q fixed src/app.py\n", "grep -q fixed src/app.py\n\nIt ends.\u2028## Not a heading\n\nand on\n")
        # the run below has a stamp to write: the fixture's own is taken off
        self.bug.write_text(re.sub(r"\n *- \*\*Verified:.*", "", self.bug.read_text(encoding="utf-8")),
                            encoding="utf-8")
        self._approve()
        self._run("verify_ac.py", "run", "--id", "BG0001")
        self.assertRegex(self.bug.read_text(encoding="utf-8"),
                         r"- \*\*Verified:\*\* yes \(.*\)\n\nIt ends\.\u2028## Not a heading\n\nand on\n")
        self._closes()
        self._page("\u2028## Not a heading", "")
        self._refused(self.MOVED)
        text = "### AC1: a\n\n- **Verify:** grep a b\u2028more\n"
        verify_ac = loader.load_script("verify_ac")
        for stamp in ("", "- **Verified:** no (2026-01-01)\u2028## end\n"):
            page = text + stamp
            lines = verify_ac.update_verified(verify_ac._lines_as_written(page),
                                              verify_ac.criteria_blocks(page)[0], "yes")
            written = verify_ac._joined(lines)
            self.assertTrue(written.startswith(text + "- **Verified:** yes ("), written)
            self.assertEqual(written.count("\u2028## end\n"), 1 if stamp else 0)
            self.assertEqual(verify_ac.criteria_blocks(written)[0].verified_state, "yes")
        ends = "### AC1: a\n\n- **Verify:** grep a b\u2028more\u2028"
        for page in (ends, ends[:-1]):
            bug = self.root / "sdlc-studio" / "bugs" / "BG0002-b.md"
            bug.write_text(f"# BG0002: b\n\n> **Status:** Open\n\n## Acceptance Criteria\n\n"
                           + page.replace("grep a b", "grep -q fixed src/app.py"), encoding="utf-8")
            self._run("verify_ac.py", "run", "--id", "BG0002")
            once = bug.read_text(encoding="utf-8")
            self._run("verify_ac.py", "run", "--id", "BG0002")
            self.assertEqual(once, bug.read_text(encoding="utf-8"))
            self.assertRegex(once, r"\n- \*\*Verified:\*\* yes \([0-9-]+\)\Z")
        # a heading or a fence mark after the break on the check's own line: still one stamp
        for mark in ("## end", "```"):
            bug.write_text("# BG0002: b\n\n> **Status:** Open\n\n## Acceptance Criteria\n\n"
                           f"### AC1: a\n\n- **Verify:** grep -q fixed src/app.py\u2028{mark}\n",
                           encoding="utf-8")
            for _ in range(2):
                self._run("verify_ac.py", "run", "--id", "BG0002")
                self.assertEqual(bug.read_text(encoding="utf-8").count("**Verified:**"), 1, mark)
        page = ("### AC1: a\n\n- **Verify:** grep a b\n- **Verified:** yes\n"
                "- **Evidence:** seen\u2028## end\u2028and on\n- kept\u2028- **Evidence:** too\n")
        left = verify_ac.drop_evidence(verify_ac._lines_as_written(page),
                                       verify_ac.criteria_blocks(page)[0])
        self.assertEqual(verify_ac._joined(left), page.replace(
            "- **Evidence:** seen\u2028## end\u2028and on\n", ""))
        # the criterion's own first line holds the break, with an evidence bullet after it
        page = ("- **AC1:** the app says fixed\u2028- **Evidence:** seen\n"
                "- **Verify:** grep a b\n- **Verified:** yes\n")
        block = verify_ac.criteria_blocks(page)[0]
        self.assertEqual(page, verify_ac._joined(
            verify_ac.drop_evidence(verify_ac._lines_as_written(page), block)))

    def test_an_approval_with_no_record_of_the_criteria_is_refused(self) -> None:
        """A row written before the criteria were kept. MUTANT: it passes. Control: a second
        approval closes the unit. The record's own token is the last, whatever source it was
        given. MUTANT: the first is read."""
        recorded = loader.load_script("small_change").recorded_criteria
        self.assertEqual("criteria:b", recorded("said criteria:a code:x=y criteria:b"))
        self._approve()
        self._ledger(r" ?criteria:\S+", "")
        self._refused("holds no record of the criteria it judged", "critic.py brief --unit BG0001")
        self._ledger(r" ?code:\S+", "")
        said = self._refused("holds no record of the code it judged")
        self.assertNotIn("of the criteria it judged", said, "one reason for a row holding neither")
        self._approve()
        self._closes()
        # the field named in the body alone is not the field: such a unit keeps no such record
        critic = loader.load_script("critic")
        self.assertNotEqual([], critic._small_change_code(self.root, "BG0001"))
        text = self.bug.read_text(encoding="utf-8")
        self.bug.write_text(re.sub(r"> \*\*Small-change:\*\* .*\n", "", text)
                            + "\nIt says **Small-change:** in passing.\n", encoding="utf-8")
        self.assertEqual([], critic._small_change_code(self.root, "BG0001"))

    def test_criteria_changed_while_the_reviewer_read_are_refused(self) -> None:
        """MUTANT: the row holds the criteria as they stand when the verdict is recorded."""
        self._cut_brief("qa")
        self._page("the app says fixed", "the app is there")
        proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", "APPROVE",
                         "--reviewer", "sam (qa)", "--author", "dev", "--tier", "full")
        self.assertEqual(0, proc.returncode, self._out(proc))
        self._refused(self.MOVED)

    def test_a_unit_with_no_code_to_record_is_held_to_its_criteria(self) -> None:
        """MUTANT: only a unit whose declared files have content keeps its criteria."""
        self._page("> **Affects:** src/app.py", "> **Affects:** sdlc-studio/src.md")
        (self.root / "sdlc-studio" / "src.md").write_text("fixed\n", encoding="utf-8")
        self._page("grep -q fixed src/app.py", "grep -q fixed sdlc-studio/src.md")
        SecondSeatRoundTests._restart_at_head(self)
        self._verify()
        self._approve()
        self._closes()
        self._page("the app says fixed", "the app is there")
        self._refused(self.MOVED)

    def test_two_seats_must_judge_the_same_criteria(self) -> None:
        """MUTANTS: a seat's APPROVE of older criteria counts; one with no record of them does.
        Control: that seat approves again and the unit closes."""
        SecondSeatTests._config(self)
        record = SecondSeatRoundTests._record
        self.assertEqual(0, record(self, "sam (qa)").returncode)
        self._page("the app says fixed", "the app is there")
        self._verify()
        self.assertEqual(0, record(self, "lee (product)").returncode)
        self._refused("the qa seat's APPROVE was of other criteria", "the qa seat is owed")
        self._ledger(r"(?m)^(\| BG0001 \| APPROVE \| sam .*?) criteria:\S+", r"\1")
        self._refused("the qa seat's APPROVE holds no record of the criteria it judged")
        self.assertEqual(0, record(self, "sam (qa)").returncode)
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))


class SecondSeatTests(_Fixture):
    """A unit in the top risk class takes two independent seats on this path too."""

    def _config(self, extra: str = "") -> None:
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            f"{extra}risk:\n  components:\n    src: high\n", encoding="utf-8")

    def _record(self, reviewer: str, *extra: str, verdict: str = "APPROVE"
                ) -> subprocess.CompletedProcess:
        """The shipped `critic.py brief`, then `record` of a transcribed verdict."""
        self._cut_brief(reviewer)
        proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", verdict,
                         "--reviewer", reviewer, "--author", "builder (engineering)",
                         "--tier", "full", *extra)
        self.assertEqual(0, proc.returncode, self._out(proc))
        return proc

    def _refused(self, *needles: str) -> str:
        proc = self._set()
        said = self._out(proc)
        self.assertEqual(1, proc.returncode, said)
        self.assertEqual("In Progress", self._status())
        for needle in needles:
            self.assertIn(needle, said)
        return said

    def test_a_high_risk_fix_needs_both_seats(self) -> None:
        """AC1. MUTANTS: the second seat is never asked for; the seat reader that ends a delivery
        at an APPROVE no lane held is used, so two seats never close it; one seat approving twice
        counts as two. Controls: two seats close it, and a standard unit closes on one."""
        self._record("sam (qa)")
        proc = self._set("Fixed")
        self.assertEqual(0, proc.returncode, "control: a standard unit closes on one seat: "
                         + self._out(proc))
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "**Status:** Fixed", "**Status:** In Progress"), encoding="utf-8")
        self._config()
        self._refused("only the qa seat has approved", "the product seat is owed",
                      "critic.py brief --unit BG0001 --seat product")
        self._record("sam (qa)")
        self._refused("only the qa seat has approved", "the product seat is owed")
        self._record("lee (product)")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertEqual("Fixed", self._status())

    def test_both_seats_must_judge_the_same_code_after_the_last_reject(self) -> None:
        """MUTANTS: a seat's APPROVE of older code counts; an APPROVE given before the REJECT
        counts. Control: the stale seat approves again and the unit closes."""
        self._config()
        self._record("sam (qa)")
        (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
        self._commit("fix(BG0001): again")
        self._verify()
        self._record("lee (product)")
        self._refused("only the product seat has approved",
                      "the qa seat's APPROVE was of other code", "the qa seat is owed")
        self._record("sam (qa)", "--issues", "[new] it is wrong", verdict="REJECT")
        self._record("sam (qa)")
        self._refused("only the qa seat has approved")
        self._record("lee (product)")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_forced_one_seat_close_still_owes_a_sprint_close(self) -> None:
        """MUTANT: the reader of closed units skips the second seat. Control: two seats, and the
        same closed unit owes nothing."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._config()
        self._record("sam (qa)")
        self.assertEqual(0, self._run("transition.py", "set", "BG0001", "Fixed",
                                      "--force").returncode)
        proc = self._run("close_owed.py", "detect")
        self.assertNotEqual(0, proc.returncode, self._out(proc))
        self.assertIn("BG0001", self._out(proc))
        self._record("lee (product)")
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_same_family_approval_is_refused_for_its_family(self) -> None:
        """AC2. MUTANT: every approval that does not count is called a self-review. Controls: a
        true self-review is still called one, and two seats of other families close the unit."""
        self._config("review:\n  cross_family: block\n")
        claude = ("--author-model", "claude-opus-5-5", "--reviewer-model")
        self._record("sam (qa)", *claude, "claude-sonnet-5.5")
        said = self._refused("review.cross_family: block", "of one family")
        self.assertNotIn("self-review", said)
        self._record("builder (engineering)", *claude, "gpt-5.4")
        said = self._refused("self-review")
        self.assertNotIn("cross_family", said)
        self._record("sam (qa)", *claude, "gpt-5.4")
        self._record("lee (product)", *claude, "gemini-3-pro")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))


class SecondSeatRoundTests(_Fixture):
    """Outside a run each seat is held to `review.max_rounds` on its own rounds."""

    _config, _refused = SecondSeatTests._config, SecondSeatTests._refused

    def _record(self, reviewer: str, verdict: str = "APPROVE", ruling: str = ""
                ) -> subprocess.CompletedProcess:
        self._cut_brief(reviewer)
        issues = ("--issues", "[new] it is wrong") if verdict == "REJECT" else ()
        issues += ("--ruling", ruling) if ruling else ()
        return self._run("critic.py", "record", "--unit", "BG0001", "--verdict", verdict,
                         "--reviewer", reviewer, "--author", self.author,
                         "--tier", "full", *issues)

    def _recorded(self, *verdicts: tuple[str, str]) -> None:
        for reviewer, verdict in verdicts:
            proc = self._record(reviewer, verdict)
            self.assertEqual(0, proc.returncode, self._out(proc))

    def _grant(self) -> None:
        (self.root / "sdlc-studio" / "decisions.md").write_text(
            "# Decisions\n\n| ID | Decision | Rationale | Status | Supersedes | Date |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| D0001 | BG0001 gets one more round. | Repaired. | accepted | -- | 2026-12-24 |\n",
            encoding="utf-8")

    def test_a_second_seat_records_after_the_first_used_both_rounds(self) -> None:
        """AC1, by the bug's own steps at the default cap. MUTANT: the cap counts the unit's
        rounds, so the product seat's first review is refused."""
        self._config()
        self._recorded(("sam (qa)", "REJECT"))
        (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
        self._commit("fix(BG0001): again")
        self._verify()
        self._recorded(("sam (qa)", "APPROVE"))
        self._refused("only the qa seat has approved", "the product seat is owed")
        self._recorded(("lee (product)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_the_step_a_refusal_names_is_one_the_ledger_takes(self) -> None:
        """BG2166, by its own steps: the refusal sends the unit to a seat with no round left, so it
        says a ruling is needed, and the record with that ruling is taken. MUTANTS: the ruling is
        never named, or is named while the seat still has a round."""
        self._config()
        self.assertNotIn("--ruling", self._refused("have a different reviewer judge it"))
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        self.assertNotIn("--ruling", self._refused("the product seat is owed"))
        self._recorded(("lee (product)", "REJECT"))
        self.assertNotIn("--ruling", self._refused("have a different reviewer judge it"))
        (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
        self._commit("fix(BG0001): again")
        self._verify()
        self._recorded(("lee (product)", "APPROVE"))
        self._refused("the qa seat is owed", "no review round left", "`--ruling <decision id>`",
                      "grants BG0001 one more round")
        self.assertEqual(2, self._record("sam (qa)").returncode)
        self._grant()
        proc = self._record("sam (qa)", ruling="D0001")
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_unit_rejected_at_the_cap_is_sent_back_with_a_ruling(self) -> None:
        """MUTANT: only the second seat's refusal names it."""
        self._config()
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "REJECT"))
        self._refused("have a different reviewer judge it", "`--ruling <decision id>`")

    def test_every_seat_the_author_did_not_hold_is_tried_before_a_ruling(self) -> None:
        """BG2166. MUTANTS: only the first seat and one second seat are tried, so a ruling is asked
        for while a third seat has its rounds; the author's own seat is named; the seats a project
        declares are not tried."""
        cases = (("builder (qa)", ("engineering",), "product", {}),
                 ("dev", ("qa", "engineering"), "product", {}),
                 ("dev", ("qa", "ops"), "security", {"ops": "Ola Berg", "security": "Kim Dahl"}))
        for author, spent, want, own in cases:
            with self.subTest(author=author, own=own):
                self.tearDown()
                self.setUp()
                self.author = author
                for role, name in own.items():
                    card = self.root / "sdlc-studio" / "personas" / "seats" / f"{role}.md"
                    card.parent.mkdir(parents=True, exist_ok=True)
                    card.write_text(f"<!-- role: {role} -->\n# {name} - {role}\n", encoding="utf-8")
                for name in spent:
                    who = own.get(name, "sam")
                    self._recorded((f"{who} ({name})", "REJECT"), (f"{who} ({name})", "APPROVE"))
                (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
                self._commit("fix(BG0001): again")
                self._verify()
                self.assertNotIn("--ruling", self._refused(
                    "changed since the approval", f"brief --unit BG0001 --seat {want}`"))
                self._recorded((f"{own.get(want, 'lee')} ({want})", "APPROVE"))
                proc = self._set()
                self.assertEqual(0, proc.returncode, self._out(proc))

    def test_the_second_seat_owed_is_one_with_a_round_left(self) -> None:
        """BG2214, by its own steps. MUTANTS: the first second seat is named with a ruling while
        another has a round; a seat that has approved, or the author's own, is named."""
        self._config()
        self._recorded(("lee (product)", "APPROVE"))
        self._refused("only the product seat has approved", "the qa seat is owed")
        self.tearDown()
        self.setUp()
        self._config()
        card = self.root / "sdlc-studio" / "personas" / "seats" / "security.md"
        card.parent.mkdir(parents=True)
        card.write_text("<!-- role: security -->\n# Kim Dahl - security\n", encoding="utf-8")
        self._recorded(("Kim Dahl (security)", "REJECT"), ("Kim Dahl (security)", "APPROVE"))
        self.assertNotIn("--ruling", self._refused("only the security seat has approved",
                                                   "the qa seat is owed"))
        (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
        self._commit("fix(BG0001): again")
        self._verify()
        self._recorded(("lee (product)", "APPROVE"))
        self.assertNotIn("--ruling", self._refused("only the product seat has approved",
                                                   "the qa seat is owed"))
        self._recorded(("sam (qa)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_refusal_for_moved_code_or_a_self_review_asks_a_seat_with_a_round(self) -> None:
        """BG2166. A step asked of no one in particular names a seat the author did not hold, one
        with a round left where there is one. MUTANTS: the first seat is always named; the seat of
        the last verdict is asked, the author's own included; the ruling is never named; the
        rejecting reviewer of a carried unit is told of a ruling the ledger does not ask for."""
        def moved(said: str) -> None:
            (self.root / "src" / "app.py").write_text(said, encoding="utf-8")
            self._commit("fix(BG0001): again")
            self._verify()

        # a standard unit: the qa seat has spent its rounds, the product seat has not
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        moved("fixed again\n")
        self.assertNotIn("--ruling", self._refused("changed since the approval",
                                                   "brief --unit BG0001 --seat product`"))
        self._recorded(("lee (product)", "REJECT"), ("lee (product)", "APPROVE"))
        moved("fixed once more\n")
        self._refused("changed since the approval", "brief --unit BG0001 --seat qa`",
                      "`--ruling <decision id>`")
        self.assertEqual(2, self._record("sam (qa)").returncode)
        self._grant()
        proc = self._record("sam (qa)", ruling="D0001")
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        # the author's own verdicts are at the cap, the seat it is sent to has both rounds
        self.tearDown()
        self.setUp()
        self._recorded(("builder (engineering)", "REJECT"), ("builder (engineering)", "APPROVE"))
        self.assertNotIn("--ruling", self._refused("brief --unit BG0001 --seat qa`"))
        self._recorded(("sam (qa)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        # a unit carried at the cap: the ledger takes its rejecting reviewer's APPROVE
        self.tearDown()
        self.setUp()
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "REJECT"))
        self._refused("brief --unit BG0001 --seat qa`", "`--ruling <decision id>`")
        (self.bug.parent / "BG0009-carry.md").write_text(_BUG.replace("BG0001", "BG0009"),
                                                         encoding="utf-8")
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.write_text(json.dumps({
            "schema": 1, "run_id": "RUN-A", "started_at": "2026-10-01T08:00:00Z",
            "outcome": "stopped", "batch": [], "batch_changes": [
                {"action": "drop", "id": "BG0001", "at": "2026-10-01T09:00:00Z",
                 "reason": "carried at the review cap: BG0009"}]}), encoding="utf-8")
        self.assertNotIn("--ruling", self._refused("brief --unit BG0001 --seat qa`"))
        self._recorded(("sam (qa)", "APPROVE"))

    def test_each_seat_keeps_its_own_cap_and_a_run_counts_as_before(self) -> None:
        """AC2. MUTANTS: outside a run nothing is refused; the other seat's verdict hands the
        first fresh rounds; a unit a run holds, or one carried at the cap, is counted per seat."""
        self._config()
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        proc = self._record("kim (qa)")
        self.assertEqual(2, proc.returncode, self._out(proc))
        self.assertIn("2 review round(s) counted for the qa seat, at the cap of 2",
                      self._out(proc))
        self.assertIn("--ruling", self._out(proc))
        self._recorded(("lee (product)", "REJECT"), ("lee (product)", "APPROVE"))
        for reviewer, seat in (("sam (qa)", "qa"), ("lee (product)", "product")):
            proc = self._record(reviewer)
            self.assertEqual(2, proc.returncode, self._out(proc))
            self.assertIn(f"counted for the {seat} seat", self._out(proc))

    def test_a_reviewer_who_names_no_seat_is_no_fresh_start(self) -> None:
        """AC2. MUTANTS: an id that names no seat is a seat of its own, so each new name brings
        two more rounds; its rounds count against no seat."""
        self._config()
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        for name in ("sam", "alex", "bo (reviewer)"):
            proc = self._record(name)
            self.assertEqual(2, proc.returncode, self._out(proc))
            self.assertIn("a reviewer who names no seat", self._out(proc))
        self._recorded(("lee (product)", "APPROVE"))

    def test_rounds_with_no_seat_count_against_every_seat(self) -> None:
        """AC2. MUTANT: a seat is not held to the rounds a seatless id recorded."""
        self._config()
        self._recorded(("alex", "REJECT"), ("alex", "APPROVE"))
        proc = self._record("sam (qa)")
        self.assertEqual(2, proc.returncode, self._out(proc))
        self.assertIn("counted for the qa seat", self._out(proc))

    def test_a_verdict_with_no_seat_hands_no_seat_fresh_rounds(self) -> None:
        """AC2. A seatless APPROVE between two rounds of one seat ends no count, whichever order
        the names come in. MUTANTS: any next row closes a review; a seatless one closes a seat's;
        any one closes it for a reviewer who names no seat."""
        for names in (("lee (product)", "alex"), ("alex",), ("lee (product)",)):
            with self.subTest(between=names):
                self.tearDown()
                self.setUp()
                self._config()
                self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
                for name in names:
                    proc = self._record(name)
                    self.assertEqual(2 if name == "alex" else 0, proc.returncode, self._out(proc))
                for verdict in ("REJECT", "APPROVE"):
                    proc = self._record("sam (qa)", verdict)
                    self.assertEqual(2, proc.returncode, self._out(proc))
        self.tearDown()
        self.setUp()
        self._config()
        self._recorded(("alex", "APPROVE"), ("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        for name in ("alex", "sam (qa)"):
            proc = self._record(name, "REJECT")
            self.assertEqual(2, proc.returncode, "a closed review gives one more, no more")
        self.tearDown()
        self.setUp()
        self._config()
        self._recorded(("sam (qa)", "APPROVE"), ("alex", "APPROVE"))
        proc = self._record("sam (qa)", "REJECT")
        self.assertEqual(2, proc.returncode, "alex's review closed none of the qa seat's")

    def test_a_review_finished_with_no_seat_leaves_every_seat_its_first(self) -> None:
        """BG2168, by its review's own steps. MUTANT: every seatless row counts against a seat, so
        two approvals by one such reviewer refuse the seats' first review and the fix cannot
        close. Only the last of their reviews counts."""
        self._config()
        self._recorded(("alex", "APPROVE"))
        (self.root / "src" / "app.py").write_text("fixed again\n", encoding="utf-8")
        self._commit("fix(BG0001): again")
        self._verify()
        self._recorded(("alex", "APPROVE"), ("sam (qa)", "APPROVE"), ("lee (product)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_run_and_a_carried_unit_count_both_seats_together(self) -> None:
        """AC2. The same verdicts in a run refuse the second seat; so do they for a unit once
        carried at the cap, outside a run. MUTANTS: either is counted per seat."""
        self._config()
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        run = {"schema": 1, "run_id": "RUN-A", "started_at": "2026-10-01T08:00:00Z",
               "outcome": "running", "batch": ["BG0001"]}
        state.write_text(json.dumps(run), encoding="utf-8")
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        proc = self._record("lee (product)")
        self.assertEqual(2, proc.returncode, self._out(proc))
        self.assertIn("numbers every seat's verdicts on a unit as one sequence", self._out(proc))
        (self.bug.parent / "BG0009-carry.md").write_text(_BUG.replace("BG0001", "BG0009"),
                                                         encoding="utf-8")
        run.update(outcome="stopped", batch=[], batch_changes=[
            {"action": "drop", "id": "BG0001", "at": "2026-10-01T09:00:00Z",
             "reason": "carried at the review cap: BG0009"}])
        state.write_text(json.dumps(run), encoding="utf-8")
        proc = self._record("lee (product)")
        self.assertEqual(2, proc.returncode, self._out(proc))
        run["batch_changes"][0]["reason"] = "not now"
        state.write_text(json.dumps(run), encoding="utf-8")
        self._recorded(("lee (product)", "APPROVE"))

    def _strip_code(self, *reviewers: str) -> None:
        """Take the `code:` tokens out of these reviewers' ledger rows."""
        ledger = self.root / "sdlc-studio" / "reviews" / "critic-verdicts.md"
        lines = [re.sub(r" ?code:\S+", "", ln) if any(f"| {r} |" in ln for r in reviewers)
                 else ln for ln in ledger.read_text(encoding="utf-8").splitlines()]
        ledger.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def test_two_seats_with_no_recorded_code_are_named_for_that(self) -> None:
        """AC3. MUTANT: the reader that ends a delivery at the last APPROVE answers, so two
        approvals read as the product seat's alone. One bare approval is named too, and one bare
        seat on its own is still one seat. Control: both approve again and the unit closes."""
        self._config()
        self._recorded(("sam (qa)", "APPROVE"))
        self._strip_code("sam (qa)")
        self._refused("only the qa seat has approved, and that approval holds no record")
        self._recorded(("lee (product)", "APPROVE"))
        said = self._refused("the qa seat's approval holds no record of the code it judged",
                             "the qa seat is owed")
        self.assertNotIn("only the", said)
        self._strip_code("lee (product)")
        said = self._refused("the product and qa seats' approvals hold no record of the code")
        self.assertNotIn("only the", said)
        self._recorded(("lee (product)", "APPROVE"), ("sam (qa)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_a_closed_unit_with_no_recorded_code_is_named_for_that(self) -> None:
        """AC3, after the close: the move to Verified gives the true reason. Control: with the
        records in place the same move goes through."""
        self._config()
        self._recorded(("sam (qa)", "APPROVE"), ("lee (product)", "APPROVE"))
        self.assertEqual(0, self._set().returncode)
        ledger = self.root / "sdlc-studio" / "reviews" / "critic-verdicts.md"
        kept = ledger.read_text(encoding="utf-8")
        self._strip_code("sam (qa)", "lee (product)")
        proc = self._set("Verified")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("seats' approvals hold no record of the code", self._out(proc))
        self.assertNotIn("only the", self._out(proc))
        ledger.write_text(kept, encoding="utf-8")
        proc = self._set("Verified")
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_two_seats_close_a_unit_that_has_no_code_to_record(self) -> None:
        """A unit whose declared files all lie under `sdlc-studio/` records no code, so two seats
        close it. MUTANT: every missing record is refused."""
        self._config("routing:\n  thresholds:\n    tiny: 0\n    small: 0\n    medium: 100\n")
        (self.root / "sdlc-studio" / "src.md").write_text("fixed\n", encoding="utf-8")
        cfg = self.root / "sdlc-studio" / ".config.yaml"
        cfg.write_text(cfg.read_text(encoding="utf-8").replace("src: high",
                                                               "sdlc-studio/src.md: high"),
                       encoding="utf-8")
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "src/app.py", "sdlc-studio/src.md"), encoding="utf-8")
        self._restart_at_head()
        self._verify()
        self._recorded(("sam (qa)", "APPROVE"))
        self._refused("only the qa seat has approved")
        self._recorded(("lee (product)", "APPROVE"))
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def _restart_at_head(self) -> None:
        """Start the unit again at HEAD, so `src/app.py` is no part of its change."""
        self.bug.write_text(re.sub(r"> \*\*Small-change:\*\* .*\n", "",
                                   self.bug.read_text(encoding="utf-8")), encoding="utf-8")
        self._commit("a page")
        proc = self._run("small_change.py", "start", "--unit", "BG0001", "--base", "HEAD")
        self.assertEqual(0, proc.returncode, self._out(proc))


class RunTakesTheUnitTests(_Fixture):
    """A run that delivers a unit takes it off the small-change path: the unit owes that run's
    close and its base is the run's. Until then the field stays, so a unit that leaves a run
    undelivered, by any route, is still held to the path's review."""

    CLEARED = "its `Small-change` field (base"

    def setUp(self) -> None:
        super().setUp()
        self.sprint = loader.load_script("sprint")
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            "> **Severity:** Low", "> **Severity:** Low\n> **Points:** 1"), encoding="utf-8")
        self.head = gitutil.git(["rev-parse", "HEAD"], self.root).stdout.decode().strip()

    def _unit(self, uid: str, field: str = "\n> **Small-change:** {base}",
              status: str = "Open") -> Path:
        """A plannable unit on the path, `field` its `Small-change` as the file spells it."""
        kind = "stories" if uid.startswith("US") else "bugs"
        (self.root / "src" / f"{uid}.py").write_text("x = 1\n", encoding="utf-8")
        path = self.root / "sdlc-studio" / kind / f"{uid}-x.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            f"# {uid}: x\n\n> **Status:** {status}{field.format(base=self.head)}\n"
            f"> **Severity:** Low\n> **Points:** 1\n> **Epic:** EP0001\n"
            f"> **Affects:** src/{uid}.py\n\n## Summary\n\nThe `Small-change` field.\n\n"
            f"## Acceptance Criteria\n\n- **AC1:** x is set\n"
            f"  - **Verify:** grep -q x src/{uid}.py\n", encoding="utf-8")
        return path

    def _sprint(self, *args: str) -> str:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                unittest.mock.patch.object(sys, "stdin", io.StringIO("")), \
                unittest.mock.patch.object(self.sprint, "_boundary_close_down",
                                           lambda *a, **k: (0, "")):
            rc = self.sprint.main([*args, "--root", str(self.root)])
        self.assertEqual(0, rc, out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    def _plan(self, *units: str, extra: tuple = ()) -> str:
        work = self.root / "work.txt"
        work.write_text("\n".join(units) + "\n", encoding="utf-8")
        said = self._sprint("plan", "--worklist", str(work), "--no-fetch", "--skip-personas",
                            "--sprint-goal", "every fix is in", "--write", *extra)
        work.unlink()
        return said

    def _delivered(self, uid: str, path: Path, status: str) -> None:
        """The open run delivers `uid`: its field goes, once, and the move says so with the base."""
        self.assertIn(f"**Small-change:** {self.head}", path.read_text(encoding="utf-8"),
                      "the run left the field alone")
        proc = self._run("transition.py", "set", uid, status, "--force")
        said = self._out(proc)
        self.assertEqual(0, proc.returncode, said)
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("**Small-change:**", text)
        self.assertIn(f"**Small-change-delivered:** {self.head}", text, "kept for a reopen")
        self.assertIn("**Severity:** Low", text)
        self.assertIn("The `Small-change` field.", text)
        self.assertEqual(1, said.count(f"the open run delivers {uid}, so {self.CLEARED} {self.head})"),
                         said)

    def test_a_run_that_delivers_the_unit_clears_the_field(self) -> None:
        """AC1, by every route into a batch. MUTANTS: the field is left, or read only on a line of
        its own, or a story keeps it. Controls: a unit no run holds keeps its field when it is
        delivered, and one that never took the path is not spoken of."""
        plain = self._unit("BG0002", field="")
        planned = self._unit("BG0003")
        self._plan("BG0002", "BG0003")
        again = self._unit("BG0004", field=" \u00b7 **Small-change:** {base} \u00b7 **Priority:** P2")
        self._plan("BG0002", "BG0004")
        added, swapped = self._unit("BG0005"), self._unit("BG0006")
        self._sprint("batch", "add", "BG0005", "--reason", "r")
        self._delivered("BG0005", added, "Fixed")
        self._sprint("batch", "swap", "--out", "BG0002", "--in", "BG0006", "--reason", "r")
        story = self._unit("US0001", status="Ready")
        self._sprint("batch", "add-epic", "--epic", "EP0001")
        for uid, path, status in (("BG0003", planned, "Fixed"), ("BG0004", again, "Verified"),
                                  ("BG0006", swapped, "Fixed"), ("US0001", story, "Done")):
            self._delivered(uid, path, status)
        self.assertIn("**Priority:** P2", again.read_text(encoding="utf-8"))
        kept = self._unit("BG0099")
        for uid in ("BG0002", "BG0099"):
            proc = self._run("transition.py", "set", uid, "Fixed", "--force")
            self.assertNotIn(self.CLEARED, self._out(proc))
        self.assertIn(f"**Small-change:** {self.head}", kept.read_text(encoding="utf-8"))
        self.assertIn("**Status:** Fixed", plain.read_text(encoding="utf-8"))

    def test_a_dry_run_and_an_abandonment_leave_the_field(self) -> None:
        """MUTANTS: any terminal clears it; a preview writes. Won't Fix delivers nothing."""
        unit = self._unit("BG0003")
        self._plan("BG0001", "BG0003")
        for args in (("Fixed", "--force", "--dry-run"), ("Won't Fix", "--force")):
            self.assertEqual(0, self._run("transition.py", "set", "BG0003", *args).returncode)
            self.assertIn(f"**Small-change:** {self.head}", unit.read_text(encoding="utf-8"))

    def _still_on_the_path(self, uid: str, base: str, file: str) -> None:
        """`uid` holds its field, its brief diffs from it, and Fixed is refused for its review."""
        brief = self._out(self._run("critic.py", "brief", "--unit", uid, "--seat", "qa"))
        self.assertIn(f"git diff {base} -- {AFFECTS}", brief)
        self.assertIn(f"\nAffects, shell-quoted: {file}\n", brief)
        proc = self._run("transition.py", "set", uid, "Fixed")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("small-change path", self._out(proc))

    def test_every_route_out_of_a_run_leaves_the_unit_on_the_path(self) -> None:
        """AC2 and AC3. A drop, a swap, a carry at the review cap, a called sprint, a stopped run,
        a second run that drops the unit after that stop, and a plan that is torn down. MUTANTS:
        entering a batch clears the field; an ended run's base beats the field of a unit it did
        not deliver."""
        self._unit("BG0002", field="")
        self._unit("BG0003", field="")
        for uid in ("BG0004", "BG0005", "BG0006", "BG0007"):
            self._unit(uid)
        base = self._field("Small-change")
        self._commit("chore(BG0002): the run opens at a later commit than the field's")
        self._plan("BG0001", "BG0002", "BG0004", "BG0005", "BG0006")
        self._sprint("batch", "swap", "--out", "BG0004", "--in", "BG0003", "--reason", "r")
        self._still_on_the_path("BG0004", self.head, "src/BG0004.py")
        self._sprint("batch", "drop", "BG0005", "--reason", "r")
        self._still_on_the_path("BG0005", self.head, "src/BG0005.py")
        for _ in range(2):
            proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", "REJECT",
                             "--reviewer", "sam (qa)", "--author", "dev", "--tier", "full",
                             "--issues", "[new] it is wrong")
            self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertIn("carried at the review cap", self._out(proc))
        self.assertEqual(base, self._field("Small-change"))
        self.assertEqual(1, self._set().returncode)
        self._sprint("stop", "--reason", "out of time", "--force")
        self._still_on_the_path("BG0006", self.head, "src/BG0006.py")
        self._plan("BG0002", "BG0006", "BG0007")
        self._sprint("batch", "drop", "BG0006", "--reason", "r")
        self._still_on_the_path("BG0006", self.head, "src/BG0006.py")
        with contextlib.redirect_stderr(io.StringIO()):
            self.sprint.call_it_here(self.root, "enough")
        self._still_on_the_path("BG0007", self.head, "src/BG0007.py")

    def test_a_unit_delivered_and_then_reopened_is_back_on_the_path(self) -> None:
        """BG2164. Reopened inside the run and then dropped, stopped with, or reopened once the run
        has stopped. MUTANTS: the base is not kept; a reopen leaves it where it was. Control: a
        move between two delivered statuses gives nothing back, and a second delivery clears it."""
        for uid in ("BG0002", "BG0003", "BG0004", "BG0005"):
            self._unit(uid)
        path = self._unit("BG0006", field=" \u00b7 **Small-change:** {base} \u00b7 **Priority:** P2")
        self._commit("chore(BG0002): the run opens at a later commit than the field's")
        self._plan("BG0002", "BG0003", "BG0004", "BG0005", "BG0006")

        def move(uid: str, status: str) -> str:
            proc = self._run("transition.py", "set", uid, status, "--force")
            self.assertEqual(0, proc.returncode, self._out(proc))
            return self._out(proc)
        for uid in ("BG0002", "BG0003", "BG0004", "BG0005", "BG0006"):
            self.assertIn(self.CLEARED, move(uid, "Fixed"))
        self.assertNotIn("back on the small-change path", move("BG0005", "Verified"))
        before = path.read_text(encoding="utf-8")
        for uid in ("BG0002", "BG0003", "BG0006"):
            self.assertIn("back on the small-change path", move(uid, "In Progress"))
        self.assertIn(f" \u00b7 **Small-change:** {self.head} \u00b7 **Priority:** P2",
                      path.read_text(encoding="utf-8"))
        self.assertIn(self.CLEARED, move("BG0006", "Fixed"))
        self.assertEqual(before, path.read_text(encoding="utf-8"))
        self._sprint("batch", "drop", "BG0002", "--reason", "r")
        self._still_on_the_path("BG0002", self.head, "src/BG0002.py")
        self._sprint("stop", "--reason", "out of time", "--force")
        self._still_on_the_path("BG0003", self.head, "src/BG0003.py")
        move("BG0004", "Open")
        text = (self.root / "sdlc-studio" / "bugs" / "BG0004-x.md").read_text(encoding="utf-8")
        for name in ("Small-change", "Small-change-delivered"):
            self.assertIn(f"> **{name}:** {self.head}", text)
        proc = self._run("transition.py", "set", "BG0004", "Fixed")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("small-change path", self._out(proc))
        self._plan("BG0004")
        self.assertIn(self.CLEARED, move("BG0004", "Fixed"))
        text = (self.root / "sdlc-studio" / "bugs" / "BG0004-x.md").read_text(encoding="utf-8")
        self.assertEqual(1, text.count("**Small-change-delivered:**"), "a second run's mark is one")
        self.assertNotIn("**Small-change:**", text)

    def test_an_empty_field_comes_back_empty_and_is_refused(self) -> None:
        """BG2171. MUTANT: a field with no value reads as none, so the unit leaves the path."""
        path = self._unit("BG0003", field="\n> **Small-change:**")
        self._plan("BG0001", "BG0003")
        for status in ("Fixed", "Open"):
            self.assertEqual(0, self._run("transition.py", "set", "BG0003", status, "--force").returncode)
        self.assertIn("**Small-change:**", path.read_text(encoding="utf-8"))
        self.assertNotIn("**Small-change-delivered:**", path.read_text(encoding="utf-8"))
        self._sprint("batch", "drop", "BG0003", "--reason", "r")
        proc = self._run("transition.py", "set", "BG0003", "Fixed")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("holds no base commit", self._out(proc))
        # Delivered by a run and reopened twice after it, the empty field is not filled in.
        self._sprint("stop", "--reason", "out of time", "--force")
        self._plan("BG0003")
        self.assertEqual(0, self._run("transition.py", "set", "BG0003", "Fixed", "--force").returncode)
        self._commit("chore(BG0003): x")
        self._sprint("stop", "--reason", "out of time", "--force")
        run = self.sprint.run_state.read(self.root)["run_id"]
        self.assertRegex(path.read_text(encoding="utf-8"),
                         rf"(?m)^> \*\*Small-change-delivered:\*\* \({run}\)$\n> \*\*Severity:\*\* Low$")
        for status in ("Open", "In Progress", "Fixed", "Open"):
            self.assertEqual(0, self._run("transition.py", "set", "BG0003", status, "--force").returncode)
        self.assertRegex(path.read_text(encoding="utf-8"), r"(?m)^> \*\*Small-change:\*\*\s*$")

    def test_a_plan_torn_down_leaves_the_field(self) -> None:
        unit = self._unit("BG0003")
        (self.root / "sdlc-studio" / ".local" / "sprint-plan.json").mkdir(parents=True)
        with self.assertRaises(AssertionError) as failed:
            self._plan("BG0003")
        self.assertIn("the sprint plan could not be written", str(failed.exception))
        self.assertIn(f"> **Small-change:** {self.head}", unit.read_text(encoding="utf-8"))

    def test_a_stopped_run_leaves_the_unit_owed(self) -> None:
        """AC1, by the bug's own steps. MUTANT: the field outlives the delivery, so the stopped run's
        unit reads as accounted for. Control: the same review and close with no run owe nothing."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        before = self.bug.read_text(encoding="utf-8")
        self._verdict("APPROVE", "qa", "dev", "light")
        self.assertEqual(0, self._set().returncode)
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))
        self.bug.write_text(before, encoding="utf-8")
        self._plan("BG0001")
        self._verdict("APPROVE", "qa", "dev", "full")
        self.assertEqual(0, self._set().returncode)
        self._sprint("stop", "--reason", "out of time", "--force")
        proc = self._run("close_owed.py", "detect")
        self.assertNotEqual(0, proc.returncode, self._out(proc))
        self.assertIn("BG0001", self._out(proc))
        # BG2171: reopened after that run and closed again, twice, the run's close is still owed.
        base = self.sprint.run_state.unit_run_base_ref(self.root, "BG0001")
        for _ in range(2):
            self.assertEqual(0, self._set("In Progress").returncode)
            self.assertEqual(base, self.sprint.run_state.unit_base_ref(self.root, "BG0001"))
            self._verify()
            proc = self._set()
            self.assertEqual(0, proc.returncode, self._out(proc))
            proc = self._run("close_owed.py", "detect")
            self.assertNotEqual(0, proc.returncode, "a reopen cleared the run's close")
            self.assertIn("BG0001", self._out(proc))
        # A base the unit was given since is its own: a later reopen does not write the older one over it.
        since = "f" * 40
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            f"**Small-change:** {self._field('Small-change')}", f"**Small-change:** {since}"), encoding="utf-8")
        self.assertEqual(0, self._set("In Progress").returncode)
        self.assertEqual(since, self._field("Small-change"))

    def test_a_second_run_undoes_only_its_own_delivery(self) -> None:
        """BG2150 and BG2171, by their review's own steps. Run 1 delivers the unit and stops; run 2
        takes it, reopens it and drops it, or delivers it, reopens it and stops. MUTANTS: a reopen
        inside a run removes an earlier run's mark; the base is the last run's to hold the unit,
        so an edit committed between the two is not in the brief."""
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._unit("BG0002", field="")
        self._commit("chore(BG0002): planned")
        self._plan("BG0001")
        self._verdict("APPROVE", "qa", "dev", "full")
        self.assertEqual(0, self._set().returncode)
        first = self.sprint.run_state.read(self.root)
        self._sprint("stop", "--reason", "out of time", "--force")
        self.assertEqual(0, self._set("In Progress").returncode)
        self._commit("chore(BG0001): between the two runs")
        self._plan("BG0002")
        self._sprint("batch", "add", "BG0001", "--reason", "r")
        second = self.sprint.run_state.read(self.root)
        self.assertNotEqual(first["base_ref"], second["base_ref"])

        def held() -> None:
            self.assertEqual(first["base_ref"],
                             self.sprint.run_state.unit_base_ref(self.root, "BG0001"))
            self._verify()
            proc = self._set()
            self.assertEqual(0, proc.returncode, self._out(proc))
            proc = self._run("close_owed.py", "detect")
            self.assertNotEqual(0, proc.returncode, "a second run cleared the first one's close")
            self.assertIn("BG0001", self._out(proc))
        self.assertEqual(0, self._run("transition.py", "set", "BG0001", "Fixed", "--force").returncode)
        self.assertIn(f"({first['run_id']}, {second['run_id']})", self._field("Small-change-delivered"))
        self.assertEqual(0, self._set("In Progress").returncode)
        self.assertIn(f"({first['run_id']})", self._field("Small-change-delivered"))
        self._sprint("batch", "drop", "BG0001", "--reason", "r")
        held()
        self._sprint("batch", "add", "BG0001", "--reason", "r")
        self.assertEqual(0, self._set("In Progress").returncode)
        self.assertIn(f"({first['run_id']})", self._field("Small-change-delivered"))
        self._sprint("stop", "--reason", "out of time", "--force")
        held()
        # Delivered by the second run too, and again once that run is resumed: each run is named
        # once, the last one's base answers, and the recorded base does when its record is lost.
        self.assertEqual(0, self._set("In Progress").returncode)
        self._sprint("reopen", "--reason", "r")
        for status in ("Fixed", "In Progress", "Fixed"):
            self.assertEqual(0, self._run("transition.py", "set", "BG0001", status, "--force").returncode)
        self.assertIn(f"({first['run_id']}, {second['run_id']})", self._field("Small-change-delivered"))
        self._sprint("stop", "--reason", "out of time", "--force")
        rs = self.sprint.run_state
        self.assertEqual(second["base_ref"], rs.unit_base_ref(self.root, "BG0001"))
        with unittest.mock.patch.object(rs, "read", lambda _r: {}), \
                unittest.mock.patch.object(rs, "archived", lambda _r: []):
            self.assertEqual(self._field("Small-change-delivered").split(" ")[0],
                             rs.unit_base_ref(self.root, "BG0001"))
        # Still Fixed when a third run takes it and reopens it: neither earlier delivery is undone.
        self._plan("BG0002")
        self._sprint("batch", "add", "BG0001", "--reason", "r")
        self.assertEqual("", self._field("Small-change"))
        self.assertEqual(0, self._set("In Progress").returncode)
        self.assertIn(f"({first['run_id']}, {second['run_id']})", self._field("Small-change-delivered"))

    def test_a_delivery_undone_inside_the_run_owes_the_run_nothing(self) -> None:
        """BG2171. MUTANT: every reopen keeps the mark, so a unit the run then drops, reviewed and
        closed on the path, owes the close of a run that did not deliver it."""
        self._unit("BG0002", field="")
        self._commit("chore(BG0002): planned")
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            self._field("Small-change"), gitutil.git(["rev-parse", "HEAD"], self.root)
            .stdout.decode().strip()), encoding="utf-8")
        self._plan("BG0001", "BG0002")
        self.assertEqual(0, self._run("transition.py", "set", "BG0001", "Fixed", "--force").returncode)
        self.assertEqual(0, self._set("In Progress").returncode)
        self._sprint("batch", "drop", "BG0001", "--reason", "r")
        self._sprint("stop", "--reason", "out of time", "--force")
        self.assertEqual(0, self._run("close_owed.py", "baseline").returncode)
        self._verify()
        self._verdict("APPROVE", "qa", "dev", "full")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))
        proc = self._run("close_owed.py", "detect")
        self.assertEqual(0, proc.returncode, self._out(proc))


if __name__ == "__main__":
    unittest.main()
