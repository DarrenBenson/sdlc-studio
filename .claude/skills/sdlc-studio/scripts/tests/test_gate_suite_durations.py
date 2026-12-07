"""US1426: the push's plan records each test's measured seconds, and CI keeps the record.

A shard split or a speed cut needs what each test cost. The full-suite lane and `--run-tests`
(which CI runs) fold pytest's per-test figures, setup, call and teardown together, into
`sdlc-studio/.local/suite-durations.json`; the full-suite lane writes what it measured, any
other run refreshes the tests it measured and keeps the rest; CI uploads the file after its
suite steps, red or green.

Cases drive the shipped CLI over a throwaway fixture project, except two parts that run in
process: AC3's atomic-write spy calls `gate.record_durations`, and AC2 reads lint.yml statically.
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
MIX = ("import time\n\nimport pytest\n\n\ndef test_normal():\n    assert True\n\n\n"
       "@pytest.mark.boundary_only\ndef test_heavy():\n    time.sleep(0.3)\n")
TWO = "def test_a():\n    assert True\n\n\ndef test_b():\n    assert True\n"
#: Appends one line per pytest session that executes tests (the master, not an xdist worker),
#: saying whether it was given the duration flags.
CONFTEST = ("import pathlib\n\n\ndef pytest_sessionstart(session):\n"
            "    cfg = session.config\n"
            "    if hasattr(cfg, 'workerinput') or cfg.option.collectonly:\n        return\n"
            "    with open(pathlib.Path(__file__).parent / 'sessions.log', 'a') as fh:\n"
            "        fh.write(f'{cfg.option.durations}\\n')\n")
INI = ("[pytest]\nmarkers =\n    serial_only: runs alone\n    boundary_only: runs at the push\n")


def _env() -> dict:
    return {k: v for k, v in os.environ.items()
            if not k.startswith(("PYTEST_XDIST", "PYTEST_CURRENT_TEST", "GIT_"))
            and k not in ("SDLC_GATE_BOUNDARY", "SDLC_STUDIO_BOUNDARY_SUITE")}


def _fixture(root: Path) -> str:
    """A repository with both suites; returns its HEAD."""
    for rel, body in ((f"{SKILL}/test_fast.py", FAST), (f"{SKILL}/test_slow.py", SLOW),
                      (f"{SKILL}/test_serial.py", SERIAL), (f"{SKILL}/test_boundary.py", BOUNDARY),
                      (f"{TOOLS}/test_tool.py", TOOL), ("pytest.ini", INI), ("conftest.py", CONFTEST),
                      ("sdlc-studio/README.md", "# fixture\n")):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    gitutil.git(["init", "-q"], root)
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "fixture"], root)
    return gitutil.git(["rev-parse", "HEAD"], root).stdout.decode().strip()


def _commit(root: Path, message: str) -> str:
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", message], root)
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
        record from the lane; record only the parallel phase; leave the commit out; run one more pytest pass without
        the duration flags."""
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
            sessions = (root / "sessions.log").read_text(encoding="utf-8").split()
            self.assertGreaterEqual(len(sessions), 2, "the lane's phases left no session")
            self.assertEqual({"0"}, set(sessions), "a pytest pass ran without the duration flags")

    def test_parse_durations_sums_the_three_phases_of_a_test(self) -> None:
        """AC1's sum. MUTANT: take the longest phase instead of adding them."""
        text = ("0.60s setup    a.py::T::t\n0.10s call     a.py::T::t\n"
                "0.20s teardown a.py::T::t\n0.05s call     a.py::u\n")
        self.assertEqual({"a.py::T::t": 0.9, "a.py::u": 0.05}, gate.parse_durations(text))

    def test_ci_s_push_plan_run_writes_and_keeps_the_same_record(self) -> None:
        """AC2. MUTANTS: record only inside the full-suite lane; an upload step without
        `if: always()`; an upload that comes before the last suite step; keep a file other
        than the record."""
        import yaml  # noqa: PLC0415 - the skill's one required third party
        jobs = yaml.safe_load(LINT_YML.read_text(encoding="utf-8"))["jobs"]
        found = [(job, i) for job, body in jobs.items() for i, step in enumerate(body["steps"])
                 if "--boundary push --run-tests" in str(step.get("run", ""))]
        self.assertTrue(found, "no CI step runs the push plan")
        # One job per suite: each job that runs the push plan keeps the record from its own last
        # suite step, so the two suites' uploads are separate artefacts.
        names = []
        for job in sorted({j for j, _ in found}):
            steps = jobs[job]["steps"]
            last = max(i for j, i in found if j == job)
            keep = [s for s in steps[last + 1:] if s.get("if") == "always()"
                    and str(s.get("uses", "")).startswith("actions/upload-artifact@")
                    and "suite-durations.json" in str(s.get("with", {}).get("path", ""))]
            self.assertTrue(keep, f"{job}: no always() upload of the record after its last suite step")
            names += [str(k["with"].get("name")) for k in keep]
        self.assertEqual(len(names), len(set(names)), f"two uploads share an artefact name: {names}")
        steps_of = {(j, i): jobs[j]["steps"][i] for j, i in found}
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as d2:
            root, ref = Path(d), Path(d2)
            _fixture(root)
            _fixture(ref)
            self.assertEqual(0, _gate(ref, "--boundary", "push", "--only", "full-suite").returncode)
            ran = 0
            for key in found:
                for line in steps_of[key]["run"].splitlines():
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
        """AC3. MUTANTS: overwrite the record whole; drop the other module's entries; replace a
        measured module whole (loses its `boundary_only` and unselected-node entries); write in
        place rather than atomically; echo the duration lines or pytest's empty rule."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            (root / SKILL / "test_mix.py").write_text(MIX, encoding="utf-8")
            (root / SKILL / "test_two.py").write_text(TWO, encoding="utf-8")
            _commit(root, "more tests")
            mix, two = f"{SKILL}/test_mix.py", f"{SKILL}/test_two.py"
            self.assertEqual(0, _gate(root, "--boundary", "push", "--only", "full-suite").returncode)
            full = _record(root)["tests"]
            heavy, test_b = f"{mix}::test_heavy", f"{two}::test_b"
            self.assertGreaterEqual(full[heavy], 0.25)
            # A commit's selection leaves `boundary_only` out: its figure must survive.
            proc = _gate(root, "--run-tests", mix)
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
            tests = _record(root)["tests"]
            self.assertEqual(full[heavy], tests[heavy])
            self.assertIn(f"{mix}::test_normal", tests)
            self.assertNotRegex(proc.stdout, r"\d+(?:\.\d+)?s (?:setup|call|teardown) ")
            self.assertNotIn("slowest durations", proc.stdout)
            # One node id refreshes itself and leaves its siblings.
            proc = _gate(root, "--run-tests", f"{two}::test_a")
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
            self.assertEqual(full[test_b], _record(root)["tests"][test_b])
            # Another module's entries are kept.
            other = f"{TOOLS}/test_other.py::test_other"
            record = _record(root)
            record["tests"][other] = 7.25
            path = root / RECORD
            path.write_text(json.dumps(record), encoding="utf-8")
            proc = _gate(root, "--run-tests", f"{SKILL}/test_fast.py")
            self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
            tests = _record(root)["tests"]
            self.assertEqual(7.25, tests[other])
            self.assertEqual(full[heavy], tests[heavy])
            self.assertIn(f"{SKILL}/test_fast.py::test_fast", tests)
            self.assertEqual([RECORD.name], os.listdir(path.parent), "a temp file was left")
            real = gate.sdlc_md.atomic_write
            with mock.patch.object(gate.sdlc_md, "atomic_write", side_effect=real) as spy:
                gate.record_durations(str(root), ["0.10s call     tools/tests/test_new.py::t"])
            self.assertEqual(1, spy.call_count)
            self.assertIn("tools/tests/test_new.py::t", _record(root)["tests"])
            self.assertIn(other, _record(root)["tests"])

    def test_the_full_suite_lane_drops_a_module_that_left_the_suite(self) -> None:
        """AC3's other side. MUTANT: the lane merges into the old record instead of writing
        what it measured, so a deleted module's entry stays under the new commit."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _fixture(root)
            self.assertEqual(0, _gate(root, "--boundary", "push", "--only", "full-suite").returncode)
            self.assertIn(f"{SKILL}/test_fast.py::test_fast", _record(root)["tests"])
            gitutil.git(["rm", "-q", f"{SKILL}/test_fast.py"], root)
            head = _commit(root, "drop a module")
            self.assertEqual(0, _gate(root, "--boundary", "push", "--only", "full-suite").returncode)
            record = _record(root)
            self.assertEqual(head, record["commit"])
            self.assertNotIn(f"{SKILL}/test_fast.py::test_fast", record["tests"])
            self.assertIn(f"{SKILL}/test_serial.py::test_serial", record["tests"])


if __name__ == "__main__":
    unittest.main()
