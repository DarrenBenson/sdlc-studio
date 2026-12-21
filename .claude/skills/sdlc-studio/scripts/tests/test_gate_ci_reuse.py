"""With CI reuse configured, a criterion a green CI job on the same tree covers is recorded as
verified by reference to that run, never as executed, and the report and reconcile keep the two
apart. Reuse is off by default and off for a different tree, a red job or an uncovered file.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

gate = loader.load_script("gate")
verify_ac = loader.load_script("verify_ac")

NAMES = ("alpha", "beta")


def _git(root: Path, *args: str) -> str:
    out = gitutil.git(list(args), cwd=root).stdout
    return (out.decode() if isinstance(out, bytes) else out).strip()


def _fixture(root: Path, config: str = "") -> None:
    """Two stories, one per module: each names `tools/tests/test_<name>.py`, one passing test."""
    (root / "tools" / "tests").mkdir(parents=True)
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    (root / ".gitignore").write_text(".local/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    for i, name in enumerate(NAMES, 1):
        (root / "tools" / "tests" / f"test_{name}.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")
        (root / "sdlc-studio" / "stories" / f"US{i:04d}-{name}.md").write_text(
            f"# US{i:04d}: {name}\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
            f"### AC1: {name} works\n\n"
            f"- **Verify:** pytest tools/tests/test_{name}.py::test_ok\n", encoding="utf-8")
    if config:
        (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")


ENABLED = ("gate:\n  ci_reuse:\n    enabled: true\n    jobs:\n"
           "      unit: [tools/tests/test_alpha.py]\n")


def _run(commit: str, tree: str, conclusion: str = "success", job: str = "unit",
         job_conclusion: str = "success") -> dict:
    return {"id": "9001", "commit": commit, "tree": tree, "conclusion": conclusion,
            "jobs": [{"name": job, "conclusion": job_conclusion}]}


def _lane(root: Path, runs: list[dict]) -> tuple[dict, list[str]]:
    """The lane's verdict and the stories it actually executed, by id."""
    ran: list[str] = []
    real = verify_ac.verify_story

    def spy(path, *a, **kw):
        ran.append(Path(path).name.split("-")[0])
        return real(path, *a, **kw)

    with mock.patch.object(verify_ac, "verify_story", spy), \
            mock.patch.object(gate, "_ci_runs", lambda _root: runs), \
            mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
        res = gate._verify_acs(str(root), batch=False, changed_only=False, record_base=True)
    return res, sorted(ran)


class CiReuseTests(unittest.TestCase):
    def _root(self, config: str = ENABLED) -> tuple[Path, str, str]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, config)
        return root, _git(root, "rev-parse", "HEAD"), _git(root, "rev-parse", "HEAD^{tree}")

    def test_covered_criterion_is_verified_by_reference_not_run(self) -> None:
        root, head, tree = self._root()
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0002"], "the covered story's command is not executed")
        self.assertEqual(res["count"], 0, res["detail"])
        refs = res["scope"]["by_reference"]
        self.assertEqual(len(refs), 1)
        self.assertEqual((refs[0]["run"], refs[0]["commit"], refs[0]["job"]),
                         ("9001", head, "unit"))
        self.assertIn("US0001::AC1", refs[0]["criteria"])
        self.assertIn("VERIFIED BY REFERENCE", res["detail"])
        self.assertIn("9001", res["detail"])

    def test_a_different_tree_reuses_nothing(self) -> None:
        root, head, tree = self._root()
        res, ran = _lane(root, [_run(head, "0" * 40)])
        self.assertEqual(ran, ["US0001", "US0002"])
        self.assertEqual(res["scope"]["by_reference"], [])
        self.assertNotIn("VERIFIED BY REFERENCE", res["detail"])
        # A dirty tree is not the release commit's tree either.
        (root / "tools" / "tests" / "test_alpha.py").write_text(
            "def test_ok():\n    assert 1\n", encoding="utf-8")
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0001", "US0002"])
        self.assertEqual(res["scope"]["by_reference"], [])

    def test_reference_is_reported_apart_from_executed(self) -> None:
        root, head, tree = self._root()
        res, _ran = _lane(root, [_run(head, tree)])
        self.assertEqual(res["scope"]["run"], 1, "one story executed, not two")
        self.assertEqual(res["scope"]["by_reference_acs"], 1)
        self.assertIn("1/1 executable AC(s) green", res["detail"])
        self.assertIsNone(gate.read_verify_base(str(root)),
                          "a run that executed less than all is not a recorded full verify")
        self.assertIn("1 AC(s) in 1 story/stories VERIFIED BY REFERENCE", res["detail"])
        # reconcile reads the recorded run: a sound reference passes, then fails when stale.
        self.assertEqual(gate.reference_drift(str(root)), [])
        run_file = root / gate.VERIFY_RUN_FILE
        record = gate.json.loads(run_file.read_text(encoding="utf-8"))
        self.assertEqual(len(record["by_reference"]), 1)
        record["by_reference"][0]["tree"] = "f" * 40
        run_file.write_text(gate.json.dumps(record), encoding="utf-8")
        self.assertEqual(len(gate.reference_drift(str(root))), 1, "a stale tree fails")
        record["by_reference"][0].pop("run")
        run_file.write_text(gate.json.dumps(record), encoding="utf-8")
        self.assertEqual(len(gate.reference_drift(str(root))), 1, "a missing run id fails")
        with mock.patch.object(gate, "reconcile_drift_tally",
                               lambda _r: {"count": 0, "blocked": 0, "settled": {}}):
            lane = gate._reconcile(str(root))
        self.assertEqual(lane["count"], 1, "reconcile counts the bad reference")

    def test_reuse_is_opt_in_and_needs_a_green_covering_job(self) -> None:
        root, head, tree = self._root(config="")
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0001", "US0002"], "default config reuses nothing")
        self.assertEqual(res["scope"]["by_reference"], [])
        root, head, tree = self._root()
        for runs in ([_run(head, tree, job_conclusion="failure")],
                     [_run(head, tree, conclusion="failure")],
                     [_run(head, tree, job="lint")],
                     []):
            res, ran = _lane(root, runs)
            self.assertEqual(ran, ["US0001", "US0002"], runs)
            self.assertEqual(res["scope"]["by_reference"], [])
        res, ran = _lane(root, [_run(head, tree)])
        self.assertEqual(ran, ["US0002"], "positive control: the green covering job reuses")


if __name__ == "__main__":
    unittest.main()
