"""BG1817: the review-currency lane dates its anchor from the last prose commit.

`sprint sign` commits a change to reviews/LATEST.md's close-status block alone. That commit must
not move the anchor's time (or its bookkeeping base) past artefacts a review never judged.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confined git for the fixture repos

# test-census-subject: .claude/skills/sdlc-studio/scripts/gate.py
SCRIPT = Path(__file__).resolve().parent.parent / "gate.py"
_spec = importlib.util.spec_from_file_location("gate", SCRIPT)
gate = importlib.util.module_from_spec(_spec)
sys.modules["gate"] = gate
_spec.loader.exec_module(gate)

BEGIN, END = "<!-- close-status:begin -->", "<!-- close-status:end -->"


def _commit(root: Path, msg: str, when: str) -> None:
    env = {"GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-qm", msg], root, env_extra=env)


class ReviewCurrentSignStampTests(unittest.TestCase):
    def _repo(self, *, prose_rewritten_last: bool) -> Path:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        story = stories / "US0001-x.md"
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        story.write_text("# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
        latest.write_text(f"# LATEST\n\nreview prose\n\n{BEGIN}\nopen\n{END}\n", encoding="utf-8")
        _commit(root, "review", "2020-01-01T00:00:00")
        story.write_text("# US0001: x\n\n> **Status:** Done\n\nchanged\n", encoding="utf-8")
        _commit(root, "artefact moves", "2020-02-01T00:00:00")
        if prose_rewritten_last:
            latest.write_text(f"# LATEST\n\nre-run prose\n\n{BEGIN}\nopen\n{END}\n",
                              encoding="utf-8")
            _commit(root, "re-run review", "2020-03-01T00:00:00")
        else:
            latest.write_text(f"# LATEST\n\nreview prose\n\n{BEGIN}\nsigned\n{END}\n",
                              encoding="utf-8")
            _commit(root, "sign stamp", "2020-03-01T00:00:00")
        return root

    def test_ac1_a_stamp_only_anchor_commit_leaves_a_later_artefact_stale(self) -> None:
        lane = gate._review_current(str(self._repo(prose_rewritten_last=False)))
        self.assertEqual(lane["count"], 1, lane["detail"])
        self.assertIn("US0001", lane["detail"])
        self.assertNotIn("close bookkeeping", lane["detail"])

    def test_ac2_control_an_anchor_rewritten_after_the_artefact_reads_current(self) -> None:
        lane = gate._review_current(str(self._repo(prose_rewritten_last=True)))
        self.assertEqual(lane["count"], 0, lane["detail"])
        self.assertIn("current", lane["detail"])

    def test_a_single_commit_anchor_still_dates_from_that_commit(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        latest.write_text("# LATEST\n\nprose\n", encoding="utf-8")
        _commit(root, "review", "2020-01-01T00:00:00")
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        self.assertEqual(gate._anchor_last_commit(root, latest), sha)


if __name__ == "__main__":
    unittest.main()
