"""BG1817: the review-currency lane dates its anchor from the last prose commit.

`sprint sign` commits a change to reviews/LATEST.md's close-status block alone. That commit must
not move the anchor's time (or its bookkeeping base) past artefacts a review never judged.
"""
from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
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
        _commit(root, "review", "2020-01-01T00:00:00+0000")
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        self.assertEqual(gate._anchor_prose_commit(root, latest),
                         (sha, "2020-01-01T00:00:00Z"))

    def _anchor_with_git_date(self, committer_date: str, spelled: str | None = None) -> str:
        """The anchor's date, with git's `%cI` output rewritten to `spelled` when given."""
        import subprocess  # noqa: PLC0415
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        latest.write_text("# LATEST\n\nprose\n", encoding="utf-8")
        _commit(root, "review", committer_date)
        real_run = subprocess.run

        def run(cmd, *a, **kw):
            out = real_run(cmd, *a, **kw)
            if spelled is not None and "--format=%H %cI" in cmd:
                sha = out.stdout.split()[0]
                out.stdout = f"{sha} {spelled}\n"
            return out
        with mock.patch.object(subprocess, "run", run):
            return gate._anchor_prose_commit(root, latest)[1]

    def test_the_anchor_date_does_not_depend_on_git_s_offset_spelling(self) -> None:
        for spelled in ("2020-05-01T00:00:00+00:00", "2020-05-01T00:00:00Z", None):
            self.assertEqual(self._anchor_with_git_date("2020-05-01T00:00:00+0000", spelled),
                             "2020-05-01T00:00:00Z", spelled)

    def test_a_non_utc_commit_date_is_converted_to_utc(self) -> None:
        self.assertEqual(self._anchor_with_git_date("2020-05-01T00:30:00+0200", None),
                         "2020-04-30T22:30:00Z")
        self.assertEqual(self._anchor_with_git_date("2020-05-01T00:00:00+0000",
                                                    "2020-05-01T05:30:00-05:00"),
                         "2020-05-01T10:30:00Z")

    def test_an_unparseable_stamp_text_is_returned_unchanged(self) -> None:
        self.assertEqual(gate._utc_stamp("not a date"), "not a date")
        self.assertEqual(gate._utc_stamp(""), "")

    def test_a_stamp_with_no_offset_is_read_as_utc(self) -> None:
        self.assertEqual(gate._utc_stamp("2020-05-01T00:00:00"), "2020-05-01T00:00:00Z")

    def test_the_commit_date_not_the_author_date_dates_the_anchor(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        latest.write_text("# LATEST\n\nprose\n", encoding="utf-8")
        gitutil.git(["add", "-A"], root)
        gitutil.git(["commit", "-qm", "review"], root, env_extra={
            "GIT_COMMITTER_DATE": "2020-05-01T00:00:00+0000",
            "GIT_AUTHOR_DATE": "2019-01-01T00:00:00+0000"})
        self.assertEqual(gate._anchor_prose_commit(root, latest)[1], "2020-05-01T00:00:00Z")

    def test_a_deleted_anchor_is_unreadable_not_skipped(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        latest.write_text("# LATEST\n\nprose\n", encoding="utf-8")
        _commit(root, "review", "2020-01-01T00:00:00")
        latest.unlink()
        _commit(root, "gone", "2020-02-01T00:00:00")
        self.assertEqual(gate._anchor_prose_commit(root, latest), ("", ""))

    def test_a_window_of_stamps_longer_than_two_still_finds_the_prose_commit(self) -> None:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        latest.write_text(f"# LATEST\n\nprose\n\n{BEGIN}\n0\n{END}\n", encoding="utf-8")
        _commit(root, "review", "2020-01-01T00:00:00")
        sha = gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()
        for n in range(1, 5):
            latest.write_text(f"# LATEST\n\nprose\n\n{BEGIN}\n{n}\n{END}\n", encoding="utf-8")
            _commit(root, f"stamp {n}", f"2020-02-0{n}T00:00:00")
        self.assertEqual(gate._anchor_prose_commit(root, latest)[0], sha)

    def test_an_unreadable_walk_falls_back_to_the_last_commit_for_the_bookkeeping_base(self) -> None:
        root = self._repo(prose_rewritten_last=False)
        (root / "sdlc-studio" / "stories" / "US0001-x.md").write_text("# US0001: x\n\nagain\n",
                                                                       encoding="utf-8")
        _commit(root, "artefact moves again", "2020-04-01T00:00:00")
        seen = []
        real_walk, real_owned = gate._anchor_prose_commit, gate._close_owned_change_only
        gate._anchor_prose_commit = lambda *_a: ("", "")
        gate._close_owned_change_only = lambda r, p, since: seen.append(since) or False
        try:
            gate._review_current(str(root))
        finally:
            gate._anchor_prose_commit, gate._close_owned_change_only = real_walk, real_owned
        last = gitutil.git(["log", "-1", "--format=%H", "--", "sdlc-studio/reviews/LATEST.md"],
                           root, text=True).stdout.strip()
        self.assertEqual(seen, [last])

    def _documented_flow(self, *, rewritten_after: bool) -> dict:
        """review (no block), artefact change, close (inserts the block), sign (refreshes it)."""
        import sprint  # noqa: PLC0415 - the shipped writer of the block
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        gitutil.git(["init", "-q"], root)
        (root / "sdlc-studio" / "stories").mkdir(parents=True)
        (root / "sdlc-studio" / "reviews").mkdir(parents=True)
        story = root / "sdlc-studio" / "stories" / "US0001-x.md"
        latest = root / "sdlc-studio" / "reviews" / "LATEST.md"
        story.write_text("# US0001: x\n\n> **Status:** Done\n", encoding="utf-8")
        latest.write_text("# LATEST\n\nreview prose\n", encoding="utf-8")
        _commit(root, "review", "2020-01-01T00:00:00")
        story.write_text("# US0001: x\n\n> **Status:** Done\n\nchanged\n", encoding="utf-8")
        _commit(root, "artefact moves", "2020-02-01T00:00:00")
        if rewritten_after:
            latest.write_text("# LATEST\n\nre-run prose\n", encoding="utf-8")
            _commit(root, "re-run review", "2020-02-15T00:00:00")
        verb = sprint.refresh_review_anchor(root, "RUN-1", "closed", 1, False, "done", "")
        self.assertEqual(verb, "inserted")
        _commit(root, "close", "2020-03-01T00:00:00")
        self.assertEqual(sprint.refresh_review_anchor(root, "RUN-1", "signed", 1, False,
                                                      "done", ""), "refreshed")
        _commit(root, "sign", "2020-04-01T00:00:00")
        return gate._review_current(str(root))

    def test_ac1_the_documented_flow_inserting_the_block_leaves_the_artefact_stale(self) -> None:
        lane = self._documented_flow(rewritten_after=False)
        self.assertEqual(lane["count"], 1, lane["detail"])
        self.assertIn("US0001", lane["detail"])

    def test_ac2_control_the_documented_flow_after_a_re_run_reads_current(self) -> None:
        lane = self._documented_flow(rewritten_after=True)
        self.assertEqual(lane["count"], 0, lane["detail"])


if __name__ == "__main__":
    unittest.main()
