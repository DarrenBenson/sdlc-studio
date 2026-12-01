"""BG1798: `at_cut()` reads a file as the commit that cut 6.5.0 left it.

A clone holding the v6.5.0 tag reads the tag's tree, so a working tree that has moved on to
6.5.1 is not judged against the 6.5.0 notes. A copy without the tag reads its working tree only
before the cut, while CHANGELOG.md has no `## [6.5.0]` section; after the cut it skips, naming
the missing tag, since its working tree is no longer what the cut tagged. The fixtures are small
temporary directories: a plain copy with no `.git`, and a git repository holding the tag.
"""
# test-census-subject: tools/tests/test_lean_release_notes_v65.py
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_lean_release_notes_v65 as v65  # noqa: E402
from test_lean_release_notes_v65 import gitutil  # noqa: E402

SCRIPT = f"{v65.SKILL_REL}/scripts/sprint_report.py"
AT_CUT = 'EVIDENCE_SCHEMA_VERSION = "1.1"\n'
MOVED_ON = 'EVIDENCE_SCHEMA_VERSION = "1.2"\n'
BEFORE = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- Drafts the notes for [6.5.0].\n\n"
          "## [6.4.0] - 2026-11-16\n")
AFTER = "# Changelog\n\n## [Unreleased]\n\n## [6.5.0] - 2026-11-29\n\n## [6.4.0] - 2026-11-16\n"


class AtCutTests(unittest.TestCase):

    def _tree(self, changelog: str, script: str) -> Path:
        """A temporary directory holding only CHANGELOG.md and `SCRIPT`."""
        root = Path(tempfile.mkdtemp(prefix="bg1798-"))
        self.addCleanup(shutil.rmtree, root)
        (root / SCRIPT).parent.mkdir(parents=True)
        (root / SCRIPT).write_text(script, encoding="utf-8")
        (root / "CHANGELOG.md").write_text(changelog, encoding="utf-8")
        return root

    def _git(self, root: Path, *argv: str) -> None:
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(root),
                        *argv], check=True, capture_output=True, env=gitutil.git_env())

    def test_a_copy_without_the_tag_after_the_cut_skips(self) -> None:
        """AC1. MUTANTS: (1) drop the CHANGELOG check, so a copy before the cut skips too;
        (2) never skip, reading the working tree after the cut; (3) match `[6.4.0]`."""
        after = self._tree(AFTER, MOVED_ON)
        probe = subprocess.run(["git", "-C", str(after), "rev-parse", "--git-dir"],
                               capture_output=True, env=gitutil.git_env())
        self.assertNotEqual(probe.returncode, 0, f"the fixture {after} sits inside a repository")
        with self.assertRaises(unittest.SkipTest) as caught:
            v65.at_cut(SCRIPT, root=after)
        self.assertIn(f"no {v65.TAG} tag", str(caught.exception))
        before = self._tree(BEFORE, MOVED_ON)
        try:
            got = v65.at_cut(SCRIPT, root=before)
        except unittest.SkipTest as e:
            self.fail(f"a copy without the tag skipped before the cut: {e}")
        self.assertEqual(MOVED_ON, got, "before the cut a copy without the tag reads its working "
                                        "tree")

    def test_with_the_tag_the_cut_tree_is_read(self) -> None:
        """AC2, on a repository tagged at version 1.1 whose working tree names 1.2, and on this
        clone when it holds the tag. MUTANTS: (1) always read the working tree; (2) skip whenever
        the working tree differs from the tag."""
        root = self._tree(AFTER, AT_CUT)
        self._git(root, "init", "-q")
        self._git(root, "add", "-A")
        self._git(root, "commit", "-q", "-m", "cut 6.5.0")
        self._git(root, "tag", v65.TAG)
        (root / SCRIPT).write_text(MOVED_ON, encoding="utf-8")
        cases = [(root, AT_CUT)]
        if v65._run("git", "-C", str(v65.REPO), "rev-parse", "-q", "--verify",
                    f"refs/tags/{v65.TAG}").returncode == 0:
            cases.append((v65.REPO, v65._run("git", "-C", str(v65.REPO), "show",
                                             f"{v65.TAG}:{SCRIPT}").stdout))
        for where, tagged in cases:
            with self.subTest(where=str(where)):
                try:
                    got = v65.at_cut(SCRIPT, root=where)
                except unittest.SkipTest as e:
                    self.fail(f"at_cut skipped in a repository holding {v65.TAG}: {e}")
                self.assertEqual(tagged, got)
                self.assertEqual("1.1", v65.SCHEMA.search(got).group(1))
                self.assertNotEqual((where / SCRIPT).read_text(encoding="utf-8"), got)


if __name__ == "__main__":
    unittest.main()
