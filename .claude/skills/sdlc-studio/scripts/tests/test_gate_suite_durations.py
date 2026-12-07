"""US1426: the push's plan records each test's measured seconds, and CI keeps the record.

A shard split or a speed cut needs what each test cost. The full-suite lane and `--run-tests`
(which CI runs) fold pytest's per-test figures, setup, call and teardown together, into
`sdlc-studio/.local/suite-durations.json`; a run replaces the modules it measured and keeps the
rest; CI uploads the file after its suite steps, red or green.

Every case drives the shipped CLI over a throwaway fixture project.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

gate = loader.load_script("gate")

GATE = Path(__file__).resolve().parent.parent / "gate.py"
LINT_YML = Path(__file__).resolve().parents[5] / ".github" / "workflows" / "lint.yml"
SKILL = ".claude/skills/sdlc-studio/scripts/tests"
TOOLS = "tools/tests"
RECORD = Path("sdlc-studio") / ".local" / "suite-durations.json"

FAST = "def test_fast():\n    assert True\n"
SLOW = ("import time\nimport unittest\n\n\n"
        "class SlowSetup(unittest.TestCase):\n"
        "    @classmethod\n    def setUpClass(cls):\n        time.sleep(0.6)\n\n"
        "    def test_first(self):\n        pass\n")
SERIAL = ("import pytest\n\n\n@pytest.mark.serial_only\n"
          "def test_serial():\n    assert True\n")
BOUNDARY = ("import pytest\n\n\n@pytest.mark.boundary_only\n"
            "def test_boundary():\n    assert True\n")
TOOL = "def test_tool():\n    assert True\n"
INI = ("[pytest]\nmarkers =\n    serial_only: runs alone\n    boundary_only: runs at the push\n")


def _env() -> dict:
    return {k: v for k, v in os.environ.items()
            if not k.startswith(("PYTEST_XDIST", "PYTEST_CURRENT_TEST", "GIT_"))
            and k not in ("SDLC_GATE_BOUNDARY", "SDLC_STUDIO_BOUNDARY_SUITE")}


def _fixture(root: Path) -> str:
    """A repository with both suites; returns its HEAD."""
    for rel, body in ((f"{SKILL}/test_fast.py", FAST), (f"{SKILL}/test_slow.py", SLOW),
                      (f"{SKILL}/test_serial.py", SERIAL), (f"{SKILL}/test_boundary.py", BOUNDARY),
                      (f"{TOOLS}/test_tool.py", TOOL), ("pytest.ini", INI),
                      ("sdlc-studio/README.md", "# fixture\n")):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    gitutil.git(["init", "-q"], root)
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "fixture"], root)
    return gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()


def _gate(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE), "--root", str(root), *args],
                          capture_output=True, text=True, env=_env(), cwd=str(GATE.parent),
                          timeout=300)


def _record(root: Path) -> dict:
    return json.loads((root / RECORD).read_text(encoding="utf-8"))


class SuiteDurationsTests(unittest.TestCase):

    def test_the_full_suite_lane_records_each_test_s_measured_seconds(self) -> None:
        """AC1. MUTANTS: record call time alone (the slow class's setup is lost); drop the
        record from the lane; record only the parallel phase; leave the commit out."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            head = _fixture(root)
            proc = _gate(root, "--boundary", "push", "--only", "full-suite")
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
            record = _record(root)
            self.assertEqual(head, record["commit"])
            tests = record["tests"]
            slow = f"{SKILL}/test_slow.py::SlowSetup::test_first"
            self.assertEqual({f"{SKILL}/test_fast.py::test_fast", slow,
                              f"{SKILL}/test_serial.py::test_serial",
                              f"{SKILL}/test_boundary.py::test_boundary",
                              f"{TOOLS}/test_tool.py::test_tool"}, set(tests))
            self.assertGreaterEqual(tests[slow], 0.5)
            self.assertLess(tests[f"{SKILL}/test_fast.py::test_fast"], 0.5)

    def test_ci_s_push_plan_run_writes_and_keeps_the_same_record(self) -> None:
        """AC2. MUTANTS: record only inside the full-suite lane; an upload step without
        `if: always()`; an upload that comes before the last suite step; keep a file other
        than the record."""
        import yaml  # noqa: PLC0415 - the skill's one required third party
        jobs = yaml.safe_load(LINT_YML.read_text(encoding="utf-8"))["jobs"]
        found = [(job, i) for job, body in jobs.items() for i, step in enumerate(body["steps"])
                 if "--boundary push --run-tests" in str(step.get("run", ""))]
        self.assertTrue(found, "no CI step runs the push plan")
        job = found[0][0]
        self.assertEqual({job}, {j for j, _ in found}, "the push-plan steps span several jobs")
        steps = jobs[job]["steps"]
        last = max(i for _, i in found)
        keep = [s for s in steps[last + 1:] if s.get("if") == "always()"
                and str(s.get("uses", "")).startswith("actions/upload-artifact@")
                and "suite-durations.json" in str(s.get("with", {}).get("path", ""))]
        self.assertTrue(keep, "no always() upload of the record after the last suite step")
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as d2:
            root, ref = Path(d), Path(d2)
            _fixture(root)
            _fixture(ref)
            self.assertEqual(0, _gate(ref, "--boundary", "push", "--only", "full-suite").returncode)
            ran = 0
            for _, i in found:
                for line in steps[i]["run"].splitlines():
                    if "--boundary push --run-tests" not in line:
                        continue
                    suite = TOOLS if "tools/tests" in line else SKILL
                    selectors = sorted(Path(p).relative_to(root).as_posix()
                                       for p in glob.glob(str(root / suite / "test_*.py")))
                    # `--only` names the lane for test_gate.py's scoping guard; `--run-tests` ignores it.
                    proc = _gate(root, "--boundary", "push", "--only", "full-suite",
                                 "--run-tests", *selectors)
                    self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
                    ran += 1
            self.assertGreaterEqual(ran, 2, "CI runs the skill suite and tools/tests")
            self.assertEqual(set(_record(ref)["tests"]), set(_record(root)["tests"]))

    def test_a_run_keeps_the_entries_it_did_not_measure(self) -> None:
        """AC3. MUTANTS: overwrite the record whole; drop the other module's entries; keep the
        stale entries of the module this run measured; write in place rather than atomically."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            other = f"{TOOLS}/test_other.py::test_other"
            stale = f"{SKILL}/test_fast.py::test_gone"
            path = root / RECORD
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"commit": "old", "tests": {other: 7.25, stale: 3.0}}),
                            encoding="utf-8")
            proc = _gate(root, "--run-tests", f"{SKILL}/test_fast.py")
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
            tests = _record(root)["tests"]
            self.assertEqual(7.25, tests[other])
            self.assertNotIn(stale, tests)
            self.assertIn(f"{SKILL}/test_fast.py::test_fast", tests)
            self.assertEqual([RECORD.name], os.listdir(path.parent), "a temp file was left")
            real = gate.sdlc_md.atomic_write
            with mock.patch.object(gate.sdlc_md, "atomic_write", side_effect=real) as spy:
                gate.record_durations(str(root), ["0.10s call     tools/tests/test_new.py::t"])
            self.assertEqual(1, spy.call_count)
            kept = _record(root)["tests"]
            self.assertEqual({other, f"{SKILL}/test_fast.py::test_fast",
                              "tools/tests/test_new.py::t"}, set(kept))


if __name__ == "__main__":
    unittest.main()
