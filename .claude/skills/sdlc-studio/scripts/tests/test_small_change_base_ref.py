"""The brief, revert-check and the line-coverage report read one base for a unit: the run that
holds it, else the commit its `Small-change` field recorded, never a run about other work.
Each test drives the shipped CLIs against a throwaway git tree."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/run_state.py
SCRIPTS = Path(__file__).resolve().parent.parent


def _bug(base: str | None) -> str:
    field = f"> **Small-change:** {base}\n" if base else ""
    return ("# BG0001: a small fix\n\n> **Status:** In Progress\n> **Severity:** Low\n"
            f"{field}> **Affects:** src/app.py\n\n## Acceptance Criteria\n\n"
            "- **AC1:** the app says fixed\n  - **Verify:** shell grep -q fixed src/app.py\n")


class SmallChangeBaseRefTests(unittest.TestCase):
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

    def _write_bug(self, base: str | None) -> None:
        self.bug.write_text(_bug(base), encoding="utf-8")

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

    def test_the_brief_names_the_recorded_base(self) -> None:
        """AC1. MUTANT: the brief reads only the run's ref, so a unit no run names gets no
        base line."""
        proc = self._brief()
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(f"git diff {self.base} -- src/app.py", proc.stdout)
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
        """AC3. MUTANT: the unit's own field is preferred over the run that holds the unit."""
        self._open_run(["BG0001"])
        proc = self._brief()
        self.assertEqual(0, proc.returncode, proc.stderr)
        self.assertIn(f"git diff {self.head} -- src/app.py", proc.stdout)
        self.assertNotIn(f"git diff {self.base} ", proc.stdout)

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
        self.assertIn(f"git diff {self.base} -- src/app.py", brief.stdout)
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
        self.assertIn(f"git diff {self.first} -- src/app.py", brief.stdout)
        self.assertIn("the run's base commit", brief.stdout)

    def test_a_run_that_redelivered_the_unit_overrides_a_stale_recorded_base(self) -> None:
        """A run opened after the field was recorded, whose uncovered edit is beneath no
        criterion, has ended: its later base is the unit's. MUTANT: the field always wins."""
        (self.root / "src" / "app.py").write_text("fixed\nuncovered\n", encoding="utf-8")
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "an uncovered edit"], self.root)
        self._end_run(["BG0001"], self.head)
        brief = self._brief()
        self.assertIn(f"git diff {self.head} -- src/app.py", brief.stdout)
        self.assertIn(f"revert-check --unit BG0001 --base {self.head}", brief.stdout)
        self.assertIn("the run's base commit", brief.stdout)
        proc = self._cli("verify_ac.py", "revert-check", "--unit", "BG0001")
        self.assertEqual(1, proc.returncode, proc.stdout + proc.stderr)

    def test_a_unit_with_no_base_does_not_blame_only_a_missing_run(self) -> None:
        """The no-base line says the unit's own field records none either."""
        self._write_bug(None)
        self.assertIn("Its `Small-change` field records none either.", self._brief().stdout)


if __name__ == "__main__":
    unittest.main()
