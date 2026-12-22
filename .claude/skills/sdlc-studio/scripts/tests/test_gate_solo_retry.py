"""A criterion that is red in the batched pass is run again alone with a longer timeout. Green
alone, it is reported as flaky under load, with the load the one shared probe read, and the
lane stays green. Red alone, it fails the lane as before. A criterion that flakes on enough
consecutive releases is listed as a bug candidate.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

gate = loader.load_script("gate")
verify_ac = loader.load_script("verify_ac")

STORY = ("# US0001: demo\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
         "### AC1: it holds\n\n- **Verify:** pytest tools/tests/test_demo.py::test_ok\n")
NODE = "pytest tools/tests/test_demo.py::test_ok"


def _result(ok: bool, code: int = 0, err: str = "") -> object:
    return verify_ac.VerifierResult(ok, "pytest", code, "", err, 5)


class SoloRetryTests(unittest.TestCase):
    def _root(self, config: str = "") -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        (root / "sdlc-studio" / "stories" / "US0001-demo.md").write_text(STORY, encoding="utf-8")
        if config:
            (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
        return root

    def _verify(self, root: Path, alone, timeout: int = 100, load: dict | None = None):
        """verify_story with the batch answering red and `alone` answering a lone run. Returns
        the report and the timeouts the lone runs were given."""
        timeouts: list[int] = []

        def fake_alone(expr, limit, cwd, **kw):
            timeouts.append(limit)
            return alone(expr) if callable(alone) else alone

        probe = {"mode": "warn", "threshold": 4.0, "load": 18.0, "runs": [], "over": True}
        from lib import drive
        with mock.patch.object(verify_ac, "resolve_pytest_from_cache",
                               return_value=_result(False, 1, "failed in the batch")), \
                mock.patch.object(verify_ac, "run_verifier", fake_alone), \
                mock.patch.object(drive, "load_probe", return_value=load or probe):
            report = verify_ac.verify_story(
                root / "sdlc-studio" / "stories" / "US0001-demo.md", dry_run=True,
                timeout=timeout, repo_root=root, pytest_cache={})
        return report, timeouts

    def test_a_retry_green_criterion_is_flaky_and_does_not_fail_the_lane(self) -> None:
        report, timeouts = self._verify(self._root(), _result(True))
        self.assertEqual(report.failed, 0)
        self.assertEqual(report.failures, [])
        self.assertEqual(report.passed, ["AC1"])
        self.assertEqual([f["ac"] for f in report.flaky], ["AC1"])
        self.assertEqual(len(timeouts), 1)

    def test_a_criterion_red_alone_still_fails_the_lane(self) -> None:
        report, _ = self._verify(self._root(), _result(False, 1, "red alone"))
        self.assertEqual(report.failed, 1)
        self.assertEqual(report.flaky, [])
        self.assertEqual(report.failures[0]["ac"], "AC1")
        self.assertIn("failed in the batch", report.failures[0]["stderr"])

    def test_a_criterion_red_alone_on_a_second_line_is_not_flaky(self) -> None:
        """A criterion whose first line flakes and whose second line is red alone fails the lane
        and is not listed as flaky, so the flake history never counts a criterion judged red.
        MUTANT: extending the flaky list from every retried line whatever the verdict."""
        root = self._root()
        story = root / "sdlc-studio" / "stories" / "US0001-demo.md"
        story.write_text(STORY + "- **Verify:** pytest tools/tests/test_demo.py::test_two\n",
                         encoding="utf-8")
        report, timeouts = self._verify(root, lambda expr: _result(
            expr.endswith("test_ok"), 0 if expr.endswith("test_ok") else 1, "red alone"))
        self.assertEqual(len(timeouts), 2)
        self.assertEqual(report.failed, 1)
        self.assertEqual(report.flaky, [])
        self.assertEqual(report.passed, [])

    def test_retry_timeout_is_scaled_by_the_config_factor(self) -> None:
        root = self._root("gate:\n  solo_retry_timeout_factor: 3\n")
        _, timeouts = self._verify(root, _result(True), timeout=100)
        self.assertEqual(timeouts, [300])
        self.assertEqual(verify_ac.solo_retry_factor(self._root()), 3)
        for bad in ("0", "-2", "many"):
            odd = self._root(f"gate:\n  solo_retry_timeout_factor: {bad}\n")
            self.assertEqual(verify_ac.solo_retry_factor(odd), 3)

    def test_flaky_report_uses_the_existing_load_probe(self) -> None:
        report, _ = self._verify(self._root(), _result(True))
        self.assertEqual(report.flaky[0]["load"], 18.0)
        line = gate._flaky_clause(report.flaky and [dict(report.flaky[0], story="US0001")], [])
        self.assertIn("load 18", line)
        for module in (gate, verify_ac):
            source = Path(module.__file__).read_text(encoding="utf-8")
            self.assertNotIn("getloadavg", source)

    def test_repeat_flakes_are_listed_for_a_bug(self) -> None:
        root = self._root("gate:\n  flake_bug_after: 3\n")
        ids = ["US0001::AC1"]
        for release in (1, 2):
            gate._write_flake_history(root, gate._flake_history_update(root, ids, set(ids)))
            self.assertEqual(gate._flaky_clause([], gate._bug_candidates(root)), "", release)
        gate._write_flake_history(root, gate._flake_history_update(root, ids, set(ids)))
        clause = gate._flaky_clause([], gate._bug_candidates(root))
        self.assertIn("US0001::AC1", clause)
        self.assertIn("bug", clause)
        # a release where it ran green resets the count
        gate._write_flake_history(root, gate._flake_history_update(root, [], set(ids)))
        self.assertEqual(gate._bug_candidates(root), [])
        saved = json.loads((root / gate.FLAKE_HISTORY_FILE).read_text(encoding="utf-8"))
        self.assertNotIn("US0001::AC1", saved)
        self.assertIsNone(re.search(r"\d{4}-\d\d-\d\d", json.dumps(saved)))


if __name__ == "__main__":
    unittest.main()
