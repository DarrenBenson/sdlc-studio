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

    def _record(self, reviewer: str, verdict: str = "APPROVE") -> subprocess.CompletedProcess:
        self._cut_brief(reviewer)
        issues = ("--issues", "[new] it is wrong") if verdict == "REJECT" else ()
        return self._run("critic.py", "record", "--unit", "BG0001", "--verdict", verdict,
                         "--reviewer", reviewer, "--author", "builder (engineering)",
                         "--tier", "full", *issues)

    def _recorded(self, *verdicts: tuple[str, str]) -> None:
        for reviewer, verdict in verdicts:
            proc = self._record(reviewer, verdict)
            self.assertEqual(0, proc.returncode, self._out(proc))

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

    def test_each_seat_keeps_its_own_cap_and_a_run_counts_as_before(self) -> None:
        """AC2. MUTANTS: outside a run nothing is refused; the other seat's verdict hands the
        first fresh rounds; a unit a run holds, or one carried at the cap, is counted per seat."""
        self._config()
        self._recorded(("sam (qa)", "REJECT"), ("sam (qa)", "APPROVE"))
        proc = self._record("kim (qa)")
        self.assertEqual(2, proc.returncode, self._out(proc))
        self.assertIn("2 review round(s) recorded by the qa seat, at the cap of 2",
                      self._out(proc))
        self.assertIn("--ruling", self._out(proc))
        self._recorded(("lee (product)", "REJECT"), ("lee (product)", "APPROVE"))
        for reviewer, seat in (("sam (qa)", "qa"), ("lee (product)", "product")):
            proc = self._record(reviewer)
            self.assertEqual(2, proc.returncode, self._out(proc))
            self.assertIn(f"recorded by the {seat} seat", self._out(proc))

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
    """A run that takes a unit into its batch takes it off the small-change path: the unit owes
    that run's close and its base is the run's."""

    CLEARED = "was on the small-change path"
    BACK = "is back on the small-change path"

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
        return self._sprint("plan", "--worklist", str(work), "--no-fetch", "--skip-personas",
                            "--sprint-goal", "every fix is in", "--write", *extra)

    def _taken(self, path: Path, said: str, uid: str) -> None:
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("**Small-change:**", text)
        self.assertIn("**Severity:** Low", text)
        self.assertIn("The `Small-change` field.", text)
        lines = [ln for ln in said.splitlines() if self.CLEARED in ln and uid in ln]
        self.assertEqual(1, len(lines), said)
        self.assertIn(self.head, lines[0])

    def test_every_route_into_a_batch_clears_the_field(self) -> None:
        """AC1. MUTANTS: any one of the plan, the added unit or the reopened run leaves the
        field; the field is read only on a line of its own. Control: a unit no run took keeps
        its field, and a unit that never took the path is not spoken of."""
        kept = self._unit("BG0099")
        plain = self._unit("BG0002", field="")
        one = self._unit("BG0003")
        said = self._plan("BG0002", "BG0003")
        self._taken(one, said, "BG0003")
        self.assertNotIn("BG0002 " + self.CLEARED, said)
        self.assertNotIn("Small-change:**", plain.read_text(encoding="utf-8"))
        again = self._unit("BG0004", field=" \u00b7 **Small-change:** {base} \u00b7 **Priority:** P2")
        self._taken(again, self._plan("BG0002", "BG0004"), "BG0004")
        self.assertIn("**Priority:** P2", again.read_text(encoding="utf-8"))
        added = self._unit("BG0005")
        self._taken(added, self._sprint("batch", "add", "BG0005", "--reason", "r"), "BG0005")
        swapped = self._unit("BG0006")
        self._taken(swapped, self._sprint("batch", "swap", "--out", "BG0005", "--in", "BG0006",
                                          "--reason", "r"), "BG0006")
        story = self._unit("US0001", status="Ready")
        self._taken(story, self._sprint("batch", "add-epic", "--epic", "EP0001"), "US0001")
        self.assertIn(self.head, kept.read_text(encoding="utf-8"))

    def test_a_boundary_and_a_reopened_run_clear_the_field(self) -> None:
        """AC1, the routes with no open run before them. MUTANT: only a plan clears."""
        self._unit("US0001", field="", status="Ready")
        self._sprint("plan", "--stories", "Ready", "--no-fetch", "--write", "--skip-personas",
                     "--cycles", "2", "--sprint-goal", "every story")
        self.assertEqual(0, self._run("transition.py", "set", "US0001", "Done",
                                      "--force").returncode)
        nxt = self._unit("US0002", status="Ready")
        self._taken(nxt, self._sprint("boundary", "--retro", "RETRO0001", "--no-fetch"), "US0002")
        run_state = self.sprint.run_state
        run_state.close_run(self.root, run_state.STOPPED)
        self._unit("US0002", status="In Progress")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            run_state.reopen_run(self.root, "evidence owed")
        self._taken(nxt, err.getvalue(), "US0002")

    def test_a_carry_that_rejoins_clears_the_field(self) -> None:
        """AC1. The APPROVE that discharges a carry returns the unit to the batch, which takes
        it off the path. MUTANT: the rejoin adds the unit without clearing."""
        self._unit("BG0002", field="")
        self._unit("BG0009", field="")
        base = self._field("Small-change")
        self._plan("BG0001", "BG0002")
        self.assertEqual("", self._field("Small-change"))
        self._sprint("batch", "drop", "BG0001", "--reason", "carried at the review cap: BG0009")
        self.assertEqual(base, self._field("Small-change"))
        proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", "APPROVE",
                         "--reviewer", "sam (qa)", "--author", "dev", "--tier", "full")
        self.assertIn("rejoins", self._out(proc))
        self.assertEqual("", self._field("Small-change"))
        self.assertIn("BG0001 " + self.CLEARED, self._out(proc))

    def test_a_field_that_cannot_be_cleared_is_said_and_the_plan_stands(self) -> None:
        """MUTANT: the failed write refuses the plan, or is not said."""
        self._unit("BG0003")
        transition = loader.load_script("transition")
        with unittest.mock.patch.object(transition, "unannotate",
                                        side_effect=OSError("read-only")):
            said = self._plan("BG0003")
        self.assertRegex(said, r"WARNING BG0003 .*could not be cleared \(read-only\)")
        self.assertIn("BG0003", self.sprint.run_state.read(self.root)["batch"])

    def test_a_run_torn_down_puts_the_field_back(self) -> None:
        """A plan whose artefact cannot be written removes its run, so the unit is on the path
        again. MUTANT: the base is lost with the run."""
        unit = self._unit("BG0003")
        (self.root / "sdlc-studio" / ".local" / "sprint-plan.json").mkdir(parents=True)
        with self.assertRaises(AssertionError) as failed:
            self._plan("BG0003")
        self.assertIn("the sprint plan could not be written", str(failed.exception))
        self.assertIn(f"> **Small-change:** {self.head}", unit.read_text(encoding="utf-8"))

    def _back(self, path: Path, said: str, uid: str, base: str) -> None:
        """`path`'s unit holds its field again, once, and one line says so with the base."""
        self.assertEqual(1, path.read_text(encoding="utf-8").count(f"**Small-change:** {base}"))
        lines = [ln for ln in said.splitlines() if ln.startswith(f"{uid} {self.BACK}")]
        self.assertEqual([f"{uid} {self.BACK} (base {base})"], lines, said)

    def test_a_unit_dropped_undelivered_goes_back_on_the_path(self) -> None:
        """AC3, by the REJECT's own steps. MUTANTS: the drop leaves the field off, so an
        unreviewed Fixed goes through; the base is not kept on the run. The brief's diff is
        asserted, then a review closes the unit: the control."""
        base = self._field("Small-change")
        self._unit("BG0002", field="")
        self._plan("BG0001", "BG0002")
        self.assertEqual("", self._field("Small-change"))
        said = self._sprint("batch", "drop", "BG0001", "--reason", "not now")
        self._back(self.bug, said, "BG0001", base)
        self._commit("chore(BG0002): its own file")
        proc = self._set()
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("still owes", self._out(proc))
        brief = self._out(self._cut_brief("qa"))
        self.assertIn(f"git diff {base} -- src/app.py", brief)
        self.assertIn("+fixed", brief)
        self._verdict("APPROVE", "qa", "dev", "full")
        proc = self._set()
        self.assertEqual(0, proc.returncode, self._out(proc))

    def test_every_route_out_of_a_batch_puts_the_field_back(self) -> None:
        """AC3. A swap, a carry at the review cap and a called sprint each drop the unit; a unit
        re-added is taken again and put back again; one that never took the path is not spoken
        of. The dropped unit is refused Fixed and its brief diffs from the base. MUTANTS: only
        the `batch drop` verb puts the field back; no route does."""
        self._unit("BG0002", field="")
        self._unit("BG0003", field="")
        one, two = self._unit("BG0004"), self._unit("BG0005")
        base = self._field("Small-change")
        self._plan("BG0001", "BG0002", "BG0004", "BG0005")
        self._back(one, self._sprint("batch", "swap", "--out", "BG0004", "--in", "BG0003",
                                     "--reason", "r"), "BG0004", self.head)
        self._taken(one, self._sprint("batch", "add", "BG0004", "--reason", "r"), "BG0004")
        self._back(one, self._sprint("batch", "drop", "BG0004", "--reason", "r"), "BG0004",
                   self.head)
        proc = self._run("transition.py", "set", "BG0004", "Fixed")
        self.assertEqual(1, proc.returncode, self._out(proc))
        self.assertIn("small-change path", self._out(proc))
        brief = self._out(self._run("critic.py", "brief", "--unit", "BG0004", "--seat", "qa"))
        self.assertIn(f"git diff {self.head} -- src/BG0004.py", brief)
        for _ in range(2):
            proc = self._run("critic.py", "record", "--unit", "BG0001", "--verdict", "REJECT",
                             "--reviewer", "sam (qa)", "--author", "dev", "--tier", "full",
                             "--issues", "[new] it is wrong")
            self.assertEqual(0, proc.returncode, self._out(proc))
        self.assertIn("carried at the review cap", self._out(proc))
        self._back(self.bug, self._out(proc), "BG0001", base)
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.sprint.call_it_here(self.root, "enough")
        self._back(two, err.getvalue(), "BG0005", self.head)
        self.assertNotIn("BG0002", err.getvalue())

    def test_a_delivered_unit_is_not_put_back(self) -> None:
        """AC3. MUTANT: every dropped unit is put back, so a unit the run delivered is excused
        its close. Control: Won't Fix delivers nothing, so that unit does go back."""
        done, wont = self._unit("BG0003"), self._unit("BG0004")
        self._plan("BG0001", "BG0003", "BG0004")
        for uid, status in (("BG0003", "Fixed"), ("BG0004", "Won't Fix")):
            proc = self._run("transition.py", "set", uid, status, "--force")
            self.assertEqual(0, proc.returncode, self._out(proc))
        said = self._sprint("batch", "drop", "BG0003", "--reason", "r")
        self.assertNotIn("**Small-change:**", done.read_text(encoding="utf-8"))
        self.assertNotIn(self.BACK, said)
        self._back(wont, self._sprint("batch", "drop", "BG0004", "--reason", "r"), "BG0004",
                   self.head)

    def test_a_field_that_cannot_be_put_back_is_said_and_the_drop_stands(self) -> None:
        """AC3. MUTANTS: the failed write stops the drop, or is not said; a damaged record of the
        bases does. An empty base goes back empty, which the gate refuses."""
        self._unit("BG0003")
        empty = self._unit("BG0004", field="\n> **Small-change:** ")
        self._plan("BG0001", "BG0003", "BG0004")
        transition, run_state = loader.load_script("transition"), self.sprint.run_state
        for failure in (OSError("read-only"), RuntimeError("unforeseen")):
            with self.subTest(failure=failure), \
                    unittest.mock.patch.object(transition, "annotate", side_effect=failure):
                said = self._sprint("batch", "drop", "BG0003", "--reason", "r")
                self.assertRegex(said, rf"WARNING BG0003.*{self.head} could not be put back "
                                       rf"\({failure}\)")
                self.assertNotIn("BG0003", run_state.read(self.root)["batch"])
            self._sprint("batch", "add", "BG0003", "--reason", "r")
        said = self._sprint("batch", "drop", "BG0004", "--reason", "r")
        self.assertIn(f"BG0004 {self.BACK} (base not recorded)", said)
        self.assertIn("**Small-change:**", empty.read_text(encoding="utf-8"))
        run_state.update(self.root, small_change_bases=["damaged"])
        said = self._sprint("batch", "drop", "BG0003", "--reason", "r")
        self.assertIn("WARNING whether BG0003 goes back", said)
        self.assertNotIn("BG0003", run_state.read(self.root)["batch"])

    def test_a_stopped_run_leaves_the_unit_owed(self) -> None:
        """AC2, by the bug's own steps. MUTANT: the field outlives the plan, so the stopped run's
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


if __name__ == "__main__":
    unittest.main()
