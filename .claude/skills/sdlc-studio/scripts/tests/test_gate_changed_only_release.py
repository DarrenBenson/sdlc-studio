"""The release verify lane runs only the criteria the files changed since the last green full
verify reach, always runs one whose own test file changed, and keeps "not in scope" apart from
"ran green". With no recorded green full verify it runs everything.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py
"""
from __future__ import annotations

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


def _fixture(root: Path, record: bool = True) -> None:
    """Three stories, one per module: each names `tools/tests/test_<name>.py`, which holds one
    passing test, and `scripts/<name>.py` is the source it is named for."""
    (root / "tools" / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / "sdlc-studio" / "stories").mkdir(parents=True)
    (root / ".gitignore").write_text(".local/\n__pycache__/\n.pytest_cache/\n", encoding="utf-8")
    for i, name in enumerate(NAMES, 1):
        (root / "scripts" / f"{name}.py").write_text("X = 1\n", encoding="utf-8")
        (root / "tools" / "tests" / f"test_{name}.py").write_text(
            "def test_ok():\n    assert True\n", encoding="utf-8")
        (root / "sdlc-studio" / "stories" / f"US000{i}-{name}.md").write_text(
            f"# US000{i}: {name}\n\n> **Status:** Done\n\n## Acceptance Criteria\n\n"
            f"### AC1: {name} works\n\n"
            f"- **Verify:** pytest tools/tests/test_{name}.py::test_ok\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "base")
    if record:
        assert gate.record_verify_base(str(root)) is not None


def _lane(root: Path) -> tuple[dict, list[str]]:
    """The lane's verdict and the stories it actually ran, by id."""
    ran: list[str] = []
    real = verify_ac.verify_story

    def spy(path, *a, **kw):
        ran.append(Path(path).name.split("-")[0])
        return real(path, *a, **kw)

    with mock.patch.object(verify_ac, "verify_story", spy), \
            mock.patch.dict(sys.modules, {"verify_ac": verify_ac}):
        return gate._verify_acs(str(root), batch=False, changed_only=True, record_base=True), sorted(ran)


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


if __name__ == "__main__":
    unittest.main()
