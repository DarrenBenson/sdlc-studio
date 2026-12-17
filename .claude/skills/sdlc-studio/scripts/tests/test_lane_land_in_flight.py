"""BG2076: a unit landed by `sprint lane land` is no longer in flight, and a lane agent's cost is
counted under the role its brief gave it.

The landing cases drive `sprint.py lane land` and `sprint.py lane brief` through their entry point
against the throwaway repository `test_lane_land` builds.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lane_land as lane_land  # noqa: E402 - the fixture repository, its hook and its lane

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from lib import cost_anatomy, run_state  # noqa: E402

A, B = lane_land.A, lane_land.B


class LandedLaneTests(lane_land._LaneFixture):

    def _open_run_in_flight(self, *units: str) -> None:
        run_state.write(self.root, {**run_state.read(self.root), "run_id": "RUN-BG2076"})
        for unit in units:
            run_state.record_lane_start(self.root, unit, "engineering")

    def _in_flight(self) -> set[str]:
        return {r["unit"] for r in run_state.lanes_in_flight(self.root)}

    def _brief(self, unit: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-B", str(lane_land.SPRINT), "lane", "brief", "--units", unit,
             "--root", str(self.root)],
            capture_output=True, text=True, timeout=600, cwd=str(self.root),
            env=self._env(), check=False)

    def _land_a(self) -> None:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_landed_unit_is_not_in_flight(self) -> None:
        self._open_run_in_flight(A, B)
        self._land_a()
        self.assertEqual({B}, self._in_flight())
        r = self._brief(B)
        self.assertNotIn(f"{A} was briefed", r.stderr)
        self.assertNotIn(A, r.stderr.split("in flight:")[-1] if "in flight:" in r.stderr else "")

    def test_a_refused_landing_leaves_the_unit_in_flight(self) -> None:
        self._open_run_in_flight(A)
        self._stage("src/a.py", "A = 2\n")
        self._stage("src/refuse.py", "X = 1\n")
        self._hand_in()
        r = self._land(A)
        self.assertEqual(1, r.returncode, r.stdout + r.stderr)
        self.assertEqual({A}, self._in_flight())

    def test_a_lane_agent_is_counted_under_the_role_it_was_briefed_for(self) -> None:
        brief = "Unit: X\nObligations on this lane:\n  Hand in, under sdlc-studio/.local/lane/ at"
        repair = brief + "\n--- REPAIR: what this repair of X answers, quoted verbatim ---"
        with tempfile.TemporaryDirectory() as tmp:
            made = {}
            for name, text in (("b", brief), ("r", repair), ("o", "do something else")):
                path = Path(tmp) / f"agent-{name}.jsonl"
                path.write_text(json.dumps({"type": "user", "message": {
                    "role": "user", "content": text}}) + "\n", encoding="utf-8")
                made[name] = cost_anatomy.spawned_lane_role(path)
        self.assertEqual({"b": "builder", "r": "repair", "o": None}, made)


if __name__ == "__main__":
    unittest.main()
