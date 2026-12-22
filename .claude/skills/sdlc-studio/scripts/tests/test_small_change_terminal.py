"""A unit that took the small-change path reaches a delivered terminal only reviewed and still
fitting the path, and `close_owed` excuses it only then. Each test drives the shipped CLIs in a
real git fixture, with a positive control beside each refusal."""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/transition.py
SCRIPTS = Path(__file__).resolve().parent.parent

_BUG = ("# BG0001: a small fix\n\n> **Status:** Open\n> **Severity:** Low\n"
        "> **Affects:** src/app.py\n\n## Summary\n\nsmall\n\n## Acceptance Criteria\n\n"
        "- **AC1:** the app says fixed\n  - **Verify:** grep -q fixed src/app.py\n")


class _Fixture(unittest.TestCase):
    """BG0001 taken down the path, its fix committed and its criterion run green."""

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

    def _verdict(self, verdict: str, reviewer: str, author: str, tier: str) -> None:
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
        proc = self._run("critic.py", "brief", "--unit", "BG0001", "--seat", "qa")
        self.assertEqual(0, proc.returncode, self._out(proc))
        line = next(ln for ln in proc.stderr.splitlines() if "record the verdict with:" in ln)
        return shlex.split(line.split("critic.py", 1)[1])

    def _record(self, argv: list[str]) -> None:
        path = Path(argv[argv.index("--from-verdict") + 1])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("VERDICT: APPROVE\nISSUES: none\nBLOCKING: none\n", encoding="utf-8")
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
