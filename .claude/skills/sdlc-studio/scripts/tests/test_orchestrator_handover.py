"""US1374: past its context budget the orchestrator hands over at the next wave boundary.

Driven through `drive._next_prompt`, the step `sprint.py drive step` ends a wave on, against a
throwaway run shaped as `test_resume_brief.Tree` shapes it. The meter's reading is the one thing
replaced: the real reader needs a harness transcript.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py -q
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sprint  # noqa: E402
from lib import cost_anatomy, drive, run_state  # noqa: E402
from test_resume_brief import Tree  # noqa: E402
import test_meter_reads_true as meter  # noqa: E402
import test_sprint_drive_step as stepped  # noqa: E402

OVER = {"context": 240_000, "source": "t.jsonl", "reason": None}
UNDER = {"context": 90_000, "source": "t.jsonl", "reason": None}
UNREAD = {"context": None, "source": None, "reason": "no session transcript (*.jsonl) in /x"}


class OrchestratorHandoverTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tree = Tree(self._tmp.name, ["US0001", "US0002"], [["US0001"], ["US0002"]])
        self.tree.accept("US0001")
        self.root = self.tree.root
        self.brief = self.root / sprint.RESUME_BRIEF_REL

    def boundary(self, reading, cannot_restart=None) -> str:
        state = run_state.read(self.root)
        with mock.patch.object(cost_anatomy, "session_context", return_value=reading):
            lines = drive._next_prompt(self.root, "US0001", state, {},  # noqa: SLF001
                                       cannot_restart=cannot_restart)
        return "\n".join(lines)

    def skips(self) -> list:
        return run_state.read(self.root).get("handover_skips") or []

    def test_past_the_budget_at_a_wave_boundary_the_run_writes_the_handover(self):
        said = self.boundary(OVER)
        self.assertTrue(self.brief.is_file(), said)
        self.assertIn("240,000", said)
        self.assertIn("150,000", said)
        self.assertIn("fresh context", said)
        self.assertIn("sprint.py resume", said)
        self.assertEqual([], self.skips())

    def test_below_the_budget_no_handover_is_asked(self):
        said = self.boundary(UNDER)
        self.assertFalse(self.brief.exists(), said)
        self.assertNotIn("fresh context", said)
        self.assertEqual([], self.skips())
        at = {"context": 150_000, "source": "t", "reason": None}
        said = self.boundary(at)
        self.assertFalse(self.brief.exists(), said)

    def test_a_skipped_handover_is_recorded_and_the_run_continues(self):
        for reading, cannot, why in ((UNREAD, None, "no session transcript"),
                                     (OVER, "this harness cannot restart", "cannot restart")):
            with self.subTest(why=why):
                said = self.boundary(reading, cannot)
                self.assertFalse(self.brief.exists(), said)
                self.assertIn("handover skipped", said)
                self.assertIn(why, said)
                self.assertIn("wave 1 of 2 has ended", said)  # the run continues
                self.assertIn(why, self.skips()[-1]["reason"])
        self.assertEqual(2, len(self.skips()))
        shown = io.StringIO()
        with mock.patch("sprint_report.main", return_value=0), redirect_stdout(shown):
            sprint.cmd_report(mock.Mock(root=self.root, id="RPT0001", format="markdown",
                                        tokens=None, elapsed_hours=None))
        self.assertIn("handover skipped", shown.getvalue())
        self.assertIn("cannot restart", shown.getvalue())

    def test_the_budget_is_configurable(self):
        with mock.patch.object(cost_anatomy, "_configured_budget", return_value=50_000):
            self.assertEqual(50_000, cost_anatomy.orchestrator_budget(self.root))
            self.assertIn("fresh context", self.boundary(UNDER))


class DriveStepWaveEndTests(stepped._StepFixture):  # noqa: SLF001
    """The real `sprint.py drive step` at the end of wave 1 of 2, the orchestrator's context
    set in the main transcript the meter reads."""

    ORDER = "sprint.py handoff"

    def end_wave_one(self, context: int) -> str:
        for agent, unit, body in (("a1", stepped.A, "A = 2\n"), ("b1", stepped.B, "B = 2\n")):
            self.builder(agent, unit, body)
            rc, out, err = self.step(agent)
            self.assertEqual(0, rc, out + err)
        self.verdict(stepped.A, stepped.APPROVE, by="ra")
        rc, out, err = self.step("ra")
        self.assertEqual(0, rc, out + err)
        story = self.root / "sdlc-studio" / "stories" / f"{stepped.C}-drive.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "**Status:** Ready", "**Status:** Done"), encoding="utf-8")
        stepped.gitutil.git(["commit", "-q", "-am", f"chore: {stepped.C} is done"], self.root)
        self.verdict(stepped.B, stepped.APPROVE, by="rb")
        meter._Transcripts._append(self.tx.main, self.tx._records(  # noqa: SLF001
            "msg_orchestrator_now", meter._usage(10, 100, 0, 0, context - 10),  # noqa: SLF001
            None, str(self.root)))
        rc, out, err = self.step("rb")
        self.assertEqual(0, rc, out + err)
        self.assertIn("wave 1 of 2 has ended", out)
        return out

    def test_below_the_budget_the_step_names_no_handoff(self) -> None:
        out = self.end_wave_one(90_000)
        self.assertNotIn(self.ORDER, out)
        self.assertNotIn("fresh", out)
        self.assertIn("the next wave starts in this context", out)
        self.assertFalse((self.root / sprint.RESUME_BRIEF_REL).exists())

    def test_above_the_budget_the_step_names_the_one_handover(self) -> None:
        out = self.end_wave_one(240_000)
        self.assertTrue((self.root / sprint.RESUME_BRIEF_REL).is_file(), out)
        self.assertIn("Continue in a fresh context with `sprint.py resume`", out)
        self.assertIn("the next wave starts in a fresh context with `sprint.py resume`", out)
        self.assertNotIn(self.ORDER, out)  # one restart order, not two
        self.assertNotIn("in this context", out)


if __name__ == "__main__":
    unittest.main()
