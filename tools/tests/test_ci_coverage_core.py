"""US1422: the CI coverage run measures with coverage's sysmon core on Python 3.12 or later, and
the setting reaches the coverage steps only, so the 3.10 floor interpreter never warns `no-sysmon`."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import yaml

# test-census-subject: .github/workflows/lint.yml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "lint.yml"
CORE = "COVERAGE_CORE"


def coverage_steps(doc: dict) -> list[tuple[str, dict]]:
    """Every (job name, step) whose command runs the suite under `coverage run`, found by command."""
    return [(name, step) for name, job in doc["jobs"].items() for step in job.get("steps", [])
            if "coverage run" in str(step.get("run", ""))]


def composed_env(doc: dict, job: str, step: dict) -> dict:
    """The environment a step sees: the workflow's `env:`, then the job's, then the step's."""
    env: dict = {}
    for layer in (doc.get("env"), doc["jobs"][job].get("env"), step.get("env")):
        env.update({k: str(v) for k, v in (layer or {}).items()})
    return env


def default_python(doc: dict, job: str) -> str:
    """The job's default interpreter: the last `setup-python` version it lists."""
    last = ""
    for step in doc["jobs"][job].get("steps", []):
        if str(step.get("uses", "")).startswith("actions/setup-python"):
            raw = str(step.get("with", {}).get("python-version", ""))
            last = [v.strip() for v in raw.splitlines() if v.strip()][-1]
    return last


def leaks(doc: dict) -> list[str]:
    """Every `env:` that sets the core where it reaches more than the coverage steps."""
    found = []
    if CORE in (doc.get("env") or {}):
        found.append("workflow-level env")
    for name, job in doc["jobs"].items():
        if CORE in (job.get("env") or {}):
            found.append(f"job-level env of {name}")
        for step in job.get("steps", []):
            if CORE in (step.get("env") or {}) and "coverage run" not in str(step.get("run", "")):
                found.append(f"env of step {step.get('name')} of {name}")
    return found


def load(text: str | None = None) -> dict:
    return yaml.safe_load(text if text is not None else WORKFLOW.read_text())


class CoverageCoreTests(unittest.TestCase):
    def test_the_ci_coverage_run_uses_the_sysmon_core(self):
        doc = load()
        steps = coverage_steps(doc)
        self.assertTrue(steps, "no step runs the suite under coverage")
        for job, step in steps:
            env = composed_env(doc, job, step)
            self.assertEqual(env.get(CORE), "sysmon", f"{job}: {step.get('name')}")
            major, minor = (int(p) for p in default_python(doc, job).split(".")[:2])
            self.assertGreaterEqual((major, minor), (3, 12))
        if sys.version_info < (3, 12):
            self.skipTest("sysmon needs 3.12 or later to run")
        self._run_fixture({CORE: composed_env(doc, *steps[0])[CORE]})

    def _run_fixture(self, env_extra: dict):
        tmp = Path(tempfile.mkdtemp(prefix="us1422-"))
        try:
            skill = tmp / "skill"
            (skill / "tests").mkdir(parents=True)
            (skill / "mod.py").write_text(textwrap.dedent("""\
                def in_process():
                    return 1


                def only_worker():
                    return 2
                """))
            (skill / "tests" / "test_a.py").write_text(
                "import mod\n\n\ndef test_a():\n    assert mod.in_process() == 1\n")
            (skill / "tests" / "test_b.py").write_text(
                "import mod\n\n\ndef test_b():\n    assert mod.only_worker() == 2\n")
            (tmp / ".coveragerc").write_text("[run]\npatch = subprocess\n")
            env = {k: v for k, v in os.environ.items() if not k.startswith(("COVERAGE", "PYTEST"))}
            env.update(env_extra)
            env.update(COVERAGE_DEBUG="sys", PYTHONPATH=str(skill), HOME=str(tmp))
            run = subprocess.run(
                [sys.executable, "-m", "coverage", "run", f"--source={skill}", "-m", "pytest",
                 "-p", "no:cacheprovider", "-n", "2", "-q", str(skill / "tests")],
                cwd=tmp, env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("core: SysMonitor", run.stdout + run.stderr)
            subprocess.run([sys.executable, "-m", "coverage", "combine"], cwd=tmp, env=env,
                           capture_output=True, text=True, timeout=60)
            rep = subprocess.run([sys.executable, "-m", "coverage", "report", "-m"], cwd=tmp,
                                 env=env, capture_output=True, text=True, timeout=60)
            self.assertIn("mod.py", rep.stdout)
            self.assertIn("100%", rep.stdout, "the line reached only in a worker was not held")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_the_sysmon_core_is_scoped_to_the_coverage_steps(self):
        self.assertEqual(leaks(load()), [])
        workflow_wide = load("env:\n  COVERAGE_CORE: sysmon\njobs:\n  a:\n    steps: []\n")
        self.assertEqual(leaks(workflow_wide), ["workflow-level env"])
        job_wide = load("jobs:\n  floor:\n    env:\n      COVERAGE_CORE: sysmon\n    steps: []\n")
        self.assertEqual(leaks(job_wide), ["job-level env of floor"])
        stray = load("jobs:\n  a:\n    steps:\n      - name: lint\n        run: x\n"
                     "        env:\n          COVERAGE_CORE: sysmon\n")
        self.assertEqual(leaks(stray), ["env of step lint of a"])
        doc = load()
        self.assertEqual(composed_env(doc, "ci", coverage_steps(doc)[0][1]).get(CORE), "sysmon")


FILE = "COVERAGE_FILE"
#: Prefixes of a path that lies inside the checked-out work tree.
INSIDE = ("${{ github.workspace }}", "$GITHUB_WORKSPACE", "${GITHUB_WORKSPACE}", "$PWD")


def coverage_data_steps(doc: dict) -> list[tuple[str, dict]]:
    """Every (job, step) that writes or reads coverage's data: `coverage run|combine|report`."""
    return [(name, step) for name, job in doc["jobs"].items() for step in job.get("steps", [])
            if any(f"coverage {verb}" in str(step.get("run", "")) for verb in ("run", "combine", "report"))]


def inside_tree(value: str) -> bool:
    """Whether a `COVERAGE_FILE` value names a place in the work tree: the workspace, or a
    relative path, which the step's working directory (the tree) resolves."""
    if value.startswith(INSIDE):
        return True
    return not (value.startswith("/") or value.startswith("${{ runner.temp }}"))


def data_file_problems(doc: dict) -> list[str]:
    """What keeps the coverage data files from lying outside the work tree, or from being read
    back together: a step with no `COVERAGE_FILE`, one inside the tree, or steps that disagree."""
    problems, seen = [], set()
    steps = coverage_data_steps(doc)
    if not steps:
        problems.append("no step runs coverage")
    for job, step in steps:
        value = composed_env(doc, job, step).get(FILE)
        if value is None:
            problems.append(f"{step.get('name')}: no {FILE}")
        elif inside_tree(value):
            problems.append(f"{step.get('name')}: {FILE} {value} is inside the work tree")
        else:
            seen.add(value)
    if len(seen) > 1:
        problems.append(f"the coverage steps disagree on {FILE}: {sorted(seen)}")
    return problems


class CoverageDataOutsideTreeTests(unittest.TestCase):
    """BG1832: coverage's parallel data files lay beside the sources, where the real-tree tests
    that copy or list the tree met files appearing and vanishing as processes exited."""

    def test_ci_coverage_data_files_live_outside_the_work_tree(self):
        doc = load()
        self.assertEqual(data_file_problems(doc), [])
        names = {s.get("name") for _, s in coverage_data_steps(doc)}
        self.assertEqual(len(names), 3, names)  # the run, the combine, the report
        ignored = (REPO / ".gitignore").read_text().splitlines()
        self.assertIn(".coverage.*", ignored)
        # negative controls: each fault is named, so the check can fail.
        step = "      - name: s\n        run: coverage run x\n"
        for bad, why in (
                ("", "no COVERAGE_FILE"),
                ("        env:\n          COVERAGE_FILE: .coverage\n", "inside the work tree"),
                ("        env:\n          COVERAGE_FILE: ${{ github.workspace }}/.coverage\n",
                 "inside the work tree")):
            fault = load("jobs:\n  a:\n    steps:\n" + step + bad)
            self.assertTrue(any(why in p for p in data_file_problems(fault)), (bad, why))
        env_a = "        env:\n          COVERAGE_FILE: /tmp/a/.c\n"
        env_b = "        env:\n          COVERAGE_FILE: /tmp/b/.c\n"
        two = load("jobs:\n  a:\n    steps:\n" + step + env_a
                   + "      - name: t\n        run: coverage combine\n" + env_b)
        self.assertTrue(any("disagree" in p for p in data_file_problems(two)))
        good = load("jobs:\n  a:\n    steps:\n" + step + env_a)
        self.assertEqual(data_file_problems(good), [])


class CensusSubjectTests(unittest.TestCase):
    """BG1831: the census attributes this file to the workflow it covers by its declared marker."""

    def test_census_attributes_this_file_by_its_marker(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("census_for_bg1831", REPO / "tools" / "test_census.py")
        census = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(census)
        module, how = census.attribute(REPO, Path("tools/tests/test_ci_coverage_core.py"))
        self.assertEqual(module, ".github/workflows/lint.yml")
        self.assertEqual(how, "marker")


if __name__ == "__main__":
    unittest.main()
