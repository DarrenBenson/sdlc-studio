"""The skill suite runs as a sharded matrix in CI, and one combine job judges the coverage floor.

AC1 runs the shard command over a fixture project and reads the node ids each shard ran against
the unsharded push plan's. AC2 places modules by recorded seconds. AC3 reads lint.yml's matrix and
combine job and runs two fixture shards under the shard step's own coverage command.

MUTANTS: a split by module count or name order; a module the record does not list dropped; a
module sent to two shards; a heavy pair left in one shard; the combine job without `if: always()`,
without `needs`, or without hidden files kept in a shard's upload; a coverage report in a shard.
"""
from __future__ import annotations

import importlib.util
import json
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
GATE = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "gate.py"
RECORD = REPO / "tools" / "test-durations.json"


def _load_gate():
    spec = importlib.util.spec_from_file_location("gate_under_shard_test", GATE)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


gate = _load_gate()


def _clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTEST_", "COVERAGE_", "SDLC_"))}
    env.update(extra)
    return env


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(text).lstrip(), encoding="utf-8")


def _record(root: Path, seconds: dict[str, float]) -> Path:
    """A durations record in the form the suite run writes: `{commit, tests: {node id: seconds}}`."""
    path = root / "tools" / "test-durations.json"
    _write(path, json.dumps({"commit": "0" * 40, "measured_on": "fixture",
                             "tests": {f"skill/tests/{m}.py::test_one": s for m, s in seconds.items()}}))
    return path


class ShardSplitTests(unittest.TestCase):

    MODULES = ("test_heavy_a", "test_heavy_b", "test_light_1", "test_light_2", "test_unlisted",
               "test_serial", "test_boundary")

    def _project(self, tmp: Path) -> Path:
        root = tmp / "proj"
        _write(root / "pytest.ini", "[pytest]\nmarkers =\n    serial_only: x\n    boundary_only: x\n")
        marks = {"test_serial": "@pytest.mark.serial_only\n", "test_boundary": "@pytest.mark.boundary_only\n"}
        for mod in self.MODULES:
            _write(root / "skill" / "tests" / f"{mod}.py",
                   "import pytest\n\n\n" + marks.get(mod, "") + "def test_one():\n    assert True\n\n\n"
                   "def test_two():\n    assert True\n")
        _record(root, {"test_heavy_a": 50.0, "test_heavy_b": 40.0, "test_light_1": 5.0,
                       "test_light_2": 5.0, "test_serial": 5.0, "test_boundary": 5.0})
        return root

    def _gate(self, root: Path, *extra: str, modules: list[str] | None = None):
        mods = modules or sorted(p.relative_to(root).as_posix()
                                 for p in (root / "skill" / "tests").glob("test_*.py"))
        return subprocess.run([sys.executable, str(GATE), "--root", str(root), "--boundary", "push",
                               "--run-tests", *mods, *extra],
                              cwd=root, env=_clean_env(), capture_output=True, text=True, timeout=300,
                              check=False)

    def _run(self, root: Path, *extra: str) -> set[str]:
        """The node ids one gate run executed, read from the durations it records."""
        record = root / "sdlc-studio" / ".local" / "suite-durations.json"
        record.unlink(missing_ok=True)
        r = self._gate(root, *extra)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        ran = set(json.loads(record.read_text(encoding="utf-8"))["tests"])
        record.unlink()
        return ran

    def test_every_test_runs_in_exactly_one_shard(self) -> None:
        shards = 3
        with tempfile.TemporaryDirectory() as d:
            root = self._project(Path(d))
            whole = self._run(root)
            self.assertEqual(2 * len(self.MODULES), len(whole), sorted(whole))
            per_shard = [self._run(root, "--shard", f"{k}/{shards}") for k in range(1, shards + 1)]
            union = set().union(*per_shard)
            self.assertEqual(whole, union, "the shards together run what the unsharded plan runs")
            self.assertEqual(len(union), sum(len(s) for s in per_shard), "a test ran in two shards")
            self.assertTrue(all(per_shard), "a shard ran nothing")
            self.assertIn("skill/tests/test_unlisted.py::test_one", union, "the unlisted module was dropped")
            self.assertIn("skill/tests/test_boundary.py::test_one", union, "the boundary_only test did not run")
            self.assertIn("skill/tests/test_serial.py::test_one", union, "the serial_only test did not run")
            # a module goes whole to one shard, and the same inputs give the same split
            for mod in self.MODULES:
                homes = [i for i, s in enumerate(per_shard)
                         if any(n.startswith(f"skill/tests/{mod}.py::") for n in s)]
                self.assertEqual(1, len(homes), f"{mod} is in shards {homes}")
            again = [self._run(root, "--shard", f"{k}/{shards}") for k in range(1, shards + 1)]
            self.assertEqual(per_shard, again, "the split moved between two runs of the same inputs")
            # positive control: a spec outside 1..N and a missing record are refused, not run
            light = ["skill/tests/test_light_1.py"]
            for bad in ("0/3", "4/3", "x"):
                r = self._gate(root, "--shard", bad, modules=light)
                self.assertEqual(2, r.returncode, bad + r.stdout + r.stderr)
            (root / "tools" / "test-durations.json").unlink()
            r = self._gate(root, "--shard", "1/2", modules=light)
            self.assertEqual(2, r.returncode, r.stdout + r.stderr)
            self.assertIn("cannot read the durations record", r.stderr)

    def test_the_split_balances_shards_by_measured_duration(self) -> None:
        modules = [f"skill/tests/test_m{i:02d}.py" for i in range(12)]

        def record(heavy: tuple[int, int]) -> dict:
            secs = {m: 5.0 for m in modules}
            secs[modules[heavy[0]]], secs[modules[heavy[1]]] = 100.0, 90.0
            return {f"{m}::test_one": s for m, s in secs.items()}

        for heavy in ((0, 1), (10, 11), (3, 4)):
            tests = record(heavy)
            shards = [gate.shard_selectors(modules, k, 2, tests) for k in (1, 2)]
            self.assertEqual(sorted(modules), sorted(shards[0] + shards[1]), "a module dropped or doubled")
            where = [0 if modules[h] in shards[0] else 1 for h in heavy]
            self.assertNotEqual(where[0], where[1], f"both heavy modules in shard {where[0] + 1}: {heavy}")
            totals = [sum(tests[f"{m}::test_one"] for m in s) for s in shards]
            self.assertLessEqual(max(totals), min(totals) + 100.0, totals)
            self.assertEqual(shards, [gate.shard_selectors(modules, k, 2, tests) for k in (1, 2)])
        # not by names or counts: a name-order split of these twelve puts the heavy pair in the same
        # shard, and a count split gives six and six; the recorded seconds give neither
        tests = record((10, 11))
        by_name = [modules[:6], modules[6:]]
        self.assertTrue(modules[10] in by_name[1] and modules[11] in by_name[1],
                        "premise: a name-order split puts both heavy modules in one shard")
        placed = [gate.shard_selectors(modules, k, 2, tests) for k in (1, 2)]
        self.assertNotEqual(by_name, placed, "the split followed the name order")
        self.assertNotEqual([6, 6], [len(s) for s in placed], "the split followed the module count")
        # a module with no recorded seconds is placed, once
        grown = modules + ["skill/tests/test_new.py"]
        placed = [gate.shard_selectors(grown, k, 2, tests) for k in (1, 2)]
        self.assertEqual(1, sum("skill/tests/test_new.py" in s for s in placed))
        # lint.yml's shard command reads the committed record, which names the run it was measured on
        self.assertIn("--durations tools/test-durations.json", WORKFLOW.read_text(encoding="utf-8"))
        committed = json.loads(RECORD.read_text(encoding="utf-8"))
        self.assertIsInstance(committed["tests"], dict)
        self.assertTrue(str(committed.get("measured_on", "")).strip(), "the record names no run")


def _run_text(job: dict) -> str:
    return "\n".join(str(s.get("run", "")) for s in job.get("steps", []))


class ShardCombineTests(unittest.TestCase):

    def test_one_combine_job_judges_coverage_over_every_shard(self) -> None:
        doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
        jobs = doc["jobs"]
        shard_name = next(n for n, j in jobs.items() if "--shard" in _run_text(j))
        shard = jobs[shard_name]
        combine = next(j for j in jobs.values() if j.get("needs") == shard_name)
        count = int(doc["env"]["SKILL_SHARDS"])
        # one N: the matrix, every shard command and the combine job
        self.assertEqual(list(range(1, count + 1)), shard["strategy"]["matrix"]["shard"])
        self.assertIs(False, shard["strategy"]["fail-fast"], "a red shard cancels the others")
        self.assertIn('--shard "${{ matrix.shard }}/$SKILL_SHARDS"', _run_text(shard))
        self.assertIn('--shards "$SKILL_SHARDS"', _run_text(combine))
        # each shard uploads its data under its own name, hidden files kept, even from a red run
        up = [s for s in shard["steps"] if str(s.get("uses", "")).startswith("actions/upload-artifact@")
              and "coverage" in str(s["with"]["name"])]
        self.assertEqual(1, len(up), up)
        self.assertIn("matrix.shard", up[0]["with"]["name"])
        self.assertIs(True, up[0]["with"].get("include-hidden-files"), "dotfiles are dropped from the upload")
        self.assertEqual("always()", up[0].get("if"))
        self.assertEqual("error", up[0]["with"].get("if-no-files-found"))
        # the combine job waits on the shards, runs after a red one, and fails unless all succeeded
        self.assertEqual("always()", combine["if"])
        guard = next(s for s in combine["steps"] if f"needs.{shard_name}.result" in str(s.get("if", "")))
        self.assertIn("!= 'success'", guard["if"])
        self.assertIn("exit 1", guard["run"])
        fetch = next(s for s in combine["steps"] if "download-artifact" in str(s.get("uses", "")))
        self.assertIs(True, fetch["with"]["merge-multiple"])
        self.assertEqual(1, len(re.findall(r"^coverage combine$", _run_text(combine), re.M)))
        self.assertEqual(1, len(re.findall(r"coverage report --omit='\*/tests/\*' --fail-under=80",
                                           _run_text(combine))))
        for name, job in jobs.items():
            if job is not combine:
                self.assertNotIn("coverage report", _run_text(job), f"{name} judges a floor of its own")
                self.assertNotIn("coverage combine", _run_text(job), f"{name} combines data of its own")
        # the shard's coverage command, run over two fixture shards, then combined as the job does
        step = next(s for s in shard["steps"] if "coverage run" in str(s.get("run", "")))
        prefix = re.search(r'python3 -m coverage run --data-file="([^"]+)" --source="([^"]+)"', step["run"])
        self.assertIsNotNone(prefix, step["run"])
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            work = tmp / "proj"
            for mod in ("mod_a", "mod_b", "mod_worker"):
                _write(work / "skill" / f"{mod}.py", "def f():\n    return 1\n")
            for mod in ("mod_a", "mod_b"):
                _write(work / "skill" / "tests" / f"test_{mod}.py",
                       f"import sys\nsys.path.insert(0, 'skill')\nimport {mod}\n\n\ndef test_{mod}():\n"
                       f"    assert {mod}.f()\n")
            _write(work / "skill" / "tests" / "test_worker.py",
                   "import sys\nsys.path.insert(0, 'skill')\n\n\ndef test_w():\n    import mod_worker\n"
                   "    assert mod_worker.f() == 1\n")
            _write(work / "pytest.ini", "[pytest]\naddopts = --import-mode=importlib\n")
            shutil.copy(REPO / ".coveragerc", work / ".coveragerc")
            merged = tmp / "merged"
            merged.mkdir()
            for n, tests in ((1, ["test_mod_a.py"]), (2, ["test_mod_b.py", "test_worker.py"])):
                runner_temp = tmp / f"shard{n}"
                data = prefix.group(1).replace("$RUNNER_TEMP", str(runner_temp))
                r = subprocess.run(
                    [sys.executable, "-m", "coverage", "run", f"--data-file={data}", "--source=skill",
                     "-m", "pytest", "-q", "-p", "no:cacheprovider", "-n", "2",
                     *[f"skill/tests/{t}" for t in tests]],
                    cwd=work, env=_clean_env(COVERAGE_CORE="sysmon"), capture_output=True, text=True,
                    timeout=300, check=False)
                self.assertEqual(0, r.returncode, r.stdout + r.stderr)
                files = list((runner_temp / "coverage").glob(".coverage*"))
                self.assertTrue(files, "the shard left no data file")
                for f in files:
                    shutil.copy(f, merged / f.name)
            env = _clean_env(COVERAGE_FILE=str(merged / ".coverage"))
            out = ""
            for argv in (["combine"], ["report", "--omit=*/tests/*", "--show-missing"]):
                r = subprocess.run([sys.executable, "-m", "coverage", *argv], cwd=work, env=env,
                                   capture_output=True, text=True, timeout=120, check=False)
                self.assertEqual(0, r.returncode, r.stdout + r.stderr)
                out = r.stdout
            for mod in ("mod_a", "mod_b", "mod_worker"):
                self.assertRegex(out, rf"skill/{mod}\.py\s+2\s+0\s+100%", out)


if __name__ == "__main__":
    unittest.main()
