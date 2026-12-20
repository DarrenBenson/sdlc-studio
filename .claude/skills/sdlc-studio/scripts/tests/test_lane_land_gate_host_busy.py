"""US1369: a land waits for, or names, a push gate holding the gate host before its hooks start.

`sprint lane land` commits through the repository's hooks under a 1800 s bound. Where
`sdlc.gateHost` is set and a push gate holds the gate host, those hooks wait on the host's lock
and were stopped by the bound in run twenty-nine. A gate writes `sdlc-gate-busy` in the clone's
git common directory while it runs (`lanes.GATE_BUSY_MARKER`); the land reads it first. Each case
runs `sprint.py lane land` as its own process on `test_lane_land`'s throwaway repository, with
the wait and its poll shrunk in that process, the gate host named through git's own environment
config (never a config write), and a pre-commit stub that records whether the hooks ran.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lane_land as base  # noqa: E402 - the lane fixture every landing case shares

A = base.A
#: the wait the land runs under, and its poll, in seconds
WAIT, POLL = 2, 0.1
#: `sprint.py` run as a command with the wait shrunk in its own process
LAND = ("import runpy, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from lib import lanes\n"
        f"lanes.GATE_HOST_WAIT = {WAIT}\n"
        f"lanes.GATE_POLL = {POLL}\n"
        "sys.argv = [sys.argv[2], *sys.argv[3:]]\n"
        "runpy.run_path(sys.argv[0], run_name='__main__')\n")


class LaneLandGateHostBusyTests(base._LaneFixture):

    def test_gate_host_probe_dir_matches_remote_gate_sh_gate_dir(self) -> None:
        """Mutants: the probe's directory spelt apart from remote-gate.sh's GATE_DIR; the probe
        built from a literal rather than the shared name."""
        import re  # noqa: PLC0415
        sys.path.insert(0, str(base.SCRIPTS))
        from lib import lanes  # noqa: PLC0415
        script = base.SCRIPTS.parents[3] / "tools" / "remote-gate.sh"
        found = re.findall(r'(?m)^GATE_DIR="([^"]+)"$', script.read_text(encoding="utf-8"))
        self.assertEqual(len(found), 1, "remote-gate.sh assigns GATE_DIR once")
        self.assertEqual(lanes.GATE_DIR, found[0])
        for leaf in ("run.lock", "run.holder"):
            self.assertIn(f"{found[0]}/{leaf}", lanes.GATE_HOST_PROBE)
        self.assertEqual(lanes.GATE_HOST_PROBE.count("/run."), 2, "every probe path uses GATE_DIR")

    def _marker(self) -> Path:
        return self.root / ".git" / "sdlc-gate-busy"

    def _hold(self, pid: int | None = None, since: float | None = None) -> None:
        self._marker().write_text(json.dumps(
            {"pid": os.getpid() if pid is None else pid,
             "since": time.time() if since is None else since}), encoding="utf-8")

    def _land_on(self, host: bool = True, until_held=None) -> subprocess.CompletedProcess:
        """The land as a command; `until_held`, when given, is called once the land has said it is
        waiting, so a case ends the gate's hold while the land waits on it."""
        env = self._env()
        if host:
            env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="sdlc.gateHost",
                       GIT_CONFIG_VALUE_0="gatehost.test")
        cmd = [sys.executable, "-B", "-c", LAND, str(base.SCRIPTS), str(base.SPRINT), "lane", "land",
               "--worktree", str(self.wt), "--units", A, "--root", str(self.root)]
        if until_held is None:
            return subprocess.run(cmd, capture_output=True, text=True, timeout=600,
                                  cwd=str(self.root), env=env, check=False)
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                              cwd=str(self.root), env=env) as proc:
            lines = []
            for line in proc.stdout:
                lines.append(line)
                if "held by a push gate" in line:
                    until_held()
            proc.wait(timeout=600)
        return subprocess.CompletedProcess(cmd, proc.returncode, "".join(lines), "")

    def _ready(self, value: int = 2) -> None:
        self._stage("src/a.py", f"A = {value}\n")
        self._hand_in()

    def _dead_pid(self) -> int:
        done = subprocess.Popen([sys.executable, "-c", "pass"])
        done.wait()
        return done.pid

    def test_a_land_waits_or_says_so_while_a_push_gate_holds_the_gate_host(self) -> None:
        """AC1. Mutants: the marker is not read; the land does not wait but starts its hooks;
        the wait has no bound; the refusal does not name the wait; a gate that ends is not seen."""
        self._ready()
        self._hold()
        refused = self._land_on()
        out = refused.stdout + refused.stderr
        self.assertNotEqual(0, refused.returncode, out)
        self.assertIn("held by a push gate", out)
        self.assertIn(f"held the gate host after {WAIT}s", out, "the refusal does not name the wait")
        self.assertEqual(0, self._hook_runs_in_the_worktree(),
                         "the commit's hooks ran while a push gate held the host")
        self.assertTrue(self.wt.exists(), "a refused land removed the worktree")
        # the gate ends while the land waits: it goes on and lands
        landed = self._land_on(until_held=self._marker().unlink)
        out = landed.stdout + landed.stderr
        self.assertEqual(0, landed.returncode, out)
        self.assertIn("held by a push gate", out)
        self.assertIn("push gate has finished", out)
        self.assertEqual(1, self._hook_runs_in_the_worktree())

    def test_a_stale_marker_does_not_block_a_land(self) -> None:
        """AC2. Mutants: a marker whose process is gone holds the land; one older than the stale
        bound does; an unreadable one does; the land does not say the marker was stale."""
        stale = {"a gate that died": dict(pid=self._dead_pid()),
                 "a gate older than the bound": dict(since=time.time() - 7 * 3600)}
        for value, (name, held) in enumerate(stale.items(), start=2):
            with self.subTest(name):
                self._ready(value)
                self._hold(**held)
                landed = self._land_on()
                out = landed.stdout + landed.stderr
                self.assertEqual(0, landed.returncode, out)
                self.assertIn("stale", out)
                self.assertNotIn("held by a push gate", out)
                self.assertEqual(1, self._hook_runs_in_the_worktree())
                self.log.unlink()
                self._reopen()
        # an unreadable marker is no live gate either
        self._ready(9)
        self._marker().write_text("not json", encoding="utf-8")
        landed = self._land_on()
        self.assertEqual(0, landed.returncode, landed.stdout + landed.stderr)
        self.assertIn("stale", landed.stdout + landed.stderr)

    def _reopen(self) -> None:
        base.gitutil.git(["worktree", "add", "-q", "-b", base.BRANCH, str(self.wt), "main"],
                         self.root)

    def test_without_a_gate_host_a_land_makes_no_check(self) -> None:
        """AC3. Mutant: the marker is read, and a held one waited on, whether or not the project
        names a gate host."""
        self._ready()
        self._hold()
        landed = self._land_on(host=False)
        out = landed.stdout + landed.stderr
        self.assertEqual(0, landed.returncode, out)
        self.assertNotIn("gate host", out)
        self.assertNotIn("stale", out)
        self.assertEqual(1, self._hook_runs_in_the_worktree())


if __name__ == "__main__":
    unittest.main()
