"""US1370: drive's paperwork commit carries a light re-review that answers a full REJECT.

The conformance lane counts a derived light APPROVE as the re-review of a full REJECT only once
the REJECT's row is in history (`conformance._answers_full_reject`), so drive's one paperwork
commit of both rows was refused (US1360, worked round by hand in 5161ffebd). Inside a commit hook
the lane now counts a REJECT row the commit itself records (`_affects_at_head_if_committing`). The fixture's pre-commit hook runs that same
lane, `conformance.py check --changed` over the working tree, and refuses on the unit's missing review.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # tests/ dir, for the sibling helper
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gitutil  # noqa: E402 - confined git for the fixture repos below
from lib import drive  # noqa: E402
import test_conformance  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
HOOK = """#!/bin/sh
out="$("{python}" -B "{scripts}/conformance.py" check --changed --root . 2>&1)"
printf '%s\\n' "$out"
# the fixture is no full project, so only the stage under test refuses: the unit's review
printf '%s\\n' "$out" | grep -Eq "^  {unit} \\(Done\\): missing .*critiqued" && exit 1
exit 0
"""


class DrivePaperworkLightRereviewTests(unittest.TestCase):
    UID = "US0002"

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        self.fixture = test_conformance.RepairApproveCoverageTests("test_a_light_repair_approve_counts_after_its_reviewers_full_reject")

    def _hook(self) -> None:
        hook = self.root / ".git" / "hooks" / "pre-commit"
        hook.write_text(HOOK.format(python=sys.executable, scripts=SCRIPTS, unit=self.UID),
                        encoding="utf-8")
        hook.chmod(0o755)

    def _verdict_file(self, brief: str) -> str:
        name = f"{brief}-{hashlib.sha256(brief.encode()).hexdigest()[:8]}.txt"
        path = self.root / "sdlc-studio" / "reviews" / "verdicts" / self.UID / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"UNIT: {self.UID}\nBRIEF: {brief}\nVERDICT: x\n", encoding="utf-8")
        return name

    def _paperwork(self):
        with contextlib.redirect_stdout(io.StringIO()):
            env = gitutil.git_env()
            with unittest.mock.patch.dict(os.environ, env, clear=True):
                return drive.paperwork(self.root, self.UID)

    def _log(self) -> list[str]:
        return gitutil.git(["log", "--format=%s"], cwd=self.root).stdout.decode().splitlines()

    def _story(self) -> Path:
        return next((self.root / "sdlc-studio" / "stories").glob(f"{self.UID}-*.md"))

    def _reopen(self) -> None:
        """The unit stands at Ready in history; `lane accept` moves it to Done by the paperwork."""
        story = self._story()
        story.write_text(story.read_text(encoding="utf-8").replace(
            "**Status:** Done", "**Status:** Ready"), encoding="utf-8")
        gitutil.git(["add", "--", str(story)], cwd=self.root)
        gitutil.git(["commit", "-qm", "chore: the unit under review"], cwd=self.root)

    def _done(self) -> None:
        story = self._story()
        story.write_text(story.read_text(encoding="utf-8").replace(
            "**Status:** Ready", "**Status:** Done"), encoding="utf-8")

    def _repair(self) -> None:
        (self.root / "src" / "mod0.py").write_text("x = 2\n", encoding="utf-8")
        gitutil.git(["add", "-A", "src"], cwd=self.root)
        gitutil.git(["commit", "-qm", "fix(US0002): the repair"], cwd=self.root)

    def test_drive_commits_a_light_rereview_answering_a_full_reject(self) -> None:
        """The REJECT's row and the light APPROVE answering it are both uncommitted, as drive
        step leaves them, and the real conformance lane runs in the pre-commit hook."""
        mod = self.fixture._rejected(self.root, commit=False)  # noqa: SLF001
        self._reopen()
        self._repair()
        self.fixture._approved(mod, self.root)  # noqa: SLF001
        self._done()
        self._hook()
        done, _paths = self._paperwork()
        self.assertEqual(0, done.returncode, f"{done.stdout}{done.stderr} {self._log()}")
        self.assertEqual(4, len(self._log()), "one paperwork commit")
        ledger = gitutil.git(["show", "HEAD:sdlc-studio/reviews/critic-verdicts.md"],
                             cwd=self.root).stdout.decode()
        self.assertIn("| REJECT |", ledger)
        self.assertIn("| APPROVE |", ledger)

    def test_a_light_rereview_answering_no_recorded_reject_is_still_refused(self) -> None:
        mod = self.fixture._rejected(self.root, verdict="approve", commit=False)  # noqa: SLF001
        self._reopen()
        self.fixture._approved(mod, self.root)  # noqa: SLF001
        self._done()
        self._hook()
        done, _paths = self._paperwork()
        self.assertNotEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertRegex(done.stdout + done.stderr, r"US0002 \(Done\): missing .*critiqued")
        self.assertEqual(["chore: the unit under review", "US0002 delivered"], self._log())


if __name__ == "__main__":
    unittest.main()
