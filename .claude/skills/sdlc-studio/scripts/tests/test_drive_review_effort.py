"""`sprint drive`'s headless review carries the plan's stamped reviewer effort where the harness's
command can, and records what it did not carry, so the sprint report never states a reviewer
effort that was not applied.

The effort table `lanes.HEADLESS_EFFORT_FLAGS` is empty today, so each test patches it.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import drive, lanes

UNIT = "US0001"
RUN = "RUN-01DRIVEREVIEW"


class DriveReviewEffortTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        plan = self.root / lanes.PLAN
        plan.parent.mkdir(parents=True)
        plan.write_text(json.dumps({"batch": [
            {"id": UNIT, "effort": {"builder": "low", "reviewer": "high"}}]}), encoding="utf-8")
        (self.root / "sdlc-studio" / ".local" / "run-state.json").write_text(
            json.dumps({"run_id": RUN}), encoding="utf-8")
        self.verdict = self.root / "verdict.txt"
        self.cmds: list[list[str]] = []

    def review(self, flags: dict[str, str]) -> str:
        """Run drive's review step for the unit on a stub harness, under the effort table
        `flags`; its line. The stub reviewer writes the verdict and records its command."""
        def run(cmd, **_kw):
            self.cmds.append(list(cmd))
            self.verdict.write_text("VERDICT: APPROVE\n", encoding="utf-8")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        wave = drive._Wave(self.root, "claude", None, None, [UNIT])  # noqa: SLF001
        ctx = {"brief": "the brief", "verdict": self.verdict}
        with unittest.mock.patch.dict(lanes.HEADLESS_EFFORT_FLAGS, flags, clear=True), \
                unittest.mock.patch.object(drive.shutil, "which", return_value="/bin/claude"), \
                unittest.mock.patch.object(lanes, "_run_in_group", side_effect=run):
            return drive._review(wave, UNIT, ctx)  # noqa: SLF001

    def test_review_command_carries_stamped_reviewer_effort(self) -> None:
        """AC1. MUTANTS: the review built with no effort; the builder's stamp (low) read in
        place of the reviewer's (high)."""
        self.review({"claude": "--effort"})
        self.assertEqual(1, len(self.cmds))
        cmd = self.cmds[0]
        at = cmd.index("--effort")
        self.assertEqual("high", cmd[at + 1], cmd)
        self.assertNotIn("low", cmd)

    def test_stamped_effort_reads_the_role_it_is_asked_for(self) -> None:
        """MUTANT: the role argument ignored, so the reviewer read the builder's stamp."""
        self.assertEqual("low", lanes.stamped_effort(self.root, UNIT))
        self.assertEqual("low", lanes.stamped_effort(self.root, UNIT, "builder"))
        self.assertEqual("high", lanes.stamped_effort(self.root, UNIT, "reviewer"))
        self.assertIsNone(lanes.stamped_effort(self.root, "US0009", "reviewer"))

    def test_a_review_whose_command_carried_no_effort_is_recorded_not_applied(self) -> None:
        """MUTANTS: no record written; a record written when the command did carry the effort;
        the record's run id dropped."""
        self.review({})
        self.assertEqual({UNIT: ["claude"]}, lanes.review_effort_not_applied(self.root, RUN))
        self.assertEqual({}, lanes.review_effort_not_applied(self.root, "RUN-01OTHER"))
        self.assertEqual({}, lanes.effort_not_applied(self.root, RUN),
                         "a review is not a builder's lane record")

    def test_a_review_that_carried_the_effort_is_not_recorded_as_not_applied(self) -> None:
        self.review({"claude": "--effort"})
        self.assertEqual({}, lanes.review_effort_not_applied(self.root, RUN))

    def test_a_review_stamped_inherit_asked_for_nothing(self) -> None:
        """MUTANT: the `inherit` exemption dropped from the review's record."""
        (self.root / lanes.PLAN).write_text(json.dumps({"batch": [
            {"id": UNIT, "effort": {"builder": "low", "reviewer": "inherit"}}]}),
            encoding="utf-8")
        self.review({})
        self.assertEqual({}, lanes.review_effort_not_applied(self.root, RUN))
        self.assertNotIn("--effort", self.cmds[0])


if __name__ == "__main__":
    unittest.main()
