"""US0940: every criterion on a Done story passes when the release gate runs it, or is retired.

`gate.py --release` read 27 criteria red on stories already at Done at 013a46d0: 19 carried in the
v5.1 baseline under D0186 and 8 new since. Each is repaired where its behaviour still ships and
retired in the D0259 pattern where the behaviour was removed on purpose, so v6 ships with no
ruling that tolerates red evidence. One of them also wrote into the tree the gate was judging.

This module runs ONLY the named criteria, through the same `verify_ac.verify_story` call and the
same per-verifier ceiling the release gate's verify lane uses, several stories at a time as that
lane runs them (`_run_all`). A criterion whose Verify lines are each a bare `pytest <node>` is a
test of this suite, so it is checked to still select a test rather than run a second time. So is
one whose Verify lines are each a `shell` run of `python3 -m pytest` over one module of this suite
with a `-k` selection, checked under that line's own environment (`_shell_pytest_selection`). It
never runs the corpus lane: a criterion that runs every criterion would recurse, and would take
the 25 minutes the lane does.

Run from the repo root:
    python3 -m unittest discover -s tools/tests -p test_lean_release_verify.py
"""
from __future__ import annotations

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"
STORIES = REPO / "sdlc-studio" / "stories"
BASELINE = REPO / "tools" / "verify-corpus-baseline.txt"

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "tests"))
import gate  # noqa: E402
import gitutil  # noqa: E402
import verify_ac  # noqa: E402
from lib import sdlc_md  # noqa: E402

try:
    import pytest
    #: Executing the named criteria costs a minute (62 s measured at load 4 to 14), so a
    #: commit's selected run defers it and the push's full suite runs it, the same trade `test_gate.py` makes for its real-gate tests.
    boundary = pytest.mark.boundary_only
except ImportError:     # the unittest runner deselects nothing, so there is no marker to set
    def boundary(test):
        return test

#: The criteria `gate.py --release` read red on stories claiming completion: 27 at 013a46d0,
#: and four more once the review-ledger and sign-off deletions landed.
MEASURED_RED = (
    "US0021::AC1", "US0040::AC3", "US0042::AC2", "US0047::AC1", "US0052::AC4", "US0063::AC1",
    "US0063::AC2", "US0070::AC1", "US0070::AC2", "US0080::AC2", "US0165::AC2", "US0202::AC3",
    "US0207::AC3", "US0268::AC1", "US0284::AC4", "US0289::AC2", "US0347::AC1", "US0512::AC4",
    "US0666::AC1", "US0162::AC1", "US0178::AC3", "US0211::AC3", "US0224::AC1", "US0224::AC2",
    "US0251::AC2", "US0268::AC3", "US0854::AC1",
    # Red on main after US0918 and US0919 landed, measured by the same lane on 5f4b7cad.
    "US0194::AC1", "US0248::AC1", "US0248::AC2", "US0941::AC5",
)

#: The D0259 retirement: the criterion says who retired it and why, and its stamp says what
#: superseded it. A bare `manual` would be a declared judgement nobody can audit.
RETIRED_VERIFY = re.compile(r"^manual - retired by (?:US|BG|CR)\d{4}: \S")
#: The one other declared shape: a criterion whose executable check waits on an OPEN bug that
#: restores it. It carries no stamp, because nothing has verified it; the bug is its owner.
DEFERRED_VERIFY = re.compile(r"^manual - deferred to (BG\d{4}): \S")
RETIRED_STAMP = re.compile(
    r"\*\*Verified:\*\*\s*manual \(\d{4}-\d{2}-\d{2}\) - retired, superseded by \S")

#: A Verify line that hands a shipped script a writing flag. `.py` then any arguments up to the
#: end of that command, so `a.py --check | b.py` is not read as `b`'s flag belonging to `a`.
WRITES = re.compile(r"\.py\b[^|;&]*?\s--(?:write|apply)\b")

#: US0251 AC2: the committed command audit matches a fresh run. The one writer found at 013a46d0.
AUDIT_CRITERION = ("US0251", "AC2")
AUDIT_REPORT = Path("sdlc-studio") / "reviews" / "command-audit.md"


def _story(root: Path, sid: str) -> Path:
    return _unit(root, sid)


def _unit(root: Path, uid: str) -> Path:
    folder = "bugs" if uid.startswith("BG") else "stories"
    [path] = sorted((root / "sdlc-studio" / folder).glob(f"{uid}-*.md"))
    return path


def _scoped_copy(path: Path, keep: set[str], into: Path) -> Path:
    """A copy of the story whose OTHER criteria carry no Verify line, so `verify_story` executes
    only `keep` and reads the rest as unspecified. The file is the one the gate reads; nothing
    about the kept criteria changes, including the `Verified:` line the gate also judges."""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    starts = sorted((b.heading_line, b.ac_id) for b in verify_ac.criteria_blocks(text))
    drop = set()
    for i, line in enumerate(lines):
        owner = next((ac for start, ac in reversed(starts) if start <= i), None)
        if owner is not None and owner not in keep and verify_ac.VERIFY_RE.match(line):
            drop.add(i)
    out = into / path.name
    out.write_text("\n".join(ln for i, ln in enumerate(lines) if i not in drop), encoding="utf-8")
    return out


def _run(path: Path, acs: set[str], root: Path, scratch: Path) -> verify_ac.StoryReport:
    """The release gate's own call on the named criteria: dry-run, its per-verifier ceiling."""
    return verify_ac.verify_story(_scoped_copy(path, acs, scratch), dry_run=True,
                                  timeout=gate._verify_timeout(), repo_root=root)


def _run_all(executable: dict[str, set[str]], root: Path,
             scratch: Path) -> dict[str, verify_ac.StoryReport]:
    """`_run` on each story's named criteria, scheduled as the release gate's verify lane
    schedules the stories its pytest batch leaves, keyed by story id (BG1183: run one story at
    a time, the module took up to 535 s). The stories run `gate._verify_workers()` at a time,
    and a story whose named criteria's Verify lines name a `serial_only` test module
    (`gate._names_serial_only`) waits until the pool has drained and then runs on its own."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
    paths = {sid: _story(root, sid) for sid in executable}
    memo: dict = {}
    serial = sorted(sid for sid, acs in executable.items() if gate._names_serial_only(
        [line for b in verify_ac.criteria_blocks(paths[sid].read_text(encoding="utf-8"))
         if b.ac_id in acs for line in b.verifiers], root, memo))
    workers, _default = gate._verify_workers()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {sid: pool.submit(_run, paths[sid], acs, root, scratch)
                   for sid, acs in executable.items() if sid not in serial}
    reports = {sid: f.result() for sid, f in futures.items()}
    for sid in serial:
        reports[sid] = _run(paths[sid], executable[sid], root, scratch)
    return reports


def _baseline_ids(metric: str) -> set[str]:
    for line in BASELINE.read_text(encoding="utf-8").splitlines():
        if line.startswith(f"{metric}|"):
            return set(line.split("|")[3].split())
    raise AssertionError(f"{BASELINE.name} carries no {metric} row")


#: The directories that hold this suite's modules, each of which the push's full suite runs.
SUITE_DIRS = ("tools/tests", ".claude/skills/sdlc-studio/scripts/tests")
#: A leading shell word that sets the command's own environment.
_ENV_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")


def _shell_pytest_selection(line: str) -> tuple[dict[str, str], str] | None:
    """`(environment, selector)` for a Verify line that is a `shell` run of this suite's pytest
    over one of its modules, `shell [NAME=value ...] python3 -m pytest [-q] <module> -k <expr>`,
    or None for any other line. The selector is the bare `pytest <module> -k <expr>` naming what
    the run selects, and the environment is the line's own. The command is the one `verify_ac`
    builds for the shell, read with the shell's operators split out, so a line that chains,
    redirects, substitutes a parameter or a command, or carries another flag, is not this
    shape."""
    try:
        kind, command = verify_ac._build_command(line.strip())
    except ValueError:
        return None
    if kind != "shell" or "$" in command or "`" in command:
        return None
    lexer = shlex.shlex(command, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    try:
        words = list(lexer)
    except ValueError:
        return None
    env = {}
    while words and _ENV_WORD.match(words[0]):
        name, _, value = words.pop(0).partition("=")
        env[name] = value
    if words[:3] != ["python3", "-m", "pytest"]:
        return None
    words = words[3:]
    if words[:1] == ["-q"]:
        words = words[1:]
    if len(words) != 3 or words[1] != "-k":
        return None
    module, _, expression = words
    if Path(module).parent.as_posix() not in SUITE_DIRS or not (REPO / module).is_file():
        return None
    return env, f"pytest {shlex.quote(module)} -k {shlex.quote(expression)}"


def _selects_under(env: dict[str, str], selector: str) -> bool | None:
    """`verify_ac.selector_resolves` on `selector`, collected afresh under `env`. Its cache keeps
    one node list per file whatever environment collected it, so it is emptied for the call and
    restored after, as the environment is."""
    with mock.patch.dict(os.environ, env), mock.patch.dict(verify_ac._COLLECT_CACHE, clear=True):
        return verify_ac.selector_resolves(selector, REPO)


class ReleaseVerifyTests(unittest.TestCase):
    @boundary
    def test_the_measured_red_criteria_pass_or_are_retired(self) -> None:
        by_story: dict[str, set[str]] = {}
        for ident in MEASURED_RED:
            sid, ac = ident.split("::")
            by_story.setdefault(sid, set()).add(ac)
        executable: dict[str, set[str]] = {}
        for sid, acs in sorted(by_story.items()):
            path = _story(REPO, sid)
            self.assertTrue(gate._claims_completion(gate._story_status(path)),
                            f"{sid} no longer claims completion, so it left the measured set")
            text = path.read_text(encoding="utf-8")
            lines = text.split("\n")
            blocks = {b.ac_id: b for b in verify_ac.criteria_blocks(text)}
            for ac in sorted(acs):
                block = blocks.get(ac)
                self.assertIsNotNone(block, f"{sid}::{ac} no longer parses as a criterion")
                deferred = DEFERRED_VERIFY.match(block.verifier or "")
                if deferred:
                    with self.subTest(criterion=f"{sid}::{ac}", kind="deferred"):
                        self.assertIsNone(block.verified_line,
                                          "a deferred criterion is stamped though nothing ran it")
                        bug = _unit(REPO, deferred.group(1))
                        self.assertFalse(sdlc_md.is_terminal_status(
                            "bug", sdlc_md.extract_field(bug.read_text("utf-8"), "Status") or ""),
                            f"{deferred.group(1)} is closed, so the check it owed is back")
                elif block.verifier and verify_ac._is_manual(block.verifier):
                    with self.subTest(criterion=f"{sid}::{ac}", kind="retired"):
                        self.assertRegex(block.verifier, RETIRED_VERIFY,
                                         "a manual line that does not say who retired it and why")
                        self.assertEqual(block.extra_verifiers, [])
                        self.assertIsNotNone(block.verified_line, "a retirement with no stamp")
                        self.assertRegex(lines[block.verified_line], RETIRED_STAMP,
                                         "the stamp does not name what superseded it")
                elif all(map(verify_ac._batchable_pytest_target, block.verifiers)):
                    # A bare `pytest <node>` names a test of this suite. The push's full suite
                    # runs it beside this test, and the release lane's pytest batch answers it as
                    # its own criterion, so executing it here ran the same test again (BG1183).
                    # What only this test sees is a node that no longer exists, which no suite
                    # run reports and the release gate reads red.
                    with self.subTest(criterion=f"{sid}::{ac}", kind="resolves"):
                        for line in block.verifiers:
                            self.assertIs(verify_ac.selector_resolves(line, REPO), True,
                                          f"{line} no longer selects a test")
                elif all(map(_shell_pytest_selection, block.verifiers)):
                    # A shell run of `python3 -m pytest` over one of this suite's modules with a
                    # `-k` names tests of this suite too, which the push's full suite runs beside
                    # this one, so executing the line here ran them again, nested under the
                    # verifier ceiling, where a 100-second rehearsal timed out on a loaded runner.
                    # The release gate still executes the line. What the push's suite cannot see
                    # is a selection that selects nothing, read here under the line's own
                    # environment.
                    with self.subTest(criterion=f"{sid}::{ac}", kind="selects"):
                        for line in block.verifiers:
                            self.assertIs(_selects_under(*_shell_pytest_selection(line)), True,
                                          f"{line} no longer selects a test")
                else:
                    executable.setdefault(sid, set()).add(ac)
        with tempfile.TemporaryDirectory() as scratch:
            reports = _run_all(executable, REPO, Path(scratch))
            for sid, acs in sorted(executable.items()):
                report = reports[sid]
                for ac in sorted(acs):
                    with self.subTest(criterion=f"{sid}::{ac}", kind="executed"):
                        failure = next((f for f in report.failures if f["ac"] == ac), None)
                        self.assertIsNone(failure, f"red when the release gate runs it: {failure}")
                        self.assertIn(ac, report.passed, "not executed, so not evidence")
        still_tolerated = sorted(set(MEASURED_RED) & _baseline_ids("red-criteria"))
        self.assertEqual(still_tolerated, [],
                         f"{BASELINE.name} still tolerates criteria this unit answered")

    def test_the_pooled_run_reads_each_red_criterion_red(self) -> None:
        """BG1183 AC1: `_run_all` keeps each story's verdicts its own and runs only the named
        criteria. Fails on a pool that hands one story's report to another, drops a story,
        reads a red criterion green, runs an unnamed criterion (US0001 AC3, US0003 AC2), or
        runs a held-back story before the pool has drained (US0003 AC1 then starts before
        US0002 writes its marker, 2 s in, and reads red)."""
        with tempfile.TemporaryDirectory() as d:
            root, scratch = Path(d) / "repo", Path(d) / "scratch"
            (root / "sdlc-studio" / "stories").mkdir(parents=True)
            scratch.mkdir()
            stories = {
                "US0001": ("shell true", "shell false", "shell false"),
                "US0002": ("shell false", "shell sleep 2 && touch two"),
                "US0003": ("shell test -f two && echo held-back", "shell false"),
            }
            for sid, lines in stories.items():
                body = "".join(f"- [ ] **AC{i}** criterion {i}\n  - **Verify:** {line}\n"
                               for i, line in enumerate(lines, 1))
                (root / "sdlc-studio" / "stories" / f"{sid}-x.md").write_text(
                    f"# {sid}: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n{body}",
                    encoding="utf-8")
            held = mock.patch.object(gate, "_names_serial_only",
                                     lambda lines, _root, _memo: any("held-back" in ln
                                                                     for ln in lines))
            with held:
                reports = _run_all({"US0001": {"AC1", "AC2"}, "US0002": {"AC1", "AC2"},
                                    "US0003": {"AC1"}}, root, scratch)
            got = {sid: (sorted(r.passed), sorted(f["ac"] for f in r.failures))
                   for sid, r in reports.items()}
            self.assertEqual({"US0001": (["AC1"], ["AC2"]), "US0002": (["AC2"], ["AC1"]),
                              "US0003": (["AC1"], [])}, got)

    def test_no_verify_line_writes_a_tracked_file(self) -> None:
        writers = []
        for path in sorted(STORIES.glob("US*.md")):
            if not gate._claims_completion(gate._story_status(path)):
                continue
            for block in verify_ac.criteria_blocks(path.read_text(encoding="utf-8")):
                writers += [f"{path.stem[:6]}::{block.ac_id}: {v}" for v in block.verifiers
                            if WRITES.search(v)]
        self.assertEqual(writers, [], "a Verify line on a Done story hands a shipped script a "
                                      "writing flag, so the release gate changes the tree it "
                                      "judges and record-green stamps a tree that differs from "
                                      "the commit")
        with tempfile.TemporaryDirectory() as d:
            clone, scratch = Path(d) / "clone", Path(d) / "scratch"
            scratch.mkdir()
            env = self._clean_clone(clone)
            sid, ac = AUDIT_CRITERION
            with mock.patch.dict(os.environ, env, clear=True):
                green = _run(_story(clone, sid), {ac}, clone, scratch)
                self.assertIn(ac, green.passed, f"the committed audit is stale: {green.failures}")
                self.assertEqual(self._porcelain(clone, env), "")
                # The control: a stale report must read RED and still leave the tree alone. A
                # line that rewrites the report before comparing reads green here, or dirties it.
                report = clone / AUDIT_REPORT
                report.write_text(report.read_text(encoding="utf-8") + "\nstale\n",
                                  encoding="utf-8")
                self._git(clone, env, "commit", "-qam", "stale the audit")
                red = _run(_story(clone, sid), {ac}, clone, scratch)
                self.assertIn(ac, [f["ac"] for f in red.failures],
                              "a stale committed audit read green")
                self.assertEqual(self._porcelain(clone, env), "",
                                 "the criterion wrote into the tree it was judging")

    @staticmethod
    def _git(root: Path, env: dict, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, text=True,
                              check=True, timeout=120).stdout

    def _clean_clone(self, clone: Path) -> dict:
        """This tree's tracked files as a fresh one-commit repository: a clean clone of the
        commit under test, including a change that is staged but not yet committed."""
        listing = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True,
                                 text=True, check=True, timeout=60).stdout
        for rel in filter(None, listing.split("\0")):
            src = REPO / rel
            if src.is_file():
                (clone / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, clone / rel)
        env = gitutil.git_env(PYTHONDONTWRITEBYTECODE="1")
        self._git(clone, env, "init", "-q")
        self._git(clone, env, "add", "-A")
        self._git(clone, env, "commit", "-qm", "clean clone")
        return env

    def _porcelain(self, root: Path, env: dict) -> str:
        return self._git(root, env, "status", "--porcelain")

    def test_us0162_ac1_judges_the_tracked_tree_not_a_lane_worktree(self) -> None:
        """A lane worktree under the ignored `.local/` holds template copies whose links do not
        resolve from there, so a walk of the working tree read the criterion red while any lane
        was open. The line still reads red on the same broken link once the index holds it."""
        [block] = [b for b in verify_ac.criteria_blocks(_story(REPO, "US0162").read_text("utf-8"))
                   if b.ac_id == "AC1"]
        kind, command = block.verifier.split(" ", 1)
        self.assertEqual(kind, "shell")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            skill = Path(".claude") / "skills" / "sdlc-studio"
            for name in ("check_links.py", "lint-style.sh", "style-allowlist.txt"):
                (root / "tools").mkdir(exist_ok=True)
                shutil.copy(REPO / "tools" / name, root / "tools" / name)
            shutil.copytree(REPO / skill / "scripts" / "lib", root / skill / "scripts" / "lib",
                            ignore=shutil.ignore_patterns("__pycache__"))
            (root / skill / "reference-retro.md").write_text("not-yet-captured\n", "utf-8")
            (root / ".gitignore").write_text("sdlc-studio/.local/\n__pycache__/\n", "utf-8")
            lane = root / "sdlc-studio" / ".local" / "worktrees" / "lane-x" / "page.md"
            lane.parent.mkdir(parents=True)
            lane.write_text("[gone](missing.md)\n", "utf-8")

            def run(*argv: str) -> subprocess.CompletedProcess:
                return subprocess.run(argv, cwd=root, env=gitutil.git_env(),
                                      capture_output=True, text=True, check=False)

            for argv in (("git", "init", "-q"), ("git", "add", "-A")):
                self.assertEqual(run(*argv).returncode, 0)
            clean = run("bash", "-c", command)
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            (root / "sdlc-studio" / "page.md").write_text("[gone](missing.md)\n", "utf-8")
            self.assertEqual(run("git", "add", "-A").returncode, 0)
            broken = run("bash", "-c", command)
            self.assertNotEqual(broken.returncode, 0)
            self.assertIn("sdlc-studio/page.md:1 -> missing.md", broken.stdout)


#: US0666 AC1's Verify line: a shell run of a 100-second rehearsal that this check executed nested.
US0666_LINE = ("shell SDLC_STUDIO_BOUNDARY_SUITE=1 python3 -m pytest -q "
               ".claude/skills/sdlc-studio/scripts/tests/test_gate.py "
               "-k the_rehearsal_lane_runs_at_the_push_and_release_boundaries")
#: A fixture module whose one test exists only when its environment asks for it, so a selection
#: of that test collected under any other environment selects nothing; and a module beside it.
_PROBE = ('import os\n\nif os.environ.get("SDLC_RV_PROBE") == "1":\n'
          '    def test_only_with_the_probe():\n        pass\n\n\ndef test_always():\n    pass\n')
_OTHER = "def test_only_in_the_other_module():\n    pass\n"
_PROBE_LINE = "shell python3 -m pytest -q tools/tests/test_probe.py -k only_with_the_probe"
_PROBE_ENV_LINE = _PROBE_LINE.replace("shell ", "shell SDLC_RV_PROBE=1 ", 1)


class ShellPytestVerifierTests(unittest.TestCase):
    """A `shell` Verify line that runs this suite's pytest over one module with a `-k` is checked
    to still select a test, under the line's own environment, and is not executed again."""

    def _fixture(self, root: Path) -> None:
        (root / "tools" / "tests").mkdir(parents=True)
        (root / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
        (root / "tools" / "tests" / "test_probe.py").write_text(_PROBE, encoding="utf-8")
        (root / "tools" / "tests" / "test_other.py").write_text(_OTHER, encoding="utf-8")

    def _story(self, root: Path, sid: str, criteria: tuple[str | tuple[str, ...], ...]) -> None:
        """A Done story whose criterion N carries the Nth entry's Verify line, or lines."""
        body = "".join(
            f"- [ ] **AC{i}** criterion {i}\n" + "".join(
                f"  - **Verify:** {line}\n" for line in ((lines,) if isinstance(lines, str)
                                                         else lines))
            for i, lines in enumerate(criteria, 1))
        folder = root / "sdlc-studio" / "stories"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{sid}-x.md").write_text(
            f"# {sid}: x\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n{body}",
            encoding="utf-8")

    def _measured(self, root: Path, ids: tuple[str, ...], executed: list) -> None:
        """The measured-red check over `ids` in `root`, recording what it hands `_run_all`."""
        def run_all(executable, _root, _scratch):
            executed.append({sid: set(acs) for sid, acs in executable.items()})
            return {sid: SimpleNamespace(failures=[], passed=sorted(acs))
                    for sid, acs in executable.items()}
        here = sys.modules[__name__]
        with mock.patch.object(here, "REPO", root), mock.patch.object(here, "MEASURED_RED", ids), \
                mock.patch.object(here, "_run_all", run_all):
            check = ReleaseVerifyTests("test_the_measured_red_criteria_pass_or_are_retired")
            check.test_the_measured_red_criteria_pass_or_are_retired()

    def test_us0666_ac1_is_read_as_a_selection_under_its_own_environment(self) -> None:
        [block] = [b for b in verify_ac.criteria_blocks(_story(REPO, "US0666").read_text("utf-8"))
                   if b.ac_id == "AC1"]
        self.assertEqual(block.verifiers, [US0666_LINE])
        selection = _shell_pytest_selection(US0666_LINE)
        self.assertEqual(selection, (
            {"SDLC_STUDIO_BOUNDARY_SUITE": "1"},
            "pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py "
            "-k the_rehearsal_lane_runs_at_the_push_and_release_boundaries"))
        self.assertIs(_selects_under(*selection), True)

    def test_the_environment_and_the_quiet_flag_are_optional(self) -> None:
        module = "tools/tests/test_lean_release_verify.py"
        self.assertEqual(_shell_pytest_selection(f"shell python3 -m pytest {module} -k pooled"),
                         ({}, f"pytest {module} -k pooled"))
        self.assertEqual(
            _shell_pytest_selection(f"shell A=1 B=two python3 -m pytest -q {module} "
                                    "-k 'pooled and not tracked'"),
            ({"A": "1", "B": "two"}, f"pytest {module} -k 'pooled and not tracked'"))
        # A word is split where the shell splits it, on whitespace, so a `:` stays in its value.
        self.assertEqual(
            _shell_pytest_selection(f"shell PYTHONPATH=tools:. python3 -m pytest {module} -k a"),
            ({"PYTHONPATH": "tools:."}, f"pytest {module} -k a"))

    def test_a_shell_line_of_any_other_shape_still_executes(self) -> None:
        module = "tools/tests/test_lean_release_verify.py"
        for line in (
                "shell true", "shell", "manual - checked by hand", f"pytest {module} -k pooled",
                f"shell python3 -m pytest -q {module}",
                f"shell python3 -m pytest -q {module} -k pooled && touch x",
                f"shell python3 -m pytest -q {module} -k pooled;true",
                f"shell python3 -m pytest -q {module} -k pooled 2>&1",
                f"shell python3 -m pytest -x {module} -k pooled",
                f"shell python3 -m pytest -q {module} {module} -k pooled",
                f"shell python3 -m pytest -q {module} -x pooled",
                f'shell python3 -m pytest -q {module} -k "$(echo pooled)"',
                f'shell python3 -m pytest -q {module} -k "`echo pooled`"',
                f"shell X=$HOME python3 -m pytest -q {module} -k pooled",
                f'shell python3 -m pytest -q {module} -k "pooled',
                f"shell python -m pytest -q {module} -k pooled",
                f"shell python3 -m unittest -q {module} -k pooled",
                "shell python3 -m pytest -q conftest.py -k pooled",
                "shell python3 -m pytest -q .claude/skills/sdlc-studio/scripts/verify_ac.py -k a",
                "shell python3 -m pytest -q tools/tests/test_no_such_module.py -k pooled",
                f"shell python3 -m pytest -q tools/tests/../tests/{Path(module).name} -k pooled"):
            with self.subTest(line=line):
                self.assertIsNone(_shell_pytest_selection(line))

    def test_the_selection_is_collected_under_the_lines_own_environment(self) -> None:
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(sys.modules[__name__], "REPO", Path(d)):
            self._fixture(Path(d))
            self.assertNotIn("SDLC_RV_PROBE", os.environ)
            # A node list cached under another environment, which must not answer for any line.
            key, stale = ("tools/tests/test_probe.py", d), ["tools/tests/test_probe.py::x"]
            with mock.patch.dict(verify_ac._COLLECT_CACHE, {key: stale}):
                for line, selects, pattern in ((_PROBE_LINE, False, "only_with_the_probe"),
                                               (_PROBE_ENV_LINE, True, "only_with_the_probe"),
                                               (_PROBE_LINE, False, "only_with_the_probe"),
                                               (_PROBE_LINE, False, "x")):
                    with self.subTest(line=line, k=pattern):
                        line = line.replace("only_with_the_probe", pattern)
                        self.assertIs(_selects_under(*_shell_pytest_selection(line)), selects)
                self.assertEqual(verify_ac._COLLECT_CACHE[key], stale)
            self.assertNotIn("SDLC_RV_PROBE", os.environ, "the line's environment outlived it")
            self.assertNotIn(key, verify_ac._COLLECT_CACHE)

    def test_a_selection_only_another_module_answers_is_not_taken_as_selecting(self) -> None:
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(sys.modules[__name__], "REPO", Path(d)):
            self._fixture(Path(d))
            line = _PROBE_LINE.replace("only_with_the_probe", "only_in_the_other_module")
            self.assertIs(_selects_under(*_shell_pytest_selection(line)), False)
            other = line.replace("test_probe.py", "test_other.py")
            self.assertIs(_selects_under(*_shell_pytest_selection(other)), True)

    def test_the_measured_check_selects_such_a_line_and_executes_any_other(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._fixture(root)
            chained = _PROBE_ENV_LINE.replace("-k only_with_the_probe", "-k always && true")
            self._story(root, "US9001", (_PROBE_ENV_LINE, chained, "shell true",
                                         (_PROBE_ENV_LINE, "shell true")))
            executed: list = []
            self._measured(root, ("US9001::AC1", "US9001::AC2", "US9001::AC3", "US9001::AC4"),
                           executed)
            self.assertEqual(executed, [{"US9001": {"AC2", "AC3", "AC4"}}])

    def test_a_shell_selection_that_selects_nothing_reads_red_and_is_not_executed(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._fixture(root)
            self._story(root, "US9002", (_PROBE_LINE,))
            executed: list = []
            with self.assertRaisesRegex(AssertionError, "no longer selects a test"):
                self._measured(root, ("US9002::AC1",), executed)
            self.assertEqual(executed, [])


if __name__ == "__main__":
    unittest.main()
