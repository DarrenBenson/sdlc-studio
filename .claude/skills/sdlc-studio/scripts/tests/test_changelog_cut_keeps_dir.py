"""A release cut keeps `changelog.d/` in the tree, so the fragment rule stays on after it.

Git tracks no empty directory, and `changelog.required` applies only where `changelog.d/`
exists. The fold that consumes the last fragment therefore leaves a tracked keep file.
"""
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

changelog = loader.load_script("changelog")

CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n## [1.0.0] - 2026-01-01\n\n- old\n"
FRAGMENT = "<!-- section: Fixed -->\n\nA thing was fixed (BG0001).\n"


def _git(root, *args):
    return subprocess.run(["git", *args], cwd=str(root), check=True, capture_output=True,
                          text=True, env=gitutil.git_env()).stdout


def _cut_repo(tmp):
    """A repo committed with one fragment, folded, and the cut committed: the post-cut state."""
    root = pathlib.Path(tmp) / "repo"
    (root / "changelog.d").mkdir(parents=True)
    (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
    (root / "changelog.d" / "BG0001.md").write_text(FRAGMENT, encoding="utf-8")
    (root / "code.py").write_text("x = 1\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "start")
    changelog.compose(root, apply=True)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "cut")
    return root


class ChangelogCutKeepsDirTests(unittest.TestCase):
    def test_folding_the_last_fragment_leaves_the_keep_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "changelog.d").mkdir()
            (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
            (root / "changelog.d" / "BG0001.md").write_text(FRAGMENT, encoding="utf-8")
            r = changelog.compose(root, apply=True)
            self.assertEqual(r["composed"], 1)
            keep = root / "changelog.d" / ".gitkeep"
            self.assertTrue(keep.is_file())
            self.assertEqual(sorted(p.name for p in (root / "changelog.d").iterdir()),
                             [".gitkeep"])
            # a second fold finds no fragment and still leaves the file alone
            before = keep.read_text(encoding="utf-8")
            self.assertEqual(changelog.compose(root, apply=True)["composed"], 0)
            self.assertEqual(keep.read_text(encoding="utf-8"), before)

    def test_an_existing_keep_file_is_neither_folded_nor_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "changelog.d").mkdir()
            (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
            (root / "changelog.d" / "BG0001.md").write_text(FRAGMENT, encoding="utf-8")
            (root / "changelog.d" / ".gitkeep").write_text("mine\n", encoding="utf-8")
            changelog.compose(root, apply=True)
            self.assertEqual((root / "changelog.d" / ".gitkeep").read_text(encoding="utf-8"),
                             "mine\n")

    def test_a_dry_run_writes_no_keep_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "changelog.d").mkdir()
            (root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
            (root / "changelog.d" / "BG0001.md").write_text(FRAGMENT, encoding="utf-8")
            changelog.compose(root)
            self.assertFalse((root / "changelog.d" / ".gitkeep").exists())

    def test_a_code_commit_after_a_cut_with_no_fragment_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = _cut_repo(tmp)
            clone = pathlib.Path(tmp) / "clone"
            _git(tmp, "clone", "-q", str(root), str(clone))
            self.assertTrue((clone / "changelog.d").is_dir())
            (clone / "code.py").write_text("x = 2\n", encoding="utf-8")
            _git(clone, "add", "code.py")
            faults = changelog.required(clone, "fix(BG9999): a code change")
            self.assertEqual(len(faults), 1)
            self.assertIn("changelog.d/BG9999.md", faults[0])
            # the fragment satisfies it
            (clone / "changelog.d" / "BG9999.md").write_text(FRAGMENT, encoding="utf-8")
            _git(clone, "add", "changelog.d/BG9999.md")
            self.assertEqual(changelog.required(clone, "fix(BG9999): a code change"), [])


if __name__ == "__main__":
    unittest.main()
