"""The tests of this repository's own backlog records run in the weekly job, not on the push (US1429).

The stories, bugs, change requests, epics, RFCs, plans, reviews and reports of this repository
change with every commit it makes, so a test that reads them is no signal on a push: it turns red
for a record's edit, not for a change to the code. Such a test carries the `repo_records` marker,
applied at collection by the repository-root `conftest.py` from one list of node ids; the push's
plan (`gate.py run_tests_plan`) leaves it out, and the weekly `skill-unittest` job runs it.

The sweep below reads both test trees as syntax, never as text: a test reads a backlog record when
one expression in it joins a name rooted in `__file__` (the repository root, or a path derived from
it) to the `sdlc-studio` workspace and then to a record directory or `decisions.md`. A test that
writes and reads an `sdlc-studio/` under a temporary root is not one, though it carries the same
words. A helper function the test calls, and a `setUp` the class runs, count as the test's own.

The mutants each test is written against are named in its docstring.

Run from the repo root:
    python3 -m pytest tools/tests/test_repo_records_marker.py
"""
# test-census-subject: conftest.py
from __future__ import annotations

import ast
import glob
import importlib.util
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILL_SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))
import gate  # noqa: E402 - the push plan under test, from the real skill tree

SKILL_TESTS = ".claude/skills/sdlc-studio/scripts/tests"
TOOL_TESTS = "tools/tests"
TREES = (SKILL_TESTS, TOOL_TESTS)
RECORD_DIRS = {"stories", "bugs", "change-requests", "epics", "rfcs", "plans", "reviews", "reports"}
RECORD_FILES = {"decisions.md"}
WORKSPACE = "sdlc-studio"
LINT_YML = REPO / ".github" / "workflows" / "lint.yml"
WEEKLY_MARKER = "-m repo_records"


def _load_conftest():
    spec = importlib.util.spec_from_file_location("us1429_repo_conftest", REPO / "conftest.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _names(node: ast.AST) -> set:
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def _strings(node: ast.AST) -> set:
    found = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            found.add(n.value)
            found.update(p for p in n.value.replace("\\", "/").split("/") if p)
    return found


def _rooted_in_file(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Name) and n.id == "__file__" for n in ast.walk(node))


def _module_roots(tree: ast.Module) -> dict:
    """Each module-level name rooted in `__file__`, or in a name that is, with the strings that
    its expression carries."""
    roots: dict = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 \
                and isinstance(stmt.targets[0], ast.Name):
            name, value = stmt.targets[0].id, stmt.value
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name) \
                and stmt.value is not None:
            name, value = stmt.target.id, stmt.value
        else:
            continue
        refs = _names(value) & set(roots)
        if _rooted_in_file(value) or refs:
            carried = _strings(value)
            for ref in refs:
                carried |= roots[ref]
            roots[name] = carried
    return roots


def _reads_records(func: ast.AST, roots: dict) -> bool:
    """Does one path expression in `func` join a `__file__`-rooted name to the workspace and then
    to a record directory or file?"""
    for node in ast.walk(func):
        if isinstance(node, ast.BinOp):
            if not isinstance(node.op, ast.Div):
                continue
        elif isinstance(node, ast.Call):
            called = node.func
            name = called.attr if isinstance(called, ast.Attribute) else getattr(called, "id", "")
            if name not in ("Path", "join", "joinpath", "PurePath"):
                continue
        else:
            continue
        refs = _names(node) & set(roots)
        if not (refs or _rooted_in_file(node)):
            continue
        carried = _strings(node)
        for ref in refs:
            carried |= roots[ref]
        if WORKSPACE in carried and (carried & RECORD_DIRS or carried & RECORD_FILES):
            return True
    return False


def _walk_tests(body: list, prefix: list, setup_reads: bool, reader: set, readers: list,
                every: list, rel: str) -> None:
    for node in body:
        if isinstance(node, ast.ClassDef):
            setup = any(isinstance(m, ast.FunctionDef) and m.name in ("setUp", "setUpClass")
                        and m.name in reader for m in node.body)
            _walk_tests(node.body, prefix + [node.name], setup, reader, readers, every, rel)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                and node.name.startswith("test"):
            node_id = "::".join([rel, *prefix, node.name])
            every.append(node_id)
            if node.name in reader or setup_reads:
                readers.append(node_id)


def scan(root: Path, listed=()) -> tuple:
    """(the test node ids, the ones that read a backlog record of `root`), over both trees. A
    module is read only when it could hold a record path (it names `__file__` and the workspace)
    or `listed` names it, so the first list holds each test of a module that is read."""
    every: list = []
    readers: list = []
    named = {e.split("::", 1)[0] for e in listed}
    for tree_dir in TREES:
        for path in sorted((root / tree_dir).glob("test_*.py")):
            rel = path.relative_to(root).as_posix()
            text = path.read_text(encoding="utf-8")
            if rel not in named and not ("__file__" in text and WORKSPACE in text):
                continue
            tree = ast.parse(text)
            funcs: dict = {}
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    funcs.setdefault(node.name, []).append(node)
            reader: set = set()
            if "__file__" in text and WORKSPACE in text:
                roots = _module_roots(tree)
                reader = {n for n, fs in funcs.items() if any(_reads_records(f, roots) for f in fs)}
                calls = {}
                for name, fs in funcs.items():
                    used = set()
                    for func in fs:
                        for x in ast.walk(func):
                            if isinstance(x, ast.Name):
                                used.add(x.id)
                            elif isinstance(x, ast.Attribute):
                                used.add(x.attr)
                    calls[name] = used
                grew = True
                while grew:
                    grew = False
                    for name, used in calls.items():
                        if name not in reader and used & reader:
                            reader.add(name)
                            grew = True
            _walk_tests(tree.body, [], False, reader, readers, every, rel)
    return every, readers


def under(node_id: str, entries) -> bool:
    """Is `node_id` (a test, parametrised or not) one of `entries` or inside one?"""
    parts = node_id.split("[", 1)[0].split("::")
    wanted = set(entries)
    return any("::".join(parts[:n]) in wanted for n in range(1, len(parts) + 1))


def audit(root: Path, listed) -> dict:
    """What the sweep finds over `root` against `listed`: the readers it names that the list
    leaves out, the entries that name no test, and the listed tests that read no record."""
    every, readers = scan(root, listed)
    return {
        "unlisted": sorted(t for t in readers if not under(t, listed)),
        "stale": sorted(e for e in listed if not any(under(t, [e]) for t in every)),
        "not_readers": sorted(t for t in every if under(t, listed) and t not in readers),
        "listed": sorted(t for t in every if under(t, listed)),
    }


def _write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


READER = '''from pathlib import Path

REPO = Path(__file__).resolve().parents[{up}]


def test_reads_a_story():
    assert (REPO / "sdlc-studio" / "stories").exists() or True
'''

BUILDER = '''import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[{up}]


def test_builds_its_own_workspace():
    script = REPO / "tools" / "x.py"
    with tempfile.TemporaryDirectory() as d:
        stories = Path(d) / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        (stories / "US0001.md").write_text("x")
        assert (stories / "US0001.md").read_text() == "x" and script.name == "x.py"
'''


def _sweep_fixture(root: Path) -> None:
    _write(root, f"{SKILL_TESTS}/test_reader.py", READER.format(up=5))
    _write(root, f"{SKILL_TESTS}/test_builder.py", BUILDER.format(up=5))
    _write(root, f"{TOOL_TESTS}/test_other.py", "def test_plain():\n    assert True\n")


RECORDER = '''import os
from pathlib import Path
{extra}

def test_{name}():
    out = Path(os.environ["US1429_RAN"])
    out.mkdir(exist_ok=True)
    (out / "{name}").write_text(os.environ.get("SDLC_STUDIO_BOUNDARY_SUITE", ""))
'''

#: (tree, module name, listed, serial_only): one listed and one unlisted test in each tree, one of
#: the listed ones, and one unlisted, `serial_only`.
FIXTURE_TESTS = (
    (SKILL_TESTS, "skill_listed", True, False),
    (SKILL_TESTS, "skill_plain", False, False),
    (SKILL_TESTS, "skill_listed_serial", True, True),
    (SKILL_TESTS, "skill_plain_serial", False, True),
    (TOOL_TESTS, "tool_listed", True, False),
    (TOOL_TESTS, "tool_plain", False, False),
)

FIXTURE_CONFTEST = '''import importlib.util

import pytest

_spec = importlib.util.spec_from_file_location("real_conftest", {real!r})
_real = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_real)
LISTED = {listed!r}


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    _real.mark_repo_records(items, LISTED)
'''


def _project_fixture(root: Path) -> tuple:
    """A project with the real `pytest.ini`, the real marking function and six recorder tests."""
    listed = []
    for tree, name, is_listed, serial in FIXTURE_TESTS:
        extra = "import pytest\n" if serial else ""
        body = RECORDER.format(name=name, extra=extra)
        if serial:
            body = body.replace("\ndef test_", "\n@pytest.mark.serial_only\ndef test_", 1)
        _write(root, f"{tree}/test_{name}.py", body)
        if is_listed:
            listed.append(f"{tree}/test_{name}.py")
    (root / WORKSPACE).mkdir(exist_ok=True)     # the lane's scope check wants a project
    _write(root, "pytest.ini", (REPO / "pytest.ini").read_text(encoding="utf-8"))
    _write(root, "conftest.py", FIXTURE_CONFTEST.format(real=str(REPO / "conftest.py"),
                                                        listed=tuple(listed)))
    return tuple(name for _t, name, is_listed, _s in FIXTURE_TESTS if is_listed), \
        tuple(name for _t, name, is_listed, _s in FIXTURE_TESTS if not is_listed)


def _env(ran: Path, **extra: str) -> dict:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTEST_XDIST", "PYTEST_CURRENT_TEST", "SDLC_STUDIO_BOUNDARY"))}
    env["US1429_RAN"] = str(ran)
    env.update(extra)
    return env


def _yml_run_lines() -> list:
    """Every command line of lint.yml, comments and blank lines left out."""
    lines = [ln.strip() for ln in LINT_YML.read_text(encoding="utf-8").splitlines()]
    return [ln for ln in lines if ln and not ln.startswith("#")]


def per_push_selectors() -> list:
    """The selector globs each per-push suite command in lint.yml hands the push's plan, read from
    lint.yml itself: the text after `--run-tests` on every line that runs it, shard selection left
    out."""
    found = []
    for line in _yml_run_lines():
        if "--boundary push --run-tests" in line:
            tail = line.split("--run-tests", 1)[1].split("||", 1)[0].strip()
            toks = [tok.replace("$skill", SKILL_TESTS.rsplit("/tests", 1)[0])
                    for tok in shlex.split(tail)]
            # A sharded command carries `--shard ${{ matrix.shard }}/$SKILL_SHARDS` and the durations
            # record: both only decide which shard runs which module, so the shards between them run
            # every selected module once. The fixture runs the whole selection in one go instead.
            kept, skip = [], False
            for tok in toks:
                if skip:
                    skip = False
                elif tok in ("--shard", "--durations"):
                    skip = True
                else:
                    kept.append(tok)
            found.append(kept)
    return found


def weekly_command() -> tuple:
    """(environment assignments, argv) of the weekly job's command: the one line of lint.yml
    that selects `repo_records`."""
    lines = [ln.removeprefix("run:").strip() for ln in _yml_run_lines() if WEEKLY_MARKER in ln]
    assert len(lines) == 1, f"lint.yml must hold one weekly repo_records command: {lines}"
    tokens = shlex.split(lines[0])
    env: dict = {}
    while tokens and "=" in tokens[0] and not tokens[0].startswith("-"):
        key, value = tokens.pop(0).split("=", 1)
        env[key] = value
    assert tokens[:3] == ["python", "-m", "pytest"], tokens
    return env, [sys.executable, *tokens[1:]]


def _expand(root: Path, selectors: list) -> list:
    out = []
    for sel in selectors:
        hits = sorted(glob.glob(str(root / sel)))
        out += [Path(h).relative_to(root).as_posix() for h in hits] or [sel]
    return out


def _ran(ran: Path) -> dict:
    return {p.name: p.read_text() for p in ran.iterdir()} if ran.is_dir() else {}


class RepoRecordsMarkerTests(unittest.TestCase):

    def test_a_sweep_names_every_unlisted_backlog_record_test(self) -> None:
        """AC1. MUTANTS: match the text `sdlc-studio` in a test, so the fixture's builder is named
        too; leave the stale-entry check out; drop the `setUp` or helper-call reach; list nothing
        in conftest.py; add an entry that names no test; list a test that reads no record."""
        reader = f"{SKILL_TESTS}/test_reader.py"
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _sweep_fixture(root)
            bare = audit(root, ())
            self.assertEqual([f"{reader}::test_reads_a_story"], bare["unlisted"], bare)
            self.assertEqual([], audit(root, (reader,))["unlisted"], "the listed reader is named")
            gone = f"{TOOL_TESTS}/test_gone.py"
            stale = audit(root, (reader, gone))
            self.assertEqual([gone], stale["stale"], stale)
            self.assertEqual([], audit(root, (reader,))["stale"], "a live entry is not stale")
            plain = f"{TOOL_TESTS}/test_other.py"
            wrong = audit(root, (reader, plain))
            self.assertEqual([f"{plain}::test_plain"], wrong["not_readers"], wrong)
        conftest = _load_conftest()
        self.assertTrue(conftest.REPO_RECORDS, "the list is empty, so nothing is marked")
        found = audit(REPO, conftest.REPO_RECORDS)
        self.assertEqual([], found["unlisted"], "backlog-record readers left off REPO_RECORDS")
        self.assertEqual([], found["stale"], "entries of REPO_RECORDS that name no test")
        self.assertEqual([], found["not_readers"], "listed tests that read no backlog record")
        self.assertTrue(found["listed"], found)

    def test_the_push_plan_leaves_them_out_and_the_weekly_job_runs_them(self) -> None:
        """AC2. MUTANTS: leave `not repo_records` out of the serial phase; leave it out of the
        xdist-less command; put the exclusion in the commit's selected run; put it in pytest.ini's
        addopts; drop the marker from conftest.py's hook; run the weekly job without
        SDLC_STUDIO_BOUNDARY_SUITE=1."""
        self.assertNotIn("repo_records", (REPO / "pytest.ini").read_text(encoding="utf-8")
                         .split("addopts =", 1)[1].split("\n", 1)[0], "addopts holds the exclusion")
        for parallel in (True, False):
            commit = " ".join(gate.run_tests_plan(["a.py"], parallel, commit=True)[0])
            self.assertNotIn("repo_records", commit, "a commit's selected run changed")
            push = [" ".join(a) for a in gate.run_tests_plan(["a.py"], parallel)]
            self.assertTrue(all("not repo_records" in a for a in push), push)
        with tempfile.TemporaryDirectory() as plan_root:
            _write(Path(plan_root), "s.py",
                   "import pytest\n\n\n@pytest.mark.serial_only\ndef test_s():\n    pass\n")
            phases = gate.run_tests_plan(["s.py"], True, plan_root)
        self.assertEqual(2, len(phases), phases)
        self.assertTrue(all("not repo_records" in " ".join(a) for a in phases), phases)
        selectors = per_push_selectors()
        self.assertGreaterEqual(len(selectors), 2, "lint.yml's per-push suite commands not found")
        env_vars, weekly = weekly_command()
        self.assertEqual({"SDLC_STUDIO_BOUNDARY_SUITE": "1"}, env_vars)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            listed, plain = _project_fixture(root)
            ran = root / "ran"
            gate_py = str(SKILL_SCRIPTS / "gate.py")
            runs = []
            for sels in selectors:
                chosen = _expand(root, sels)
                runs.append(([sys.executable, gate_py, "--root", str(root), "--boundary", "push",
                              "--run-tests", *chosen],
                             {n for n in plain + listed if f"test_{n}.py" in " ".join(chosen)}))
            runs.append(([sys.executable, gate_py, "--root", str(root), "--boundary", "push",
                          "--only", "full-suite"], set(plain + listed)))
            for argv, scope in runs:
                proc = subprocess.run(argv, cwd=root, capture_output=True, text=True,
                                      env=_env(ran), timeout=300)
                got = _ran(ran)
                self.assertEqual(scope & set(plain), set(got),
                                 f"{argv}\n{proc.stdout}{proc.stderr}")
                for name in listed:
                    self.assertNotIn(name, got)
                for name in list(ran.iterdir()):
                    name.unlink()
            proc = subprocess.run(weekly, cwd=root, capture_output=True, text=True,
                                  env=_env(ran, **env_vars), timeout=300)
            got = _ran(ran)
            self.assertEqual(set(listed), set(got), f"{weekly}\n{proc.stdout}{proc.stderr}")
            self.assertEqual({"1"}, set(got.values()), got)
            for name in list(ran.iterdir()):
                name.unlink()
            # A plain pytest naming a listed test still runs it: the exclusion is the plan's.
            subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                            f"{SKILL_TESTS}/test_skill_listed.py"], cwd=root, capture_output=True,
                           text=True, env=_env(ran), timeout=300, check=False)
            self.assertEqual({"skill_listed"}, set(_ran(ran)))

    def test_every_listed_test_is_collected_by_the_weekly_job_alone(self) -> None:
        """AC3. MUTANTS: list a test and delete it from its module; list a node id nothing
        collects; mark a test the weekly selection does not reach; leave the per-push plan
        collecting a listed test."""
        conftest = _load_conftest()
        every, _readers = scan(REPO, conftest.REPO_RECORDS)
        expected = {t for t in every if under(t, conftest.REPO_RECORDS)}
        self.assertTrue(expected)
        _env_vars, weekly = weekly_command()
        proc = subprocess.run([*weekly, "--collect-only"], cwd=REPO, capture_output=True,
                              text=True, env=_env(REPO), timeout=600)
        collected = {ln.split("[", 1)[0] for ln in proc.stdout.splitlines()
                     if "::" in ln and not ln.startswith((" ", "=", "-"))}
        self.assertEqual(expected, collected, proc.stdout[-2000:] + proc.stderr[-2000:])
        modules = sorted({t.split("::")[0] for t in expected})
        for parallel in (True, False):
            for argv in gate.run_tests_plan(modules, parallel, str(REPO)):
                argv = [a for a in argv if a not in ("-n", "auto", "--maxschedchunk=1")]
                out = subprocess.run([*argv, "--collect-only"], cwd=REPO,
                                     capture_output=True, text=True, env=_env(REPO), timeout=600)
                picked = {ln.split("[", 1)[0] for ln in out.stdout.splitlines()
                          if "::" in ln and not ln.startswith((" ", "=", "-"))}
                self.assertEqual(set(), picked & expected,
                                 f"{argv} still collects a listed test")


if __name__ == "__main__":
    unittest.main()
