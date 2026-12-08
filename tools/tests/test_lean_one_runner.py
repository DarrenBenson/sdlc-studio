"""US0939: CI and the push gate give one verdict on tools/tests, because both run it the same way.

The push's `full-suite` lane runs tools/tests under pytest (xdist, the `serial_only` tests after);
CI ran them under `python3 -m unittest discover` in one process. Each runner hides a class the
other shows, so a push the gate passed went red on CI for a runner difference alone (BG0770: a
module global shared between importers is shared only under unittest). CI moves to the push's
runner rather than the push to CI's: the push stays as it is, and one runner is deleted.

US1263 moves the skill tree after it: CI runs it through the same plan, under coverage and held
to the push's noise gate (recorded by each CI shard, judged once by the combine job), so a test green at the push is
green in CI. `tools/skill-tests.sh` and its unittest path stay for the commit hook's fallback.
"""
from __future__ import annotations

import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "lint.yml"
PACKAGE = REPO / "package.json"
RUN_SUITE = REPO / "tools" / "run-suite.sh"
GATE_REL = ".claude/skills/sdlc-studio/scripts/gate.py"
GATE = REPO / GATE_REL

#: The push's plan for tools/tests, as CI and the local runners spell it.
PUSH_PLAN = "gate.py --boundary push --run-tests tools/tests/test_*.py"
#: The runner this story retires for tools/tests.
RETIRED = "unittest discover -s tools/tests"


def _ci_steps(suite: str = PUSH_PLAN) -> list[dict]:
    """The steps of the one job that runs `suite` (a command fragment), found by command: the
    tools/tests job by default, the skill suite's by `NOISE_GATE`."""
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    found = [job["steps"] for job in jobs.values()
             if any(suite in str(s.get("run", "")) for s in job.get("steps", []))]
    if len(found) != 1:
        raise AssertionError(f"expected one job running `{suite}`, found {len(found)}")
    return found[0]


def _installed(step: dict) -> set[str]:
    """The distribution names a step's `pip install` lines name, a `-r <file>` read from the
    file: CI installs the suite's packages from requirements-dev.txt (US1004), so a pin on what
    CI installs reads through the file rather than only the line."""
    names: set[str] = set()
    for line in str(step.get("run", "")).splitlines():
        m = re.search(r"\bpip3?\s+install\b(.*)$", line.split("#", 1)[0])
        if not m:
            continue
        words, reqs = m.group(1).split(), []
        for i, word in enumerate(words):
            if word in ("-r", "--requirement") and i + 1 < len(words):
                reqs += (REPO / words[i + 1]).read_text(encoding="utf-8").splitlines()
            elif not word.startswith("-") and (i == 0 or words[i - 1] not in ("-r", "--requirement")):
                reqs.append(word.strip("'\""))
        for req in reqs:
            req = req.split("#", 1)[0].strip()
            if req:
                names.add(re.split(r"[<>=!~;\[ ]", req, maxsplit=1)[0].lower())
    return names


def _all_runs() -> list[str]:
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    return [str(s.get("run", "")) for job in jobs.values() for s in job.get("steps", [])]


def _suite_index(steps: list[dict]) -> int:
    found = [i for i, s in enumerate(steps) if PUSH_PLAN in str(s.get("run", ""))]
    if len(found) != 1:
        raise AssertionError(f"expected one ci step running `{PUSH_PLAN}`, found {len(found)}")
    return found[0]


def _ci_tools_command() -> str:
    """The command CI runs over tools/tests: the suite step's lines that name the tree."""
    for step in _ci_steps():
        lines = [ln.strip() for ln in str(step.get("run", "")).splitlines()
                 if "tools/tests" in ln and not ln.strip().startswith("#")]
        if lines:
            return " && ".join(lines)
    raise AssertionError("no ci step runs tools/tests")


def _run_suite_cases() -> dict[str, str]:
    """`tools/run-suite.sh`'s `<suite>) CMD=...` lines, keyed by suite, with each `$NAME` the
    script assigns on a line of its own (`NAME='...'`) expanded to that value."""
    text = RUN_SUITE.read_text(encoding="utf-8")
    assigned = dict(re.findall(r"^([A-Z_]+)='([^'\n]*)'\s*$", text, re.M))

    def expand(command: str) -> str:
        return re.sub(r"\$\{?([A-Z_]+)\}?", lambda m: assigned.get(m.group(1), m.group(0)),
                      command)
    return {m.group(1): expand(m.group(2)) for m in
            re.finditer(r"^\s*(scripts|tools|all)\)\s*CMD=(.*?);;\s*$", text, re.M)}


#: GitHub's `RUNNER_TEMP`, which the skill step's `--data-file` is rooted in: one private
#: directory for the module, removed at exit.
_RUNNER_TEMP = tempfile.mkdtemp(prefix="runner-temp-")
atexit.register(shutil.rmtree, _RUNNER_TEMP, ignore_errors=True)


def _runner_temp(root: Path) -> str:
    """A `RUNNER_TEMP` of this fixture's own, so one fixture's coverage data is never combined
    into another's."""
    return str(Path(_RUNNER_TEMP) / root.name)


def _clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k != "SDLC_GATE_BOUNDARY"}
    env["PATH"] = os.pathsep.join([str(Path(sys.executable).parent), env.get("PATH", "")])
    env["RUNNER_TEMP"] = _RUNNER_TEMP
    env.update(extra)
    return env


def _project(root: Path) -> Path:
    """A project shaped like this one for the runners: its pytest config and both conftests."""
    tests = root / "tools" / "tests"
    tests.mkdir(parents=True)
    (root / "sdlc-studio").mkdir()      # the gate reads a project here
    for rel in ("pytest.ini", "conftest.py", "tools/tests/conftest.py"):
        shutil.copy2(REPO / rel, root / rel)
    return tests


#: BG0770's pair. The gate module keeps a shared template in a module global and its teardown
#: deletes the directory WITHOUT forgetting it; the importer (first in discover's order) runs
#: that teardown on whatever module object `import test_bg_gate` gives it. Each test records that
#: it ran, so a run that collected nothing cannot agree by accident. The template is keyed to the
#: process: the sharing BG0770 is about lives in one process's module global, and the push's two
#: workers must not delete each other's directory (BG0810).
_GATE_MODULE = '''\
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_TEMPLATE = None


def template():
    global _TEMPLATE
    if _TEMPLATE is None:
        _TEMPLATE = ROOT / f"shared-template-{os.getpid()}"
        _TEMPLATE.mkdir(exist_ok=True)
    return _TEMPLATE


def ran(name):
    with open(ROOT / "ran.log", "a", encoding="utf-8") as fh:
        fh.write(name + "\\n")


def tearDownModule():
    if _TEMPLATE is not None:
        import shutil
        shutil.rmtree(_TEMPLATE, ignore_errors=True)


class GateTests(unittest.TestCase):
    def test_template_is_there(self):
        ran("gate")
        self.assertTrue(template().is_dir(), "the shared template was deleted under us")
'''

_IMPORTER_MODULE = '''\
import unittest

from test_bg_gate import ran, tearDownModule, template  # noqa: F401 - the shared teardown


class ImporterTests(unittest.TestCase):
    def test_uses_the_template(self):
        ran("importer")
        self.assertTrue(template().is_dir())
'''


class OneRunnerTests(unittest.TestCase):

    def test_ci_and_local_run_tools_tests_through_the_push_plan(self) -> None:
        """AC1. CI, `npm run test:tools` and `run-suite.sh tools|all` all run the push's plan,
        and nothing runs tools/tests under unittest discover.
        MUTANT: HEAD, or changing CI alone - the local commands still say unittest."""
        steps = _ci_steps()
        suite = steps[_suite_index(steps)]
        self.assertNotIn("if", suite, "the suite step runs on every push")
        self.assertIn(f"python3 {GATE_REL.replace('gate.py', '')}{PUSH_PLAN}", suite["run"])
        for run in _all_runs():
            self.assertNotIn(RETIRED, run, "a workflow step still runs tools/tests under unittest")

        scripts = json.loads(PACKAGE.read_text(encoding="utf-8"))["scripts"]
        self.assertIn(PUSH_PLAN, scripts["test:tools"])
        self.assertIn("npm run test:tools", scripts["test"])
        for name, command in scripts.items():
            self.assertNotIn(RETIRED, command, f"package.json {name}")

        cases = _run_suite_cases()
        for suite_name in ("tools", "all"):
            self.assertIn(PUSH_PLAN, cases.get(suite_name, ""), f"run-suite.sh {suite_name}")
        live = [ln for ln in RUN_SUITE.read_text(encoding="utf-8").splitlines()
                if not ln.lstrip().startswith("#")]
        self.assertFalse([ln for ln in live if RETIRED in ln],
                         "run-suite.sh still runs tools/tests under unittest")

    def test_ci_and_push_agree_on_a_shared_global_fixture(self) -> None:
        """AC2. Over BG0770's pair, CI's command (read from lint.yml) and the push's full-suite
        lane return the same verdict. The control shows the pair still splits the two runners
        the old CI step used, so agreement here is the runner, not a fixture that never fails.
        MUTANT: HEAD's CI command, `unittest discover`, which is red where the push is green."""
        with tempfile.TemporaryDirectory(prefix="us0939-") as tmp:
            root = Path(tmp)
            tests = _project(root)
            (tests / "test_bg_gate.py").write_text(_GATE_MODULE, encoding="utf-8")
            (tests / "test_a_importer.py").write_text(_IMPORTER_MODULE, encoding="utf-8")
            log = root / "ran.log"
            env = _clean_env(SDLC_STUDIO_BOUNDARY_SUITE="1")

            def verdict(argv: list[str]) -> tuple[bool, str]:
                log.unlink(missing_ok=True)
                cp = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True,
                                    timeout=600)
                out = cp.stdout + cp.stderr
                ran = sorted(set(log.read_text(encoding="utf-8").split())) if log.exists() else []
                self.assertEqual(["gate", "importer"], ran, f"both tests ran:\n{out}")
                return cp.returncode == 0, out

            ci_command = _ci_tools_command().replace(GATE_REL, str(GATE))
            ci_green, ci_out = verdict(["bash", "-c", ci_command])
            push_green, push_out = verdict([sys.executable, str(GATE), "--root", str(root),
                                            "--boundary", "push", "--only", "full-suite"])
            self.assertEqual(push_green, ci_green,
                             f"CI and the push disagree.\nCI ({ci_command}):\n{ci_out}\n"
                             f"push:\n{push_out}")

            with self.subTest("control: the pair splits unittest discover from the push"):
                old_green, old_out = verdict(["bash", "-c", f"python3 -m {RETIRED}"])
                self.assertNotEqual(push_green, old_green, old_out)

    def test_the_template_is_private_to_its_process(self) -> None:
        """BG0810 AC1. The push runs the pair's two modules in separate worker processes; a
        teardown in one must not delete the template the other is still asserting.
        MUTANT: a template path shared across processes (`ROOT / "shared-template"`), where B's
        teardown removes the directory A created and A reads it gone."""
        with tempfile.TemporaryDirectory(prefix="bg0810-") as tmp:
            root = Path(tmp)
            tests = _project(root)
            (tests / "test_bg_gate.py").write_text(_GATE_MODULE, encoding="utf-8")
            head = f"import sys; sys.path.insert(0, {str(tests)!r}); import test_bg_gate as g; "
            holder = subprocess.Popen(
                [sys.executable, "-c", head + "t = g.template(); print('ready', flush=True); "
                 "sys.stdin.readline(); print(t.is_dir(), flush=True)"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=_clean_env())
            try:
                self.assertEqual("ready", holder.stdout.readline().strip())
                other = subprocess.run(
                    [sys.executable, "-c", head + "g.template(); g.tearDownModule()"],
                    capture_output=True, text=True, env=_clean_env(), timeout=60)
                self.assertEqual(0, other.returncode, other.stderr)
                out, _ = holder.communicate("\n", timeout=60)
            finally:
                if holder.poll() is None:
                    holder.kill()
            self.assertEqual("True", out.strip(),
                             "another process's teardown deleted this process's template")

    def test_a_boundary_run_keeps_boundary_only_tests(self) -> None:
        """AC3. `--run-tests` at `--boundary push` runs the `boundary_only` tests; without a
        boundary (a commit's selection) they are still left to the push.
        MUTANT: `cmd_run_tests` passing `commit=True` whatever the boundary."""
        with tempfile.TemporaryDirectory(prefix="us0939-") as tmp:
            root = Path(tmp)
            tests = _project(root)
            (tests / "test_marked.py").write_text(
                "from pathlib import Path\n\nimport pytest\n\n"
                "ROOT = Path(__file__).resolve().parents[2]\n\n\n"
                "@pytest.mark.boundary_only\n"
                "def test_deferred():\n    (ROOT / 'deferred.ran').write_text('1')\n\n\n"
                "def test_plain():\n    (ROOT / 'plain.ran').write_text('1')\n",
                encoding="utf-8")

            def run(*boundary: str) -> subprocess.CompletedProcess:
                for name in ("deferred.ran", "plain.ran"):
                    (root / name).unlink(missing_ok=True)
                return subprocess.run([sys.executable, str(GATE), "--root", str(root),
                                       *boundary, "--run-tests", "tools/tests/test_marked.py"],
                                      cwd=root, env=_clean_env(), capture_output=True,
                                      text=True, timeout=300)

            cp = run("--boundary", "push")
            self.assertEqual(0, cp.returncode, cp.stdout + cp.stderr)
            self.assertTrue((root / "plain.ran").exists())
            self.assertTrue((root / "deferred.ran").exists(),
                            f"a push-boundary run dropped the boundary_only test:\n{cp.stdout}")

            cp = run()
            self.assertEqual(0, cp.returncode, cp.stdout + cp.stderr)
            self.assertTrue((root / "plain.ran").exists())
            self.assertFalse((root / "deferred.ran").exists(),
                             "a commit's selection ran a boundary_only test")

    def test_ci_installs_xdist_before_the_suite(self) -> None:
        """AC4. pytest-xdist is installed, unguarded, before the suite step, so the `-n 2`
        variants of `test_lean_tmp_hygiene` run in CI rather than skip.
        MUTANT: the install line without `pytest-xdist`, or installed after the suite."""
        steps = _ci_steps()
        suite = _suite_index(steps)
        installs = [i for i, s in enumerate(steps) if "pytest-xdist" in _installed(s)]
        self.assertTrue(installs, "no ci step installs pytest-xdist")
        self.assertLess(installs[0], suite, "pytest-xdist is installed after the suite runs")
        self.assertNotIn("if", steps[installs[0]], "the xdist install runs on every push")


SKILL_REL = ".claude/skills/sdlc-studio/scripts"
SKILL = REPO / SKILL_REL
SKILL_SUITE_PLAN = "--boundary push --run-tests"
#: The skill suite's shard step, found by its command: the push plan over the skill tests, one shard.
SHARD_RUN = '--run-tests "$skill"/tests/test_*.py --shard'
#: The combine job's noise command, which judges every shard's record once.
JUDGE = "--judge-shards"


def _skill_step() -> dict:
    """The one ci step that runs a shard of the skill suite under coverage."""
    found = [s for s in _ci_steps(SHARD_RUN) if SHARD_RUN in str(s.get("run", ""))]
    if len(found) != 1:
        raise AssertionError(f"expected one ci step running `{SHARD_RUN}`, found {len(found)}")
    return found[0]


def _skill_script() -> str:
    """The shard step's own script, runnable on its own: the matrix expression filled in as GitHub
    fills it, for a one-shard matrix; the step's status is the shard's."""
    run = str(_skill_step()["run"]).replace("${{ matrix.shard }}", "1")
    return "export SKILL_SHARDS=1\n" + run + "\n"


def _combine_steps() -> list[dict]:
    """The steps of the job that `needs` the shard job: the combine, the floor and the noise gate."""
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    shard = [n for n, j in jobs.items() if any(SHARD_RUN in str(s.get("run", "")) for s in j.get("steps", []))]
    found = [j["steps"] for j in jobs.values() if j.get("needs") in shard]
    if len(shard) != 1 or len(found) != 1:
        raise AssertionError(f"expected one combine job beside one shard job: {shard}, {len(found)}")
    return found[0]


def _judge_script() -> str:
    """The combine job's noise command, for the one shard the fixture ran."""
    steps = [s for s in _combine_steps() if JUDGE in str(s.get("run", ""))]
    if len(steps) != 1:
        raise AssertionError(f"expected one combine step running `{JUDGE}`, found {len(steps)}")
    return "export SKILL_SHARDS=1\n" + str(steps[0]["run"]) + "\n"


def _coverage_commands() -> str:
    """The combine job's coverage steps, the combine then the report, run as `python -m coverage`
    on this interpreter."""
    steps = [s for s in _combine_steps() if str(s.get("run", "")).startswith("coverage ")]
    if [str(s["run"]).split()[1] for s in steps] != ["combine", "report"]:
        raise AssertionError(f"expected combine steps `coverage combine` then `coverage report`: {steps}")
    # the step's own `COVERAGE_FILE`, with GitHub's `runner.temp` as the shell's `$RUNNER_TEMP`
    data = str(steps[0].get("env", {}).get("COVERAGE_FILE", "")).replace(
        "${{ runner.temp }}", "$RUNNER_TEMP")
    assert data, "the combine step names no COVERAGE_FILE"
    # the 80% floor is the real tree's; the fixture's source dir holds the whole gate and its library
    return f'export COVERAGE_FILE="{data}"\n' + "\n".join(re.sub(
        r"--fail-under=\d+", "--fail-under=0",
        re.sub(r"^coverage\b", f"{sys.executable} -m coverage", ln.strip()))
        for ln in str(steps[0]["run"]).splitlines() if ln.strip())


def _skill_project(root: Path, budget: int = 0, coveragerc: bool = True) -> Path:
    """A project shaped like this one for the skill suite's CI run: the gate, its library, the
    noise gate's files and a baseline of `budget` lines; returns the skill's tests directory."""
    _project(root)
    tests = root / SKILL_REL / "tests"
    tests.mkdir(parents=True)
    shutil.copy2(GATE, root / SKILL_REL / "gate.py")
    shutil.copytree(SKILL / "lib", root / SKILL_REL / "lib",
                    ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("run-suite.sh", "test_noise.py"):
        shutil.copy2(REPO / "tools" / name, root / "tools" / name)
    (root / "tools" / "test-noise-baseline.json").write_text(
        json.dumps({"_total": budget}), encoding="utf-8")
    (root / "tools" / "test-durations.json").write_text('{"tests": {}}\n', encoding="utf-8")
    if coveragerc:
        shutil.copy2(REPO / ".coveragerc", root / ".coveragerc")
    return tests


_PROBE = "def reached_in_a_worker():\n    return 1\n"
_PROBE_TEST = '''\
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import probe_mod

LOG = Path(__file__).resolve().parents[5] / "ran.log"


class ProbeTests(unittest.TestCase):
    def test_probe(self):
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("ran\\n")
        self.assertEqual(1, probe_mod.reached_in_a_worker())
'''


class SkillSuiteOneRunnerTests(unittest.TestCase):
    """US1263: the skill suite is one run, through the push's plan, under coverage and the
    push's noise gate."""

    def _run(self, root: Path, script: str) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", "-e", "-c", script], cwd=root,
                              env=_clean_env(SDLC_STUDIO_BOUNDARY_SUITE="1", RUNNER_TEMP=_runner_temp(root)),
                              capture_output=True, text=True, timeout=900)

    def test_ci_runs_the_skill_suite_through_the_push_plan(self) -> None:
        """AC1. The skill suite's command is the push's plan over the skill tests directory, and
        no job a push or pull request triggers runs the whole skill suite under unittest.
        MUTANT: HEAD, where the step runs `bash tools/skill-tests.sh` (unittest discover)."""
        run = str(_skill_step()["run"])
        plan = [ln for ln in run.splitlines() if SKILL_SUITE_PLAN in ln and "--shard" in ln]
        self.assertEqual(1, len(plan), f"one command runs the skill suite through the plan:\n{run}")
        self.assertIn('/gate.py" --boundary push --run-tests "$skill"/tests/test_*.py', plan[0])
        self.assertNotIn("tools/tests", plan[0])
        jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
        for name, job in jobs.items():
            guard = str(job.get("if", ""))
            if "schedule" in guard and "!=" not in guard:
                continue                    # a scheduled job may keep unittest (US1425)
            for step in job.get("steps", []):
                text = "\n".join(ln for ln in str(step.get("run", "")).splitlines()
                                 if not ln.strip().startswith("#"))
                self.assertNotIn("skill-tests.sh", text, f"job {name} runs the skill suite by script")
                self.assertNotIn("unittest discover", text, f"job {name} runs unittest discover")

    def test_ci_and_push_agree_on_a_skill_module_the_runners_split(self) -> None:
        """AC2. Over BG0770's pair placed in the skill tests directory, CI's command (read from
        lint.yml) and the push's full-suite lane return one verdict; the control shows the pair
        still splits `unittest discover` from the push.
        MUTANT: CI's command back on `unittest discover`, red where the push is green."""
        with tempfile.TemporaryDirectory(prefix="us1263-") as tmp:
            root = Path(tmp)
            tests = _skill_project(root)
            for name, source in (("test_bg_gate.py", _GATE_MODULE),
                                 ("test_a_importer.py", _IMPORTER_MODULE)):
                # the skill's tests import a sibling by putting their directory on sys.path
                # themselves; tools/tests has a conftest that does it
                path = "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).parent))\n"
                (tests / name).write_text(path + source.replace("parents[2]", "parents[5]"),
                                          encoding="utf-8")
            log = root / "ran.log"

            def verdict(argv: list[str]) -> tuple[bool, str]:
                log.unlink(missing_ok=True)
                cp = subprocess.run(argv, cwd=root, env=_clean_env(SDLC_STUDIO_BOUNDARY_SUITE="1", RUNNER_TEMP=_runner_temp(root)),
                                    capture_output=True, text=True, timeout=900)
                out = cp.stdout + cp.stderr
                ran = sorted(set(log.read_text(encoding="utf-8").split())) if log.exists() else []
                self.assertEqual(["gate", "importer"], ran, f"both tests ran:\n{out}")
                return cp.returncode == 0, out

            ci_green, ci_out = verdict(["bash", "-e", "-c", _skill_script()])
            push_green, push_out = verdict([sys.executable, str(GATE), "--root", str(root),
                                            "--boundary", "push", "--only", "full-suite"])
            self.assertEqual(push_green, ci_green,
                             f"CI and the push disagree.\nCI:\n{ci_out}\npush:\n{push_out}")
            self.assertTrue(ci_green, ci_out)

            with self.subTest("control: the pair splits unittest discover from the push"):
                old_green, old_out = verdict(
                    ["bash", "-c", f"python3 -m unittest discover -s {SKILL_REL}/tests"])
                self.assertNotEqual(push_green, old_green, old_out)

    def test_the_push_plan_run_writes_coverage_from_one_run(self) -> None:
        """AC3. The CI command over a fixture skill, then lint.yml's coverage step: the report holds
        the fixture script's line, reached only in a worker, and the suite ran once.
        MUTANT: no `.coveragerc` (worker lines lost) or the suite run again to collect coverage."""
        def project(tmp: str, **kw) -> Path:
            root = Path(tmp)
            tests = _skill_project(root, **kw)
            (root / SKILL_REL / "probe_mod.py").write_text(_PROBE, encoding="utf-8")
            (tests / "test_probe_mod.py").write_text(_PROBE_TEST, encoding="utf-8")
            run = self._run(root, _skill_script())
            self.assertEqual(0, run.returncode, run.stdout + run.stderr)
            return root

        with tempfile.TemporaryDirectory(prefix="us1263-") as tmp:
            root = project(tmp)
            cov = self._run(root, _coverage_commands()
                            + f"\n{sys.executable} -m coverage json -o cov.json")
            self.assertEqual(0, cov.returncode, cov.stdout + cov.stderr)
            files = json.loads((root / "cov.json").read_text(encoding="utf-8"))["files"]
            entry = files[f"{SKILL_REL}/probe_mod.py"]
            self.assertIn(2, entry["executed_lines"], "the worker-only line is missing from the report")
            self.assertEqual([], entry["missing_lines"])
            self.assertEqual(["ran"], (root / "ran.log").read_text(encoding="utf-8").split(),
                             "the suite did not run exactly once")

        with self.subTest("control: without .coveragerc the worker's line is not measured"):
            with tempfile.TemporaryDirectory(prefix="us1263-") as tmp:
                root = project(tmp, coveragerc=False)
                cov = self._run(root, _coverage_commands())
                self.assertNotIn("probe_mod.py", cov.stdout, "the control measured the worker anyway")

    def test_ci_holds_the_skill_suite_to_the_push_noise_gate(self) -> None:
        """AC4. A passing test printing two diagnostic lines against a budget of one is refused
        naming the module; one line passes. The wrapper is the push's, and the budget is not raised.
        The shard records what it printed and the combine job's command judges it. MUTANT: the
        recorder dropped from the shard step, so pytest's capture hides the leak."""
        run = str(_skill_step()["run"]) + _judge_script()
        for forbidden in ("TEST_NOISE_BUDGET_FILE", "test-noise-baseline"):
            self.assertNotIn(forbidden, run, "the step names its own budget")

        def leaker(lines: int) -> str:
            body = "".join(f"        print('error: fixture diagnostic {n}')\n" for n in range(lines))
            return ("import unittest\n\n\nclass LeakTests(unittest.TestCase):\n"
                    f"    def test_leaks(self):\n{body}        self.assertTrue(True)\n")

        results = {}
        for lines in (2, 1):
            with tempfile.TemporaryDirectory(prefix="us1263-") as tmp:
                root = Path(tmp)
                tests = _skill_project(root, budget=1)
                (tests / "test_leaky_probe.py").write_text(leaker(lines), encoding="utf-8")
                results[lines] = self._run(root, _skill_script() + _judge_script())
        over, within = results[2], results[1]
        self.assertNotEqual(0, over.returncode, over.stdout + over.stderr)
        self.assertIn("test_leaky_probe", over.stdout + over.stderr)
        self.assertIn("green-run noise gate", over.stdout + over.stderr)
        self.assertEqual(0, within.returncode, within.stdout + within.stderr)


SKILL_TESTS = "tools/skill-tests.sh"


def _jobs() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]


def _live(step: dict) -> str:
    """A step's command with its comment lines dropped."""
    return "\n".join(ln for ln in str(step.get("run", "")).splitlines()
                     if not ln.strip().startswith("#"))


def _unittest_jobs() -> dict[str, dict]:
    """The jobs with a step that runs the skill suite under unittest, by script or directly."""
    return {name: job for name, job in _jobs().items()
            if any(SKILL_TESTS in _live(st) or "unittest discover" in _live(st)
                   for st in job.get("steps", []))}


def _weekly_step() -> dict:
    """The one step of the one weekly job that runs the skill suite under unittest."""
    jobs = _unittest_jobs()
    if len(jobs) != 1:
        raise AssertionError(f"expected one job running the skill suite under unittest: {sorted(jobs)}")
    (job,) = jobs.values()
    found = [st for st in job["steps"] if SKILL_TESTS in _live(st)]
    if len(found) != 1:
        raise AssertionError(f"expected one step running `{SKILL_TESTS}`, found {len(found)}")
    return found[0]


class WeeklyUnittestLaneTests(unittest.TestCase):
    """US1425: the skill suite also runs under `unittest discover`, weekly and on no push, so the
    runner-split class the push's pytest plan cannot see stays checked."""

    def test_the_skill_suite_runs_under_unittest_weekly_and_never_on_push(self) -> None:
        """AC1. One job, guarded to the schedule and a manual dispatch, runs `tools/skill-tests.sh`
        with the boundary marker after the prerequisite steps; no push or pull request job does.
        MUTANT: the job's guard dropped, or the marker `SDLC_STUDIO_BOUNDARY_SUITE=1` dropped, or
        the run left in the `ci` job, or run there through `npm run test:skill`, or the guard
        widened, or the Node steps dropped."""
        jobs = _unittest_jobs()
        self.assertEqual(1, len(jobs), f"one job runs the skill suite under unittest: {sorted(jobs)}")
        ((name, job),) = jobs.items()
        guard = str(job.get("if", ""))
        self.assertEqual("github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'",
                         " ".join(guard.split()), "the guard is exactly the schedule or a dispatch")
        self.assertFalse(job.get("continue-on-error"), "a job-level flag turns a red into a green run")
        on = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))[True]
        self.assertIn("schedule", on, "the workflow has no weekly trigger")

        steps = job["steps"]
        step = _weekly_step()
        self.assertFalse(step.get("continue-on-error"), "a red must fail the job")
        self.assertNotIn("if", step, "a step guard can keep the suite from running")
        command = [ln.strip() for ln in _live(step).splitlines() if SKILL_TESTS in ln]
        self.assertEqual(1, len(command), command)
        self.assertRegex(command[0], rf"^SDLC_STUDIO_BOUNDARY_SUITE=1 bash {re.escape(SKILL_TESTS)}$")
        self.assertNotIn("||", _live(step), "a red is swallowed")
        before = steps[:steps.index(step)]
        text = "\n".join(str(st.get("uses", "")) + str(st.get("run", "")) for st in before)
        for needed in ("actions/checkout", "actions/setup-node", "npm ci", "actions/setup-python",
                       "ripgrep", "requirements-dev.txt"):
            self.assertIn(needed, text, f"no {needed} step before the weekly run")

        for other, body in _jobs().items():
            if other == name:
                continue
            for st in body.get("steps", []):
                self.assertNotIn(SKILL_TESTS, _live(st), f"job {other} runs the skill suite by script")
                self.assertNotIn("unittest discover", _live(st), f"job {other} runs unittest discover")
                for via in ("npm run test:skill", "npm test", "npm run test "):
                    self.assertNotIn(via, _live(st) + " ", f"job {other} runs unittest discover via {via}")
            self.assertNotIn("unittest", str(body.get("if", "")))

    def test_the_weekly_lane_is_red_on_a_pair_only_unittest_splits(self) -> None:
        """AC2. Over BG0770's pair in a fixture skill, the weekly command (read from lint.yml) is red
        naming the failing test, the per-push skill-suite command is green, and both ran the pair.
        MUTANT: the weekly command run through pytest or the push plan, which passes the pair."""
        weekly = _live(_weekly_step()).strip()
        with tempfile.TemporaryDirectory(prefix="us1425-") as tmp:
            root = Path(tmp)
            tests = _skill_project(root)
            shutil.copy2(REPO / SKILL_TESTS, root / SKILL_TESTS)
            prelude = "import sys\nfrom pathlib import Path\n\nsys.path.insert(0, str(Path(__file__).parent))\n"
            for name, source in (("test_bg_gate.py", _GATE_MODULE),
                                 ("test_a_importer.py", _IMPORTER_MODULE)):
                (tests / name).write_text(prelude + source.replace("parents[2]", "parents[5]"),
                                          encoding="utf-8")
            log = root / "ran.log"
            # the noise ratchet reads its budget's shrink-only rule from git: commit the baseline
            for argv in (["init", "-q"], ["add", "tools/test-noise-baseline.json"],
                         ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                          "commit", "-q", "-m", "baseline"]):
                subprocess.run(["git", *argv], cwd=root, env=_clean_env(), check=True,
                               capture_output=True)

            def run(script: str) -> tuple[subprocess.CompletedProcess, list[str]]:
                log.unlink(missing_ok=True)
                cp = subprocess.run(["bash", "-e", "-c", script], cwd=root, env=_clean_env(RUNNER_TEMP=_runner_temp(root)),
                                    capture_output=True, text=True, timeout=900)
                ran = sorted(set(log.read_text(encoding="utf-8").split())) if log.exists() else []
                return cp, ran

            red, red_ran = run(weekly)
            out = red.stdout + red.stderr
            self.assertNotEqual(0, red.returncode, f"the weekly lane passed the pair:\n{out}")
            self.assertIn("test_template_is_there", out)
            self.assertEqual(["gate", "importer"], red_ran, f"both modules ran weekly:\n{out}")

            green, green_ran = run(_skill_script())
            self.assertEqual(0, green.returncode, green.stdout + green.stderr)
            self.assertEqual(["gate", "importer"], green_ran, "both modules ran on the push path")


if __name__ == "__main__":
    unittest.main()
