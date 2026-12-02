"""US1370: drive's paperwork commit carries a light re-review that answers a full REJECT.

The conformance lane counts a derived light APPROVE as the re-review of a full REJECT only once
the REJECT's row is in history (`conformance._answers_full_reject`), so drive's one paperwork
commit of both rows was refused (US1360, worked round by hand in 5161ffebd). `drive.paperwork`
commits the REJECT's row and verdict file first. The fixture's pre-commit hook runs that same
conformance reading, `tier_covers`, over every live APPROVE row of the unit.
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
exec "{python}" -B -c '
import sys
sys.path.insert(0, "{scripts}")
import conformance as c
root, uid = ".", "US0002"
bad = [r for r in c.critic._live_verdict_rows(root, uid)
       if r["verdict"].upper() == "APPROVE" and not c.tier_covers(root, uid, r)]
if bad:
    print("conformance: the light re-review does not cover " + uid)
    sys.exit(1)
'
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
        hook.write_text(HOOK.format(python=sys.executable, scripts=SCRIPTS), encoding="utf-8")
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

    def _show(self, ref: str) -> str:
        return gitutil.git(["show", f"{ref}:sdlc-studio/reviews/critic-verdicts.md"],
                           cwd=self.root).stdout.decode()

    def test_drive_commits_a_light_rereview_answering_a_full_reject(self) -> None:
        mod = self.fixture._rejected(self.root, commit=False)  # noqa: SLF001
        name = self._verdict_file("0123456789ab")
        ledger = self.root / drive.LEDGER   # a real row cites its verdict file in its Source
        ledger.write_text(ledger.read_text(encoding="utf-8").replace(
            "| full | - |", f"| full | sha256:x {name} |"), encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=self.root)
        gitutil.git(["reset", "-q", "--", "sdlc-studio"], cwd=self.root)
        (self.root / "src" / "mod0.py").write_text("x = 2\n", encoding="utf-8")
        gitutil.git(["add", "-A", "src"], cwd=self.root)
        gitutil.git(["commit", "-qm", "fix(US0002): the repair"], cwd=self.root)
        self.fixture._approved(mod, self.root)  # noqa: SLF001
        self._hook()
        done, paths = self._paperwork()
        self.assertEqual(0, done.returncode, f"{done.stdout}{done.stderr} {self._log()}")
        subjects = self._log()
        self.assertEqual("docs(US0002): record US0002's REJECT ahead of its re-review",
                         subjects[1])
        self.assertTrue(subjects[0].startswith("docs(US0002): record US0002's review"))
        first, last = self._show("HEAD~1"), self._show("HEAD")
        self.assertIn("| REJECT |", first)
        self.assertNotIn("| APPROVE |", first)
        self.assertIn("| APPROVE |", last)
        self.assertIn("| REJECT |", last, "the APPROVE's commit kept the REJECT row")
        left = gitutil.git(["status", "--porcelain", "--", "sdlc-studio"],
                           cwd=self.root).stdout.decode().splitlines()
        self.assertEqual([], [ln for ln in left if ".local/" not in ln])
        named = gitutil.git(["show", "--name-only", "--format=", "HEAD~1"],
                            cwd=self.root).stdout.decode()
        self.assertIn("verdicts/US0002/0123456789ab-", named)

    def test_a_light_rereview_answering_no_recorded_reject_is_still_refused(self) -> None:
        mod = self.fixture._rejected(self.root, verdict="approve", commit=False)  # noqa: SLF001
        self.assertEqual(0, len(self._log()) - 1)
        # a derived light APPROVE whose previous row is no REJECT answers nothing
        self.fixture._approved(mod, self.root)  # noqa: SLF001
        self._hook()
        done, _paths = self._paperwork()
        self.assertNotEqual(0, done.returncode)
        self.assertIn("does not cover", done.stdout + done.stderr)
        self.assertEqual(["US0002 delivered"], self._log())


if __name__ == "__main__":
    unittest.main()
