"""Sign re-derives a page from the close commit with the machine state the close read.

`sprint._tree_of` checks the close commit out in a scratch worktree. A worktree carries no
ignored files, so `sdlc-studio/.local` (the goal review, the run state) was absent there and a
page the close filed correctly re-derived differently, which refused the seal.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import importlib
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gitutil  # noqa: E402 - the confined git helper
import sprint  # noqa: E402

GOAL = b'{"goal": "the sweep", "rounds": []}\n'


class _CloseFixture(unittest.TestCase):
    """A repository whose close commit is HEAD, with an ignored `.local` beside it."""

    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="sign-local-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        (self.root / "sdlc-studio" / ".gitignore").write_text(".local/\n", encoding="utf-8")
        (self.root / "sdlc-studio" / "plan.md").write_text("# plan\n", encoding="utf-8")
        (self.root / "leak_probe_bg1949.py").write_text("WHERE = 'committed'\n", encoding="utf-8")
        self.local = self.root / "sdlc-studio" / ".local"
        (self.local / "goal-review.json").write_bytes(GOAL)
        (self.local / "lane").mkdir()
        (self.local / "lane" / "bulky.patch").write_text("x", encoding="utf-8")
        for cmd in (["init", "-q", "."], ["add", "-A"],
                    ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                     "commit", "-qm", "the close"]):
            gitutil.git(cmd, self.root, check=False)
        self.commit = gitutil.git(["rev-parse", "HEAD"], self.root, text=True).stdout.strip()


class SignRederiveLocalStateTests(_CloseFixture):

    def test_ac1_the_scratch_tree_reads_the_local_state_the_close_read(self) -> None:
        """AC1. MUTANT: _tree_of yielding the bare worktree reads no goal review."""
        with sprint._tree_of(self.root, self.commit) as tree:
            self.assertNotEqual(Path(tree).resolve(), self.root.resolve())
            got = Path(tree) / "sdlc-studio" / ".local" / "goal-review.json"
            self.assertTrue(got.is_file(), "the scratch tree has no .local goal review")
            self.assertEqual(GOAL, got.read_bytes())
            self.assertEqual(GOAL, (Path(tree) / sprint.GOAL_REVIEW_REL).read_bytes())
            # Lane worktrees are not inputs to the page, and are the bulk of `.local`.
            self.assertFalse((Path(tree) / "sdlc-studio" / ".local" / "lane").exists())

    def test_ac2_the_scratch_copy_leaves_the_root_local_untouched(self) -> None:
        """AC2. MUTANT: linking .local instead of copying it lets the re-derivation write
        through to the root."""
        with sprint._tree_of(self.root, self.commit) as tree:
            copy = Path(tree) / "sdlc-studio" / ".local"
            self.assertFalse(copy.is_symlink())
            (copy / "goal-review.json").write_bytes(b"{}\n")
            (copy / "scratch-only.json").write_text("{}", encoding="utf-8")
        self.assertEqual(GOAL, (self.local / "goal-review.json").read_bytes())
        self.assertFalse((self.local / "scratch-only.json").exists())
        self.assertEqual(["goal-review.json", "lane"], sorted(p.name for p in self.local.iterdir()))


class SignRederiveLeavesNoModulesTests(_CloseFixture):
    """The re-derivation imports the scratch tree's own scripts; none may outlive the tree."""

    def setUp(self) -> None:
        super().setUp()
        saved_path = list(sys.path)
        self.addCleanup(sys.path.__setitem__, slice(None), saved_path)
        self.addCleanup(sys.modules.pop, "leak_probe_bg1949", None)

    def test_ac1_no_module_or_path_entry_under_the_scratch_tree_survives(self) -> None:
        """AC1. MUTANT: _tree_of not restoring sys.modules or sys.path."""
        sys.modules.pop("leak_probe_bg1949", None)
        with sprint._tree_of(self.root, self.commit) as tree:
            where = str(Path(tree).resolve())
            sys.path.insert(0, where)
            importlib.import_module("leak_probe_bg1949")
        self.assertNotIn("leak_probe_bg1949", sys.modules)
        self.assertFalse([e for e in sys.path if e.startswith(where)])
        self.assertFalse([m for m, v in list(sys.modules.items())
                          if str(getattr(v, "__file__", "") or "").startswith(where)])

    def test_ac2_a_module_imported_before_is_the_same_object_after(self) -> None:
        """AC2. MUTANT: restoring sys.path alone leaves the tree's copy in sys.modules."""
        sys.path.insert(0, str(self.root))
        before = importlib.import_module("leak_probe_bg1949")
        with sprint._tree_of(self.root, self.commit) as tree:
            sys.path.insert(0, str(Path(tree).resolve()))
            del sys.modules["leak_probe_bg1949"]
            inside = importlib.import_module("leak_probe_bg1949")
            self.assertIsNot(before, inside)
        self.assertIs(before, sys.modules["leak_probe_bg1949"])


if __name__ == "__main__":
    unittest.main()
