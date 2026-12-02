"""US1367: a land leaves no tracked file deleted at the root after it writes a self-check record.

`sprint lane land` records each unit's self-check on the root. A record handed in with no runner
report removes the unit's tracked kept mutant list, and every record appends a row to the
ledger. The land names each such path, and only those its own record step wrote, so the next
`sprint drive step` paperwork commit carries them; each case runs `sprint.py lane land` on
`test_lane_land`'s throwaway repository and reads the root's `git status` afterwards.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/lanes.py
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import test_lane_land as base  # noqa: E402 - the lane fixture every landing case shares

from lib import drive  # noqa: E402

A = base.A
KEPT = f"sdlc-studio/reviews/author-mutants/{A}.json"
LEDGER = "sdlc-studio/reviews/author-self-checks.md"
OTHER = "sdlc-studio/reviews/author-mutants/US0999.json"
STRAY = "sdlc-studio/reviews/notes-of-another-unit.md"
NAMED = "left for the paperwork commit"


class LaneLandSelfCheckPathsTests(base._LaneFixture):

    def _track_on_root(self, files: dict[str, str]) -> None:
        for rel, body in files.items():
            base._write(self.root, rel, body)
            gitutil.git(["add", "--", rel], self.root)
        gitutil.git(["commit", "-q", "-m", "chore: tracked records"], self.root)
        gitutil.git(["worktree", "remove", "--force", str(self.wt)], self.root)
        gitutil.git(["branch", "-q", "-D", base.BRANCH], self.root)
        gitutil.git(["worktree", "add", "-q", "-b", base.BRANCH, str(self.wt), "main"], self.root)

    def _porcelain(self) -> list[tuple[str, str]]:
        """(status letters, path) for each change at the root outside the land's own scratch."""
        raw = gitutil.git(["status", "--porcelain", "--untracked-files=all"], self.root,
                          text=True).stdout.splitlines()
        return [(ln[:2], ln[3:]) for ln in raw if not ln[3:].startswith("sdlc-studio/.local/")]

    def _landed(self) -> str:
        self._stage("src/a.py", "A = 2\n")
        self._hand_in()
        r = self._land(A)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def _carried(self) -> list[str]:
        """The paths drive's paperwork commit would carry for the unit."""
        return drive._paperwork_paths(self.root, A)[0]  # noqa: SLF001

    def test_a_removed_mutant_list_is_not_left_deleted_at_the_root(self) -> None:
        self._track_on_root({KEPT: '{"unit": "US0101"}\n'})
        out = self._landed()
        status = self._porcelain()
        self.assertTrue(any("D" in how and rel == KEPT for how, rel in status),
                        f"the record did not remove the kept list: {status}")
        # not left unannounced: the land's output names the path, and drive's paperwork carries it
        named = [ln for ln in out.splitlines() if NAMED in ln]
        self.assertEqual(1, len(named), out)
        self.assertIn(KEPT, named[0])
        self.assertIn(KEPT, self._carried())

    def test_a_written_record_is_committed_or_named_and_nothing_else_is(self) -> None:
        self._track_on_root({LEDGER: "# ledger\n", OTHER: "{}\n", STRAY: "notes\n"})
        base._write(self.root, OTHER, '{"edited": true}\n')
        base._write(self.root, STRAY, "edited\n")
        out = self._landed()
        named = [ln for ln in out.splitlines() if NAMED in ln]
        self.assertEqual(1, len(named), out)
        self.assertIn(LEDGER, named[0])
        for rel in (KEPT, OTHER, STRAY):
            self.assertNotIn(rel, named[0], "the land named a path its record did not write")
        self.assertIn(LEDGER, self._carried())


if __name__ == "__main__":
    unittest.main()
