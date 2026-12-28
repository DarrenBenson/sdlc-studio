"""The test budget `refine` and `sprint plan` print (`lib/story_budget.py`): tiers, prices, the
two warnings, and that all of it is advice.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import loader  # noqa: E402
from lib import run_state, story_budget  # noqa: E402

refine = loader.load_script("refine")
sprint = loader.load_script("sprint")
gate = loader.load_script("gate")
verify = loader.load_script("verify_ac")

_E2E_REFERENCE = _SCRIPTS.parent / "reference-test-e2e-guidelines.md"


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _criteria(lines: list[str | None]) -> str:
    """An Acceptance Criteria section with one criterion per entry; None has no Verify line."""
    out = "## Acceptance Criteria\n\n"
    for n, line in enumerate(lines, 1):
        out += f"### AC{n}: it holds ({n})\n\n- **Given** a state\n"
        out += f"- **Verify:** {line}\n\n" if line is not None else "\n"
    return out


def _unit(root: Path, uid: str, lines: list[str | None], status: str | None = None) -> dict:
    """A groomed story or bug carrying `lines`, returned as a batch item."""
    bug = uid.startswith("BG")
    status = status or ("Open" if bug else "Ready")
    _write(root / "src" / f"{uid}.py", "")
    path = _write(root / "sdlc-studio" / ("bugs" if bug else "stories") / f"{uid}-x.md",
                  f"# {uid}: x\n\n> **Status:** {status}\n> **Severity:** Medium\n"
                  f"> **Points:** 2\n> **Affects:** src/{uid}.py\n\n" + _criteria(lines))
    return {"id": uid, "type": "bug" if bug else "story", "path": str(path)}


def _records(root: Path, tests: dict | None = None, failures: dict | None = None) -> None:
    local = root / "sdlc-studio" / ".local"
    if tests is not None:
        _write(local / "suite-durations.json", json.dumps({"commit": "x", "tests": tests}))
    if failures is not None:
        _write(local / "verify-report.json", json.dumps(
            {"stories": {f"{uid}-x": {"failures": rows} for uid, rows in failures.items()}}))


def _red(ac: str, verifier: str, millis: int, exit_code: int = 1, **more) -> dict:
    return {"ac": ac, "verifier": verifier, "duration_ms": millis, "exit_code": exit_code, **more}


def _run(module, argv: list[str]) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = module.main(argv)
    return rc, out.getvalue()


def _line(text: str, start: str) -> str:
    found = [ln for ln in text.splitlines() if ln.startswith(start)]
    assert len(found) == 1, f"{len(found)} lines start {start!r} in:\n{text}"
    return found[0]


class _Project(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        # no transcript store, so a `plan --write` here never reads the operator's session
        empty = self.root / "no-transcripts"
        empty.mkdir()
        env = unittest.mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(empty)})
        env.start()
        self.addCleanup(env.stop)

    def plan(self, ids: list[str], *extra: str) -> tuple[int, str]:
        worklist = _write(self.root / "w.txt", "".join(f"{i}\n" for i in ids))
        return _run(sprint, ["plan", "--worklist", str(worklist), "--no-fetch",
                             "--skip-personas", "--root", str(self.root), *extra])


class RefineBudgetTests(_Project):
    def _request(self) -> None:
        _write(self.root / "src" / "a.py", "")
        _write(self.root / "sdlc-studio" / "change-requests" / "CR0001-x.md",
               "# CR-0001: x\n\n> **Status:** Approved\n> **Priority:** P1\n"
               "> **Type:** Improvement\n> **Size:** L\n> **Affects:** src/a.py\n\n"
               "## Summary\n\ns\n\n## Acceptance Criteria\n\n- [ ] it works\n\n## Impact\n\ni\n")

    def _refine(self, verb: str, epic: str, *stories: str, extra: tuple = ()) -> str:
        argv = [verb, "--root", str(self.root), "--request", "CR0001", "--epic-title", epic]
        for story in stories:
            argv += ["--story", story]
        rc, out = _run(refine, [*argv, *extra])
        self.assertEqual(0, rc, out)
        return out

    def test_refine_prints_each_storys_budget(self) -> None:
        self._request()
        applied = self._refine("apply", "First", "A|2", "B|3", extra=("--skip-personas",))
        self.assertEqual("  US0001 tests: not yet budgeted", _line(applied, "  US0001 tests:"))
        self.assertEqual("  US0002 tests: not yet budgeted", _line(applied, "  US0002 tests:"))
        self.assertIn("2 not yet budgeted", _line(applied, "  total of 2 unit(s):"))
        story = next((self.root / "sdlc-studio" / "stories").glob("US0001-*.md"))
        text = story.read_text(encoding="utf-8")
        head, tail = text.split("## Acceptance Criteria", 1)
        story.write_text(head + _criteria([
            "pytest tests/test_a.py::T::one", "pytest tests/integration/test_b.py",
            "shell npx playwright test e2e/a.spec.ts", "grep x src/a.py", "manual read it",
        ]) + "## Revision History" + tail.split("## Revision History", 1)[1], encoding="utf-8")

        added = self._refine("add", "Second", "C|1")

        self.assertIn("1 unit, 1 integration, 1 end-to-end, 1 other, 1 manual; check cost",
                      _line(added, "  US0001 tests:"))
        self.assertEqual("  US0003 tests: not yet budgeted", _line(added, "  US0003 tests:"))
        self.assertIn("total of 3 unit(s):", added)
        self.assertNotIn("0.0s", added)
        dry = self._refine("add", "Third", "D|1", extra=("--dry-run",))
        self.assertIn("1 unit, 1 integration", _line(dry, "  US0001 tests:"))
        self.assertEqual("  new story 1 tests: not yet budgeted", _line(dry, "  new story 1 tests:"))
        rc, out = _run(refine, ["add", "--root", str(self.root), "--request", "CR0001",
                                "--epic-title", "Fourth", "--story", "E|1", "--format", "json"])
        self.assertEqual(0, rc)
        rows = json.loads(out)["test_budget"]["units"]
        self.assertEqual(1, rows[0]["tiers"]["end-to-end"])

    def test_a_closed_story_of_the_request_is_not_budgeted_again(self) -> None:
        for uid, status in (("US0001", "Done"), ("US0002", "Ready")):
            item = _unit(self.root, uid, ["pytest tests/test_a.py"], status=status)
            path = Path(item["path"])
            path.write_text(path.read_text(encoding="utf-8").replace(
                "> **Points:**", "> **Delivers:** CR0001\n> **Points:**"), encoding="utf-8")
        _unit(self.root, "US0003", ["pytest tests/test_a.py"])     # delivers something else
        found = story_budget.request_units(self.root, "CR-0001", [])
        self.assertEqual(["US0002"], [u["id"] for u in found])


class PlanBudgetTests(_Project):
    def test_the_plan_prints_each_units_budget_and_a_total(self) -> None:
        _records(self.root, tests={"tests/test_a.py::T::one": 2.0})
        _unit(self.root, "US0001", ["pytest tests/test_a.py::T::one",
                                    "shell npx playwright test e2e/a.spec.ts"])
        _unit(self.root, "BG0001", ["pytest tests/integration/test_b.py"])
        _unit(self.root, "US0002", ["manual read it", None])

        rc, text = self.plan(["US0001", "BG0001", "US0002"])
        self.assertEqual(0, rc, text)
        self.assertEqual("  US0001 tests: 1 unit, 0 integration, 1 end-to-end, 0 other, 0 manual; "
                         "check cost 2.0s (1 recorded (2.0s), 1 not priced)",
                         _line(text, "  US0001 tests:"))
        self.assertIn("0 unit, 1 integration", _line(text, "  BG0001 tests:"))
        self.assertIn("\n  US0002 tests: 0 unit, 0 integration, 0 end-to-end, 0 other, 1 manual; "
                      "no check to run; 1 with no check named\n", text)
        total = _line(text, "  total of 3 unit(s):")
        self.assertIn("1 unit, 1 integration, 1 end-to-end, 0 other, 1 manual", total)
        self.assertIn("2.0s (1 recorded (2.0s), 2 not priced)", total)

        rc, out = self.plan(["US0001", "BG0001", "US0002"], "--format", "json")
        self.assertEqual(0, rc, out)
        data = json.loads(out)["test_budget"]
        self.assertEqual({"unit": 1, "integration": 1, "end-to-end": 1, "other": 0, "manual": 1},
                         data["total"]["tiers"])
        self.assertEqual(2.0, data["total"]["cost"]["seconds"])
        self.assertEqual(2, data["total"]["cost"]["unpriced"])
        self.assertEqual({"US0001", "BG0001", "US0002"}, {r["id"] for r in data["units"]})

        rc, written = self.plan(["US0001", "BG0001", "US0002"], "--write")
        self.assertEqual(0, rc, written)
        self.assertEqual(total, _line(written, "  total of 3 unit(s):"))
        saved = self.root / "sdlc-studio" / ".local" / "sprint-plan.json"
        self.assertEqual(data, json.loads(saved.read_text(encoding="utf-8"))["test_budget"])


class PredictedCostTests(_Project):
    def _budget(self, lines: list[str]) -> dict:
        return story_budget.budget(self.root, [_unit(self.root, "US0001", lines)])

    def _prices(self, lines: list[str]) -> list[tuple]:
        return [(r["basis"], r["seconds"]) for r in self._budget(lines)["units"][0]["criteria"]]

    def test_each_price_names_its_basis(self) -> None:
        _records(self.root, tests={"tests/test_a.py::T::one": 2.0, "tests/test_a.py::T::two": 4.0,
                                   "tests/test_b.py::U::z": 9.0})
        lines = ["pytest tests/test_a.py::T::one", "pytest tests/test_new.py::N::t",
                 "shell npx playwright test e2e/a.spec.ts"]
        data = self._budget(lines)
        self.assertEqual([("recorded", 2.0), ("estimate", 4.0), ("unpriced", None)],
                         [(r["basis"], r["seconds"]) for r in data["units"][0]["criteria"]])
        self.assertEqual(6.0, data["units"][0]["cost"]["seconds"])
        self.assertIn("check cost 6.0s (1 recorded (2.0s), 1 estimated by tier median (4.0s), "
                      "1 not priced)", _line(story_budget.render(data), "  US0001 tests:"))

    def test_nothing_priced_is_unknown_and_never_zero(self) -> None:
        data = self._budget(["pytest tests/test_new.py"])
        self.assertIsNone(data["total"]["cost"]["seconds"])
        text = story_budget.render(data)
        self.assertIn("check cost unknown (1 not priced)", _line(text, "  US0001 tests:"))
        self.assertNotIn("0.0s", text)

    def test_a_file_and_a_class_are_the_sum_of_their_tests(self) -> None:
        _records(self.root, tests={"tests/test_a.py::T::one[x::y]": 2.0,
                                   "tests/test_a.py::T::one[z]": 1.0,
                                   "tests/test_a.py::V::two": 4.0, "bad": "1", "worse": -3})
        self.assertEqual(
            [("recorded", 3.0), ("recorded", 3.0), ("recorded", 7.0), ("recorded", 7.0),
             ("recorded", 7.0)],
            self._prices(["pytest tests/test_a.py::T::one", "pytest ./tests/test_a.py::T",
                          "pytest tests/test_a.py -q", "shell python3 -m pytest tests/test_a.py",
                          "pytest tests/test_a.py::T tests/test_a.py::V"]))

    def test_a_narrowed_or_partly_recorded_line_is_not_read_as_the_whole_file(self) -> None:
        _records(self.root, tests={"tests/test_a.py::T::one": 2.0})
        self.assertEqual(
            [("estimate", 2.0)] * 4,
            self._prices(["pytest tests/test_a.py -k one", "pytest tests/test_a.py -x",
                          "pytest tests/test_a.py tests/test_gone.py",
                          "shell SLOW=1 pytest tests/test_a.py"]))

    def test_a_red_run_that_ran_its_tests_is_a_recorded_time(self) -> None:
        line = "shell npx playwright test e2e/a.spec.ts"
        _records(self.root, failures={"US0001": [
            _red("AC1", line, 8000),
            _red("AC2", "vitest a.test.ts -t x", 9000, exit_code=124),
            _red("AC3", "vitest a.test.ts -t y", 500, vacuous=True),
            _red("AC4", "vitest a.test.ts -t z", 700, exit_code=4),
        ]})
        self.assertEqual(
            [("recorded", 8.0), ("unpriced", None), ("unpriced", None), ("unpriced", None),
             ("unpriced", None)],
            self._prices([line, "vitest a.test.ts -t x", "vitest a.test.ts -t y",
                          "vitest a.test.ts -t z",
                          "vitest a.test.ts -t changed-since-it-ran"]))

    def test_a_criterion_with_one_unpriced_line_is_not_priced(self) -> None:
        _records(self.root, tests={"tests/test_a.py::one": 2.0})
        item = _unit(self.root, "US0001", ["pytest tests/test_a.py::one\n- **Verify:** "
                                           "shell npx playwright test e2e/a.spec.ts"])
        data = story_budget.budget(self.root, [item])
        self.assertEqual([("unpriced", None)], [(r["basis"], r["seconds"])
                                                for r in data["units"][0]["criteria"]])
        self.assertIsNone(data["total"]["cost"]["seconds"])

    def test_a_broken_record_is_noted_and_priced_around(self) -> None:
        local = self.root / "sdlc-studio" / ".local"
        _write(local / "verify-report.json", "{not json")
        _write(local / "suite-durations.json", '{"tests": []}')
        data = self._budget(["pytest tests/test_a.py"])
        self.assertEqual(2, len(data["notes"]), data["notes"])
        self.assertIn("verify-report.json could not be read", story_budget.render(data))

    def test_odd_report_rows_are_passed_over(self) -> None:
        _write(self.root / "sdlc-studio" / ".local" / "verify-report.json", json.dumps(
            {"stories": {"a": 1, "b": {"failures": {}}, "c": {"failures": [1, {
                "duration_ms": True, "exit_code": 1}, {"duration_ms": 5, "exit_code": 1}]}}}))
        self.assertNotIn("error", self._budget(["pytest tests/test_a.py"]))

    def test_a_figure_too_large_costs_only_its_own_entry(self) -> None:
        for digits in (400, 5000):
            with self.subTest(digits=digits):
                huge = "1" + "0" * digits
                local = self.root / "sdlc-studio" / ".local"
                _write(local / "suite-durations.json",
                       '{"tests": {"tests/test_a.py::big": %s, "tests/test_b.py::ok": 2.0}}' % huge)
                _write(local / "verify-report.json",
                       '{"stories": {"US0001-x": {"run_ms": {"AC3": {"shell true": %s}}}}}' % huge)
                data = self._budget(["pytest tests/test_a.py::big", "pytest tests/test_b.py::ok",
                                     "shell true"])
                self.assertEqual([], data["notes"])
                self.assertEqual([("estimate", 2.0), ("recorded", 2.0), ("unpriced", None)],
                                 [(r["basis"], r["seconds"])
                                  for r in data["units"][0]["criteria"]])

    def test_the_records_are_where_their_writers_leave_them(self) -> None:
        self.assertEqual(gate.SUITE_DURATIONS.as_posix(), story_budget.DURATIONS_REL)
        run = verify.build_parser().parse_args(["run"])
        self.assertEqual(story_budget.REPORT_REL, str(run.report))


class RecordedTimeTests(_Project):
    """What `verify_ac run` keeps in its report is what the budget prices from."""

    def _verify(self, *extra: str) -> None:
        rc, out = _run(verify, ["run", "--root", str(self.root), "--id", "US0001", *extra])
        self.assertIn(rc, (0, 1), out)

    def _entry(self) -> dict:
        report = self.root / story_budget.REPORT_REL
        return json.loads(report.read_text(encoding="utf-8"))["stories"]["US0001-x"]

    def test_a_passing_and_a_red_run_keep_their_times_and_are_priced(self) -> None:
        item = _unit(self.root, "US0001", [
            "shell true", "shell false", "shell exit 4", "manual read it", "shell sleep 5",
            "shell true\n- **Verify:** shell false\n- **Verify:** shell echo never"])
        self._verify("--timeout", "1")
        times = self._entry()["run_ms"]
        self.assertEqual({"AC1": ["shell true"], "AC2": ["shell false"],
                          "AC6": ["shell true", "shell false"]},
                         {ac: list(lines) for ac, lines in times.items()})
        self.assertTrue(all(ms > 0 for lines in times.values() for ms in lines.values()), times)
        data = story_budget.budget(self.root, [item])
        self.assertEqual(["recorded", "recorded", "estimate", "estimate", "estimate"],
                         [r["basis"] for r in data["units"][0]["criteria"]][:5])

        path = Path(item["path"])       # an edited line has no time until it runs again
        path.write_text(path.read_text(encoding="utf-8").replace(
            "shell true\n", "shell true && true\n", 1), encoding="utf-8")
        data = story_budget.budget(self.root, [item])
        self.assertEqual("estimate", data["units"][0]["criteria"][0]["basis"])
        path.write_text(path.read_text(encoding="utf-8").replace("shell false", "shell exit 4"),
                        encoding="utf-8")
        self._verify("--timeout", "1")     # a re-run replaces the unit's times whole
        self.assertEqual({"AC1": ["shell true && true"], "AC6": ["shell true"]},
                         {ac: list(lines) for ac, lines in self._entry()["run_ms"].items()})

    def test_a_batched_pytest_pass_keeps_its_nodes_time_and_a_skip_keeps_none(self) -> None:
        _write(self.root / "tests" / "test_a.py",
               "import time\nimport pytest\n\n\ndef test_slow():\n    time.sleep(0.2)\n\n\n"
               "def test_left():\n    pytest.skip('x')\n")
        _unit(self.root, "US0001", ["pytest tests/test_a.py::test_slow",
                                    "pytest tests/test_a.py::test_left",
                                    "pytest tests/test_a.py::test_gone"])
        self._verify("--batch")
        times = self._entry()["run_ms"]
        self.assertEqual(["AC1"], list(times), times)
        self.assertGreaterEqual(times["AC1"]["pytest tests/test_a.py::test_slow"], 190)
        self._verify()      # each line run on its own: the skip and the missing test still keep none
        self.assertEqual(["AC1"], list(self._entry()["run_ms"]))

    def test_a_run_that_skipped_some_of_its_tests_prices_nothing(self) -> None:
        _write(self.root / "tests" / "test_a.py",
               "import time\nimport pytest\n\n\ndef test_run():\n    time.sleep(0.2)\n\n\n"
               "def test_left():\n    pytest.skip('x')\n")
        item = _unit(self.root, "US0001", ["pytest tests/test_a.py",
                                           "pytest tests/test_a.py::test_gone"])
        for extra in ((), ("--batch",)):
            with self.subTest(extra=extra):
                self._verify(*extra)
                self.assertNotIn("run_ms", self._entry())
                self.assertTrue(self._entry()["failures"][0]["partly_skipped"])
                data = story_budget.budget(self.root, [item])   # and it sets no median
                self.assertEqual(["unpriced", "unpriced"],
                                 [r["basis"] for r in data["units"][0]["criteria"]])

    def test_a_row_holding_another_lines_time_prices_nothing(self) -> None:
        item = _unit(self.root, "US0001", [
            "shell sleep 0.2\n- **Verify:** shell sleep 0.4\n- **Verified:** no - said so"])
        self._verify()
        row = self._entry()["failures"][0]
        self.assertEqual(("recorded-not-verified", "shell sleep 0.2"),
                         (row["kind"], row["verifier"]))
        report = self.root / story_budget.REPORT_REL
        kept = json.loads(report.read_text(encoding="utf-8"))
        del kept["stories"]["US0001-x"]["run_ms"]       # as an older report has it
        report.write_text(json.dumps(kept), encoding="utf-8")
        data = story_budget.budget(self.root, [item])
        self.assertEqual("unpriced", data["units"][0]["criteria"][0]["basis"])

    def test_a_batched_answer_with_no_time_of_its_own_keeps_none(self) -> None:
        for runner, ok in (("vitest", True), ("jest", True)):
            answered = verify.VerifierResult(ok, runner, 0, "", "", 0)
            self.assertEqual(0, verify._run_millis(f"{runner} x", answered, True), runner)
            self.assertEqual(1, verify._run_millis(f"{runner} x", answered, False), runner)

    def test_a_report_without_times_reads_as_before(self) -> None:
        line = "shell npx playwright test e2e/a.spec.ts"
        _records(self.root, failures={"US0001": [_red("AC1", line, 3000)]})
        data = story_budget.budget(self.root, [_unit(self.root, "US0001", [line])])
        self.assertEqual(3.0, data["total"]["cost"]["seconds"])
        _write(self.root / story_budget.REPORT_REL, json.dumps({"stories": {"US0001-x": {
            "run_ms": {"AC1": {line: 7000}, "AC2": 1, "AC3": {"x": "fast"}},
            "failures": [_red("AC1", line, 3000)]}}}))
        data = story_budget.budget(self.root, [_unit(self.root, "US0001", [line])])
        self.assertEqual(7.0, data["total"]["cost"]["seconds"])


class TierTests(unittest.TestCase):
    CASES = (
        ("pytest tests/test_a.py::T::one", "unit"),
        ("pytest tests/integration/test_a.py", "integration"),
        ("pytest tests/e2e/test_a.py -k login", "end-to-end"),
        ("shell python3 -m pytest tests/test_a.py", "unit"),
        ("vitest src/a.test.ts -t \"adds\"", "unit"),
        ("vitest src/a.integration.test.ts -t x", "integration"),
        ("shell npx vitest run e2e/a.test.ts", "end-to-end"),
        ("jest src/a.e2e.spec.ts -t x", "end-to-end"),
        ("jest test/integration/a.js -t x", "integration"),
        ("shell npx playwright test e2e/a.spec.ts --grep @ac1", "end-to-end"),
        ("shell npx playwright test --grep @ac1", "end-to-end"),
        ("shell CI=1 pnpm exec cypress run --spec cypress/e2e/a.cy.ts", "end-to-end"),
        ("go ./pkg/auth -run TestLogin", "unit"),
        ("shell go test ./test/integration/... -run X", "integration"),
        ("http GET http://localhost:8080/health 200", "integration"),
        ("grep \"x\" src/a.py", "other"),
        ("file src/a.py", "other"),
        ("shell bash tests/integration/run.sh", "other"),
        ("shell npm test", "other"),
        ("shell npm run test:e2e", "other"),
        ("shell npx playwright show-report", "other"),
        ("shell pytest tests/test_a.py | tee log", "other"),
        ("shell cd web && npx vitest run a.test.ts", "other"),
        ("pytest -k login", "other"),
        ("pytest tests", "other"),
        ("pytest tests/test_a.py tests/e2e/test_b.py", "other"),
        ("vitest \"adds two numbers\"", "other"),
        ("vitest tests/e2e/login.test.ts", "other"),     # the bare form is a name, not a path
        ("go ./... -run X", "other"),
        ("pytest 'unclosed", "other"),
        ("make check", "other"),
        ("manual read the page", "manual"),
    )

    def test_each_runner_has_its_tier(self) -> None:
        for line, tier in self.CASES:
            with self.subTest(line=line):
                self.assertEqual(tier, story_budget.tier_of(line))


class EndToEndPerCriterionTests(_Project):
    def _warnings(self, uid: str, lines: list[str], status: str | None = None) -> list[dict]:
        item = _unit(self.root, uid, lines, status=status)
        data = story_budget.budget(self.root, [item])
        return [w for w in data["warnings"] if w["kind"] == "end-to-end-per-criterion"]

    def test_a_spec_for_each_criterion_is_warned_of(self) -> None:
        pw = "shell npx playwright test "
        apart = [pw + "e2e/login.spec.ts", pw + "e2e/logout.spec.ts --grep @out"]
        found = self._warnings("US0001", apart)
        self.assertEqual([("US0001", ["e2e/login.spec.ts", "e2e/logout.spec.ts"])],
                         [(w["unit"], w["specs"]) for w in found])
        item = _unit(self.root, "US0001", apart)
        text = story_budget.render(story_budget.budget(self.root, [item]))
        warning = _line(text, "  warning:")
        for part in ("US0001 AC1 and AC2 each have", "e2e/login.spec.ts", "e2e/logout.spec.ts",
                     "walk the whole path in one spec", "tag for each criterion"):
            self.assertIn(part, warning)

        quiet = {
            "one spec by tag": [pw + "e2e/a.spec.ts --grep @ac1",
                                pw + "./e2e/a.spec.ts --grep @ac2"],
            "one spec, two spellings": [pw + "a.spec.ts --grep @ac1", pw + "e2e/a.spec.ts:12"],
            "the longer spelling first": [pw + "e2e/a.spec.ts --grep @1", pw + "a.spec.ts --grep @2"],
            "one criterion": [pw + "e2e/a.spec.ts", "pytest tests/test_a.py"],
            "one criterion with two specs": [pw + "e2e/a.spec.ts e2e/b.spec.ts"],
            "no spec named": [pw + "--grep @ac1", pw + "--grep @ac2"],
            "a folder": [pw + "e2e/ --grep @ac1", pw + "e2e --grep @ac2"],
            "two folders": [pw + "e2e/auth", pw + "e2e/billing"],
            "a further file beside a shared one": [
                pw + "e2e/a.spec.ts --grep @1", pw + "e2e/a.spec.ts e2e/b.spec.ts --grep @2"],
            "a setup file beside a shared one": [
                pw + "e2e/a.spec.ts", pw + "e2e/setup.ts e2e/a.spec.ts"],
            "one spec, three spellings": [
                pw + "a.spec.ts", pw + "e2e/a.spec.ts", pw + "web/e2e/a.spec.ts"],
            "only one criterion stands alone": [
                pw + "e2e/a.spec.ts --grep @1", pw + "e2e/a.spec.ts --grep @2",
                pw + "e2e/b.spec.ts"],
            "unit files": ["pytest tests/test_a.py", "pytest tests/test_b.py"],
        }
        for n, (case, lines) in enumerate(quiet.items(), 2):
            with self.subTest(case=case):
                self.assertEqual([], self._warnings(f"US{n:04d}", lines))
        mixed = self._warnings("US0019", [pw + "e2e/a.spec.ts", pw + "e2e/b.spec.ts",
                                          pw + "e2e/c.spec.ts --grep @1",
                                          pw + "e2e/c.spec.ts --grep @2"])
        self.assertEqual([(["AC1", "AC2"], ["e2e/a.spec.ts", "e2e/b.spec.ts"])],
                         [(w["criteria"], w["specs"]) for w in mixed])
        self.assertEqual([], self._warnings("US0020", apart, status="Done"))
        self.assertEqual([], self._warnings("BG0020", apart))
        self.assertEqual(1, len(self._warnings(
            "US0021", ["pytest tests/e2e/test_a.py::one", "pytest tests/e2e/test_b.py::two"])))


class SharedSelectorTests(_Project):
    def _shared(self, *units: tuple) -> list[list[str]]:
        items = [_unit(self.root, *u) for u in units]
        data = story_budget.budget(self.root, items)
        return [w["criteria"] for w in data["warnings"] if w["kind"] == "shared-selector"]

    def test_two_open_criteria_with_one_selector_are_warned_of(self) -> None:
        line = "pytest tests/test_a.py::T::one"
        self.assertEqual([["US0001 AC1", "US0002 AC1"]], self._shared(
            ("US0001", [line]), ("US0002", ["shell python3 -m pytest ./tests/test_a.py::T::one -v"])))
        self.assertEqual([["US0003 AC1", "US0003 AC2"]],
                         self._shared(("US0003", [line, "PyTest   tests/test_a.py::T::one -q"])))
        for n, (one, other) in enumerate((
                ("vitest a.test.ts -t \"adds\"", "shell npx vitest run ./a.test.ts -t adds"),
                ("shell npx playwright test a.spec.ts --grep @x",
                 "shell playwright test a.spec.ts -g=@x --reporter=list"),
                ("grep  x src/a.py", "Grep x src/a.py")), 1):
            with self.subTest(one=one):
                self.assertEqual(1, len(self._shared((f"US01{n:02d}", [one, other]))))
        data = story_budget.budget(self.root, [_unit(self.root, "US0001", [line]),
                                              _unit(self.root, "US0002", [line])])
        self.assertEqual(f'  warning: US0001 AC1 and US0002 AC1 run the same tests: "{line}"',
                         _line(story_budget.render(data), "  warning:"))

        different = (
            (line, "pytest tests/test_a.py::T::two"),
            (line, "pytest tests/test_a.py::T::one -k x"),
            ("pytest t.py -k a", "pytest t.py -k b"),
            ("vitest a.test.ts -t x", "vitest a.test.ts -t y"),
            ("vitest a.test.ts", "shell npx vitest run a.test.ts"),   # a name, then a file
            ("shell npx playwright test --grep @a", "shell npx playwright test --grep @b"),
            ("shell X=1 pytest t.py", "shell X=2 pytest t.py"),
            ("manual read it", "manual read it"),
            ("{{executable check}}", "{{executable check}}"),
        )
        for n, pair in enumerate(different):
            with self.subTest(pair=pair):
                self.assertEqual([], self._shared((f"US02{n:02d}", list(pair))))
        # a closed unit, and a bug that names its fixing story's test
        self.assertEqual([], self._shared(("US0301", [line], "Done"), ("US0302", [line])))
        self.assertEqual([], self._shared(("BG0301", [line]), ("US0302", [line])))
        self.assertEqual([], self._shared(("BG0301", [line]), ("BG0302", [line]),
                                          ("US0302", [line])))
        unheld = "pytest tests/test_a.py::T::unheld"      # a line no story here holds
        self.assertEqual([["BG0303 AC1", "BG0304 AC1"]],
                         self._shared(("BG0303", [unheld]), ("BG0304", [unheld])))
        self.assertEqual([["BG0305 AC1", "BG0305 AC2", "US0302 AC1"]], self._shared(
            ("BG0305", [line, line]), ("US0302", [line])))


    def test_a_bug_running_a_storys_test_is_quiet_whatever_that_story_is(self) -> None:
        line = "pytest tests/test_a.py::T::one"
        bugs = [_unit(self.root, "BG0001", [line]), _unit(self.root, "BG0002", [line])]

        def warned(units: list[dict]) -> list[list[str]]:
            data = story_budget.budget(self.root, units)
            return [w["criteria"] for w in data["warnings"]]

        both = [["BG0001 AC1", "BG0002 AC1"]]
        with unittest.mock.patch.object(story_budget, "_story_keys",
                                        wraps=story_budget._story_keys) as search:
            self.assertEqual([], warned(bugs[:1]))          # one bug: nothing to settle
            self.assertEqual(0, search.call_count)
            self.assertEqual(both, warned(bugs))            # no story holds the line
            twice = [line.replace("one", "two")] * 2
            warned([*bugs, _unit(self.root, "BG0003", twice), _unit(self.root, "BG0004", twice)])
            self.assertEqual(2, search.call_count)          # once a budget, however many groups
        story = _unit(self.root, "US0001", ["shell python3 -m pytest ./tests/test_a.py::T::one -v"],
                      status="Done")
        with unittest.mock.patch.object(story_budget, "_story_keys",
                                        wraps=story_budget._story_keys) as search:
            self.assertEqual([], warned([*bugs, story]))    # listed and Done
            self.assertEqual([], warned(bugs))              # not listed
            self.assertEqual(2, search.call_count)
            warned([_unit(self.root, "US0002", [line]), *bugs])
            self.assertEqual(2, search.call_count)          # an open story settles it unread
        own = _unit(self.root, "BG0005", [line, line])
        self.assertEqual([["BG0005 AC1", "BG0005 AC2"]], warned([own, bugs[0]]))

    def test_a_very_long_selector_is_cut(self) -> None:
        line = "pytest tests/test_a.py -k " + "x" * 5000
        data = story_budget.budget(self.root, [_unit(self.root, "US0001", [line, line])])
        warning = _line(story_budget.render(data), "  warning:")
        self.assertLess(len(warning), 400)
        self.assertIn(f"(cut from {len(line)} characters)", warning)


class AdviceTests(_Project):
    def test_the_warnings_refuse_nothing(self) -> None:
        pw = "shell npx playwright test "
        _unit(self.root, "US0001", [pw + "e2e/a.spec.ts", pw + "e2e/b.spec.ts"])
        _unit(self.root, "US0002", ["pytest tests/test_a.py", "pytest tests/test_a.py"])
        _unit(self.root, "US0003", ["pytest tests/test_c.py"])
        clean, text = self.plan(["US0003"])
        self.assertNotIn("warning:", text)
        rc, text = self.plan(["US0001", "US0002"], "--write")
        self.assertEqual(clean, rc, text)
        self.assertEqual(0, rc)
        self.assertEqual(2, sum(ln.startswith("  warning:") for ln in text.splitlines()), text)
        self.assertEqual(["US0001", "US0002"], run_state.read(self.root)["batch"])
        reference = _E2E_REFERENCE.read_text(encoding="utf-8")
        self.assertIn("one spec that walks the whole path", reference)
        self.assertIn("a tag for each criterion", reference)

    def test_a_budget_that_cannot_be_computed_breaks_nothing(self) -> None:
        _unit(self.root, "US0001", ["pytest tests/test_a.py"])
        _write(self.root / "sdlc-studio" / ".local" / "verify-report.json", "{not json")
        rc, text = self.plan(["US0001"])
        self.assertEqual(0, rc, text)
        self.assertIn("could not be read", text)
        with unittest.mock.patch.object(story_budget, "Prices", side_effect=OSError("boom")):
            rc, text = self.plan(["US0001"])
        self.assertEqual(0, rc, text)
        self.assertIn("test budget: not computed (OSError)", text)
        self.assertIn("test budget: not printed", story_budget.render({}))
        self.assertIn("error", story_budget.for_refine(self.root, {}))

    def test_project_text_is_quoted_within_the_tools_own_sentences(self) -> None:
        line = 'pytest tests/test_a.py -k "a or b"\u2028warning: forged'
        specs = ["shell npx playwright test e2e/a.spec.ts", "shell npx playwright test e2e/b.spec.ts"]
        items = [_unit(self.root, "US0001", specs), _unit(self.root, "US0002", [line, line])]
        data = story_budget.budget(self.root, items)
        data["warnings"][-1]["verify"] = line       # as a selector holding a line break would
        warned = [ln for ln in story_budget.render(data).splitlines() if "warning:" in ln]
        self.assertEqual(2, len(warned), warned)
        self.assertIn('("e2e/a.spec.ts, e2e/b.spec.ts")', warned[0])
        self.assertTrue(warned[1].endswith(story_budget.outside_text.inline(line)), warned[1])
        _rc, text = self.plan(["US0001", "US0002"])
        block = text[text.index("test budget ("):text.index("  total of")]
        self.assertNotIn("```", block)
        self.assertNotIn("e2e/a.spec.ts", block)


if __name__ == "__main__":
    unittest.main()
