"""A line is green from a shared or batched run only where its own run would be green.

A run gives greens when it exited 0 and collected no coverage. After a run with failures, one
repeat without them gives greens when it exits 0; any other line runs alone. vitest and jest are
stubs on the PATH (the vitest one is `test_verify_vitest_named_line`'s); pytest is real, run in a
throwaway project.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import verify_ac  # noqa: E402
from test_verify_vitest_named_line import _Fixture  # noqa: E402

SKILL = HERE.parent.parent

JEST = r'''
import json, os, re, sys
here = os.path.dirname(os.path.realpath(__file__))
args = sys.argv[1:]
spec = json.load(open(os.path.join(here, "jest.json")))
if args == ["--showConfig"]:
    print(spec.get("shown") or json.dumps({"configs": [spec.get("project", {})],
                                           "globalConfig": spec.get("config", {})}))
    sys.exit(0)
open(os.path.join(here, "jest.log"), "a").write(" ".join(args) + "\n")
name = args[args.index("-t") + 1] if "-t" in args else None
rows = []
for title, status in spec["tests"]:
    if name is not None and not re.search(name, title, re.I):
        status = "pending"
    rows.append({"fullName": title, "status": status})
passed = sum(r["status"] == "passed" for r in rows)
data = {"testResults": [{"name": "a.test.js", "assertionResults": rows}]}
if spec.get("coverage") and not spec.get("processor"):
    data["coverageMap"] = {"a.js": {}}
print(json.dumps(data))
red = any(r["status"] == "failed" for r in rows)
under = spec.get("coverage") and passed < len(rows)
noisy = spec.get("noisy") and "--silent" not in args     # what reads the console fails the run
sys.exit(1 if red or under or noisy or spec.get("exit") else 0)
'''

ONE = [["one", "passed"], ["two", "passed"]]
RED_BESIDE = [["one", "passed"], ["two", "passed"], ["three", "failed"]]
LINES = ['vitest "one"', 'vitest "two"', 'vitest tests/a.test.ts -t "one"',
         "shell npx vitest run tests/a.test.ts", "shell npx vitest run tests/b.test.ts"]
#: What a runner says of a project with a reporter of its own.
OWN_VITEST = '["default",null]'
OWN_JEST = {"reporters": [["default", {}], ["/p/reporter.js", {}]]}
JEST_LINES = ['jest "one"', 'jest "two"']


def vitest_spec(tests=ONE, **why) -> dict:
    return {"tests/a.test.ts": {"tests": tests, **why},
            "tests/b.test.ts": {"tests": [["other", "passed"]]}}


#: Projects in each state a shared run can meet.
VITEST = {
    "plain": vitest_spec(),
    "coverage": vitest_spec(coverage=True),
    "the exit code alone": vitest_spec(exit=1),
    "an error no test owns": vitest_spec(banner=True),
    "a failure beside": vitest_spec(RED_BESIDE),
    "a failure beside, and the exit code": vitest_spec(RED_BESIDE, exit=1),
    "a failure beside, and coverage": vitest_spec(RED_BESIDE, coverage=True),
    "a reporter of its own": vitest_spec(reporter=True),
    # The repeat leaves the failing file out and still exits red for the other one.
    "a failure beside, and another file's exit code": {
        "tests/a.test.ts": {"tests": RED_BESIDE},
        "tests/b.test.ts": {"tests": [["other", "passed"]], "exit": 1}},
}
JEST_SPECS = {
    "plain": {"tests": ONE},
    "coverage": {"tests": ONE, "coverage": True},
    "the exit code alone": {"tests": ONE, "exit": 1},
    "a failure beside": {"tests": RED_BESIDE},
    "a failure beside, and the exit code": {"tests": RED_BESIDE, "exit": 1},
    "a failure beside, and coverage": {"tests": RED_BESIDE, "coverage": True},
    "a run its console output fails": {"tests": ONE, "noisy": True},
    "coverage a results processor hides": {
        "tests": ONE, "coverage": True, "processor": True,
        "config": {"testResultsProcessor": "/p/processor.js"}},
    "a failure in another case": {"tests": [*ONE, ["ONE loudly", "failed"]]},
}

TESTS = "def test_one():\n    pass\n\ndef test_two():\n    pass\n"
FAILING = TESTS + "\ndef test_three():\n    assert False\n"
SESSION = "def pytest_sessionfinish(session):\n    session.exitstatus = 1\n"
# Fails a run that did not run both tests, as a coverage threshold does, and is asked for the way
# pytest-cov is: `--cov` in `addopts`.
COVERAGE = '''
RAN = []

def pytest_addoption(parser):
    parser.addoption("--cov", action="append", dest="cov_source")

def pytest_runtest_logreport(report):
    RAN.append(report.nodeid) if report.when == "call" else None

def pytest_sessionfinish(session):
    if session.config.option.cov_source and len(RAN) < 2:
        session.exitstatus = 1
'''
#: Fails a run of `test_one`, from what the process that ran it saw.
SAW = '''
SEEN = []

def pytest_runtest_makereport(item):
    SEEN.append(item.name) if item.name == "test_one" else None

'''
ENDS = {
    "a hook as the session ends": "def pytest_sessionfinish(session):\n"
                                  "    session.exitstatus = 1 if SEEN else session.exitstatus\n",
    "a hook on the summary": "def pytest_terminal_summary(terminalreporter):\n"
                             "    if SEEN:\n        terminalreporter._session.exitstatus = 1\n",
    "a hook that raises as pytest closes": "def pytest_unconfigure():\n"
                                           "    if SEEN:\n        raise RuntimeError('seen')\n",
}
#: The same, by ways a worker alone sees and no hook of the run's end shows.
FIXTURE = """
import pytest

@pytest.fixture(autouse=True)
def after(request):
    yield
    if request.node.name == "test_one":
        %s
"""
WORKER = {
    "a wrapper of the test loop": SAW + "import pytest\n\n@pytest.hookimpl(hookwrapper=True)\n"
                                  "def pytest_runtestloop(session):\n    outcome = yield\n"
                                  "    outcome.get_result()\n"
                                  "    if SEEN:\n        raise session.Failed('seen')\n",
    "a fixture that counts a failure": FIXTURE % "request.session.testsfailed += 1",
    "a cleanup that raises": FIXTURE % "request.config.add_cleanup(lambda: 1 / 0)",
}
NODES = ["tests/test_a.py::test_one", "tests/test_a.py::test_two"]
PYTEST = {
    "plain": {"tests/test_a.py": TESTS},
    "coverage": {"tests/test_a.py": TESTS, "conftest.py": COVERAGE,
                 "pytest.ini": "[pytest]\naddopts = --cov=x\n"},
    "the exit code alone": {"tests/test_a.py": TESTS, "conftest.py": SESSION},
    "a failure beside": {"tests/test_a.py": FAILING},
    "a failure beside, and the exit code": {"tests/test_a.py": FAILING, "conftest.py": SESSION},
    "a file that does not load": {"tests/test_a.py": TESTS, "tests/test_b.py": "import nothing_x\n"},
    **{why: {"tests/test_a.py": TESTS, "tests/conftest.py": SAW + hook}
       for why, hook in ENDS.items()},
    **{why: {"tests/test_a.py": TESTS, "tests/conftest.py": body} for why, body in WORKER.items()},
}


class SharedRunExitTests(_Fixture):

    def vitest(self, spec: dict) -> tuple[Path, dict]:
        """The project, and `{line: the batch's answer}`."""
        root = self.project({}, spec, LINES)
        if any(held.get("reporter") for held in spec.values()):
            (root / "bin" / "reporters.txt").write_text(OWN_VITEST + "\n", encoding="utf-8")
        targets = verify_ac.vitest_batch_targets([root / "sdlc-studio/stories/US9001-x.md"])
        with contextlib.redirect_stderr(io.StringIO()):
            rows = verify_ac.vitest_batch_cache(root, list(dict.fromkeys(f for f, _ in targets)), 30)
        return root, {ln: verify_ac.resolve_vitest_from_cache(ln, rows.view()) for ln in LINES}

    def jest(self, spec: dict) -> tuple[Path, dict]:
        root = self.project({}, {}, JEST_LINES)
        (root / "bin" / "jest.json").write_text(json.dumps(spec), encoding="utf-8")
        stub = root / "bin" / "jest"
        stub.write_text(f"#!{sys.executable}\n{JEST}", encoding="utf-8")
        stub.chmod(0o755)
        (root / "bin" / "npx").write_text('#!/bin/sh\n[ "$1" = --no-install ] && shift\n'
                                          'runner="$1"; shift\nexec "${0%/*}/$runner" "$@"\n',
                                          encoding="utf-8")
        asserts = verify_ac.jest_batch_cache(root, 30)
        return root, {ln: verify_ac.resolve_jest_from_cache(ln, asserts) for ln in JEST_LINES}

    def pytest(self, files: dict) -> tuple[Path, dict, verify_ac.PytestBatch]:
        root = self.project({"pytest.ini": "[pytest]\n", **files}, {})
        stub = root / "bin" / "pytest"
        stub.write_text(f'#!/bin/sh\nexec "{sys.executable}" -m pytest "$@"\n', encoding="utf-8")
        stub.chmod(0o755)
        cache = verify_ac.pytest_batch_cache(root, 60, NODES, batch_timeout=120)
        collected = verify_ac.pytest_batch_collected(cache)
        # a copy, as each story is given by the release lane
        view = verify_ac.PytestBatch(cache, ceiling=cache.ceiling, durations=cache.durations)
        return root, {f"pytest {n}": verify_ac.resolve_pytest_from_cache(f"pytest {n}", view,
                                                                         collected)
                      for n in NODES}, cache

    @staticmethod
    def green(answers: dict) -> list[str]:
        return [line for line, result in answers.items() if result is not None and result.ok]

    def test_a_batched_green_is_never_a_line_red_by_itself(self) -> None:
        states = ([(why, self.vitest, spec) for why, spec in VITEST.items()]
                  + [(why, self.jest, spec) for why, spec in JEST_SPECS.items()]
                  + [(why, self.pytest, files) for why, files in PYTEST.items()])
        judged = 0
        for why, build, spec in states:
            root, answers, *_ = build(spec)
            for line in self.green(answers):
                judged += 1
                self.assertTrue(verify_ac.run_verifier(line, 60, root).ok, (why, line))
        self.assertGreater(judged, 0, "positive control: some lines are answered green")

    def test_no_green_from_a_run_that_failed_for_another_reason(self) -> None:
        for why in ("coverage", "the exit code alone", "an error no test owns",
                    "a failure beside, and coverage",
                    "a failure beside, and another file's exit code"):
            root, answers = self.vitest(VITEST[why])
            greens = self.green(answers)
            # `b.test.ts` owns nothing wrong, but its run was the same one.
            self.assertEqual(greens, [], why)
        for why in ("coverage", "the exit code alone", "a failure beside, and coverage",
                    "a failure beside, and the exit code"):
            self.assertEqual(self.green(self.jest(JEST_SPECS[why])[1]), [], why)
        for why in ("coverage", "the exit code alone", "a failure beside, and the exit code",
                    "a file that does not load"):
            if why != "a file that does not load":      # its file is not one the lines name
                self.assertEqual(self.green(self.pytest(PYTEST[why])[1]), [], why)
        self.assertEqual(len(self.green(self.vitest(VITEST["plain"])[1])), len(LINES))
        self.assertEqual(self.green(self.jest(JEST_SPECS["plain"])[1]), JEST_LINES)
        self.assertEqual(len(self.green(self.pytest(PYTEST["plain"])[1])), 2)

    def test_a_project_with_a_reporter_of_its_own_has_no_shared_run(self) -> None:
        for said, shared in (('["default"]', True), ('["dot","junit","html"]', True), ("[]", True),
                             (OWN_VITEST, False), ('["default","/p/reporter.js"]', False),
                             ("nothing it can read", False)):
            root = self.project({}, vitest_spec())
            (root / "bin" / "reporters.txt").write_text(said + "\n", encoding="utf-8")
            files = ["tests/a.test.ts", verify_ac.NameOnly("one"), verify_ac.NameOnly("two")]
            with contextlib.redirect_stderr(io.StringIO()) as err:
                rows = verify_ac.vitest_batch_cache(root, files, 30)
            self.assertEqual((bool(rows), bool(rows.names), bool(self.calls(root))), (shared,) * 3,
                             said)
            self.assertEqual("each vitest line runs alone" in err.getvalue(), not shared, said)
        for spec, shared in (({}, True), ({"config": {"reporters": None}}, True),
                             ({"config": {"reporters": [["default", {}], ["summary", {}]]}}, True),
                             ({"config": OWN_JEST}, False),
                             ({"config": {"testResultsProcessor": "/p/x.js"}}, False),
                             ({"project": {"testResultsProcessor": "/p/x.js"}}, False),
                             ({"shown": "nothing it can read"}, False), ({"shown": "{}"}, False)):
            root, answers = self.jest({"tests": ONE, **spec})
            self.assertEqual(self.green(answers), JEST_LINES if shared else [], spec)
            self.assertEqual((root / "bin" / "jest.log").exists(), shared, spec)

    def test_a_node_runner_that_cannot_be_asked_gives_no_shared_run(self) -> None:
        root = self.project({}, vitest_spec())
        for name, body in (("no answer", None), ("a red exit", "echo 'reporters=[]'\nexit 1\n"),
                           ("too slow", "exec /bin/sleep 5\n")):
            node = root / "bin" / "node"
            node.unlink(missing_ok=True)
            if body:
                node.write_text("#!/bin/sh\n" + body, encoding="utf-8")
                node.chmod(0o755)
            self.assertFalse(verify_ac._only_builtin_reporters("vitest", root, 0.5), name)
        for said, only in (("", False), ("no configuration", False), ("{}", False),
                           ('{"globalConfig": null}', False), ('{"globalConfig": {}}', True)):
            with unittest.mock.patch.object(verify_ac, "_runner_says", return_value=said):
                self.assertIs(only, verify_ac._only_builtin_reporters("jest", root, 0.5), said)

    def test_a_hook_that_can_fail_the_run_as_it_ends_gets_a_serial_batch(self) -> None:
        for why in ENDS:
            root, answers, cache = self.pytest(PYTEST[why])
            self.assertEqual(self.green(answers), [], why)
            self.assertEqual(len(cache), 2, why)
        plain = self.pytest(PYTEST["plain"])[2].phases
        self.assertEqual(plain, ("parallel",), "positive control: pytest-xdist is there")
        quiet = {**PYTEST["plain"], "tests/conftest.py": "def pytest_sessionfinish():\n    pass\n"}
        root, answers, cache = self.pytest(quiet)
        self.assertEqual((cache.phases, len(self.green(answers))), (("parallel", "serial"), 2))

    def test_a_line_is_answered_by_a_clean_run_or_its_own(self) -> None:
        root, answers = self.vitest(VITEST["a failure beside"])
        self.assertEqual(self.green(answers), ['vitest "one"', 'vitest "two"',
                                               "shell npx vitest run tests/b.test.ts"])
        ran = [c for c in self.calls(root) if "--reporter=json" in c]
        self.assertEqual(len(ran), 3, "a run and one repeat for the files; the names' run was green")
        self.assertNotIn("tests/a.test.ts", ran[1], "the repeat leaves the failing file out")
        self.assertIn("tests/b.test.ts", ran[1])
        # the failed file's own lines: left to their own runs, never called green
        self.assertIsNone(answers['vitest tests/a.test.ts -t "one"'])
        self.assertFalse(answers["shell npx vitest run tests/a.test.ts"].ok)
        # A failed name is left out of the repeat of the run over the whole suite.
        root = self.project({}, vitest_spec(RED_BESIDE))
        names = [verify_ac.NameOnly(n) for n in ("one", "two", "three", "nothing")]
        rows = verify_ac.vitest_batch_cache(root, names, 30)
        self.assertEqual(rows.names, {"one": True, "two": True, "three": False})
        self.assertEqual([c.partition(" -t ")[2] for c in self.calls(root)],
                         ["(one)|(two)|(three)|(nothing)", "(one)|(two)|(nothing)"])
        for why in ("coverage", "the exit code alone"):
            root, _ = self.vitest(VITEST[why])
            self.assertEqual(len([c for c in self.calls(root) if "--reporter=json" in c]), 2,
                             f"{why}: nothing failed, so there is nothing to repeat without")

        root, answers = self.jest(JEST_SPECS["a failure beside"])
        self.assertEqual(self.green(answers), JEST_LINES)
        ran = (root / "bin" / "jest.log").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(ran), 2, ran)
        self.assertIn("-t ^(?!(?:three)$)", ran[1])

        root, answers, cache = self.pytest(PYTEST["a failure beside"])
        self.assertEqual(self.green(answers), [f"pytest {n}" for n in NODES])
        self.assertFalse(cache["tests/test_a.py::test_three"], "the red is still the first run's")

        root, answers, _ = self.pytest(PYTEST["a file that does not load"])
        self.assertEqual(len(self.green(answers)), 2, "it is left out of the repeat")

    def test_a_red_retried_alone_is_green_only_where_its_run_exits_0(self) -> None:
        for spec, ok in ((vitest_spec(), True), (vitest_spec(exit=1), False)):
            root = self.project({}, spec)
            line = 'vitest tests/a.test.ts -t "one"'
            self.assertEqual(verify_ac._node_line_alone(line, 30, root).ok, ok, spec)
        for why, ok in (("plain", True), ("the exit code alone", False)):
            root, _ = self.jest(JEST_SPECS[why])
            self.assertEqual(verify_ac._node_line_alone('jest "one"', 30, root).ok,
                             ok, why)

    def test_a_worker_that_would_have_failed_alone_gives_no_green(self) -> None:
        for why in WORKER:
            root, answers, cache = self.pytest(PYTEST[why])
            self.assertEqual(self.green(answers), [], why)
            self.assertEqual(cache.phases, ("parallel",), f"{why}: the case is a worker's")
        # a failed test beside it leaves the batch's greens to the repeat, not to nothing
        answers = self.pytest(PYTEST["a failure beside"])[1]
        self.assertEqual(len(self.green(answers)), 2)

    def test_a_vitest_answer_that_is_not_json_gives_no_shared_run(self) -> None:
        with unittest.mock.patch.object(verify_ac, "_runner_says", return_value="reporters=[x]"):
            self.assertFalse(verify_ac._only_builtin_reporters("vitest", Path("."), 1))

    def test_a_run_that_cannot_say_whether_it_collected_coverage_gives_no_green(self) -> None:
        with unittest.mock.patch.object(verify_ac, "_COVERAGE_PLUGIN", "# {seen}\n"):
            root, answers, cache = self.pytest(PYTEST["plain"])
        self.assertEqual(self.green(answers), [])
        self.assertEqual(len(cache), 2, "positive control: the batch did run")

    def test_a_retried_line_is_not_counted_as_answered_by_the_batch(self) -> None:
        line = 'vitest tests/a.test.ts -t "one"'
        root = self.project({}, vitest_spec(), [line])
        rows = verify_ac.VitestBatch([{"file": "tests/a.test.ts", "rel": "tests/a.test.ts",
                                       "name": "one", "status": "failed"}])
        report = verify_ac.verify_story(root / "sdlc-studio/stories/US9001-x.md", True, 30, root,
                                        vitest_cache=rows, retry_red=True)
        self.assertEqual((report.failed, len(report.flaky), rows.resolved), (0, 1, 0))

    def test_the_pages_state_the_order_limit_both_ways(self) -> None:
        verify = " ".join((SKILL / "reference-verify.md").read_text(encoding="utf-8").split())
        self.assertNotIn("One limit is known", verify)
        self.assertIn("a test that passes only after an earlier test can be green in a shared run "
                      "and red alone", verify)
        self.assertIn("a test that fails only after an earlier test can be red in a shared run and "
                      "green alone", verify)
        self.assertIn("fails a run for how many tests it ran, or for their order", verify)
        self.assertIn("A project with a reporter of its own gets no vitest or jest batch", verify)
        self.assertNotIn("is not run by the batch", verify)
        gate_page = (SKILL / "help" / "gate.md").read_text(encoding="utf-8")
        self.assertIn("reference-verify.md#shared-runs", gate_page)
        self.assertIn("{#shared-runs}", verify)


if __name__ == "__main__":
    unittest.main()
