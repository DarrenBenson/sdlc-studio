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
import importlib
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
from lib import drive, sdlc_md  # noqa: E402
import reconcile  # noqa: E402
import transition  # noqa: E402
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


class DerivedCloseTests(unittest.TestCase):
    """US1383: a story's close finishes its epic, and the epic's its request, in one commit."""

    #: request -> (epic, its stories); CR0002's epic keeps a story open
    TREE = {"CR0001": ("EP0001", ("US0001",)), "CR0002": ("EP0002", ("US0002", "US0003"))}
    DIRS = {"CR": "change-requests", "EP": "epics", "US": "stories"}

    def _path(self, aid: str) -> Path:
        return self.root / "sdlc-studio" / self.DIRS[aid[:2]] / f"{aid}-x.md"

    def _put(self, rel: str, body: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")

    def _index(self, rows: dict[str, str]) -> None:
        for prefix, folder in self.DIRS.items():
            lines = "".join(f"| [{a}]({a}-x.md) | x | {st} |\n" for a, st in rows.items()
                            if a.startswith(prefix))
            self._put(f"sdlc-studio/{folder}/_index.md",
                      f"# {folder}\n\n| ID | Title | Status |\n| --- | --- | --- |\n{lines}")

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self._put("sdlc-studio/.config.yaml", "two_backlog:\n  enforce: true\n")
        self._put(".gitignore", "sdlc-studio/.local/\n")
        rows = {}
        for request, (epic, stories) in self.TREE.items():
            self._put(f"sdlc-studio/change-requests/{request}-x.md",
                      f"# CR-{request[2:]}: x\n\n> **Status:** In Progress\n> **Size:** M\n"
                      f"> **Decomposed-into:** {epic}\n\n## Summary\n\nx\n")
            listed = "".join(f"- [ ] [{s}](../stories/{s}-x.md)\n" for s in stories)
            self._put(f"sdlc-studio/epics/{epic}-x.md",
                      f"# {epic}: x\n\n> **Status:** In Progress\n> **Parent:** {request}\n\n"
                      f"## Story Breakdown\n\n{listed}")
            rows.update({request: "In Progress", epic: "In Progress"})
            for story in stories:
                self._put(f"sdlc-studio/stories/{story}-x.md",
                          f"# {story}: x\n\n> **Status:** Ready\n> **Epic:** {epic}\n"
                          f"> **Points:** 1\n")
                rows[story] = "Ready"
        self._index(rows)
        env = unittest.mock.patch.dict(os.environ, gitutil.git_env(), clear=True)
        env.start()
        self.addCleanup(env.stop)
        gitutil.git(["init", "-q", "-b", "main"], cwd=self.root)
        gitutil.git(["add", "-A"], cwd=self.root)
        gitutil.git(["commit", "-qm", "chore: the fixture"], cwd=self.root)

    def _close(self, story: str) -> None:
        """The story moved to Done in the working tree, as an accept leaves it."""
        with contextlib.redirect_stdout(io.StringIO()):
            transition.transition(self.root, story, "Done", force=True)

    def _status(self, aid: str) -> str:
        return sdlc_md.extract_field(self._path(aid).read_text(encoding="utf-8"), "Status")

    def _git(self, *args: str) -> str:
        return gitutil.git(list(args), cwd=self.root).stdout.decode()

    def _drift(self) -> list:
        return reconcile.detect_all(self.root)[1]

    def test_the_epic_and_the_request_close_in_the_same_commit(self) -> None:
        self.assertEqual([], self._drift(), "the fixture drifts before anything closed")
        for way in ("paperwork", "settle"):
            with self.subTest(way):
                if way == "settle":
                    gitutil.git(["reset", "-q", "--hard", "HEAD~1"], cwd=self.root)
                self._close("US0001")
                self._close("US0002")
                if way == "paperwork":
                    with contextlib.redirect_stdout(io.StringIO()):
                        said = drive._paperwork_step(self.root, "US0001")  # noqa: SLF001
                    self.assertIn("derived: EP0001 In Progress -> Done; CR0001 In Progress -> "
                                  "Complete", said)
                    self.assertEqual("", self._git("status", "--porcelain"))
                    self.assertEqual("2", self._git("rev-list", "--count", "HEAD").strip())
                else:
                    gitutil.git(["add", "-A"], cwd=self.root)
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out):
                        self.assertEqual(0, reconcile.main(["settle", "--root", str(self.root)]))
                    self.assertIn("settled CR0001: In Progress -> Complete (every child it "
                                  "produced is resolved)", out.getvalue())
                    # everything settle wrote is staged: the one commit carries it
                    self.assertEqual("", self._git("diff", "--name-only"))
                    self.assertEqual("", self._git("ls-files", "--others", "--exclude-standard"))
                self.assertEqual(("Done", "Complete"),
                                 (self._status("EP0001"), self._status("CR0001")))
                self.assertEqual(("In Progress", "In Progress"),
                                 (self._status("EP0002"), self._status("CR0002")),
                                 "a child is still open, or the epic was closed early")
                self.assertEqual([], self._drift())

    def test_a_close_the_gates_refuse_is_named_and_left(self) -> None:
        self._close("US0001")
        # the module `close_derived` will import, which another test file may have reloaded
        module = importlib.import_module("transition")
        real = module.transition

        def refusing(root, aid, status, **kw):
            if aid.replace("-", "") == "CR0001":
                raise ValueError("CR0001 -> Complete blocked: the gate says no")
            return real(root, aid, status, **kw)

        with unittest.mock.patch.object(module, "transition", refusing), \
                contextlib.redirect_stdout(io.StringIO()):
            said = drive._paperwork_step(self.root, "US0001")  # noqa: SLF001
        self.assertRegex(said, r"CR0001 left open:\n```external-text [^\n]*\n"
                               r"CR0001 -> Complete blocked: the gate says no\n```")
        self.assertEqual(("Done", "In Progress"),
                         (self._status("EP0001"), self._status("CR0001")))

    def test_another_units_uncommitted_move_feeds_no_close(self) -> None:
        """US0003 moved by a stopped unit of the same batch: its artefact stays out of the
        commit, so EP0002 is not closed from it."""
        self._close("US0002")
        self._close("US0003")
        with unittest.mock.patch.object(drive.run_state, "read",
                                        return_value={"batch": ["US0002", "US0003"]}), \
                contextlib.redirect_stdout(io.StringIO()):
            said = drive._paperwork_step(self.root, "US0002")  # noqa: SLF001
        self.assertRegex(said, r"EP0002 left open:\n```external-text [^\n]*\n"
                               r"it derives from unstaged edits")
        self.assertEqual("In Progress", self._status("EP0002"))


if __name__ == "__main__":
    unittest.main()
