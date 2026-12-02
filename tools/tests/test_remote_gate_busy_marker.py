"""US1369: a push gate holds a busy marker for the life of its run.

`tools/remote-gate.sh` writes `sdlc-gate-busy` in the clone's git common directory before the
remote run starts, and removes it on every exit, so `sprint lane land` can wait on a gate it
would otherwise meet as a commit timeout. The fixture is `test_remote_gate_push`'s throwaway
clone and stubbed transport; the stub gate on the fake host reads the marker WHILE it runs and
records what it saw, so a marker written late, or left behind, shows.
"""
# test-census-subject: tools/remote-gate.sh
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import textwrap
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_remote_gate_push as base  # noqa: E402 - the clone, bare origin and stub transport

MARKER = "sdlc-gate-busy"

#: The gate, as the host runs it: records the marker it finds at the clone it was sent from, and
#: where a `hold` file exists in the clone, says it started and waits to be stopped.
STUB_GATE = textwrap.dedent('''
    import json, os, sys, time
    from pathlib import Path
    clone = Path({clone!r})
    marker = clone / ".git" / {marker!r}
    try:
        seen = json.loads(marker.read_text())
    except (OSError, ValueError):
        seen = None
    Path(os.environ["STUB_GATE_LOG"]).open("a").write(
        json.dumps({{"argv": sys.argv[1:], "marker": seen}}) + "\\n")
    if (clone / "hold").exists():
        (clone / "started").write_text("1")
        time.sleep(60)
    verdict = int((Path.cwd() / "verdict").read_text().strip())
    raise SystemExit(verdict)
''')


class RemoteGateBusyMarkerTests(unittest.TestCase):

    def setUp(self) -> None:
        self.fx = base._HostClone()
        self.addCleanup(self.fx.cleanup)
        self.marker = self.fx.clone / ".git" / MARKER
        gate = self.fx.clone / ".claude/skills/sdlc-studio/scripts/gate.py"
        gate.write_text(STUB_GATE.format(clone=str(self.fx.clone), marker=MARKER), encoding="utf-8")
        self.fx.commit("a gate that reads the marker")

    def _seen(self) -> list[dict]:
        return [json.loads(line) for line in self.fx._lines("gate.log")]

    def _env(self) -> dict:
        fx = self.fx
        return {**os.environ, "PATH": str(fx.path()), "STUB_SSH_LOG": str(fx.tmp / "ssh.log"),
                "STUB_GATE_LOG": str(fx.tmp / "gate.log"), "STUB_PREREQ_LOG": str(fx.tmp / "p.log"),
                "STUB_HOST_HOME": str(fx.host_home), "STUB_HOST_PATH": fx.host_path(),
                "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}

    def _gate(self, *args: str, popen: bool = False):
        """`remote-gate.sh push --commit HEAD ...` as a command, as the pre-push hook runs it."""
        sha = base._git(self.fx.clone, "rev-parse", "HEAD").stdout.strip()
        cmd = ["bash", "tools/remote-gate.sh", "push", "--commit", sha, *args]
        if popen:
            return subprocess.Popen(cmd, cwd=self.fx.clone, env=self._env(), text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return subprocess.run(cmd, cwd=self.fx.clone, env=self._env(), capture_output=True,
                              text=True, timeout=120, check=False)

    def test_the_gate_holds_its_marker_while_it_runs_and_clears_it_on_exit(self) -> None:
        """AC4. Mutants: the marker is written after the remote run, or never; it is removed
        only on a pass; an interrupt leaves it; a commit's selection writes it too; it names no
        pid or start time."""
        fx = self.fx
        self.assertFalse(self.marker.exists())

        # a passing run: held while the host's gate ran, gone after
        done = self._gate()
        self.assertEqual(0, done.returncode, done.stderr)
        seen = self._seen()[-1]["marker"]
        self.assertIsNotNone(seen, "the marker was not there while the host's gate ran")
        self.assertIsInstance(seen["pid"], int)
        self.assertIsInstance(seen["since"], int)
        self.assertGreater(seen["since"], 0)
        self.assertFalse(self.marker.exists(), "a passing run left its marker behind")

        # a failing run
        fx.commit("a red tree", verdict="1\n")
        done = self._gate()
        self.assertEqual(1, done.returncode, done.stderr)
        self.assertIsNotNone(self._seen()[-1]["marker"], "no marker while a refused gate ran")
        self.assertFalse(self.marker.exists(), "a refused run left its marker behind")

        # a failure of the connection mid-run, and a refusal before the run starts
        for when in ("during", "before"):
            fx.commit(f"transport {when}")
            env = self._env()
            env["STUB_SSH_FAIL"] = when
            sha = base._git(fx.clone, "rev-parse", "HEAD").stdout.strip()
            done = subprocess.run(["bash", "tools/remote-gate.sh", "push", "--commit", sha],
                                  cwd=fx.clone, env=env, capture_output=True, text=True,
                                  timeout=120, check=False)
            self.assertEqual(3, done.returncode, done.stderr)
            self.assertFalse(self.marker.exists(), f"a {when} transport failure left the marker")

        # an interrupt while the host's gate runs
        fx.commit("a gate that waits", hold="1\n")
        proc = self._gate(popen=True)
        try:
            deadline = time.monotonic() + 60
            while not (fx.clone / "started").exists():
                self.assertIsNone(proc.poll(), "the gate ended before the host's gate started")
                self.assertLess(time.monotonic(), deadline, "the host's gate never started")
                time.sleep(0.1)
            self.assertTrue(self.marker.exists(), "no marker while the host's gate waited")
            proc.send_signal(signal.SIGTERM)
            proc.communicate(timeout=60)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.communicate()
        self.assertEqual(130, proc.returncode)
        self.assertFalse(self.marker.exists(), "an interrupted run left its marker behind")
        (fx.clone / "hold").unlink()

    def test_a_commits_selection_writes_no_marker(self) -> None:
        """A land's own commit hooks run a selection through the host, so it must not hold
        the marker the land waits on. Mutant: `staged` writes it as a push does."""
        fx = self.fx
        (fx.clone / "new.txt").write_text("x\n", encoding="utf-8")
        base._git(fx.clone, "add", "new.txt")
        done = subprocess.run(["bash", "tools/remote-gate.sh", "staged", "--test", "tests/t.py"],
                              cwd=fx.clone, env=self._env(), capture_output=True, text=True,
                              timeout=120, check=False)
        self.assertEqual(0, done.returncode, done.stderr)
        ran = self._seen()
        self.assertTrue(ran, "the host's gate never ran")
        self.assertIsNone(ran[-1]["marker"], "a commit's selection held the busy marker")


if __name__ == "__main__":
    unittest.main()
