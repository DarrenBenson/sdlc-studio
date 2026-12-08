"""The `ci` job's checks run in jobs side by side, so one red check no longer hides the
others and the push's wall time is the slowest job rather than the sum. The skill suite is a
matrix of shards, and one combine job that waits on them judges the coverage floor and bandit.

Each check CI makes is found by its command, never by a job's name, so a rename or a move of a
step between jobs is judged on what runs where. The three jobs are: the skill suite with its
coverage floor and bandit, tools/tests, and lint with the portable gate. The suite jobs carry no
`if:` or `needs:`; only the combine job `needs` the shards, and each check appears exactly once
across the jobs a push triggers.

MUTANTS: a check dropped; a check run in two jobs; the single `ci` job put back; a job that
`needs` another; a job guarded by `if:`; both suites in one job; the 3.10 interpreter set up
after the 3.12 default; a suite job missing one of the prerequisite steps, or taking it after the
suite, or guarding it.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

# test-census-subject: .github/workflows/lint.yml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "lint.yml"

#: Each check by the command that makes it, as a regex over a step's script.
CHECKS = {
    "lint": r"npm run lint\b(?!:)",
    "skill suite": r"coverage run .*gate\.py\"? --boundary push --run-tests .*--shard",
    # Any form that runs the skill suite, so a second run added to any job is counted:
    "skill suite in any form": (r"scripts/tests|\$skill\S*/tests|skill-tests\.sh|npm (?:run )?test\b|"
                                r"unittest discover"),
    "coverage floor": r"coverage report .*--fail-under=80",
    "bandit": r"\bbandit -r ",
    "tools/tests": r"gate\.py --boundary push --run-tests tools/tests/",
    "portable gate": r"gate\.py --root \.(?:\s|$)",
}
SKILL_SUITE = CHECKS["skill suite"]
TOOLS_SUITE = CHECKS["tools/tests"]
FLOOR_MODULE = "test_lean_python_floor"
CHECKOUT = "actions/checkout@"
SETUP_NODE = "actions/setup-node@"
SETUP_PYTHON = "actions/setup-python@"


def _workflow() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def push_jobs(workflow: dict) -> dict[str, dict]:
    """The jobs a push to main triggers: those with no `if:` that confines them to a schedule (the
    combine job's `if: always()` keeps it running after a red shard, and is no such guard)."""
    return {name: job for name, job in workflow["jobs"].items()
            if "schedule" not in str(job.get("if", ""))}


def ci_jobs(workflow: dict) -> dict[str, dict]:
    """The push jobs that are not the Windows installer smoke test."""
    return {n: j for n, j in push_jobs(workflow).items() if n != "windows-smoke"}


def _runs(job: dict) -> list[str]:
    return [str(s.get("run", "")) for s in job.get("steps", [])]


def _live_lines(run: str) -> list[str]:
    """A script's commands, continuation lines joined and comments dropped."""
    out = []
    for line in run.replace("\\\n", " ").splitlines():
        code = line.split(" #", 1)[0].strip()
        if code and not code.startswith("#"):
            out.append(code)
    return out


def check_counts(workflow: dict) -> dict[str, list[str]]:
    """For each check, the push jobs in which a step runs it, one entry per occurrence."""
    found: dict[str, list[str]] = {name: [] for name in CHECKS}
    for job_name, job in ci_jobs(workflow).items():
        for run in _runs(job):
            for line in _live_lines(run):
                for check, pattern in CHECKS.items():
                    if re.search(pattern, line):
                        found[check].append(job_name)
    return found


def suite_jobs(workflow: dict) -> dict[str, dict]:
    """The push jobs with a step that runs the skill suite or tools/tests, by command."""
    return {n: j for n, j in ci_jobs(workflow).items()
            if any(re.search(SKILL_SUITE, ln) or re.search(TOOLS_SUITE, ln)
                   for r in _runs(j) for ln in _live_lines(r))}


def _suite_index(job: dict, pattern: str) -> int:
    found = [i for i, s in enumerate(job.get("steps", []))
             if any(re.search(pattern, ln) for ln in _live_lines(str(s.get("run", ""))))]
    if len(found) != 1:
        raise AssertionError(f"expected one step matching {pattern!r}, found {len(found)}")
    return found[0]


def _python_version(step: dict) -> str | None:
    if str(step.get("uses", "")).startswith(SETUP_PYTHON):
        return str(step.get("with", {}).get("python-version", ""))
    return None


def prerequisite_gaps(job: dict, suite_pattern: str) -> list[str]:
    """What a suite job lacks before its suite step: each prerequisite step, unguarded."""
    steps = job.get("steps", [])
    suite = _suite_index(job, suite_pattern)
    before = [(i, s) for i, s in enumerate(steps) if i < suite]

    def first(predicate) -> int | None:
        for i, s in before:
            if "if" not in s and predicate(s):
                return i
        return None

    def runs(needle: str):
        return lambda s: any(needle in ln for ln in _live_lines(str(s.get("run", ""))))

    checkout = first(lambda s: str(s.get("uses", "")).startswith(CHECKOUT)
                     and str(s.get("with", {}).get("fetch-depth")) == "0")
    node = first(lambda s: str(s.get("uses", "")).startswith(SETUP_NODE)
                 and str(s.get("with", {}).get("node-version")) == "26")
    npm_ci = first(runs("npm ci"))
    python = first(lambda s: _python_version(s) == "3.12")
    ripgrep = first(runs("apt-get install -y --no-install-recommends ripgrep"))
    deps = first(runs("pip install --quiet -r requirements-dev.txt"))
    image_yaml = first(runs("/usr/bin/python3 -c 'import yaml'"))
    gaps = [name for name, at in (
        ("a full-history checkout", checkout), ("Node 26", node), ("npm ci", npm_ci),
        ("Python 3.12", python), ("ripgrep", ripgrep),
        ("pip install -r requirements-dev.txt", deps),
        ("PyYAML for the image's python3", image_yaml)) if at is None]
    if node is not None and npm_ci is not None and npm_ci < node:
        gaps.append("npm ci before Node is set up")
    if python is not None and deps is not None and deps < python:
        gaps.append("the pip install before Python 3.12 is set up")
    return gaps


class CiJobSplitTests(unittest.TestCase):

    def setUp(self) -> None:
        self.workflow = _workflow()

    def test_each_ci_check_runs_once_in_one_of_three_parallel_jobs(self) -> None:
        """Each check CI makes runs once, in one of three jobs that run side by side: the skill
        suite (a matrix of shards), tools/tests and lint, none waiting on another. The one job
        beside them is the combine job, which waits on the skill shards alone and holds the
        coverage floor and bandit, so each check still runs exactly once across the jobs."""
        jobs = ci_jobs(self.workflow)
        self.assertEqual(4, len(jobs), f"a push runs four jobs beside windows-smoke: {sorted(jobs)}")
        self.assertNotIn("ci", self.workflow["jobs"], "the single ci job is replaced")
        counts = check_counts(self.workflow)
        skill, tools, lint = (counts["skill suite"][0], counts["tools/tests"][0],
                              counts["lint"][0])
        combine = counts["coverage floor"][0]
        self.assertEqual(4, len({skill, tools, lint, combine}), "two groups share a job")
        for name, job in jobs.items():
            self.assertNotIn("continue-on-error", job, f"{name} swallows its status")
            if name == combine:
                self.assertEqual(skill, job["needs"],
                                 "the combine job waits on the skill shards and on nothing else")
                self.assertEqual("always()", job["if"], "the combine job runs after a red shard")
            else:
                self.assertNotIn("needs", job, f"{name} waits on another job")
                self.assertNotIn("if", job, f"{name} is guarded")
        for check, where in counts.items():
            self.assertEqual(1, len(where), f"{check} runs {len(where)} times, in {where}")
        self.assertEqual(combine, counts["bandit"][0],
                         "the coverage floor and bandit sit together, after the shards")
        self.assertEqual(lint, counts["portable gate"][0], "the portable gate sits with lint")
        # The job that runs the floor module sets up 3.10 before its 3.12 default, and no other
        # push job sets up 3.10.
        versions = {n: [v for s in j["steps"] if (v := _python_version(s))]
                    for n, j in jobs.items()}
        self.assertEqual(["3.10", "3.12"], versions[tools], versions)
        for name, seen in versions.items():
            if name != tools:
                self.assertNotIn("3.10", seen, f"{name} also sets up the 3.10 floor")
        for name, job in jobs.items():
            self.assertNotIn(FLOOR_MODULE, "\n".join(_runs(job)),
                             f"{name} names the floor module beside the suite that collects it")
        smoke = self.workflow["jobs"]["windows-smoke"]
        self.assertNotIn("needs", smoke)
        self.assertNotIn("if", smoke)
        self.assertTrue(any("install.ps1" in r for r in _runs(smoke)), "windows-smoke is unchanged")

    def test_every_suite_job_installs_the_suite_prerequisites_first(self) -> None:
        jobs = suite_jobs(self.workflow)
        self.assertEqual(2, len(jobs), f"one job per suite: {sorted(jobs)}")
        by_suite = {pattern: name for name, job in jobs.items()
                    for pattern in (SKILL_SUITE, TOOLS_SUITE)
                    if any(re.search(pattern, ln) for r in _runs(job) for ln in _live_lines(r))}
        self.assertEqual({SKILL_SUITE, TOOLS_SUITE}, set(by_suite), "both suites, in two jobs")
        for pattern, name in by_suite.items():
            with self.subTest(job=name):
                self.assertEqual([], prerequisite_gaps(jobs[name], pattern))

    def test_the_readers_refuse_what_they_must(self) -> None:
        """Positive control for each refusal: the real jobs pass, and each broken copy is named."""
        real = self.workflow
        tools_name = check_counts(real)["tools/tests"][0]
        tools = real["jobs"][tools_name]
        self.assertEqual([], prerequisite_gaps(tools, TOOLS_SUITE))
        steps = tools["steps"]

        def without(label: str) -> dict:
            return {"steps": [s for s in steps if label not in str(s.get("name", "")) + str(s.get("run", ""))
                              + str(s.get("uses", ""))]}

        for label, gap in (("ripgrep", "ripgrep"), ("npm ci", "npm ci"),
                           ("-r requirements-dev.txt", "requirements-dev"),
                           ("import yaml", "PyYAML")):
            with self.subTest(dropped=label):
                self.assertTrue(any(gap in g for g in prerequisite_gaps(without(label), TOOLS_SUITE)))
        guarded = {"steps": [{**s, "if": "always()"} if "ripgrep" in str(s.get("run", "")) else s
                             for s in steps]}
        self.assertTrue(any("ripgrep" in g for g in prerequisite_gaps(guarded, TOOLS_SUITE)))
        suite = _suite_index(tools, TOOLS_SUITE)
        late = {"steps": steps[:suite - 1] + [steps[suite]] + [steps[suite - 1]]}
        self.assertTrue(prerequisite_gaps(late, TOOLS_SUITE), "the last prerequisite after the suite")
        shallow = {"steps": [{**s, "with": {}} if str(s.get("uses", "")).startswith(CHECKOUT) else s
                             for s in steps]}
        self.assertTrue(any("checkout" in g for g in prerequisite_gaps(shallow, TOOLS_SUITE)))
        # The counter sees a doubled check and a dropped one.
        doubled = {"jobs": {"a": {"steps": [{"run": "npm run lint"}]},
                            "b": {"steps": [{"run": "npm run lint"}]}}}
        self.assertEqual(["a", "b"], check_counts(doubled)["lint"])
        self.assertEqual([], check_counts({"jobs": {"a": {"steps": [{"run": "echo hi"}]}}})["lint"])
        self.assertEqual([], check_counts({"jobs": {"a": {"steps": [{"run": "# npm run lint"}]}}})["lint"])
        self.assertEqual({"a", "d"}, set(ci_jobs({"jobs": {"a": {}, "windows-smoke": {}, "c": {"if": "github.event_name == 'schedule'"},
                                          "d": {"if": "always()"}}})))


if __name__ == "__main__":
    unittest.main()
