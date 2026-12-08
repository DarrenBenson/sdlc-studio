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

if __name__ == "__main__":
    unittest.main()
