"""BG2255: the outer limit `drive` puts on a landing, by both routes that land: the walk and
`drive step`. `lane land` itself is stood in for, so no gate host is asked.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/drive.py
from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil
import test_sprint_drive_step as step_fixture
from lib import lanes

A = step_fixture.A


class LandingWaitTests(step_fixture._StepFixture):  # noqa: SLF001
    def waited(self, *argv: str) -> float:
        """The timeout drive gave the one `lane land` that `argv` makes."""
        limits = []

        def spy(real, root, script, *args, **kw):
            if args[:2] == ("lane", "land"):
                limits.append(kw["timeout"])
                return subprocess.CompletedProcess(args, 1, "", "stopped here\\n")
            return real(root, script, *args, **kw)

        rc, out, err = self.run_sprint(*argv, wrap=spy)
        self.assertEqual(1, len(set(limits[:1])), out + err)
        return limits[0]

    def test_the_wait_covers_the_gate_hosts_own(self) -> None:
        """AC1. MUTANTS: the gate host's wait left out of either route's limit; added where no
        gate host is set."""
        self.builder("a1", A, "A = 2\\n")
        step = ("drive", "step", "--after", "a1")
        commit = lanes.commit_timeout(self.root)
        self.assertEqual(commit + 600, self.waited(*step))
        gitutil.git(["config", "sdlc.gateHost", "gate.invalid"], self.root)
        self.assertGreaterEqual(self.waited(*step), commit + lanes.GATE_HOST_WAIT)
        self.assertGreaterEqual(self.waited("drive", "--harness", "claude"),
                                commit + lanes.GATE_HOST_WAIT)


if __name__ == "__main__":
    unittest.main()
