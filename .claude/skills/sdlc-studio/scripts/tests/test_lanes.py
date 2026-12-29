"""What a landing and a review dispatch say of a repair, in `lib/lanes.py`.

BG2253: a landing of a remade worktree that can name no agent says the repair's cost has no role.
BG2256: a review of a repair raised above the review tier says the reviewer is a lower tier.

The landing cases drive `sprint.py lane land` against `test_lane_land`'s throwaway repository;
the review cases a bare project holding one unit and its ledger rows.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402
import test_lane_land as landing  # noqa: E402 - the landing fixture, not its cases

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from lib import lanes  # noqa: E402

critic = loader.load_script("critic")
loader.load_script("sprint")

A = landing.A
NO_ROLE = "so the repair agent's cost has no role"


class UnnamedRepairAgentTests(landing._LaneFixture):

    def _round(self, *extra: str, body: str = "A = 3\n") -> subprocess.CompletedProcess:
        self._stage("src/a.py", body)
        self._hand_in()
        return subprocess.run(
            [sys.executable, "-B", str(landing.SPRINT), "lane", "land", "--worktree",
             str(self.wt), "--units", A, *extra, "--root", str(self.root)],
            capture_output=True, text=True, timeout=600, cwd=str(self.root), env=self._env(),
            check=False)

    def test_a_landing_with_no_agent_id_says_so(self) -> None:
        """MUTANTS: no warning at all; a warning on the first landing; one despite `--agent`;
        the refused attempt's record losing that the worktree was remade."""
        first = self._round(body="A = 2\n")
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self.assertNotIn(NO_ROLE, first.stdout + first.stderr)
        lanes.restore_for_repair(self.root, A)
        # refused by the hook, then landed again: still the worktree the repair remade
        self._stage("src/refuse.py", "R = 1\n")
        refused = self._round()
        self.assertNotEqual(0, refused.returncode, refused.stdout + refused.stderr)
        landing.gitutil.git(["rm", "-q", "-f", "src/refuse.py"], self.wt)
        second = self._round()
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        self.assertIn(NO_ROLE, second.stderr)
        self.assertIn(f"sprint.py lane return --units {A} --agent <id>", second.stderr)
        self.assertNotIn("external-text", second.stderr)
        lanes.restore_for_repair(self.root, A)
        named = self._round("--agent", "a1b2", body="A = 4\n")
        self.assertEqual(0, named.returncode, named.stdout + named.stderr)
        self.assertNotIn(NO_ROLE, named.stdout + named.stderr)

    def test_a_second_repair_is_not_priced_by_the_first_ones_run(self) -> None:
        """MUTANT: a finished landing's `remade` time read for the next repair, so the first
        repair's `lane run` record is counted for a second one no agent is named for."""
        self.assertEqual(0, self._round(body="A = 2\n").returncode)
        built = (self.root / lanes.LANDED / lanes.LAND_RECORD.format(name=self.wt.name)).stat()
        lanes.restore_for_repair(self.root, A)
        record = self.root / lanes.RUN_RECORDS / A / "s1.json"
        record.parent.mkdir(parents=True)
        record.write_text(json.dumps({"repair": True, "worktree": str(self.wt)}),
                          encoding="utf-8")
        # the run is dated at the build's landing: after it, and before the first repair's
        os.utime(record, ns=(built.st_atime_ns, built.st_mtime_ns))
        first = self._round()
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self.assertNotIn(NO_ROLE, first.stderr)
        lanes.restore_for_repair(self.root, A)
        second = self._round(body="A = 4\n")
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        self.assertIn(NO_ROLE, second.stderr)

    def test_a_repair_lane_run_recorded_is_not_called_roleless(self) -> None:
        """MUTANT: the `lane run` record not asked, so a priced repair is said to have no role."""
        self.assertEqual(0, self._round(body="A = 2\n").returncode)
        lanes.restore_for_repair(self.root, A)
        record = self.root / lanes.RUN_RECORDS / A / "s1.json"
        record.parent.mkdir(parents=True)
        record.write_text(json.dumps({"repair": True, "worktree": str(self.wt)}),
                          encoding="utf-8")
        done = self._round()
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertNotIn(NO_ROLE, done.stdout + done.stderr)


class AgentNamedWorktreeTests(landing._LaneFixture):
    WORKTREE = "agent-a1b2c3"

    def test_a_worktree_whose_name_gives_the_id_says_nothing(self) -> None:
        """MUTANT: the warning keyed on `--agent` alone, not on the id the name gives."""
        for body in ("A = 2\n", "A = 3\n"):
            self._stage("src/a.py", body)
            self._hand_in()
            done = self._land(A)
            self.assertEqual(0, done.returncode, done.stdout + done.stderr)
            self.assertNotIn(NO_ROLE, done.stdout + done.stderr)
            lanes.restore_for_repair(self.root, A)


class RaisedRepairTests(unittest.TestCase):

    def project(self, reviewer: str, rejects: int = 1, limit: int = 1) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        config = ("routing:\n  models:\n    medium: model-m\n    large: model-l\n"
                  "    xlarge: model-x\n  roles:\n    builder: medium\n    repair: medium\n"
                  f"    reviewer: {reviewer}\n  escalation:\n    max_same_tier: {limit}\n")
        landing._write(root, "sdlc-studio/.config.yaml", config)
        landing._story(root, A, "src/a.py")
        for _ in range(rejects):
            critic.record_verdict(root, A, "REJECT", reviewer="qa-seat (qa)", author="builder",
                                  issues="[new] it is red")
        return root

    def dispatches(self, root: Path) -> tuple[str, str]:
        """What `lane review` prints, and the reviewer line a repair's landing writes."""
        done = subprocess.run(
            [sys.executable, "-B", str(landing.SPRINT), "lane", "review", "--units", A,
             "--root", str(root)], capture_output=True, text=True, timeout=300, check=False)
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        return done.stdout, lanes._reviewer_line(root, A) or ""

    def test_a_weaker_reviewer_is_named(self) -> None:
        """MUTANTS: either dispatch silent; the matching tier not suggested; `<` read as `<=`
        (a matching review tier warned); a higher review tier warned; a repair never
        raised warned; the reviewer line broken in two, which its fingerprint cannot strip."""
        said = "reviewer is a lower tier than its author"
        review, line = self.dispatches(self.project("medium"))
        for text in (review, line):
            self.assertIn(said, text)
            self.assertIn("the matching review tier is large (model model-l)", text)
        self.assertNotIn("\n", line)
        self.assertTrue(line.startswith(critic.REVIEWER_LINE), line)
        for reviewer, rejects, limit in (("large", 1, 1), ("xlarge", 1, 1), ("medium", 1, 2),
                                         ("medium", 0, 1)):
            with self.subTest(reviewer=reviewer, rejects=rejects, limit=limit):
                review, line = self.dispatches(self.project(reviewer, rejects, limit))
                self.assertNotIn(said, review + line)


if __name__ == "__main__":
    unittest.main()
