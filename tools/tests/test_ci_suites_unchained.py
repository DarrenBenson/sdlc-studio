"""BG0968: CI ran tools/tests in the same `run:` block as the skill suite, one command after the
other, and the step's shell stops at the first failing command. A red skill suite therefore
hid every tools/tests failure: the second suite never ran, so a second defect survived the fix
of the first.

Each suite now runs in a job of its own (the skill suite's job is a matrix of shards, and a
separate combine job that waits on them judges the floor and the noise; no suite job waits). These tests run each suite's step itself, under the
shell GitHub runs an unconfigured step with (`bash -e`), in a fixture where the suite is a stub
that records it ran and exits with the code the case asks for. A step must fail exactly when its
own suite does, and no job waits on another, so a red suite stops no other job.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

# test-census-subject: .github/workflows/lint.yml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "lint.yml"
SKILL_SUITE = "--shard"   # the skill suite's step runs the push plan over one shard of the matrix
TOOLS_SUITE = "--run-tests tools/tests/"
GATE_REL = ".claude/skills/sdlc-studio/scripts/gate.py"
#: What GitHub runs a `run:` step with on Linux when the step and the job name no shell.
STEP_SHELL = ("bash", "-e")


def _suite_jobs() -> dict[str, list[tuple[dict, dict]]]:
    """Every (job, step) that runs a suite, by the suite it runs, found by the step's command
    whatever the job is named."""
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    found: dict[str, list[tuple[dict, dict]]] = {"skill": [], "tools": []}
    for job in jobs.values():
        for step in job.get("steps", []):
            run = str(step.get("run", ""))
            for suite, marker in (("skill", SKILL_SUITE), ("tools", TOOLS_SUITE)):
                if marker in run and (suite == "tools" or "--run-tests" in run):
                    found[suite].append((job, step))
    return found


def _run_step(step: dict, skill_exit: int, tools_exit: int) -> subprocess.CompletedProcess:
    """Run `step`'s script in a fixture whose two suites are stubs exiting as asked: one stub
    gate, which names the suite it was given (tools/tests or the skill tests) and exits with that
    suite's code. The matrix expression is filled in as GitHub fills it, with shard 1."""
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "tools").mkdir()
        (root / "tools" / "test_noise.py").write_text("print('sdlc_green_noise')\n", encoding="utf-8")
        gate = root / GATE_REL
        gate.parent.mkdir(parents=True)
        gate.write_text(
            "import os, sys\n"
            "tools = any('tools/tests/' in a for a in sys.argv)\n"
            "print('TOOLS-SUITE-RAN' if tools else 'SKILL-SUITE-RAN')\n"
            "sys.exit(int(os.environ['STUB_TOOLS_EXIT' if tools else 'STUB_SKILL_EXIT']))\n",
            encoding="utf-8")
        script = root / "step.sh"
        script.write_text(step["run"].replace("${{ matrix.shard }}", "1"), encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SDLC_", "SKILL_"))}
        env.update(STUB_SKILL_EXIT=str(skill_exit), STUB_TOOLS_EXIT=str(tools_exit),
                   RUNNER_TEMP=str(root / "tmp"), SKILL_SHARDS="6")
        return subprocess.run([*STEP_SHELL, str(script)], cwd=root, env=env,
                              capture_output=True, text=True, timeout=60)


class SuitesUnchainedTests(unittest.TestCase):

    def test_each_suite_job_fails_on_its_own_suite_and_waits_on_no_other(self):
        """AC2. Each suite runs in a job of its own, in a step that runs only that suite, and the
        step fails exactly when its suite does. MUTANTS: both suites in one step or job; a suite
        step that swallows its suite's status (`|| true`, `continue-on-error`); a job that
        `needs` another or is guarded by `if:`; the step failing on a green suite."""
        found = _suite_jobs()
        for suite in ("skill", "tools"):
            self.assertEqual(1, len(found[suite]), f"{suite}: one step runs it, found {found[suite]}")
        (skill_job, skill_step), (tools_job, tools_step) = found["skill"][0], found["tools"][0]
        self.assertIsNot(skill_job, tools_job, "the two suites run in separate jobs")
        self.assertNotIn(TOOLS_SUITE, skill_step["run"])
        self.assertNotIn(SKILL_SUITE, tools_step["run"])
        for name, job, step in (("skill", skill_job, skill_step), ("tools", tools_job, tools_step)):
            for where, node in (("job", job), ("step", step)):
                self.assertNotIn("continue-on-error", node, f"the {name} {where} swallows its status")
            self.assertNotIn("needs", job, f"the {name} job waits on another job")
            self.assertNotIn("if", job, f"the {name} job is guarded")
            self.assertNotIn("if", step, f"the {name} suite step is guarded")
            self.assertNotIn("shell", step, "the step's shell is the default this test runs")
        # The step's own suite decides its status, whatever the other suite is doing: the stub
        # of the other suite is absent from the fixture, so a step that touched it would fail.
        for exit_code in (0, 1, 3):
            with self.subTest(exit=exit_code):
                r = _run_step(skill_step, skill_exit=exit_code, tools_exit=0)
                self.assertIn("SKILL-SUITE-RAN", r.stdout, r.stderr)
                self.assertNotIn("TOOLS-SUITE-RAN", r.stdout)
                self.assertEqual(exit_code != 0, r.returncode != 0, f"{r.stdout}{r.stderr}")
                r = _run_step(tools_step, skill_exit=0, tools_exit=exit_code)
                self.assertIn("TOOLS-SUITE-RAN", r.stdout, r.stderr)
                self.assertNotIn("SKILL-SUITE-RAN", r.stdout)
                self.assertEqual(exit_code != 0, r.returncode != 0, f"{r.stdout}{r.stderr}")
        # Positive control: a red skill suite leaves the tools step green, so only its own
        # job is red.
        self.assertEqual(0, _run_step(tools_step, skill_exit=1, tools_exit=0).returncode)

    def _suite_steps(self):
        found = _suite_jobs()
        self.assertEqual((1, 1), (len(found["skill"]), len(found["tools"])), found)
        return found["skill"][0], found["tools"][0]

    def test_tools_tests_run_when_the_skill_suite_fails_and_both_results_are_reported(self):
        """BG0968 AC1 over the job split. A red skill suite fails the skill step, the tools
        step runs and reports on its own, and the tools job does not wait on the skill job, so
        both results are reported. MUTANT: the tools job `needs` the skill job, which skips it
        when the skill job is red."""
        (skill_job, skill_step), (tools_job, tools_step) = self._suite_steps()
        self.assertIsNot(skill_job, tools_job)
        self.assertNotIn("needs", tools_job, "tools/tests waits on the skill job")
        red = _run_step(skill_step, skill_exit=1, tools_exit=0)
        self.assertIn("SKILL-SUITE-RAN", red.stdout, red.stderr)
        self.assertNotEqual(0, red.returncode, "the skill suite's failure was not reported")
        ran = _run_step(tools_step, skill_exit=1, tools_exit=0)
        self.assertIn("TOOLS-SUITE-RAN", ran.stdout, f"{ran.stdout}{ran.stderr}")
        self.assertEqual(0, ran.returncode, "the tools job turned red on a green tools/tests")
        both = _run_step(tools_step, skill_exit=1, tools_exit=1)
        self.assertNotEqual(0, both.returncode, "the tools suite's own failure was not reported")

    def test_the_suites_are_not_chained_whichever_one_fails(self):
        """BG0968 AC2 over the job split. Every combination of results: each suite runs in
        its own job and its step fails exactly when its own suite does. MUTANTS: a suite's
        status swallowed; a step failing on a green suite; either suite dropped; both suites in
        one step."""
        (skill_job, skill_step), (tools_job, tools_step) = self._suite_steps()
        self.assertIsNot(skill_job, tools_job, "the suites share a job")
        self.assertNotIn(TOOLS_SUITE, skill_step["run"])
        self.assertNotIn(SKILL_SUITE, tools_step["run"])
        for skill_exit, tools_exit in ((0, 0), (1, 0), (0, 1), (1, 1), (3, 0)):
            with self.subTest(skill=skill_exit, tools=tools_exit):
                s = _run_step(skill_step, skill_exit, tools_exit)
                t = _run_step(tools_step, skill_exit, tools_exit)
                self.assertIn("SKILL-SUITE-RAN", s.stdout, s.stderr)
                self.assertIn("TOOLS-SUITE-RAN", t.stdout, t.stderr)
                self.assertEqual(bool(skill_exit), s.returncode != 0, f"{s.stdout}{s.stderr}")
                self.assertEqual(bool(tools_exit), t.returncode != 0, f"{t.stdout}{t.stderr}")


if __name__ == "__main__":
    unittest.main()
