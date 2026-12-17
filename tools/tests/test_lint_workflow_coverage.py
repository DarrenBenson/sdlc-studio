"""US0815 AC7: the CI workflow installs `coverage` BEFORE the suite that needs it, and the
repository's own docs name the dependency. The order is the assertion - the module was already
installed after the suite, for the coverage gate, and a test for presence alone would have
passed while the suite step ran without it."""
from __future__ import annotations

import ast
import re
import tempfile
import shlex
import unittest
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "lint.yml"
GATE = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "gate.py"
SPRINT = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts" / "sprint.py"
BASELINE = REPO / "tools" / "verify-corpus-baseline.txt"
BUGS = REPO / "sdlc-studio" / "bugs"
CORPUS_JOB = "corpus-verify"
LANE = "tools/verify-corpus.sh"
#: The slowest criterion the corpus lane executes, against gate.py's 120 s default ceiling.
#: Re-measured on a developer machine at BG0676's delivery review: the precommit-selection run
#: tests behind US0220 take 104-136 s, and GateRealWrapperTests behind US0031 and US0284 about
#: 97 s for all 23 - the figure below is the higher of the two, which is what a ceiling needs,
#: and the 136 was attributed to the wrong criterion when it was first written down.
SLOWEST_CRITERION_S = 136
#: The red-criteria row's identities at 3f73ab64, the commit the re-measure is judged from. A
#: literal, so an id the re-measure ADDS is judged against a fixed prior set rather than against
#: whatever the file says today.
PRIOR_RED = frozenset(
    "US0021::AC1 US0040::AC3 US0042::AC2 US0047::AC1 US0052::AC4 US0063::AC1 US0063::AC2 "
    "US0070::AC1 US0070::AC2 US0080::AC2 US0165::AC2 US0202::AC3 US0207::AC3 US0268::AC1 "
    "US0284::AC4 US0289::AC2 US0347::AC1 US0512::AC4 US0666::AC1 US0666::AC2".split())
_RUN_LINE = re.compile(r"^# re-measured from CI run (\d+)\s*$", re.M)
_ID = re.compile(r"^[A-Z]{2}\d{4}::AC\d+$")
_JUSTIFIED = re.compile(r"^#\s+(?P<id>[A-Z]{2}\d{4}::AC\d+)\s+(?P<rest>.*)$")
_SEPARATORS = {"&&", "||", ";", "|"}


def _skill_job_name() -> str:
    """The job that runs the skill suite under coverage, found by its command."""
    jobs = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]
    found = [n for n, j in jobs.items()
             if any("coverage run" in str(s.get("run", "")) for s in j.get("steps", []))]
    assert len(found) == 1, f"expected one job running the suite under coverage: {found}"
    return found[0]


SKILL_JOB = _skill_job_name()


def _job(name: str) -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"][name]


#: A step guarded into never running. `if: false` is a bool to YAML, `if: ${{ false }}` a
#: string, and either one installs nothing while leaving the step's text in the file for a
#: reader that only greps.
_DEAD_IF = {False, "false", "${{ false }}", "${{false}}"}


def _live(step: dict) -> bool:
    guard = step.get("if", True)
    return not (guard in _DEAD_IF or (isinstance(guard, str) and guard.strip().lower() in _DEAD_IF))


def _step_index(job: dict, needle: str) -> int:
    """Where a step running `needle` sits in the job, or -1. Position is the assertion: an
    install that runs AFTER the lane it equips is the defect this bug was filed for."""
    for i, step in enumerate(job.get("steps", [])):
        if _live(step) and needle in str(step.get("run", "")):
            return i
    return -1


def _commands(job: dict) -> list[list[str]]:
    """Every live shell command in one job's `run:` steps, as argv. A line YAML keeps inside a
    block but the shell reads as a comment carries nothing, and a trailing comment is cut. A
    step guarded `if: false` carries nothing either, however complete its text."""
    out: list[list[str]] = []
    for step in (s for s in job.get("steps", []) if _live(s)):
        for line in str(step.get("run", "")).replace("\\\n", " ").splitlines():
            argv: list[str] = []
            for tok in shlex.split(line, comments=True):
                if tok in _SEPARATORS:
                    out.append(argv)
                    argv = []
                else:
                    argv.append(tok)
            out.append(argv)
    return [a for a in out if a]


def _coverage_requirements(job: dict) -> list[str]:
    """The `coverage` requirement tokens every `pip install` in the job names."""
    found = []
    for argv in _commands(job):
        names = [Path(t).name for t in argv]
        pips = [i for i, t in enumerate(names) if t in ("pip", "pip3")]
        if not pips or "install" not in argv[pips[0] + 1:]:
            continue
        args = argv[argv.index("install", pips[0]) + 1:]
        tokens = list(args)
        # A `-r <file>` installs that file's requirements: CI installs the suite's packages
        # from requirements-dev.txt (US1004), so the floor is read where it is declared.
        for i, arg in enumerate(args):
            if arg in ("-r", "--requirement") and i + 1 < len(args):
                tokens += [ln.split("#", 1)[0].strip() for ln in
                           (REPO / args[i + 1]).read_text(encoding="utf-8").splitlines()]
        found += [t for t in tokens if re.match(r"^coverage(\[[^\]]*\])?(?![\w.-])", t)]
    return found


def _override_name() -> str:
    """The variable gate.py's verify lane reads, taken from the read itself in its source."""
    tree = ast.parse(GATE.read_text(encoding="utf-8"))
    consts = {t.id: n.value.value for n in tree.body if isinstance(n, ast.Assign)
              and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)
              for t in n.targets if isinstance(t, ast.Name)}
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
              and n.name == "_verify_timeout")
    for node in ast.walk(fn):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and isinstance(node.func.value, ast.Attribute)
                and node.func.value.attr == "environ" and node.args):
            arg = node.args[0]
            if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                return arg.value
            if isinstance(arg, ast.Name) and arg.id in consts:
                return consts[arg.id]
    raise AssertionError("gate.py's `_verify_timeout` reads no environment variable")


def _baseline_problems(text: str, bugs: Path) -> list[str]:
    """Why a re-measured red-criteria baseline cannot be trusted, or [] when it can."""
    problems = []
    if not _RUN_LINE.search(text):
        problems.append("no `# re-measured from CI run <databaseId>` line")
    row = next((ln for ln in text.splitlines() if ln.startswith("red-criteria|")), None)
    if row is None:
        return problems + ["no red-criteria row"]
    fields = row.split("|", 3)
    if len(fields) != 4 or not fields[1].isdigit():
        return problems + [f"the red-criteria row is not `metric|count|prose|ids`: {row}"]
    ids = fields[3].split()
    stray = [t for t in ids if not _ID.match(t)]
    if stray:
        problems.append(f"field 4 carries non-id token(s), which the lane reads as ids: {stray}")
    if int(fields[1]) != len(ids):
        problems.append(f"the row counts {fields[1]} and names {len(ids)} id(s)")
    reasons: dict[str, list[str]] = {}
    for ln in text.splitlines():
        m = _JUSTIFIED.match(ln)
        if m:
            reasons.setdefault(m["id"], []).append(m["rest"])

    def justified(rest: str) -> bool:
        return bool(re.search(r"\bcause:\s*\S", rest)) or any(
            any(bugs.glob(f"{bg}-*.md")) for bg in re.findall(r"\bBG\d{4}\b", rest))

    for ident in (i for i in ids if i not in PRIOR_RED):
        if not any(justified(r) for r in reasons.get(ident, [])):
            problems.append(f"{ident} was added with no comment line of its own naming an "
                            f"existing bug or a `cause:`")
    return problems


#: A coverage requirement carrying the 7.10 floor, with anything beside it (an upper bound, an
#: extra, a marker): what the ci job's install and requirements-dev.txt must declare.
COVERAGE_FLOOR = re.compile(r"^coverage(\[[^\]]*\])?\s*>=\s*7\.10(?![\d.])")


class CoverageBeforeSuiteTests(unittest.TestCase):
    def test_coverage_is_installed_before_the_suite_runs_and_named_as_a_dependency(self) -> None:
        """MUTANTS: move the coverage install step below the suite step in lint.yml; delete
        `coverage` from AGENTS.md's soft-dependency table; drop the `>=7.10` floor from the
        install line."""
        text = (REPO / ".github" / "workflows" / "lint.yml").read_text(encoding="utf-8")
        # Directly, or through the requirements file CI installs from (US1004), which must then
        # carry the floor itself.
        found = [m for m in (re.search(r"pip install[^\n]*'coverage>=7\.10'", text),
                             re.search(r"pip install[^\n]*-r requirements-dev\.txt", text)) if m]
        install = min(found, key=lambda m: m.start()) if found else None
        self.assertIsNotNone(install, "lint.yml must install coverage>=7.10 explicitly")
        if "requirements-dev.txt" in install.group(0):
            reqs = (REPO / "requirements-dev.txt").read_text(encoding="utf-8")
            self.assertTrue(any(COVERAGE_FLOOR.match(line.strip()) for line in reqs.splitlines()),
                            "requirements-dev.txt must declare coverage>=7.10")
        suite = text.index('--run-tests "$skill"/tests/test_*.py --shard')
        self.assertLess(install.start(), suite, "the coverage install must sit BEFORE the suite step, by position")
        agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        start = agents.index("## Soft dependencies")
        self.assertIn("`coverage` 7.10 or later", agents[start:start + 2000], "AGENTS.md's soft-dependency table must name coverage")
        # The dependency sentence moved from the README to the install guide's requirements,
        # which the README's try route links; the stale wording is refused on both pages.
        install_doc = (REPO / "docs" / "INSTALL.md").read_text(encoding="utf-8")
        self.assertIn("**coverage** 7.10 or later, needed only by `verify_ac run --coverage`", install_doc, "INSTALL.md's dependency sentence must name coverage and what needs it")
        for page in ("README.md", "docs/INSTALL.md"):
            self.assertNotIn("PyYAML** is the one optional dependency", (REPO / page).read_text(encoding="utf-8"), page)


_MEASURED = re.compile(r"^#: measured: ([A-Z]{2}\d{4}::AC\d+) (\d+) s in (\S.*), "
                       r"headroom (\d+) s$")


def _release_ceiling(source: str, name: str = "VERIFY_TIMEOUT") -> tuple[int, list]:
    """`(name's value, the measured lines in the comment block directly above it)`."""
    lines = source.splitlines()
    at = [i for i, ln in enumerate(lines) if re.match(rf"{name} = \d+$", ln)]
    assert len(at) == 1, f"expected one {name} assignment: {at}"
    found, i = [], at[0] - 1
    while i >= 0 and lines[i].startswith("#"):
        match = _MEASURED.match(lines[i])
        if match:
            found.append(match.groups())
        i -= 1
    return int(lines[at[0]].split("=")[1]), found


class ReleaseGateCeilingTests(unittest.TestCase):

    def test_the_release_ceiling_records_its_measurement(self) -> None:
        """MUTANTS: drop the measured line; move it away from the constant; change the ceiling
        and leave the line; record under a quarter's headroom; let `_verify_timeout` fall back elsewhere."""
        source = GATE.read_text(encoding="utf-8")
        ceiling, measured = _release_ceiling(source)
        self.assertEqual(len(measured), 1, "one `measured:` line sits beside VERIFY_TIMEOUT")
        criterion, seconds, run, headroom = measured[0]
        self.assertGreaterEqual(int(headroom) * 4, int(seconds),
                                f"{criterion} in {run}: {headroom} s of headroom is under a "
                                f"quarter of its {seconds} s")
        self.assertEqual(int(seconds) + int(headroom), ceiling,
                         f"the ceiling {ceiling} is not {criterion}'s {seconds} s plus {headroom}")
        fallback = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
                        and n.name == "_verify_timeout")
        self.assertIn("VERIFY_TIMEOUT", [n.id for n in ast.walk(fallback)
                                         if isinstance(n, ast.Name)],
                      "the measured constant is not the default the release lane reads")

    def test_the_lane_land_ceiling_records_its_measurement(self) -> None:
        """BG2052. sprint.py's LANE_VERIFY_TIMEOUT held lane criteria to 300 s with no measurement.
        MUTANTS: drop its measured line; change the ceiling and leave the line; let it drift
        from the gate's ceiling or measurement."""
        gate_ceiling, gate_measured = _release_ceiling(GATE.read_text(encoding="utf-8"))
        ceiling, measured = _release_ceiling(SPRINT.read_text(encoding="utf-8"),
                                             "LANE_VERIFY_TIMEOUT")
        self.assertEqual(len(measured), 1, "one `measured:` line sits beside LANE_VERIFY_TIMEOUT")
        _, seconds, _, headroom = measured[0]
        self.assertEqual(int(seconds) + int(headroom), ceiling)
        self.assertGreaterEqual(int(headroom) * 4, int(seconds))
        self.assertEqual(ceiling, gate_ceiling, "the lane ceiling is derived from the gate's")
        self.assertEqual(measured, gate_measured)

    def test_every_default_verify_ceiling_records_its_measurement(self) -> None:
        """BG2052. Each default per-verifier ceiling in the gate and the sprint lane carries one
        measured line that its own seconds-plus-headroom sum equals."""
        for path, name in ((GATE, "VERIFY_TIMEOUT"), (SPRINT, "LANE_VERIFY_TIMEOUT")):
            ceiling, measured = _release_ceiling(path.read_text(encoding="utf-8"), name)
            self.assertEqual(len(measured), 1, f"{name} has no single measured line")
            self.assertEqual(int(measured[0][1]) + int(measured[0][3]), ceiling, name)

    def test_the_measured_line_names_a_criterion_that_exists(self) -> None:
        """BG2055. The criterion and run in the measured line were free text. MUTANT: name a
        criterion no story or bug carries (a typo, a deleted story)."""
        _, measured = _release_ceiling(GATE.read_text(encoding="utf-8"))
        self.assertEqual(len(measured), 1)
        criterion = measured[0][0]
        owner, ac = criterion.split("::")
        kind = "bugs" if owner.startswith("BG") else "stories"
        files = list((REPO / "sdlc-studio" / kind).glob(f"{owner}-*.md"))
        self.assertEqual(len(files), 1, f"{criterion}: no single {owner} file in {kind}")
        text = files[0].read_text(encoding="utf-8")
        self.assertRegex(text, rf"(?m)^(?:### |- (?:\[[ x]\] )?\*\*){ac}\b",
                         f"{owner} carries no {ac}")

    def test_the_documented_ceilings_match_the_constant(self) -> None:
        """MUTANTS: the PRD row or the shipped workflow template keeps a superseded figure."""
        ceiling, _ = _release_ceiling(GATE.read_text(encoding="utf-8"))
        rows = [ln for ln in (REPO / "sdlc-studio" / "prd.md").read_text(encoding="utf-8")
                .splitlines() if ln.startswith("| `SDLC_VERIFY_TIMEOUT` |")]
        self.assertEqual(len(rows), 1, "one PRD row describes SDLC_VERIFY_TIMEOUT")
        self.assertIn(f"| {ceiling} at the gate,", rows[0])
        template = (GATE.parents[1] / "templates" / "workflows" / "release-gate.md")
        self.assertIn(f"under a {ceiling} s ceiling", template.read_text(encoding="utf-8"))


class CorpusJobEnvironmentTests(unittest.TestCase):
    """The scheduled corpus-verify job read 20 criteria red that pass on any developer machine:
    it lacked `coverage`, gave verifiers the 120 s default, and cloned one commit deep. Each is
    pinned against that job's own block, never the whole file, because the ci job already
    carries the same install and a whole-file search finds it there."""

    def test_the_readers_refuse_what_they_must(self) -> None:
        """The refusal paths of the helpers above, over synthetic jobs and pages: a reader that
        cannot say NO is a reader that says YES to everything, and each of these branches is
        the one a real defect would land on.

        MUTANTS: `_step_index` returning 0 rather than -1 when nothing matches, so an absent
        install reads as the first step; `_commands` keeping one argv across `&&`, so a
        separator hides the command after it; `_baseline_problems` returning [] for a page with
        no red-criteria row, or for a row whose count field is not a number."""
        self.assertEqual(_step_index({"steps": [{"run": "echo hi"}]}, "pip install"), -1,
                         "a job with no matching step did not report -1")
        self.assertEqual(_step_index({"steps": [{"run": "pip install x", "if": "false"},
                                                {"run": "pip install y"}]}, "pip install"), 1,
                         "a dead step was taken as the live one")
        self.assertEqual(_commands({"steps": [{"run": "a && b || c ; d | e"}]}),
                         [["a"], ["b"], ["c"], ["d"], ["e"]],
                         "a shell separator did not split the command that follows it")
        self.assertEqual(_baseline_problems("# re-measured from CI run 7\n", Path("/nonexistent")),
                         ["no red-criteria row"])
        # The coverage floor: an upper bound or extra beside it is still the floor (BG1053).
        for spec in ("coverage>=7.10", "coverage>=7.10,<8", "coverage[toml]>=7.10",
                     "coverage>=7.10 ; python_version >= '3.10'"):
            with self.subTest(floored=spec):
                self.assertIsNotNone(COVERAGE_FLOOR.match(spec), spec)
        for spec in ("coverage>=7.1", "coverage>=7.100", "coverage==7.10", "coverage", "pytest"):
            with self.subTest(unfloored=spec):
                self.assertIsNone(COVERAGE_FLOOR.match(spec), spec)
        self.assertIn("not `metric|count|prose|ids`",
                      _baseline_problems("# re-measured from CI run 7\nred-criteria|many|x|y\n",
                                         Path("/nonexistent"))[0])

    def test_the_corpus_job_installs_coverage(self) -> None:
        """MUTANTS: drop `'coverage>=7.10'` from the corpus-verify install while the ci job's
        keeps it; install plain `coverage`, unversioned; leave the install at `pyyaml pytest`
        and add `# pip install 'coverage>=7.10'` under the job as a comment; MOVE the install
        step below the lane step it equips; guard the install step with `if: false`. The last
        two restore this bug's exact defect - a job whose verifiers run without coverage - and
        an install read by presence alone survives both."""
        job = _job(CORPUS_JOB)
        install, lane = _step_index(job, "pip install"), _step_index(job, LANE)
        self.assertNotEqual(install, -1, f"no live install step in the {CORPUS_JOB} job - a step "
                                         f"guarded `if: false` installs nothing")
        self.assertNotEqual(lane, -1, f"no live step runs {LANE} in the {CORPUS_JOB} job")
        self.assertLess(install, lane, f"the {CORPUS_JOB} job installs coverage AFTER the step "
                                       f"that runs {LANE}, so the lane's verifiers run without "
                                       f"it - the defect BG0676 was filed for")
        reqs = _coverage_requirements(job)
        self.assertTrue(reqs, f"no live `pip install` in the {CORPUS_JOB} job names coverage: "
                              f"{_commands(job)}")
        for req in reqs:
            self.assertRegex(req, r"^coverage(\[[^\]]*\])?>=7\.10(?!\d)",
                             f"the {CORPUS_JOB} job installs coverage without the >=7.10 floor")
        # The reader is scoped, not lucky: the same reader over the skill suite's job finds that job's own
        # floored install, and a commented-out install reads as nothing.
        self.assertTrue(any(COVERAGE_FLOOR.match(r) for r in _coverage_requirements(_job(SKILL_JOB))),
                        _coverage_requirements(_job(SKILL_JOB)))
        self.assertEqual(_coverage_requirements(
            {"steps": [{"run": "# pip install 'coverage>=7.10'\npip install pyyaml pytest"}]}), [])

    def test_the_corpus_job_gives_verifiers_time(self) -> None:
        """MUTANTS: set the override to 130 s, above the 120 s default yet short of the 136 s
        the slowest criterion needs; set it on the ci job's suite step instead; rename it in the
        corpus job to `SDLC_VERIFY_TIMEOUT_S`, which gate.py never reads.

        Only the job's own env or its verification step's env counts: a value on another step
        of the job never reaches the lane."""
        name = _override_name()
        self.assertEqual(name, "SDLC_VERIFY_TIMEOUT", "the name AC2's lane reads has moved")
        job = _job(CORPUS_JOB)
        lanes = [s for s in job.get("steps", []) if LANE in str(s.get("run", ""))]
        self.assertEqual(len(lanes), 1, f"exactly one {CORPUS_JOB} step runs {LANE}")
        step_env = lanes[0].get("env") or {}
        value = step_env[name] if name in step_env else (job.get("env") or {}).get(name)
        self.assertIsNotNone(value, f"the {CORPUS_JOB} job sets no {name} on itself or on the "
                                    f"step that runs {LANE}")
        self.assertNotIsInstance(value, bool)
        self.assertRegex(str(value), r"^\d+$", f"{name} must be whole seconds, got {value!r}")
        self.assertGreater(int(value), SLOWEST_CRITERION_S,
                           f"{name}={value} does not clear the slowest criterion's "
                           f"{SLOWEST_CRITERION_S} s")

    def test_the_baseline_names_its_ci_run(self) -> None:
        """MUTANTS: append US0031::AC3 to field 4 and bump the count with no new comment line,
        so only the header prose mentions it; write no CI run line; justify an added id with
        BG9999, which no file carries; justify one with a bare `cause:`.

        The controls first, so a checker that refuses every id, or none, fails here rather
        than passing a real baseline that happens to add nothing."""
        bug = "BG0001"
        self.assertFalse(any(BUGS.glob("BG9999-*.md")), "the negative control's id exists")
        prior = " ".join(sorted(PRIOR_RED))

        def page(*comments: str, extra: str = "", run: bool = True) -> str:
            ids = f"{prior} {extra}".strip()
            head = ["# re-measured from CI run 1234567890"] if run else ["# local 3f73ab64"]
            return "\n".join(head + list(comments) + [
                f"red-criteria|{len(ids.split())}|what it counts|{ids}", ""])

        with tempfile.TemporaryDirectory() as d:
            fake_bugs = Path(d)
            (fake_bugs / f"{bug}-x.md").write_text("x", encoding="utf-8")
            good = page("# US9998::AC1 cause: coverage, absent on the runner",
                        f"# US9999::AC2 - {bug}", extra="US9998::AC1 US9999::AC2")
            self.assertEqual(_baseline_problems(good, fake_bugs), [],
                             "a baseline whose added ids each carry a cause or a real bug is "
                             "refused, so the checker refuses everything")
            for why, bad in {
                "prose mention only": page("# Its extra row was US9998::AC1, which timed out",
                                           extra="US9998::AC1"),
                "no run line": page("# US9998::AC1 cause: coverage", extra="US9998::AC1",
                                    run=False),
                "a bug no file carries": page("# US9998::AC1 - BG9999", extra="US9998::AC1"),
                "a bare cause": page("# US9998::AC1 cause:", extra="US9998::AC1"),
                "a count its list does not support":
                    page().replace("red-criteria|20|", "red-criteria|21|"),
                "a cause written into field 4": page(extra="US9998::AC1 cause: coverage"),
            }.items():
                self.assertNotEqual(_baseline_problems(bad, fake_bugs), [], why)

        problems = _baseline_problems(BASELINE.read_text(encoding="utf-8"), BUGS)
        self.assertEqual(problems, [], f"{BASELINE.name} cannot be trusted as a re-measure: "
                                       f"{problems}")


if __name__ == "__main__":
    unittest.main()
