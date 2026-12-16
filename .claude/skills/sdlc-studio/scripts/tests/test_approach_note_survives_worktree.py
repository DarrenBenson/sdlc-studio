"""BG1797: an approach-first builder's note outlives the hand-back of its worktree.

On Claude Code an agent's worktree is kept at hand-back only when git reports a change in it
(its HEAD moved, or `git status --porcelain` prints a line, an untracked `??` one included). A
note under the ignored `sdlc-studio/.local/lane/` alone shows nothing, so the worktree went, and
the note with it. The place this unit gives the note, per the orchestrator's ruling, is the
worktree's own top: `.sdlc-hand-in/`, untracked and not ignored. The harness itself is not in
these fixtures, so the tests pin its proxy, a non-empty porcelain status, and drive `sprint.py
lane brief` and `sprint.py lane land` through their entry points.
"""
from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402
import test_solution_review_land as land  # noqa: E402 - its fixture, borrowed below

critic = loader.load_script("critic")
sprint = loader.load_script("sprint")
from lib import run_state  # noqa: E402

FOLDER = ".sdlc-hand-in"
LEGACY = "sdlc-studio/.local/lane"
A, B, H = "US0101", "US0102", "US0104"
POINTS = {A: 3, B: 1, H: 3}
ON = "review:\n  solution_review:\n    min_points: 2\n"
PANEL = ON + "    panel: [qa]\n"
REPO = Path(__file__).resolve().parents[5]


def _relative(name: str) -> re.Pattern:
    """`.sdlc-hand-in/<name>` named as a path relative to the builder's worktree top, so a
    path under any other directory (the main checkout's, say) does not match."""
    return re.compile(rf"(?<![/\w]){re.escape(FOLDER)}/{re.escape(name)}")


class ApproachNoteSurvivesTests(unittest.TestCase):

    # -- AC1: the brief ----------------------------------------------------------------------

    def _tmpdir(self) -> Path:
        held = tempfile.TemporaryDirectory()
        self.addCleanup(held.cleanup)
        return Path(held.name).resolve()

    def _brief_fixture(self) -> Path:
        tmp = self._tmpdir()
        transcripts = tmp / "transcripts"
        transcripts.mkdir()
        env = unittest.mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)
        root = tmp / "repo"
        stories = root / "sdlc-studio" / "stories"
        stories.mkdir(parents=True)
        for uid, points in POINTS.items():
            home = "> **Isolation:** home\n" if uid == H else ""
            (stories / f"{uid}-x.md").write_text(
                f"# {uid}: x\n\n> **Status:** Ready\n> **Affects:** src/a.py, tests/test_a.py\n"
                f"> **Points:** {points}\n{home}\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
                "- **Verify:** pytest tests/test_a.py::T::test_holds\n", encoding="utf-8")
        run_state.open_run(root, batch=list(POINTS), goal="g")
        return root

    @staticmethod
    def _without_question_row(out: str) -> str:
        """The brief less its QUESTION obligation, whose `-question.md` path (US1459) is in the
        hand-in folder: the approach note and HANDOFF.md must still be absent."""
        return "\n".join(ln for ln in out.splitlines() if not ln.startswith("  - QUESTION:"))

    @staticmethod
    def _brief(root: Path, uid: str) -> str:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "brief", "--units", uid, "--root", str(root)])
        assert rc == 0, err.getvalue()
        return out.getvalue()

    @staticmethod
    def _record(root: Path, verdict: str) -> None:
        note = root.parent / "note.md"
        note.write_text("# approach\n\n## Tests\n\n- AC1\n", encoding="utf-8")
        changes = root.parent / "changes.md"
        changes.write_text("1. say more\n", encoding="utf-8")
        argv = ["--root", str(root), "approach", "record", "--unit", A, "--verdict", verdict,
                "--note", str(note), "--reviewer", "Sam (qa)", "--author", "b (engineering)"]
        argv += ["--changes", str(changes)] if verdict == "changes" else []
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert (sys.modules.get("critic") or critic).main(argv) == 0

    def _porcelain_after(self, *rels: str) -> str:
        """`git status --porcelain` of a fresh worktree once each of `rels` is written in it."""
        base = self._tmpdir()
        repo, wt = base / "repo", base / "wt"
        land._write(repo, ".gitignore", "sdlc-studio/.local/\n")
        land._git(repo, "init", "-q", "-b", "main")
        land._git(repo, "add", "-A")
        land._git(repo, "commit", "-q", "-m", "fixture")
        land._git(repo, "worktree", "add", "-q", "-b", "lane", str(wt), "main")
        for rel in rels:
            land._write(wt, rel, "x\n")
        return land._git(wt, "status", "--porcelain")

    def test_the_brief_names_a_hand_in_place_that_keeps_the_worktree(self) -> None:
        """AC1: a worktree lane's brief names `.sdlc-hand-in/` at the worktree's top, per the
        orchestrator's ruling, for the note and HANDOFF.md, relative to that top and never the
        ignored legacy note path, in each state; git reports the folder as a change where the
        legacy place shows nothing; a home lane keeps the legacy place; an unnamed unit gets no
        section. MUTANTS: the folder put under an ignored path; an absolute path; the sentence
        dropped from either renderer; the hand-in list left on the legacy path; the home lane
        given the folder; the unnamed unit given the section."""
        root = self._brief_fixture()
        (root / "sdlc-studio" / ".config.yaml").write_text(ON, encoding="utf-8")
        legacy_note = f"{LEGACY}/{A}-approach.md"
        handoff_rel = None
        for state in ("none", "changes", "go"):
            if state != "none":
                self._record(root, state)
            with self.subTest(state=state):
                out = self._brief(root, A)
                self.assertRegex(out, _relative(f"{A}-approach.md"))
                self.assertNotIn(legacy_note, out)
                if state != "go":
                    self.assertRegex(out, _relative("HANDOFF.md"))
                    self.assertIn("may be removed by the harness", out)
                    handoff_rel = _relative("HANDOFF.md").search(out).group(0)
                hand_in = [ln for ln in out.splitlines() if f"{A}-approach.md - the approach" in ln]
                self.assertEqual(len(hand_in), 1, out)
                self.assertRegex(hand_in[0], _relative(f"{A}-approach.md"))
                self.assertIn("at your worktree's top, outside the folder above,", hand_in[0])
        with self.subTest(panel=True):
            (root / "sdlc-studio" / ".config.yaml").write_text(PANEL, encoding="utf-8")
            (root / "sdlc-studio" / "reviews" / "solution-reviews.md").unlink()
            out = self._brief(root, A)
            self.assertIn("Its panel", out)
            self.assertRegex(out, _relative(f"{A}-approach.md"))
            self.assertRegex(out, _relative("HANDOFF.md"))
            self.assertIn("may be removed by the harness", out)
            self.assertNotIn(legacy_note, out)
        with self.subTest(git="the named place is a change git reports; the legacy is not"):
            named = [f"{FOLDER}/{A}-approach.md", handoff_rel]
            self.assertTrue(self._porcelain_after(*named).startswith(f"?? {FOLDER}/"))
            self.assertEqual(self._porcelain_after(legacy_note, f"{LEGACY}/HANDOFF.md"), "")
        with self.subTest(lane="home"):
            out = self._brief(root, H)
            self.assertIn(f"{LEGACY}/{H}-approach.md", out)
            self.assertIn(f"write {LEGACY}/HANDOFF.md", out)
            self.assertNotIn(FOLDER, self._without_question_row(out))
            # a home lane has no worktree: nothing sends it to one, nor says it may be removed
            self.assertNotIn("worktree's top", out)
            self.assertNotIn("may be removed by the harness", out)
        with self.subTest(unit="unnamed"):
            out = self._brief(root, B)
            self.assertNotIn("--- SOLUTION REVIEW ---", out)
            self.assertNotIn(FOLDER, self._without_question_row(out))
        top = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, env=gitutil.git_env(), check=False)
        if top.returncode == 0 and Path(top.stdout.strip()) == REPO:
            with self.subTest(gitignore="this repository's own .gitignore leaves it untracked"):
                ignored = subprocess.run(
                    ["git", "-C", str(REPO), "check-ignore", "--no-index", f"{FOLDER}/x.md"],
                    capture_output=True, text=True, env=gitutil.git_env(), check=False)
                self.assertEqual(ignored.returncode, 1, ignored.stdout + ignored.stderr)

    # -- AC2: the landing ----------------------------------------------------------------------

    setUp = land.SolutionReviewLandTests.setUp
    tearDown = land.SolutionReviewLandTests.tearDown
    _hand_in = land.SolutionReviewLandTests._hand_in
    _record_go = land.SolutionReviewLandTests._record
    _land = land.SolutionReviewLandTests._land
    _flat = land.SolutionReviewLandTests._flat

    def _fresh(self) -> None:
        self.tearDown()
        self.setUp()

    def _folder_note(self, body: str = land.NOTE) -> Path:
        path = self.wt / FOLDER / f"{A}-approach.md"
        land._write(path.parent, path.name, body)
        return path

    def _hook(self, code: int) -> None:
        land._write(self.base, "hooks/pre-commit", f"#!/bin/sh\nexit {code}\n")
        (self.base / "hooks" / "pre-commit").chmod(0o755)

    def _kept(self, *rel: str) -> Path:
        return self.root.joinpath(land.LANE, "landed", self.wt.name, *rel)

    def _agreed(self, body: str = land.NOTE) -> Path:
        """A's change handed in with its note in the folder only, agreed by a GO on it."""
        self._hand_in(self.wt, A)
        note = self._folder_note(body)
        self._record_go(A, "go", note)
        return note

    def test_the_landing_reads_the_note_from_the_hand_in_place(self) -> None:
        """AC2: with the note in the worktree's `.sdlc-hand-in/`, at its top per the
        orchestrator's ruling, and none under sdlc-studio/.local/lane/, the land passes on it,
        keeps the folder at any depth, clears it and removes the worktree; the folder's note is
        judged before the legacy one; with no note the refusal names the folder, and the
        `critic.py approach brief` command it prints, run, briefs a note written there. The
        guards beside it are the tests that follow, one landing each, so this Verify stays
        short on a loaded host. MUTANTS: the legacy path read only, or first; a top-level-only
        copy; no kept note; the folder unnamed in the refusal or its command."""
        self._agreed()
        land._write(self.wt, f"{FOLDER}/sub/deep.md", "deep\n")
        done = self._land(A)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(f"{A} solution review agreed", done.stdout)
        self.assertEqual(self._kept(f"{A}-approach.md").read_bytes(), land.NOTE.encode())
        self.assertEqual(self._kept(FOLDER, "sub", "deep.md").read_text(), "deep\n")
        self.assertFalse(self.wt.exists(), done.stdout + done.stderr)
        self.assertNotIn(FOLDER, land._git(self.root, "show", "--stat", "--format=", "main"))

        with self.subTest(case="the folder's note is judged first"):
            self._fresh()
            land._write(self.wt, f"{land.LANE}/{A}-approach.md", "# stale\n")
            self._agreed(land.NOTE + "\nnew\n")
            done = self._land(A)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            self.assertEqual(self._kept(f"{A}-approach.md").read_bytes(),
                             (land.NOTE + "\nnew\n").encode())

        with self.subTest(case="no note: the refusal and the command it prints name the folder"):
            self._fresh()
            self._hand_in(self.wt, A)
            done = self._land(A)
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
            said = self._flat(done.stderr)
            folder_note = self.wt / FOLDER / f"{A}-approach.md"
            self.assertIn(f"no approach note at {folder_note}", said)
            printed = re.search(r"`(critic\.py approach brief --unit (\S+) --seat <role> "
                                r"--note (\S+))`", said)
            self.assertIsNotNone(printed, said)
            self.assertEqual(printed.group(3), str(folder_note))

            def run_printed() -> subprocess.CompletedProcess:
                return subprocess.run(
                    [sys.executable, "-B", str(land.CRITIC), "approach", "brief", "--unit",
                     printed.group(2), "--seat", "qa", "--note", printed.group(3), "--root",
                     str(self.root)], capture_output=True, text=True, timeout=600,
                    cwd=str(self.root), env=gitutil.git_env(), check=False)
            self.assertNotEqual(run_printed().returncode, 0)  # the note is not written yet
            self._folder_note()
            briefed = run_printed()
            self.assertEqual(briefed.returncode, 0, briefed.stdout + briefed.stderr)

    def test_a_hook_refused_land_keeps_the_note_for_a_re_run(self) -> None:
        """The folder is cleared after the commit, never at step 1, so a hook-refused land
        leaves the note in place and a re-run lands. MUTANT: the folder cleared at step 1."""
        note = self._agreed()
        self._hook(1)
        done = self._land(A)
        self.assertNotEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(note.read_bytes(), land.NOTE.encode())
        self._hook(0)
        done = self._land(A)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse(self.wt.exists())

    def test_a_file_changed_since_it_was_kept_leaves_folder_and_worktree(self) -> None:
        """A file at any depth of the folder, changed after the landing kept it, leaves the
        folder and the worktree with a WARNING and exit 1. MUTANTS: no byte-equal guard; the
        guard checking presence only; the guard reading the folder's top level only."""
        note = self._agreed()
        land._write(self.wt, f"{FOLDER}/sub/deep.md", "awaits\n")
        self._hook(1)
        self.assertNotEqual(self._land(A).returncode, 0)
        land._write(self.wt, f"{FOLDER}/sub/deep.md", "changed after it was kept\n")
        self._hook(0)
        done = subprocess.run(
            [sys.executable, "-B", str(land.SPRINT), "lane", "land", "--resume",
             "--worktree", str(self.wt), "--units", A, "--root", str(self.root)],
            capture_output=True, text=True, timeout=600,
            cwd=str(self.root), env=gitutil.git_env(), check=False)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("WARNING", done.stderr)
        self.assertIn(f"{FOLDER}/sub/deep.md", self._flat(done.stderr))
        self.assertTrue(note.is_file())
        self.assertTrue((self.wt / FOLDER / "sub" / "deep.md").is_file())

    def test_a_go_on_the_legacy_note_alone_does_not_pass_a_changed_folder(self) -> None:
        """The folder's note is judged when it exists, so a GO bound to the legacy note's
        digest does not pass a different folder note. MUTANT: either note accepted."""
        self._hand_in(self.wt, A)
        legacy = self.wt / land.LANE / f"{A}-approach.md"
        land._write(legacy.parent, legacy.name, land.NOTE)
        self._record_go(A, "go", legacy)
        self._folder_note(land.NOTE + "\nchanged\n")
        done = self._land(A)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn(str(self.wt / FOLDER / f"{A}-approach.md"), self._flat(done.stderr))

    def test_a_near_miss_beside_the_folder_is_a_leftover(self) -> None:
        """The leftover exemption covers `.sdlc-hand-in/` with its slash and nothing beside it.
        MUTANT: the prefix compared without its trailing slash."""
        self._agreed()
        land._write(self.wt, f"{FOLDER}.bak/x", "x\n")
        done = self._land(A)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        said = self._flat(done.stderr)
        self.assertIn(f"{FOLDER}.bak/x", said)
        self.assertNotIn(f"{FOLDER}/", said)

    def test_a_staged_folder_path_is_refused_before_anything_moves(self) -> None:
        """The folder is not ignored, so `git add -A` could stage it: a staged path under it is
        refused, exit 2, before any commit. MUTANT: no staged check."""
        self._agreed()
        land._git(self.wt, "add", "--", f"{FOLDER}/{A}-approach.md")
        before = land._git(self.root, "rev-parse", "main")
        done = self._land(A)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn(f"{FOLDER}/{A}-approach.md", self._flat(done.stderr))
        self.assertIn("staged", self._flat(done.stderr))
        self.assertEqual(land._git(self.root, "rev-parse", "main"), before)
if __name__ == "__main__":
    unittest.main()
