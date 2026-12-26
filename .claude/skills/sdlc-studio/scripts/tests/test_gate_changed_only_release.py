"""The release verify lane runs only the criteria the files changed since the last green full
verify reach, always runs one whose own test file changed, and keeps "not in scope" apart from
"ran green". With no recorded green full verify it runs everything.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py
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
import gitutil  # noqa: E402
import loader  # noqa: E402

gate = loader.load_script("gate")
verify_ac = loader.load_script("verify_ac")

NAMES = ("alpha", "beta", "gamma")


def _git(root: Path, *args: str) -> None:
    gitutil.git(list(args), cwd=root)


def _fixture(root: Path, record: bool = True, names: tuple = NAMES) -> None:
    """Three stories, one per module: each names `tools/tests/test_<name>.py`, which holds one
    passing test and imports the source it is named for, `scripts/<name>.py`."""
    (root / "tools" / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    (root / ".gitignore").write_text(".local/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    for i, name in enumerate(names, 1):
        (root / "scripts" / f"{name}.py").write_text("X = 1\n", encoding="utf-8")
        (root / "tools" / "tests" / f"test_{name}.py").write_text(
            f"import sys\n\nsys.path.insert(0, 'scripts')\nimport {name}\n\n\n"
            f"def test_ok():\n    assert {name}.X\n", encoding="utf-8")
        (root / "sdlc-studio" / "stories" / f"US{i:04d}-{name}.md").write_text(
            f"# US{i:04d}: {name}\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
            f"### AC1: {name} works\n\n"
            f"- **Verify:** pytest tools/tests/test_{name}.py::test_ok\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "base")
    if record:
        assert gate.record_verify_base(str(root)) is not None


def _lane(root: Path, **kwargs) -> tuple[dict, list[str]]:
    """The lane's verdict and the stories it actually ran, by id."""
    ran: list[str] = []
    real = verify_ac.verify_story

    def spy(path, *a, **kw):
        ran.append(Path(path).name.split("-")[0])
        return real(path, *a, **kw)

    with mock.patch.object(verify_ac, "verify_story", spy), \
            mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
        opts = {"batch": False, "changed_only": True, "record_base": True, **kwargs}
        return gate._verify_acs(str(root), **opts), sorted(ran)


class ChangedOnlyReleaseTests(unittest.TestCase):
    def _root(self, record: bool = True):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, record)
        return root

    def test_only_reached_criteria_run(self) -> None:
        root = self._root()
        (root / "scripts" / "alpha.py").write_text("X = 2\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0001"], "only the story the changed file reaches runs")
        self.assertEqual(res["count"], 0, res["detail"])
        self.assertEqual(res["scope"]["mode"], "changed-only")
        self.assertEqual(res["scope"]["run"], 1)

    def test_a_changed_test_file_always_runs(self) -> None:
        root = self._root()
        (root / "tools" / "tests" / "test_beta.py").write_text(
            "def test_ok():\n    assert 1 == 1\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0002"], "the test file changed, its source did not")
        self.assertEqual(res["count"], 0, res["detail"])

    def test_not_in_scope_is_never_counted_as_ran_green(self) -> None:
        root = self._root()
        (root / "scripts" / "gamma.py").write_text("X = 3\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0003"])
        self.assertIn("1/1 executable AC(s) green", res["detail"],
                      "the green figure counts what ran, not the corpus")
        self.assertNotIn("3/3", res["detail"])
        self.assertIn("2 AC(s) in 2 story/stories NOT IN SCOPE, not run and not counted as green",
                      res["detail"])
        self.assertEqual(res["scope"]["not_in_scope"], 2)
        # a red criterion that is in scope still blocks, beside the not-in-scope clause
        (root / "tools" / "tests" / "test_gamma.py").write_text(
            "import sys\n\nsys.path.insert(0, 'scripts')\nimport gamma\n\n\n"
            "def test_ok():\n    assert not gamma.X\n", encoding="utf-8")
        res, _ = _lane(root)
        self.assertEqual(res["count"], 1, res["detail"])
        self.assertIn("NOT IN SCOPE", res["detail"])

    def test_no_base_means_a_full_run(self) -> None:
        root = self._root(record=False)
        (root / "scripts" / "alpha.py").write_text("X = 2\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0001", "US0002", "US0003"])
        self.assertEqual(res["scope"]["mode"], "full")
        self.assertEqual(res["scope"]["not_in_scope"], 0)
        self.assertNotIn("NOT IN SCOPE", res["detail"])
        # the scope itself, asked directly: no base is a full scope, not an empty one
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
        scope = gate.verify_scope(str(root), stories)
        self.assertEqual((scope["mode"], len(scope["run"]), scope["not_in_scope"]),
                         ("full", 3, []))
        # a base the repository does not know is no base: the probe cannot answer, all run
        (root / ".local").mkdir(exist_ok=True)
        (root / "sdlc-studio" / ".local").mkdir(parents=True, exist_ok=True)
        (root / gate.VERIFY_BASE_FILE).write_text('{"commit": "deadbeef0"}', encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(len(ran), 3)
        self.assertEqual(res["scope"]["mode"], "full")

    def test_a_criterion_whose_reach_is_unknown_always_runs(self) -> None:
        root = self._root()
        story = root / "sdlc-studio" / "stories" / "US0002-beta.md"
        story.write_text(story.read_text(encoding="utf-8").replace(
            "pytest tools/tests/test_beta.py::test_ok",
            "pytest -p no:cacheprovider tools/tests/test_beta.py")
            + "\n### AC2: and the plain one\n\n"
              "- **Verify:** pytest tools/tests/test_beta.py::test_ok\n", encoding="utf-8")
        _git(root, "commit", "-q", "-am", "flagged run")
        gate.record_verify_base(str(root))
        (root / "scripts" / "alpha.py").write_text("X = 2\n", encoding="utf-8")
        _, ran = _lane(root)
        self.assertEqual(ran, ["US0001", "US0002"], "a plugin option changes what loads")

    def test_a_changed_story_file_always_runs(self) -> None:
        root = self._root()
        story = root / "sdlc-studio" / "stories" / "US0003-gamma.md"
        story.write_text(story.read_text(encoding="utf-8") + "\nedited\n", encoding="utf-8")
        _, ran = _lane(root)
        self.assertEqual(ran, ["US0003"], "its own criteria may have changed")

    def test_a_full_green_run_records_the_base_and_a_dirty_tree_does_not(self) -> None:
        root = self._root(record=False)
        self.assertIsNone(gate.read_verify_base(str(root)))
        (root / "scripts" / "alpha.py").write_text("X = 2\n", encoding="utf-8")
        gate._verify_acs(str(root), record_base=True)
        self.assertIsNone(gate.read_verify_base(str(root)), "dirty tree: nothing recorded")
        _git(root, "commit", "-q", "-am", "edit")
        gate._verify_acs(str(root), record_base=True)
        base = gate.read_verify_base(str(root))
        self.assertIsNotNone(base)
        # a changed-only green does not move the base: only a full run earns it
        (root / "scripts" / "beta.py").write_text("X = 2\n", encoding="utf-8")
        _git(root, "commit", "-q", "-am", "edit again")
        _lane(root)
        self.assertEqual(gate.read_verify_base(str(root)), base)


TEN = tuple(f"mod{i}" for i in range(10))


class ReleaseModeReportTests(unittest.TestCase):
    def _root(self, names: tuple = TEN, record: bool = True) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, record, names)
        return root

    def _config(self, root: Path, value: str) -> None:
        """The setting, committed under a new base, and one source file changed after it."""
        (root / "sdlc-studio" / ".config.yaml").write_text(
            f"gate:\n  full_verify_every: {value}\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "config")
        gate.record_verify_base(str(root))
        (root / "scripts" / "mod0.py").write_text(f"X = {value!r}\n", encoding="utf-8")

    def _record_at(self, root: Path, days_ago: int, since_full: int = 0) -> None:
        import json
        from datetime import datetime, timedelta, timezone
        path = root / gate.VERIFY_BASE_FILE
        data = json.loads(path.read_text(encoding="utf-8"))
        then = datetime.now(timezone.utc) - timedelta(days=days_ago)
        data.update(recorded_at=then.strftime("%Y-%m-%dT%H:%M:%SZ"), since_full=since_full)
        path.write_text(json.dumps(data), encoding="utf-8")

    def test_report_names_mode_base_and_count_not_run(self) -> None:
        root = self._root()
        base = gate.read_verify_base(str(root))
        for name in TEN[:3]:
            (root / "scripts" / f"{name}.py").write_text("X = 2\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(len(ran), 3)
        self.assertIn(f"VERIFY MODE: changed-only, base {base[:9]}, 7 AC(s) not run", res["detail"])
        self.assertNotIn("VERIFY MODE: full", res["detail"])
        self.assertEqual(res["scope"]["not_in_scope_acs"], 7)

    def test_full_flag_runs_every_criterion(self) -> None:
        root = self._root()
        (root / "scripts" / "mod0.py").write_text("X = 2\n", encoding="utf-8")
        res, ran = _lane(root, full=True)
        self.assertEqual(len(ran), 10)
        self.assertEqual(res["scope"]["mode"], "full")
        self.assertIn("VERIFY MODE: full (--full), 0 AC(s) not run", res["detail"])
        self.assertNotIn("NOT IN SCOPE", res["detail"])
        # the flag is wired from the command line through the gate to the lane
        self.assertTrue(gate.build_parser().parse_args(["--release", "--full"]).full)
        seen: dict = {}
        ok = lambda *a, **kw: {"count": 0, "detail": "", "blocking": True}  # noqa: E731
        with mock.patch.object(gate, "_verify_acs", lambda r, **kw: seen.update(kw) or ok()), \
                mock.patch.object(gate, "_review_legs", ok), \
                mock.patch.object(gate, "_versions_strict", ok), \
                mock.patch.object(gate, "_changelog_fragments", ok):
            gate.run_gate(str(root), release=True, full=True, checks={},
                          only=["verify", "review-legs", "versions", "changelog-fragments"])
        self.assertIs(seen.get("full"), True)
        helptext = " ".join(gate.build_parser().format_help().split())
        self.assertNotIn("EXECUTE every story's Verify", helptext)
        self.assertIn("changed-only", helptext)

    def test_schedule_forces_a_full_run_when_due(self) -> None:
        root = self._root()
        self._config(root, "weekly")
        gate.record_verify_base(str(root))
        (root / "scripts" / "mod0.py").write_text("X = 2\n", encoding="utf-8")
        self._record_at(root, days_ago=1)
        res, ran = _lane(root)
        self.assertEqual((res["scope"]["mode"], len(ran)), ("changed-only", 1))
        self._record_at(root, days_ago=8)
        res, ran = _lane(root)
        self.assertEqual((res["scope"]["mode"], len(ran)), ("full", 10))
        self.assertIn("scheduled", res["detail"])
        # every N releases: the Nth run since the last full one runs the whole corpus
        self._config(root, "3")
        self._record_at(root, days_ago=0, since_full=0)
        modes = [_lane(root)[0]["scope"]["mode"] for _ in range(3)]
        self.assertEqual(modes, ["changed-only", "changed-only", "full"])

    def test_an_unrecognised_schedule_is_named_and_falls_back_to_weekly(self) -> None:
        """BG2110 AC2. Mutants: the unrecognised value read as `never` (a week-old record then
        runs changed-only); the report not naming the bad value; a whole number below 1 read as
        recognised; a recognised value (`weekly`, `3`, `never`) reported as bad."""
        root = self._root()
        gate.record_verify_base(str(root))
        (root / "scripts" / "mod0.py").write_text("X = 2\n", encoding="utf-8")
        for bad in ("fortnightly", "0", "-2", "2.5"):
            with self.subTest(bad=bad):
                self._config(root, bad)
                self.assertEqual(("weekly", bad), gate.full_verify_setting(str(root)))
                self._record_at(root, days_ago=8)
                res, ran = _lane(root)
                self.assertEqual(("full", 10), (res["scope"]["mode"], len(ran)))
                self.assertIn(f"gate.full_verify_every '{bad}' is not recognised", res["detail"])
                self._record_at(root, days_ago=1)
                res, ran = _lane(root)
                self.assertEqual("changed-only", res["scope"]["mode"])
                self.assertIn(f"gate.full_verify_every '{bad}' is not recognised", res["detail"])
        for good in ("weekly", "3", "never", "off"):
            with self.subTest(good=good):
                self._config(root, good)
                self.assertIsNone(gate.full_verify_setting(str(root))[1])
                self._record_at(root, days_ago=1)
                self.assertNotIn("is not recognised", _lane(root)[0]["detail"])
        self._config(root, "never")
        self._record_at(root, days_ago=30)
        self.assertEqual("changed-only", _lane(root)[0]["scope"]["mode"])

    def test_changed_only_green_does_not_advance_the_full_base(self) -> None:
        root = self._root()
        base = gate.read_verify_base(str(root))
        path = root / gate.VERIFY_BASE_FILE
        import json
        self._record_at(root, days_ago=1)
        stamp = json.loads(path.read_text(encoding="utf-8"))["recorded_at"]
        (root / "scripts" / "mod1.py").write_text("X = 2\n", encoding="utf-8")
        _git(root, "commit", "-q", "-am", "edit")
        res, ran = _lane(root)
        self.assertEqual((res["count"], res["scope"]["mode"]), (0, "changed-only"))
        self.assertEqual(gate.read_verify_base(str(root)), base)
        self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["recorded_at"], stamp)
        # only a full green run moves it
        _lane(root, full=True)
        self.assertNotEqual(gate.read_verify_base(str(root)), base)


class ChangedOnlySafetyTests(unittest.TestCase):
    """A change the scope cannot place widens it, and a changed-only pass is never a full green."""

    def _root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        _fixture(root, record=False)
        # alpha's test reads a data file, which no import links to it
        (root / "data").mkdir()
        (root / "data" / "rules.txt").write_text("ok\n", encoding="utf-8")
        (root / "docs").mkdir()
        (root / "docs" / "notes.md").write_text("n\n", encoding="utf-8")
        (root / "tools" / "tests" / "test_alpha.py").write_text(
            "from pathlib import Path\n\n\ndef test_ok():\n"
            "    assert Path('data/rules.txt').read_text().strip() == 'ok'\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "data")
        self.assertIsNotNone(gate.record_verify_base(str(root)))
        return root

    def test_a_changed_data_file_runs_every_story(self) -> None:
        root = self._root()
        (root / "data" / "rules.txt").write_text("broken\n", encoding="utf-8")
        for committed in (False, True):
            if committed:
                _git(root, "commit", "-q", "-am", "edit the data")
            res, ran = _lane(root)
            self.assertEqual(ran, ["US0001", "US0002", "US0003"], f"committed={committed}")
            self.assertEqual(res["count"], 1, res["detail"])
            self.assertIn("3 story/stories ran because a change reaches them by more than an import, "
                          "most often: data/rules.txt changed, which is neither source nor "
                          "documentation", res["detail"])

    def test_a_document_no_test_names_is_still_out_of_scope(self) -> None:
        root = self._root()
        (root / "docs" / "notes.md").write_text("changed\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, [], "positive control: the widening is by kind, not for everything")
        self.assertEqual(res["count"], 0)
        self.assertIn("0 criteria ran: no file changed since the last green full verify reaches 3 "
                      "story/stories [", res["detail"])

    def test_an_unreadable_test_file_cannot_be_ruled_out(self) -> None:
        root = self._root()
        (root / "tools" / "tests" / "test_beta.py").write_bytes(b"\xff\xfe\x00")
        _git(root, "commit", "-q", "-am", "unreadable")
        self.assertIsNotNone(gate.record_verify_base(str(root)))
        (root / "docs" / "notes.md").write_text("changed\n", encoding="utf-8")
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
        scope = gate.verify_scope(str(root), stories)
        self.assertEqual([p.name[:6] for p in scope["run"]], ["US0002"])
        self.assertEqual(scope["why"], " 1 story/stories ran because their reach is not known, "
                                       "most often: a file that cannot be read.")

    def test_a_run_that_ran_nothing_is_recorded_as_changed_only(self) -> None:
        root = self._root()
        (root / "docs" / "notes.md").write_text("changed\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual((ran, res["count"], res["scope"]["run"]), ([], 0, 0))
        record = json.loads((root / gate.VERIFY_RUN_FILE).read_text(encoding="utf-8"))
        self.assertEqual((record["mode"], record["stories_run"]), ("changed-only", 0))

    def test_tag_check_refuses_a_changed_only_green_and_allows_a_full_one(self) -> None:
        cut = loader.load_script("release_cut")
        root = self._root()
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        with mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            (root / "docs" / "notes.md").write_text("changed\n", encoding="utf-8")
            _lane(root)
            _git(root, "commit", "-q", "-am", "notes")
            sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
            _lane(root)                                   # changed-only, on the commit to tag
            cut.record_green(root, sha)
            self.assertEqual(cut.green_stamp(root)["verify_mode"], "changed-only")
            allowed, reason = cut.tag_check(root, sha)
            self.assertFalse(allowed)
            self.assertIn("CHANGED-ONLY", reason)
            res, _ = _lane(root, full=True)               # the full run on the same commit
            self.assertEqual(res["scope"]["mode"], "full")
            cut.record_green(root, sha)
            self.assertEqual(cut.green_stamp(root)["verify_mode"], "full")
            allowed, reason = cut.tag_check(root, sha)
            self.assertTrue(allowed, reason)

    def test_a_stamp_with_no_mode_is_refused_only_where_the_verify_is_scoped(self) -> None:
        cut = loader.load_script("release_cut")
        root = self._root()
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        with mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            _lane(root)                                   # a run recorded on the earlier commit
            _git(root, "commit", "-q", "--allow-empty", "-m", "later")
            sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
            cut.record_green(root, sha)                   # no verify run was recorded on this one
            self.assertNotIn("verify_mode", cut.green_stamp(root))
            allowed, reason = cut.tag_check(root, sha)
            self.assertFalse(allowed)
            self.assertIn("records no verify mode", reason)
            (root / gate.VERIFY_BASE_FILE).unlink()       # a checkout that never scoped
            allowed, reason = cut.tag_check(root, sha)
            self.assertTrue(allowed, reason)

    def test_the_run_record_has_one_path_in_both_scripts(self) -> None:
        cut = loader.load_script("release_cut")
        self.assertEqual(cut.VERIFY_RUN_REL, gate.VERIFY_RUN_FILE)
        self.assertEqual(cut.VERIFY_BASE_REL, gate.VERIFY_BASE_FILE)


SRC = {"src/app/__init__.py": "", "src/app/core.py": "X = 1\n",
       "src/app/front.py": "from app.core import X\n", "src/app/other.py": "Y = 1\n"}


def _test(module: str) -> str:
    return (f"import sys\nfrom pathlib import Path\n\n"
            f"sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))\n"
            f"from app import {module}\n\n\ndef test_ok():\n    assert {module}\n")


class _Project(unittest.TestCase):
    def project(self, files: dict, lines: list[str], install: bool = False) -> Path:
        """A committed project holding `files`, one Done story per Verify line, with HEAD
        recorded as the last green full verify."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        files = {".gitignore": ".local/\n__pycache__/\n.pytest_cache/\n", **files}
        for i, line in enumerate(lines, 1):
            files[f"sdlc-studio/stories/US{i:04d}-s.md"] = (
                f"# US{i:04d}: s\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
                f"### AC1: works\n\n- **Verify:** {line}\n")
        if install:
            scripts = ".claude/skills/sdlc-studio/scripts"
            files[f"{scripts}/gate.py"] = "X = 1\n"
            files[f"{scripts}/tests/test_gate.py"] = "def test_ok():\n    assert True\n"
        for rel, body in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(body, encoding="utf-8")
        _git(root, "init", "-q", "-b", "main")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "base")
        self.assertIsNotNone(gate.record_verify_base(str(root)))
        return root

    def scope(self, root: Path, path: str | None, body: str = "Z = 2\n") -> list[str]:
        """The stories in scope after `path` alone changes (None: nothing does)."""
        _git(root, "checkout", "-q", ".")
        if path:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(body, encoding="utf-8")
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
        ran = [p.name[:6] for p in gate.verify_scope(str(root), stories)["run"]]
        _git(root, "clean", "-qfd", "-e", "sdlc-studio/.local")
        return ran


class ProjectLayoutTests(_Project):
    def test_a_projects_own_test_folder_scopes_like_tools_tests(self) -> None:
        for folder in ("tests", "tools/tests"):
            with self.subTest(folder=folder):
                up = "[1]" if folder == "tests" else "[2]"
                files = {**SRC, **{f"{folder}/test_{m}.py": _test(m).replace("[1]", up)
                                   for m in ("front", "other")}}
                root = self.project(files, [f"pytest {folder}/test_front.py::test_ok",
                                            f"pytest {folder}/test_other.py::test_ok"])
                self.assertEqual(self.scope(root, "src/app/front.py"), ["US0001"])
                self.assertEqual(self.scope(root, "src/app/core.py"), ["US0001"])
                self.assertEqual(self.scope(root, "src/app/other.py"), ["US0002"])
                self.assertEqual(self.scope(root, "docs/n.md"), [])

    def test_an_installed_skills_tests_are_not_the_projects_suites(self) -> None:
        root = self.project({**SRC, "tests/test_front.py": _test("front"),
                             "tests/test_other.py": _test("other")},
                            ["pytest tests/test_front.py::test_ok",
                             "pytest tests/test_other.py::test_ok"], install=True)
        (root / "src/app/front.py").write_text("from app.core import X  # edited\n",
                                               encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0001"], res["detail"])
        self.assertEqual((res["count"], res["scope"]["mode"]), (0, "changed-only"), res["detail"])

    def test_a_vitest_jest_or_flagged_pytest_story_is_scoped_by_its_imports(self) -> None:
        files = {**SRC, "tests/test_front.py": _test("front"),
                 "package.json": '{"devDependencies": {"vitest": "^3.0.0"}}',
                 "src/add.ts": "export const add = 1\n",
                 "src/double.ts": "import { add } from './add'\n",
                 "web/double.test.ts": "import '../src/double'\n",
                 "web/plain.test.js": "test('x', () => {})\n"}
        root = self.project(files, ['vitest web/double.test.ts -t "x"',
                                    'jest web/plain.test.js -t "x"',
                                    "pytest -q tests/test_front.py"])
        self.assertEqual(self.scope(root, "src/add.ts"), ["US0001"])
        self.assertEqual(self.scope(root, "src/double.ts"), ["US0001"])
        self.assertEqual(self.scope(root, "web/plain.test.js", "//\n"), ["US0002"])
        self.assertEqual(self.scope(root, "src/app/core.py"), ["US0003"])
        self.assertEqual(self.scope(root, "docs/n.md"), [])

    def test_a_run_that_left_nothing_out_is_recorded_as_full(self) -> None:
        cut = loader.load_script("release_cut")
        root = self.project({**SRC, "tests/test_front.py": _test("front")},
                            ["pytest tests/test_front.py::test_ok"])
        (root / "src/app/core.py").write_text("X = 3\n", encoding="utf-8")
        with mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            _git(root, "commit", "-q", "-am", "core")
            sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
            res, ran = _lane(root)
            self.assertEqual(ran, ["US0001"])
            self.assertEqual(res["scope"]["mode"], "full", res["detail"])
            self.assertIn("VERIFY MODE: full", res["detail"])
            self.assertNotIn("changed-only", res["detail"])
            self.assertEqual(gate.read_verify_base(str(root)), sha, "its green is the base")
            cut.record_green(root, sha)
            allowed, reason = cut.tag_check(root, sha)
            self.assertTrue(allowed, reason)

    def test_the_verdict_says_how_many_ran_for_unknown_reach(self) -> None:
        root = self.project({**SRC, "tests/test_front.py": _test("front")},
                            ["pytest tests/test_front.py::test_ok", "shell true",
                             "shell true && true"])
        (root / "docs.md").write_text("x\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, ["US0002", "US0003"])
        self.assertIn("2 story/stories ran because their reach is not known, most often: a "
                      "Verify line that names no test file", res["detail"])

    def test_a_renamed_module_still_reaches_its_importer(self) -> None:
        root = self.project({**SRC, "tests/test_front.py": _test("front"),
                             "tests/test_other.py": _test("other"),
                             "src/app/spare.py": "from app import base\n"},
                            ["pytest tests/test_front.py::test_ok",
                             "pytest tests/test_other.py::test_ok"])
        _git(root, "mv", "src/app/core.py", "src/app/base.py")
        self.assertIn("src/app/core.py", gate.changed_paths(str(root)))
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
        self.assertEqual([p.name[:6] for p in gate.verify_scope(str(root), stories)["run"]],
                         ["US0001"])


class LaneRuleTests(_Project):
    def test_each_rule_of_the_lane_is_pinned(self) -> None:
        files = {**SRC, "tests/test_front.py": _test("front"),
                 "tests/test_other.py": _test("other")}
        lines = ["pytest tests/test_front.py::test_ok", "pytest tests/test_other.py::test_ok"]
        root = self.project(files, lines)
        base = gate.read_verify_base(str(root))
        stories = sorted((root / "sdlc-studio" / "stories").glob("US*.md"))
        story = stories[1]
        green = story.read_text(encoding="utf-8")
        with self.subTest("a red full run never becomes the base"):
            story.write_text(green.replace(lines[1], "shell false"), encoding="utf-8")
            _git(root, "commit", "-q", "-am", "red")
            res, _ = _lane(root, full=True)
            self.assertEqual(res["count"], 1, res["detail"])
            self.assertEqual(gate.read_verify_base(str(root)), base)
        with self.subTest("an unbuilt full run never becomes the base"):
            story.write_text(green.replace(lines[1], "shell false").replace("Done", "Ready"),
                             encoding="utf-8")
            _git(root, "commit", "-q", "-am", "unbuilt")
            res, _ = _lane(root, full=True)
            self.assertEqual((res["count"], res.get("unbuilt")), (0, 1), res["detail"])
            self.assertEqual(gate.read_verify_base(str(root)), base)
        story.write_text(green, encoding="utf-8")
        _git(root, "commit", "-q", "-am", "green")
        self.assertIsNotNone(gate.record_verify_base(str(root)))
        with self.subTest("a test file that cannot be placed keeps its story"):
            story.write_text(green.replace("tests/test_other.py", "tests/test_gone.py"),
                             encoding="utf-8")
            _git(root, "commit", "-q", "-am", "gone")
            self.assertIsNotNone(gate.record_verify_base(str(root)))
            self.assertEqual(self.scope(root, "docs/n.md"), ["US0002"])
            story.write_text(green, encoding="utf-8")
            _git(root, "commit", "-q", "-am", "back")
            self.assertIsNotNone(gate.record_verify_base(str(root)))
            self.assertEqual(self.scope(root, "docs/n.md"), [], "positive control")
        with self.subTest("an unanswerable selection forces a full run"):
            no = {"resolved": False, "total": 1, "selectors": [], "reason": "nothing is known"}
            with mock.patch.object(gate, "select_tests", lambda *a: no):
                self.assertEqual(self.scope(root, "docs/n.md"), ["US0001", "US0002"])
            with mock.patch.object(gate, "changed_paths", lambda *a: None):
                self.assertEqual(self.scope(root, "docs/n.md"), ["US0001", "US0002"])
            with mock.patch("lib.story_reach.Project.files", None):
                self.assertEqual(self.scope(root, "docs/n.md"), ["US0001", "US0002"])
        with self.subTest("CI reuse needs every test file covered"):
            story.write_text(green + f"- **Verify:** {lines[0]}\n", encoding="utf-8")
            (root / "sdlc-studio" / ".config.yaml").write_text(
                "gate:\n  ci_reuse:\n    enabled: true\n    jobs:\n"
                "      unit: [tests/test_other.py]\n", encoding="utf-8")
            _git(root, "add", "-A")
            _git(root, "commit", "-q", "-m", "two files")
            tree = gitutil.git(["rev-parse", "HEAD^{tree}"], root, text=True).stdout.strip()
            run = {"id": "1", "commit": "c", "tree": tree, "conclusion": "success",
                   "jobs": [{"name": "unit", "conclusion": "success"}]}
            with mock.patch.object(gate, "_ci_runs", lambda _r: [run]):
                to_run, refs = gate.ci_reuse_split(str(root), stories)
            self.assertEqual(([p.name[:6] for p in to_run], refs), (["US0001", "US0002"], []))


SKILL = Path(__file__).resolve().parents[2]
REPO = SKILL.parents[2]
#: A block that sends the reader to a tag, or says what the gate's verify covers.
_PRE_TAG = re.compile(r"(?i)pre-tag|one command|only command|clear to tag|release tag|"
                      r"(?:before|do not|cut) (?:a |every |any |the )?(?:release )?(?:is )?tag|"
                      r"every (?:story's|story) `Verify:|executing")
#: The gate's own `--release`; `archive.py`, `known_issues.py` and `remote-gate.sh` have others.
_GATE_RELEASE = re.compile(r"`--release\b|gate(?:\.py\"?)?(?: --root \S+)? --release\b")


def _blocks(text: str) -> list[str]:
    """A page as the units a reader takes in one go: each fenced line, table row and heading on
    its own, each list item or paragraph joined to one line. The revision history is left out:
    it records what was true at each date."""
    out: list[str] = []
    fenced = open_block = False
    for line in text.split("\n## Revision History", 1)[0].splitlines():
        if line.lstrip().startswith("```"):
            fenced, open_block = not fenced, False
        elif fenced or line.startswith(("|", "#")):
            out.append(line)
            open_block = False
        elif not line.strip():
            open_block = False
        elif open_block and not re.match(r"\s*(?:[-*]|\d+\.)\s", line):
            out[-1] += " " + line.strip()
        else:
            out.append(line.strip())
            open_block = True
    return out


def _bare_pre_tag(text: str) -> list[str]:
    """The blocks naming the gate's `--release` before a tag without giving `--release --full`."""
    return [b for b in _blocks(text) if _GATE_RELEASE.search(b) and _PRE_TAG.search(b)
            and "--release --full" not in b]


class PreTagPagesTests(unittest.TestCase):
    """`gate.py --release` leaves criteria out by default, so a page that sends a reader to a tag
    names `--release --full`."""

    #: The pages that name the pre-tag gate, each of which must give the full form.
    NAMING = ("SKILL.md", "help/gate.md", "help/arguments.md", "reference-doctrine.md",
              "reference-scripts.md", "reference-scripts-verify.md", "reference-config.md",
              "templates/workflows/release-gate.md")

    def test_every_page_gives_the_full_form_before_a_tag(self) -> None:
        pages = sorted(SKILL.rglob("*.md"))
        pages = [p for p in pages if "tests" not in p.relative_to(SKILL).parts]
        self.assertGreater(len(pages), 100, "the shipped pages were not read")
        # The skill's own repository holds more pages; an installed skill has none of them.
        pages += [p for p in (REPO / "AGENTS.md", REPO / "README.md", REPO / "sdlc-studio/trd.md",
                              REPO / "sdlc-studio/tsd.md", *sorted((REPO / "docs").glob("*.md")))
                  if p.is_file() and not p.name.startswith("release-notes-")]
        for page in pages:
            with self.subTest(page=page.name):
                self.assertEqual(_bare_pre_tag(page.read_text(encoding="utf-8")), [])
        for name in self.NAMING:
            with self.subTest(page=name):
                self.assertIn("--release --full", (SKILL / name).read_text(encoding="utf-8"))

    def test_the_reader_finds_each_shape_the_pages_held(self) -> None:
        """The scan above passes on a page it cannot read, so each old form must be caught."""
        for old in ("| Gate a release tag (one exit code) | `scripts/gate.py --release` |",
                    "| \"Are we clear to tag?\" | `/sdlc-studio gate --release` |",
                    "## `--release`: the one command before a tag",
                    "```bash\npython3 \"$X/scripts/gate.py\" --root . --release || exit 1   "
                    "# do not tag on a red exit\n```",
                    "5. **One command before every release\n   tag: `scripts/gate.py --release`.**",
                    "- `gate.py --release` passes before a release is tagged.",
                    "- Honest: `gate.py --release` EXECUTES every story's `Verify:`\n  expression."):
            with self.subTest(old=old):
                self.assertEqual(len(_bare_pre_tag(old)), 1)
                self.assertEqual(_bare_pre_tag(old.replace("--release", "--release --full")), [])
        self.assertEqual(_bare_pre_tag("`gate.py --release` fails on a missing leg."), [])

    def test_the_gate_page_states_the_default(self) -> None:
        text = (SKILL / "help" / "gate.md").read_text(encoding="utf-8")
        section = " ".join(text.split("\n## `--release --full`", 1)[1].split("\n## ", 1)[0].split())
        for claim in ("Without `--full` the lane is **changed-only**",
                      "the rest are left out: counted as not in scope, not run and never as green",
                      "`release_cut.py tag-check` refuses a changed-only green",
                      "**It writes no tracked file.**",
                      "`gate.solo_retry_timeout_factor`", "`gate.ci_reuse`"):
            with self.subTest(claim=claim):
                self.assertIn(claim, section)
        self.assertNotIn("writes nothing.", section)
        # Each record the lane writes is named, read from the paths the gate itself uses.
        for path in (gate.VERIFY_BASE_FILE, gate.VERIFY_RUN_FILE, gate.FLAKE_HISTORY_FILE):
            with self.subTest(path=path):
                self.assertTrue(path.startswith("sdlc-studio/.local/"))
                self.assertIn(f"`{Path(path).name}`", section)
        self.assertIn("`sdlc-studio/.local/`", section)


if __name__ == "__main__":
    unittest.main()
