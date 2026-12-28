"""A criterion that is red in the batched pass is run again alone with a longer timeout. Green
alone, it is reported as flaky under load, with the load the one shared probe read, and the
lane stays green. Red alone, it fails the lane as before. A criterion that flakes on enough
consecutive releases is listed as a bug candidate.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py
"""
from __future__ import annotations

import json
import os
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


#: A stand-in runner: each call is logged; a test named in FAILS is red on its first answer
#: (the batch's, where there is one) and, with `always`, on every later one.
STUB = """#!/usr/bin/env python3
import json, pathlib, sys
here = pathlib.Path.cwd()
runner = pathlib.Path(sys.argv[0]).name
log = here / ".local" / (runner + ".log")
log.parent.mkdir(exist_ok=True)
seen = log.read_text() if log.exists() else ""
log.write_text(seen + " ".join(sys.argv[1:]) + "\\n")
red = not seen or (here / ".local" / "always").exists()
status = "failed" if red else "passed"
mode = here / ".local" / "second"       # what the second run says, where it is not a pass
if not red and mode.exists():
    status = mode.read_text()
if "--json" in sys.argv or "--reporter=json" in sys.argv:
    rows = [{"title": "adds", "fullName": "adds", "status": status}]
    print(json.dumps({"testResults": [{"name": str(here / "web/a.test.js"),
                                       "assertionResults": rows}]}))
else:
    print(f" Tests  1 {status} (1)" if runner == "vitest" else f"Tests:       1 {status}, 1 total")
    sys.exit(1 if red else 0)
"""

FLAKY = """import pathlib
def test_ok():
    mark = pathlib.Path('.local/{name}')
    mark.parent.mkdir(exist_ok=True)
    first = not mark.exists()
    mark.write_text('x')
    assert not first and not pathlib.Path('.local/always').exists()
"""

#: Each form a criterion can take, and whether a batch answers it first.
FORMS = {
    "bare pytest": ("pytest tests/test_bare.py::test_ok", ""),
    "flagged pytest": ("pytest -q tests/test_flag.py::test_ok", ""),
    "shell": ("shell test -e .local/s && test ! -e .local/always || "
              "{ mkdir -p .local; touch .local/s; exit 1; }", ""),
    "vitest": ('vitest web/a.test.js -t "adds"', "vitest"),
    "jest": ("jest adds", "jest"),
}


class EveryVerifierFormTests(unittest.TestCase):
    def _lane(self, line: str, always: bool, status: str = "Done",
              second: str = "") -> tuple[dict, Path]:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for rel, body in {
                "sdlc-studio/stories/US0001-demo.md": STORY.replace(NODE, line).replace(
                    "Done", status),
                "tests/test_bare.py": FLAKY.format(name="b"),
                "tests/test_flag.py": FLAKY.format(name="f"),
                "web/a.test.js": "test('adds', () => {})\n",
                "bin/vitest": STUB, "bin/jest": STUB,
                "node_modules/.bin/jest": STUB}.items():   # the jest batch goes through npx
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(body, encoding="utf-8")
        for stub in ("bin/vitest", "bin/jest", "node_modules/.bin/jest"):
            (root / stub).chmod(0o755)
        if always:
            (root / ".local").mkdir()
            (root / ".local" / "always").write_text("", encoding="utf-8")
        if second:
            (root / ".local").mkdir(exist_ok=True)
            (root / ".local" / "second").write_text(second, encoding="utf-8")
        path = f"{root / 'bin'}{os.pathsep}{os.environ['PATH']}"
        # The stubs have no configuration to show; the gate's own copy of verify_ac asks for it.
        with mock.patch.dict(os.environ, {"PATH": path}), mock.patch.object(
                loader.load_script("verify_ac"), "_only_builtin_reporters", return_value=True):
            res = gate._verify_acs(str(root), batch=True, changed_only=False, record_base=False)
        return res, root

    def test_every_verifier_form_is_retried_alone(self) -> None:
        for form, (line, runner) in FORMS.items():
            with self.subTest(form):
                res, root = self._lane(line, always=False)
                self.assertEqual(res["count"], 0, res["detail"])
                self.assertIn("FLAKY UNDER LOAD: 1 criterion", res["detail"])
                if runner:
                    calls = (root / ".local" / f"{runner}.log").read_text().splitlines()
                    self.assertEqual(len(calls), 2, "the batch, then once alone")
                    self.assertIn("json", calls[0])

    def test_every_verifier_form_red_alone_still_fails(self) -> None:
        for form, (line, runner) in FORMS.items():
            with self.subTest(form):
                res, root = self._lane(line, always=True)
                self.assertEqual(res["count"], 1, res["detail"])
                self.assertNotIn("FLAKY", res["detail"])
                if runner:
                    calls = (root / ".local" / f"{runner}.log").read_text().splitlines()
                    self.assertEqual(len(calls), 2)

    def test_a_run_alone_that_skips_is_as_red_as_the_batch(self) -> None:
        lines = {"jest": FORMS["jest"][0], "vitest": FORMS["vitest"][0],
                 "shell": 'shell npx vitest run web/a.test.js -t "adds"'}
        for form, line in lines.items():
            for second in ("pending", "skipped", "todo"):
                with self.subTest(form=form, second=second):
                    res, _ = self._lane(line, always=False, second=second)
                    self.assertEqual(res["count"], 1, res["detail"])
                    self.assertNotIn("FLAKY", res["detail"])
            with self.subTest(control=form):
                self.assertEqual(self._lane(line, always=False)[0]["count"], 0)

    def test_a_retry_runs_with_nothing_beside_it(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        # Each check logs its start and end, and is red the first time.
        for n in range(1, 5):
            line = (f"shell echo s{n} >> log; sleep 0.2; echo e{n} >> log; "
                    f"test -e m{n} || {{ touch m{n}; exit 1; }}")
            (root / "sdlc-studio" / "stories" / f"US000{n}-demo.md").write_text(
                STORY.replace("US0001", f"US000{n}").replace(NODE, line), encoding="utf-8")
        with mock.patch.dict(os.environ, {gate.VERIFY_WORKERS_ENV: "4"}):
            res = gate._verify_acs(str(root), batch=False, changed_only=False, record_base=False)
        self.assertIn("FLAKY UNDER LOAD: 4 criterion", res["detail"])
        self.assertIn("red on the first run and green when run again alone", res["detail"])
        log = (root / "log").read_text(encoding="utf-8").split()
        for n in "1234":
            again = len(log) - 1 - log[::-1].index(f"s{n}")
            self.assertEqual(log[again + 1], f"e{n}", log)
        self.assertNotEqual(log[1][0], "e", "positive control: first runs go beside one another")

    def test_the_vitest_report_is_read_from_a_file_outside_the_project(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        stub = root / "node_modules" / ".bin" / "vitest"
        stub.parent.mkdir(parents=True)
        stub.write_text("#!/usr/bin/env python3\nimport json, sys\n"
                        "out = [a for a in sys.argv if a.startswith('--outputFile=')]\n"
                        "open(out[0].split('=', 1)[1], 'w').write(json.dumps({'testResults': "
                        "[{'name': 'a.test.js', 'assertionResults': [{'title': 'adds', "
                        "'status': 'passed'}]}]}))\nprint('JSON report written')\n",
                        encoding="utf-8")
        stub.chmod(0o755)
        with mock.patch("shutil.which", lambda _name: None), \
                mock.patch.object(verify_ac, "_only_builtin_reporters", return_value=True):
            rows = verify_ac.vitest_batch_cache(root, ["a.test.js"], 60)
        self.assertEqual([r["status"] for r in rows], ["passed"])
        self.assertEqual(sorted(p.name for p in root.iterdir()), ["node_modules"])

    def test_a_story_claiming_no_completion_is_not_retried(self) -> None:
        res, root = self._lane(FORMS["vitest"][0], always=True, status="Ready")
        self.assertEqual((res["count"], res["unbuilt"]), (0, 1), res["detail"])
        self.assertEqual(len((root / ".local" / "vitest.log").read_text().splitlines()), 1)

    def test_a_refused_line_is_never_run_by_the_retry(self) -> None:
        live = loader.load_script("verify_ac")   # the gate's copy, which others replace
        with mock.patch.object(live, "shell_allowed_for", lambda *a, **kw: False), \
                mock.patch.object(live, "run_verifier", wraps=live.run_verifier) as ran:
            res, root = self._lane(FORMS["shell"][0], always=False)
        self.assertIn("BLOCKED", res["detail"])
        self.assertEqual(ran.call_count, 1, "the refusal itself, and no second run")
        self.assertFalse((root / ".local" / "s").exists())


if __name__ == "__main__":
    unittest.main()
