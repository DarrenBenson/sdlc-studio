"""The release verify lane runs only the criteria the files changed since the last green full
verify reach, always runs one whose own test file changed, and keeps "not in scope" apart from
"ran green". With no recorded green full verify it runs everything.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py
"""
from __future__ import annotations

import json
import os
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
    passing test, and `scripts/<name>.py` is the source it is named for."""
    (root / "tools" / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    (root / ".gitignore").write_text(".local/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    for i, name in enumerate(names, 1):
        (root / "scripts" / f"{name}.py").write_text("X = 1\n", encoding="utf-8")
        (root / "tools" / "tests" / f"test_{name}.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")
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
            "def test_ok():\n    assert False\n", encoding="utf-8")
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
            "pytest tools/tests/test_beta.py::test_ok", "pytest -q tools/tests/test_beta.py")
            + "\n### AC2: and the plain one\n\n"
              "- **Verify:** pytest tools/tests/test_beta.py::test_ok\n", encoding="utf-8")
        _git(root, "commit", "-q", "-am", "flagged run")
        gate.record_verify_base(str(root))
        (root / "scripts" / "alpha.py").write_text("X = 2\n", encoding="utf-8")
        _, ran = _lane(root)
        self.assertEqual(ran, ["US0001", "US0002"], "a flagged run names no file to scope by")
        self.assertIsNone(verify_ac.story_pytest_files(story))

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
        (root / "sdlc-studio" / ".config.yaml").write_text(
            f"gate:\n  full_verify_every: {value}\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "config")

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
        (root / "docs" / "notes.txt").write_text("n\n", encoding="utf-8")
        (root / "tools" / "tests" / "test_alpha.py").write_text(
            "from pathlib import Path\n\n\ndef test_ok():\n"
            "    assert Path('data/rules.txt').read_text().strip() == 'ok'\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "data")
        self.assertIsNotNone(gate.record_verify_base(str(root)))
        return root

    def test_a_data_file_a_test_reads_widens_the_scope_to_that_story(self) -> None:
        root = self._root()
        (root / "data" / "rules.txt").write_text("broken\n", encoding="utf-8")
        for committed in (False, True):
            if committed:
                _git(root, "commit", "-q", "-am", "edit the data")
            res, ran = _lane(root)
            self.assertEqual(ran, ["US0001"], f"committed={committed}")
            self.assertEqual(res["count"], 1, res["detail"])

    def test_a_file_no_test_names_is_still_out_of_scope(self) -> None:
        root = self._root()
        (root / "docs" / "notes.txt").write_text("changed\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual(ran, [], "positive control: the widening is by name, not for everything")
        self.assertEqual(res["count"], 0)

    def test_an_unreadable_test_file_cannot_be_ruled_out(self) -> None:
        self.assertTrue(gate._names_any(Path("/nonexistent/test_x.py"), ["rules.txt"]))
        self.assertFalse(gate._names_any(Path("/nonexistent/test_x.py"), []))

    def test_a_run_that_ran_nothing_is_recorded_as_changed_only(self) -> None:
        root = self._root()
        (root / "docs" / "notes.txt").write_text("changed\n", encoding="utf-8")
        res, ran = _lane(root)
        self.assertEqual((ran, res["count"], res["scope"]["run"]), ([], 0, 0))
        record = json.loads((root / gate.VERIFY_RUN_FILE).read_text(encoding="utf-8"))
        self.assertEqual((record["mode"], record["stories_run"]), ("changed-only", 0))

    def test_tag_check_refuses_a_changed_only_green_and_allows_a_full_one(self) -> None:
        cut = loader.load_script("release_cut")
        root = self._root()
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        with mock.patch.dict(os.environ, gitutil.git_env(), clear=True):
            (root / "docs" / "notes.txt").write_text("changed\n", encoding="utf-8")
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


if __name__ == "__main__":
    unittest.main()
