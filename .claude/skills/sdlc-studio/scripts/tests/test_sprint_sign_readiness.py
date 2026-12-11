"""US1434: `sprint sign` refuses a run the close recorded as not ready, and seals nothing.

These run the real `sprint close` and `sprint sign` on BG0848's close-and-sign fixture
(`test_lean_sign._SignMovesRun`). The close's verdict is the one `sprint_report.readiness`
returns, held in run state under `CLOSE_READINESS`; a waived and re-closed run records a ready one.

MUTANTS, each of which a test here fails on: (1) sign never reads the verdict and seals an
unready run (AC1); (2) sign names only the first item, or none; (3) a refused sign still moves a
unit or writes the outcome; (4) a ready verdict is refused too; (5) a STOP-SHIP known issue
refuses the seal (AC2).
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lean_sign as signing  # noqa: E402 - the close-and-sign fixture, shared

run_state = signing.run_state
sprint = signing.sprint

IDS = ("stage-a", "figure-b", "late-c")


def _checklist(waived: tuple = ()) -> dict:
    """A checklist of one NOT RUN, one UNANSWERED and one EXPIRED row, a not-measured row and a
    row that ran; each id in `waived` is waived instead."""
    import sprint_report  # noqa: PLC0415

    def row(rid, state):
        return {"id": rid, "kind": sprint_report.STAGE, "title": rid, "state": state,
                "value": "v", "detail": "", "waiver": "D0001" if rid in waived else None}
    rows = [row("stage-a", sprint_report.NOT_RUN), row("figure-b", sprint_report.UNANSWERED),
            row("late-c", sprint_report.EXPIRED), row("quiet-d", sprint_report.UNMEASURABLE),
            row("fine-e", sprint_report.RAN)]
    for r in rows:
        if r["id"] in waived:
            r["state"] = sprint_report.WAIVED
    return {"ok": True, "id": "RETRO9100", "items": rows, "expired": [], "not_measured": [],
            "outstanding": [], "pending_in_close": []}


class SignReadinessTests(unittest.TestCase):
    def _closed(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        run = signing._SignMovesRun(tmp.name)
        env = unittest.mock.patch.dict(os.environ, run.env, clear=True)
        env.start()
        self.addCleanup(env.stop)
        run.build()
        return run, run.close()

    def _record(self, run, waived: tuple = ()) -> None:
        """What a close over `_checklist(waived)` records: the verdict from the one function."""
        import sprint_report  # noqa: PLC0415
        run_state.update(run.root, **{
            sprint_report.CLOSE_READINESS: sprint_report.readiness(_checklist(waived))})

    def _sign(self, run, report: str):
        run.spend(3000)
        with unittest.mock.patch.object(run_state, "_unit_clock",
                                        lambda: "2026-09-30T10:00:00Z"), \
                unittest.mock.patch.object(sprint, "_principal_refusals", lambda *a, **k: []):
            return signing._run(run.root, "sign", "--report", report, "--principal", "Darren")

    def test_refuses_each_unwaived_item_and_seals_nothing(self) -> None:
        run, report = self._closed()
        self._record(run)
        before = {u: run.status(u) for u in run.UNITS}
        rc, out, err = self._sign(run, report)
        self.assertEqual(2, rc, out + err)
        for rid in IDS:
            self.assertIn(f"sign REFUSED: {rid} is ", err)
        self.assertNotIn("quiet-d", err)
        self.assertIn("nothing is sealed", err)
        self.assertEqual(before, {u: run.status(u) for u in run.UNITS})
        state = run_state.read(run.root)
        self.assertNotIn(state.get("outcome"), run_state.CLOSED)
        self.assertFalse(state.get("signature"), state)
        # Control: the same run, one item waived and re-closed, still refuses the other two.
        self._record(run, waived=("stage-a",))
        rc, _out, err = self._sign(run, report)
        self.assertEqual(2, rc)
        self.assertNotIn("stage-a is", err)
        self.assertIn("figure-b is ", err)

    def test_waived_and_reclosed_run_signs_and_stop_ship_still_seals(self) -> None:
        run, report = self._closed()
        self._record(run, waived=IDS)
        rc, out, err = self._sign(run, report)
        self.assertEqual(0, rc, out + err)
        self.assertNotIn("not ready to sign", err)
        self.assertIn(run_state.read(run.root).get("outcome"), run_state.CLOSED)
        # STOP-SHIP is a shown verdict, never a refusal: a ready run holding one seals over it.
        import sprint_report  # noqa: PLC0415
        stop = [{"source": "checklist", "stop_ship": True, "detail": "BG0009 is ruled STOP-SHIP"}]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            signing._state(root, close_known_issues=stop, **{
                sprint_report.CLOSE_READINESS: sprint_report.readiness(_checklist(IDS))})
            rc, out, err = signing._sign(root)
            self.assertEqual(0, rc, err)
            self.assertIn("STOP-SHIP known issue on RPT0001: BG0009", out)
            self.assertEqual("goal-reached", signing._read(root)["outcome"])
        # Control: the same STOP-SHIP on a run that is not ready is refused for the items.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            signing._state(root, close_known_issues=stop, **{
                sprint_report.CLOSE_READINESS: sprint_report.readiness(_checklist())})
            rc, _out, err = signing._sign(root)
            self.assertEqual(2, rc)
            self.assertIn("sign REFUSED: stage-a is not-run", err)
            self.assertEqual("running", signing._read(root)["outcome"])


class GoalPanelCloseOrderTests(unittest.TestCase):
    """US1435 AC1, at the close's own order: the checklist step runs BEFORE the goal panel is
    recorded, so the verdict the close files and `sprint sign` reads must be re-read after it.

    MUTANTS: (1) the close never recomputes readiness after recording the panel (a silent panel
    files READY); (2) the previous attempt's `close_goal_judgement` is not cleared before the
    chain (a re-close whose panel answers still files NOT READY)."""

    SILENT = "UNANSWERED over 1 clause(s), 2 seat(s); UNANSWERED (2 seat(s) silent): the goal"
    ANSWERED = "achieved over 1 clause(s), 2 seat(s); achieved: the goal"

    def _close(self, root: Path, panel: str) -> dict:
        import test_lean_close as lean  # noqa: PLC0415 - the close fixture, shared

        def judge(_root, _state, seats=None, record=None):
            record["panel"] = panel
            return []
        # The module the close resolves NOW (`lean._live`), not the one held from import time: a
        # sibling suite that reloads `sprint` leaves a patch on the held one unread.
        with unittest.mock.patch.object(lean._live("sprint"), "close_goal_judgement", judge):
            rc, out, err = lean._close(root, real=("checklist",))
        self.assertEqual(0, rc, out + err)
        return run_state.read(root)

    def _ids(self, state: dict) -> list:
        import sprint_report  # noqa: PLC0415
        return state[sprint_report.CLOSE_READINESS]["ids"]

    def test_a_silent_panel_on_a_first_close_files_not_ready_and_a_re_close_that_answers_files_ready(
            self) -> None:
        import test_lean_close as lean  # noqa: PLC0415
        import sprint_report  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            lean._fixture(root)
            # The retro names the batch, so the report finds this run's goal and verdict.
            retro = root / "sdlc-studio" / "retros" / "RETRO0001-lean.md"
            retro.write_text(retro.read_text(encoding="utf-8").replace(
                "> **Date:** 2026-09-23\n", "> **Date:** 2026-09-23\n> **Batch:** US0101\n"),
                encoding="utf-8")
            state = self._close(root, self.SILENT)
            self.assertIn("goal-judged", self._ids(state))
            self.assertIn("NOT READY", state[sprint_report.CLOSE_READINESS]["line"])
            refusal = lean._live("sprint")._unready_refusal(state)
            self.assertTrue(any(r.startswith("goal-judged is not-run") for r in refusal), refusal)
            filed = Path(root, "sdlc-studio", "reports")
            self.assertTrue(any("NOT READY TO SIGN" in f.read_text(encoding="utf-8")
                                for f in filed.rglob("*.md")), "the filed report reads READY")
            # The close is run again and the panel now answers: the first attempt's silent
            # panel is not read, and the verdict is not held on goal-judged.
            state = self._close(root, self.ANSWERED)
            self.assertNotIn("goal-judged", self._ids(state))
            refusal = lean._live("sprint")._unready_refusal(state)
            self.assertFalse(any(r.startswith("goal-judged") for r in refusal), refusal)
            # Nor does the checklist step carry it to the report as a known issue.
            self.assertNotIn("goal-judged", str(state.get("close_known_issues")), state)

    def _prior_panel_root(self, root: Path) -> None:
        """A run whose previous close attempt recorded a silent goal panel, with the retro naming
        the batch so the checklist finds the run's goal and verdict."""
        import test_lean_close as lean  # noqa: PLC0415
        import sprint_report  # noqa: PLC0415
        lean._fixture(root, **{sprint_report.CLOSE_GOAL_JUDGEMENT: {"panel": self.SILENT}})
        retro = root / "sdlc-studio" / "retros" / "RETRO0001-lean.md"
        retro.write_text(retro.read_text(encoding="utf-8").replace(
            "> **Date:** 2026-09-23\n", "> **Date:** 2026-09-23\n> **Batch:** US0101\n"),
            encoding="utf-8")

    def test_a_re_close_dry_run_does_not_read_the_previous_attempts_panel(self) -> None:
        """BG1854 AC1. Mutant: the preview reads the recorded panel, so a re-close whose seats
        have answered since is told goal-judged blocks."""
        import test_lean_close as lean  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._prior_panel_root(root)
            mod = lean._live("sprint")
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                result = json.dumps(mod.close_dry_run(root, "RETRO0001"))
            self.assertNotIn("goal panel silent", result)
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                mod.main(["close", "--dry-run", "--retro", "RETRO0001", "--root", str(root)])
            self.assertNotIn("goal panel silent", out.getvalue())

    def test_a_re_close_preflight_ignores_the_previous_panel_and_writes_nothing(self) -> None:
        """BG1854 AC2. Mutants: the pre-flight reads the recorded panel; or it clears the
        recorded judgement in the run state to avoid reading it."""
        import test_lean_close as lean  # noqa: PLC0415
        import sprint_report  # noqa: PLC0415
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._prior_panel_root(root)
            mod = lean._live("sprint")
            before = run_state.read(root)
            reader = sprint_report._run_record
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()):
                pre = mod.close_preflight(root, "RETRO0001", record_cost=False)
                rows = mod._checklist_blockers(root, "RETRO0001", before)
            self.assertIs(reader, sprint_report._run_record, "the pre-flight left its reader")
            text = json.dumps([pre["blockers"], rows])
            self.assertNotIn("goal-judged", text)
            self.assertEqual({"panel": self.SILENT},
                             run_state.read(root)[sprint_report.CLOSE_GOAL_JUDGEMENT])
            self.assertEqual(before, run_state.read(root))
            # the record is still read by everything that is not this preview
            self.assertEqual({"panel": self.SILENT}, before[sprint_report.CLOSE_GOAL_JUDGEMENT])


if __name__ == "__main__":
    unittest.main()
