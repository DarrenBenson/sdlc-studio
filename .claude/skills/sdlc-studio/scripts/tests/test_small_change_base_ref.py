"""The brief, revert-check and the line-coverage report read one base for a unit: the run that
holds it, or the earlier base it had on the small-change path, else the commit its `Small-change`
field recorded, never a run about other work.
Each test drives the shipped CLIs against a throwaway git tree."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
from brief_text import AFFECTS  # noqa: E402 - a diff line names no path

# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/run_state.py
SCRIPTS = Path(__file__).resolve().parent.parent


def _bug(base: str | None, status: str = "In Progress") -> str:
    field = f"> **Small-change:** {base}\n" if base else ""
    return (f"# BG0001: a small fix\n\n> **Status:** {status}\n> **Severity:** Low\n"
            f"{field}> **Affects:** src/app.py\n\n## Acceptance Criteria\n\n"
            "- **AC1:** the app says fixed\n  - **Verify:** shell grep -q fixed src/app.py\n")


class _BaseFixture(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = gitutil.committed_repo(tmp.name, {"src/app.py": "broken\n"})
        self.first = self._head()
        gitutil.git(["commit", "-q", "--allow-empty", "-m", "before the fix"], self.root)
        self.base = self._head()
        (self.root / "src" / "app.py").write_text("fixed\n", encoding="utf-8")
        (self.root / "sdlc-studio" / "bugs").mkdir(parents=True)
        self.bug = self.root / "sdlc-studio" / "bugs" / "BG0001-a-small-fix.md"
        self._write_bug(self.base)
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "fix"], self.root)
        self.head = self._head()

    def _head(self) -> str:
        return gitutil.git(["rev-parse", "HEAD"], self.root).stdout.decode().strip()

    def _write_bug(self, base: str | None, status: str = "In Progress") -> None:
        self.bug.write_text(_bug(base, status), encoding="utf-8")

    def _open_run(self, batch: list[str]) -> None:
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps({"schema": 1, "run_id": "RUN-A", "outcome": "running",
                                     "started_at": "2026-10-01T08:00:00Z", "batch": batch,
                                     "base_ref": self.head}), encoding="utf-8")

    def _end_run(self, batch: list[str], base: str) -> None:
        """A run that delivered `batch` has ended; its state still names the units."""
        state = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps({"schema": 1, "run_id": "RUN-A", "outcome": "goal-reached",
                                     "started_at": "2026-10-01T08:00:00Z",
                                     "ended_at": "2026-10-02T08:00:00Z", "batch": batch,
                                     "base_ref": base}), encoding="utf-8")

    def _cli(self, script: str, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args,
                               "--root", str(self.root)],
                              capture_output=True, text=True, check=False, timeout=300)

    def _brief(self) -> subprocess.CompletedProcess:
        return self._cli("critic.py", "brief", "--unit", "BG0001", "--seat", "qa")


class SmallChangeBaseRefTests(_BaseFixture):
    def test_the_brief_names_the_recorded_base(self) -> None:
        """AC1. MUTANT: the brief reads only the run's ref, so a unit no run names gets no
        base line."""
        proc = self._brief()
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(f"git diff {self.base} -- {AFFECTS}", proc.stdout)
        self.assertIn("\nAffects, shell-quoted: src/app.py\n", proc.stdout)
        self.assertIn("verify_ac.py revert-check --unit BG0001", proc.stdout)
        # control: a unit with no run and no field has no base line
        self._write_bug(None)
        proc = self._brief()
        self.assertNotIn("git diff ", proc.stdout)
        self.assertNotIn("revert-check --unit", proc.stdout)

    def test_revert_check_uses_the_recorded_base(self) -> None:
        """AC2. MUTANT: revert-check reads only the open run's base and refuses for want of one."""
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        out = proc.stdout + proc.stderr
        self.assertEqual(0, proc.returncode, out)
        self.assertIn("PASSES", out)
        self.assertIn("1 criterion/criteria go red", out)

    def test_a_run_that_holds_the_unit_keeps_its_base(self) -> None:
        """AC3. The run's base answers for a unit with no field, for one started at that base,
        and for one whose field is no ancestor of it. MUTANT: the unit's own field is preferred
        over the run that holds the unit, wherever it lies."""
        gitutil.git(["checkout", "-q", "-b", "aside", self.first], self.root)
        gitutil.git(["commit", "-q", "--allow-empty", "-m", "aside"], self.root)
        aside = self._head()
        gitutil.git(["checkout", "-q", "-"], self.root)
        self._open_run(["BG0001"])
        for field in (None, self.head, aside):
            with self.subTest(field=field):
                self._write_bug(field)
                proc = self._brief()
                self.assertEqual(0, proc.returncode, proc.stderr)
                self.assertIn(f"Diff against the base commit of RUN-A: git diff {self.head} "
                              f"-- {AFFECTS}", proc.stdout)

    def test_an_edit_made_on_the_path_before_the_run_is_in_its_brief(self) -> None:
        """BG2175 AC1 to AC3, by the bug's own steps: the fix was committed on the path, then a
        run took the unit. The brief carries the edit and says whose base it diffs from, and
        revert-check reverts it. MUTANT: the run's base answers. Controls: once the unit is
        delivered, on the path or by the run, the run's base answers again."""
        self._open_run(["BG0001"])
        proc = self._brief()
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn("Diff against the base commit its `Small-change` field recorded: "
                      f"git diff {self.base} -- {AFFECTS}", proc.stdout)
        self.assertIn("+fixed", proc.stdout)
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        self.assertIn("1 criterion/criteria go red", proc.stdout + proc.stderr)
        self._write_bug(self.base, "Fixed")
        self.assertIn(f"git diff {self.head} ", self._brief().stdout)
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            f"**Small-change:** {self.base}", f"**Small-change-delivered:** {self.base} (RUN-A)"),
            encoding="utf-8")
        self.assertIn(f"git diff {self.head} ", self._brief().stdout)

    def test_another_runs_base_is_not_this_units(self) -> None:
        """AC4. MUTANT: revert-check keeps the open run's base as its fallback, measuring the
        unit against a run about other work."""
        self._write_bug(None)
        self._open_run(["BG0002"])
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        out = proc.stdout + proc.stderr
        self.assertNotEqual(0, proc.returncode, out)
        self.assertIn("small_change.py start", out)
        self.assertNotIn("PASSES", out)
        # control: the same run holding the unit measures against its base
        self._open_run(["BG0001"])
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        self.assertNotIn("small_change.py start", proc.stdout + proc.stderr)

    def test_line_coverage_measures_against_the_recorded_base(self) -> None:
        """AC5. MUTANT: coverage keeps the run-only reader, so a project that chose `block` is
        refused for want of a run. Holds with or without `coverage` installed: the no-base
        refusal is absent and, when it is measured, the base is named."""
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "review:\n  line_coverage: block\n", encoding="utf-8")
        proc = self._cli("verify_ac.py", "run", "--id", "BG0001", "--coverage")
        out = proc.stdout + proc.stderr
        self.assertNotIn("no base ref", out)
        self.assertNotIn("no run's approved batch", out)
        self.assertIn(f"base {self.base[:12]}", out)
        # control: with no recorded base the same command refuses naming the missing base
        self._write_bug(None)
        proc = self._cli("verify_ac.py", "run", "--id", "BG0001", "--coverage")
        self.assertIn("no base ref", proc.stdout + proc.stderr)

    def test_an_ended_run_does_not_override_a_newer_recorded_base(self) -> None:
        """An ended run that held the unit must not beat the base a later small change recorded;
        only an open run holding it does. MUTANT: the ended run's ref beats the field whatever
        their order.
        Every reader is asserted. Control: with no field, the ended run's base still answers."""
        self._end_run(["BG0001"], self.first)
        brief = self._brief()
        self.assertIn(f"git diff {self.base} -- {AFFECTS}", brief.stdout)
        self.assertIn(f"revert-check --unit BG0001 --base {self.base}", brief.stdout)
        self.assertNotIn(f"git diff {self.first} ", brief.stdout)
        self.assertIn("`Small-change` field recorded", brief.stdout)
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        (self.root / "sdlc-studio" / ".config.yaml").write_text(
            "review:\n  line_coverage: block\n", encoding="utf-8")
        cov = self._cli("verify_ac.py", "run", "--id", "BG0001", "--coverage")
        self.assertIn(f"base {self.base[:12]}", cov.stdout + cov.stderr)
        # control: no recorded base, so the ended run's base is the unit's
        self._write_bug(None)
        brief = self._brief()
        self.assertIn(f"git diff {self.first} -- {AFFECTS}", brief.stdout)
        self.assertIn("the base commit of RUN-A:", brief.stdout)

    def test_a_run_that_redelivered_the_unit_overrides_a_stale_recorded_base(self) -> None:
        """A run opened after the field was recorded, whose uncovered edit is beneath no
        criterion, has ended: its later base is the unit's, once delivered. MUTANT: the field
        always wins. Control: undelivered, the unit is on the path still, and its field answers."""
        (self.root / "src" / "app.py").write_text("fixed\nuncovered\n", encoding="utf-8")
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "an uncovered edit"], self.root)
        self._end_run(["BG0001"], self.head)
        self.assertIn(f"git diff {self.base} -- {AFFECTS}", self._brief().stdout)
        self._write_bug(self.base, "Fixed")
        brief = self._brief()
        self.assertIn(f"git diff {self.head} -- {AFFECTS}", brief.stdout)
        self.assertIn(f"revert-check --unit BG0001 --base {self.head}", brief.stdout)
        self.assertIn("the base commit of RUN-A:", brief.stdout)
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        self.assertEqual(1, proc.returncode, proc.stdout + proc.stderr)

    def test_a_unit_with_no_base_does_not_blame_only_a_missing_run(self) -> None:
        """The no-base line says the unit's own field records none either."""
        self._write_bug(None)
        self.assertIn("Its `Small-change` field records none either.", self._brief().stdout)


class LatestDeliveryBaseTests(_BaseFixture):
    """BG2140: the base of the run that redelivered a unit outlives that run's record."""

    def _archive(self, run_id: str, day: int, batch: list[str], base: str) -> None:
        path = self.root / "sdlc-studio" / ".local" / "run-archive" / f"{run_id}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"run_id": run_id, "outcome": "goal-reached", "batch": batch,
                                    "started_at": f"2026-09-{day:02d}T08:00:00Z",
                                    "base_ref": base}), encoding="utf-8")

    def _revert(self, *extra: str) -> subprocess.CompletedProcess:
        return self._cli("verify_ac.py", "revert-check", "--unit", "BG0001", *extra)

    def test_a_later_run_does_not_bring_back_a_stale_base(self) -> None:
        """AC1, by the bug's own steps, the runs opened by the shipped library: a small change
        at A, a redelivery in a run opened at B with an uncovered edit, a run about BG0002.
        MUTANTS: only the current record is read; the field is left on the unit and wins; an
        archived run that never held the unit answers. Control: `--base A` still passes."""
        code = ("import sys; sys.path.insert(0, sys.argv[1]); from lib import run_state as r; "
                "r.open_run(sys.argv[2], batch=[sys.argv[3]])")
        close = ("import sys; sys.path.insert(0, sys.argv[1]); from lib import run_state as r; "
                 "r.close_run(sys.argv[2], r.GOAL_REACHED)")

        def lib(src: str, *args: str) -> None:
            subprocess.run([sys.executable, "-B", "-c", src, str(SCRIPTS), str(self.root), *args],
                           check=True, capture_output=True, timeout=120)

        for left in (False, True):
            with self.subTest(field_left_on_the_unit=left):
                self._write_bug(self.base)
                gitutil.git(["checkout", "-q", "--", "src/app.py"], self.root)
                opened = self._head()
                lib(code, "BG0001")
                (self.root / "src" / "app.py").write_text(
                    f"fixed\nuncovered {left}\n", encoding="utf-8")
                gitutil.git(["add", "src"], self.root)
                gitutil.git(["commit", "-q", "-m", "an uncovered edit"], self.root)
                lib(close)
                self._write_bug(self.base if left else None, "Fixed")   # an old version left it
                lib(code, "BG0002")
                proc = self._revert()
                self.assertEqual(1, proc.returncode, proc.stdout + proc.stderr)
                brief = self._brief().stdout
                self.assertIn(f"git diff {opened} -- {AFFECTS}", brief)
                self.assertRegex(brief, r"the base commit of RUN-\w+: git diff")
                proc = self._revert("--base", self.base)
                self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
                lib(close)

    def test_the_newest_archived_run_that_held_the_unit_answers(self) -> None:
        """MUTANTS: the oldest archived run answers; a run about other work does; an archived
        base beats a small change recorded after it; one that delivered the unit beats the
        open run that holds it since (BG2175)."""
        self._write_bug(None)
        self._archive("RUN-B", 1, ["BG0001"], self.first)
        self._archive("RUN-0", 2, ["BG0001"], self.base)
        self._archive("RUN-C", 3, ["BG0002"], self.head)
        self._open_run(["BG0002"])
        self.assertIn(f"git diff {self.base} -- {AFFECTS}", self._brief().stdout)
        self._write_bug(self.head)
        self.assertIn(f"git diff {self.head} -- {AFFECTS}", self._brief().stdout)
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            f"**Small-change:** {self.head}", f"**Small-change-delivered:** {self.first} (RUN-0)"),
            encoding="utf-8")
        self._open_run(["BG0001"])
        self.assertIn(f"git diff {self.head} -- {AFFECTS}", self._brief().stdout)

    def test_a_reopened_unit_a_new_run_holds_is_measured_from_the_run_that_delivered_it(
            self) -> None:
        """BG2175. An ended run delivered the unit, it was reopened, and an open run holds it:
        the brief diffs from the ended run's base and names that run. MUTANT: the brief says
        its `Small-change` field recorded that commit. Control: a unit no run
        delivered is measured from its field, under the field's name."""
        self._archive("RUN-0", 1, ["BG0001"], self.base)
        self._open_run(["BG0001"])
        self._write_bug(self.first)
        self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
            f"**Small-change:** {self.first}\n", f"**Small-change:** {self.first}\n"
            f"> **Small-change-delivered:** {self.first} (RUN-0)\n"), encoding="utf-8")
        self.assertIn(f"Diff against the base commit of RUN-0: git diff {self.base} -- {AFFECTS}",
                      self._brief().stdout)
        self._write_bug(self.first)
        self.assertIn("Diff against the base commit its `Small-change` field recorded: "
                      f"git diff {self.first} -- {AFFECTS}", self._brief().stdout)

    def test_the_diff_line_names_where_the_base_came_from(self) -> None:
        """BG2198. RUN-0 delivered the unit and an ended RUN-A named it since. MUTANTS: the
        latest run to name the unit is given for one that delivered it; the field is named
        though it holds no such commit, or though the unit has no field; a base whose run has no
        record is called that run's."""
        def says(source: str, base: str) -> None:
            self.assertIn(f"Diff against {source}: git diff {base} -- {AFFECTS}",
                          self._brief().stdout)

        def mark(text: str) -> None:
            self.bug.write_text(self.bug.read_text(encoding="utf-8").replace(
                "> **Severity:**", f"> **Small-change-delivered:** {text}\n> **Severity:**"),
                encoding="utf-8")
            self.assertIn("Small-change-delivered", self.bug.read_text(encoding="utf-8"))

        self._archive("RUN-0", 1, ["BG0001"], self.base)
        self._end_run(["BG0001"], self.head)
        self._write_bug(None)
        mark(f"{self.first} (RUN-0)")
        says("the base commit of RUN-0", self.base)
        self._write_bug(self.head)       # taken back to the path, from a commit after that run
        mark(f"{self.first} (RUN-0)")
        says("the base commit its `Small-change` field recorded", self.head)
        self._write_bug(None)
        mark(f"{self.first} (RUN-GONE)")
        says("the base commit its `Small-change-delivered` field recorded", self.first)
        self._write_bug(None)
        says("the base commit of RUN-A", self.head)

    def test_runs_opened_in_one_second_are_read_in_the_order_they_were_archived(self) -> None:
        """BG2165. MUTANT: the random run id breaks the tie, so the older run's base answers."""
        self._write_bug(None)
        for first, second in (("RUN-A", "RUN-Z"), ("RUN-Y", "RUN-B")):
            for at, (run, base) in enumerate(((first, self.first), (second, self.base)), 1):
                self._archive(run, 1, ["BG0001"], base)
                os.utime(self.root / "sdlc-studio" / ".local" / "run-archive" / f"{run}.json",
                         ns=(at, at))
            with self.subTest(newest=second):
                self.assertEqual(self.base, self._lib("unit_run_base_ref", "BG0001"))
            for run in (first, second):
                (self.root / "sdlc-studio" / ".local" / "run-archive" / f"{run}.json").unlink()

    #: One call into the shipped library: `<function> <root> <arguments>`.
    LIB = ("import sys; sys.path.insert(0, sys.argv[1]); from lib import run_state as r; "
           "out = getattr(r, sys.argv[2])(*sys.argv[3:]); "
           "print(out if isinstance(out, str) else '')")

    def _lib(self, function: str, *args: str) -> str:
        proc = subprocess.run([sys.executable, "-B", "-c", self.LIB, str(SCRIPTS), function,
                               str(self.root), *args], capture_output=True, text=True,
                              check=False, timeout=120)
        self.assertEqual(0, proc.returncode, proc.stderr)
        return proc.stdout.strip()

    def test_a_unit_taken_and_dropped_is_measured_from_the_base_it_had(self) -> None:
        """BG2150 AC3. The run that took the unit and dropped it answers for it no longer,
        whether or not work on it landed meanwhile; the field it kept does, and covers that
        work. Reopening the run after a close leaves its archived copy naming the unit, which
        answers nothing either. MUTANTS: a run that dropped the unit still answers; the archived
        copy of the live run does. While the run holds the unit the field's base answers too,
        since it is the earlier (BG2175)."""
        for landed, reopened in ((False, False), (True, False), (True, True)):
            with self.subTest(landed=landed, reopened=reopened):
                self._write_bug(self.base)
                opened = self._head()
                self._lib("open_run")
                self._lib("add_to_batch", "BG0001")
                self.assertEqual(opened, self._lib("unit_run_base_ref", "BG0001"))
                self.assertEqual(self.base, self._lib("unit_base_ref", "BG0001"))
                if landed:
                    (self.root / "src" / "app.py").write_text(
                        f"fixed\nlanded {reopened}\n", encoding="utf-8")
                    gitutil.git(["add", "src"], self.root)
                    gitutil.git(["commit", "-q", "-m", "fix(BG0001): landed"], self.root)
                if reopened:
                    self._lib("close_run", "stopped")
                    self._lib("reopen_run", "evidence owed")
                self._lib("drop_from_batch", "BG0001", "not now")
                self.assertEqual("", self._lib("unit_run_base_ref", "BG0001"))
                self.assertEqual(self.base, self._lib("unit_base_ref", "BG0001"))
                brief = self._brief().stdout
                self.assertIn(f"git diff {self.base} -- {AFFECTS}", brief)
                self.assertEqual(landed, "+landed" in brief)
                self._lib("close_run", "stopped")


if __name__ == "__main__":
    unittest.main()
