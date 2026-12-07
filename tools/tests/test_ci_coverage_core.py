"""US1422: the CI coverage run measures with coverage's sysmon core on Python 3.12 or later, and
the setting reaches the coverage steps only, so the 3.10 floor interpreter never warns `no-sysmon`."""
from __future__ import annotations

import os
import re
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
        job, step = coverage_steps(doc)[0]      # the job that runs the suite, found by command
        self.assertEqual(composed_env(doc, job, step).get(CORE), "sysmon")


FILE = "COVERAGE_FILE"
#: The only places a data file may be put: the runner's temp directory, outside the work tree.
OUTSIDE = ("$RUNNER_TEMP/", "${RUNNER_TEMP}/", "${{ runner.temp }}/")
FLAG = re.compile(r"--data-file=(?P<path>\"[^\"]*\"|'[^']*'|\S+)")


def coverage_data_steps(doc: dict) -> list[tuple[str, dict]]:
    """Every (job, step) that writes or reads coverage's data: `coverage run|combine|report`."""
    return [(name, step) for name, job in doc["jobs"].items() for step in job.get("steps", [])
            if any(f"coverage {verb}" in str(step.get("run", "")) for verb in ("run", "combine", "report"))]


def outside_tree(value: str) -> bool:
    """Whether a data file path lies in the runner's temp directory: it starts with one of the
    spelt-out `OUTSIDE` prefixes and climbs out of it nowhere. Any other path, an absolute one
    into the checkout included, is not held to be outside."""
    return value.startswith(OUTSIDE) and ".." not in value.split("/")


def data_file_problems(doc: dict) -> list[str]:
    """What keeps the coverage data files from lying outside the work tree, or from being read
    back together: a step with no data file (the `--data-file` flag, or for the combine and report
    steps `COVERAGE_FILE`), one inside the tree, steps that disagree, or a `COVERAGE_FILE`
    variable reaching the suite, where it overrides the rcfile of every
    `coverage` the suite's own fixtures start (verify_ac's `--coverage` runs, BG1832)."""
    problems, seen = [], set()
    steps = coverage_data_steps(doc)
    if not steps:
        problems.append("no step runs coverage")
    for job, step in steps:
        name, run = step.get("name"), str(step.get("run", ""))
        env_value = composed_env(doc, job, step).get(FILE)
        runs_suite = "coverage run" in run
        if env_value is not None and runs_suite:
            problems.append(f"{name}: {FILE} is set, and reaches the suite's own coverage fixtures")
        flag = FLAG.search(run)
        value = flag.group("path").strip("\"'") if flag else env_value
        if value is None:
            problems.append(f"{name}: no --data-file")
            continue
        for spelt in ("${{ runner.temp }}", "${RUNNER_TEMP}"):
            value = value.replace(spelt, "$RUNNER_TEMP")
        if not outside_tree(value):
            problems.append(f"{name}: data file {value} is inside the work tree")
        else:
            seen.add(value)
    if len(seen) > 1:
        problems.append(f"the coverage steps disagree on --data-file: {sorted(seen)}")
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
        def one(run, env=""):
            return load("jobs:\n  a:\n    steps:\n      - name: s\n        run: " + run + "\n" + env)
        good = 'coverage run --data-file="$RUNNER_TEMP/c/.c" x'
        self.assertEqual(data_file_problems(one(good)), [])
        for bad, why in (
                ("coverage run x", "no --data-file"),
                ("coverage run --data-file=.coverage x", "inside the work tree"),
                ('coverage run --data-file="$GITHUB_WORKSPACE/.c" x', "inside the work tree"),
                ("coverage run --data-file=/home/runner/work/r/r/.coverage x", "inside the work tree"),
                ('coverage run --data-file="$RUNNER_TEMP/../work/r/r/.c" x', "inside the work tree")):
            self.assertTrue(any(why in p for p in data_file_problems(one(bad))), (bad, why))
        leaking = one(good, "        env:\n          COVERAGE_FILE: ${{ runner.temp }}/c/.c\n")
        self.assertTrue(any("reaches the suite" in p for p in data_file_problems(leaking)))
        job_wide = load("jobs:\n  a:\n    env:\n      COVERAGE_FILE: /tmp/a\n    steps:\n"
                        "      - name: s\n        run: " + good + "\n")
        self.assertTrue(any("reaches the suite" in p for p in data_file_problems(job_wide)))
        two = load("jobs:\n  a:\n    steps:\n      - name: s\n        run: " + good
                   + "\n      - name: t\n        run: coverage combine --data-file=$RUNNER_TEMP/d/.c\n")
        self.assertTrue(any("disagree" in p for p in data_file_problems(two)))

    def test_a_fixture_coverage_run_keeps_its_own_data_file_under_ci_s_flag(self):
        """The flag, unlike the variable, leaves an inner `coverage` its rcfile's data file."""
        tmp = Path(tempfile.mkdtemp(prefix="bg1832-"))
        try:
            (tmp / "inner.py").write_text("print('inner')\n")
            (tmp / "rc").write_text(f"[run]\nparallel = True\ndata_file = {tmp}/own/.cov\n")
            (tmp / "parent.py").write_text(textwrap.dedent(f"""\
                import os, subprocess, sys
                env = dict(os.environ, COVERAGE_RCFILE={str(tmp / "rc")!r})
                subprocess.run([sys.executable, "-m", "coverage", "run", {str(tmp / "inner.py")!r}],
                               env=env, check=True)
                """))
            base = {k: v for k, v in os.environ.items() if not k.startswith(("COVERAGE", "PYTEST"))}
            for how, argv, extra in (
                    ("flag", ["--data-file", str(tmp / "ci" / ".cov")], {}),
                    ("variable", [], {FILE: str(tmp / "ci" / ".cov")})):
                for d in ("own", "ci"):
                    shutil.rmtree(tmp / d, ignore_errors=True)
                (tmp / "ci").mkdir()
                run = subprocess.run([sys.executable, "-m", "coverage", "run", *argv,
                                      str(tmp / "parent.py")], cwd=tmp, env={**base, **extra},
                                     capture_output=True, text=True, timeout=120)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                own = list((tmp / "own").glob(".cov*")) if (tmp / "own").exists() else []
                if how == "flag":
                    self.assertTrue(own, "the fixture's own data file was not written")
                else:
                    # the control: the variable is the leak this test exists to refuse
                    self.assertFalse(own, "COVERAGE_FILE no longer overrides an inner rcfile")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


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
