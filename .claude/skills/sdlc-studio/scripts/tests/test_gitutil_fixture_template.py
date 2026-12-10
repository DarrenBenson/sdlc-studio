"""The committed-repository fixture is built once per process and copied per test (US1431).

Three setups used to pay for `git init`, `git add` and `git commit` on every test: the lane
fixture, the transition coverage-gate repository and the engagement-floor helpers. They now copy
`gitutil.committed_repo`'s template. Each test here builds its repositories under `tempfile`.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gitutil  # noqa: E402

FILES = {"a.txt": "one\n", "dir/b.txt": "two\n"}


class _Spy:
    """Record every git subcommand `gitutil.git` is asked to run while the block is active."""

    def __enter__(self) -> list:
        self.calls: list = []
        real = gitutil.subprocess.run

        def run(cmd, *a, **kw):
            self.calls.append(list(cmd[1:]))
            return real(cmd, *a, **kw)

        self._patch = mock.patch.object(gitutil.subprocess, "run", side_effect=run)
        self._patch.start()
        return self.calls

    def __exit__(self, *exc) -> None:
        self._patch.stop()


def _verbs(calls: list) -> list:
    return [c[0] for c in calls]


class CommittedRepoTemplateTests(unittest.TestCase):

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name).resolve()
        self.addCleanup(self._tmp.cleanup)

    def _head(self, repo: Path) -> str:
        return gitutil.git(["rev-parse", "HEAD"], repo, text=True).stdout.strip()

    def _dirty(self, repo: Path) -> bool:
        return gitutil.git(["diff-index", "--quiet", "HEAD"], repo, check=False).returncode != 0

    def test_a_copy_is_one_commit_on_main_holding_exactly_the_files(self) -> None:
        repo = gitutil.committed_repo(self.base / "r", FILES)
        branch = gitutil.git(["symbolic-ref", "--short", "HEAD"], repo, text=True).stdout.strip()
        self.assertEqual("main", branch)
        count = gitutil.git(["rev-list", "--count", "HEAD"], repo, text=True).stdout.strip()
        self.assertEqual("1", count)
        listed = gitutil.git(["ls-files"], repo, text=True).stdout.split()
        self.assertEqual(sorted(FILES), sorted(listed))
        self.assertEqual("two\n", (repo / "dir/b.txt").read_text(encoding="utf-8"))

    def test_a_copy_reads_clean_and_an_unrefreshed_copy_reads_dirty(self) -> None:
        repo = gitutil.committed_repo(self.base / "r", FILES)
        self.assertFalse(self._dirty(repo), "the refreshed copy reads dirty to plumbing")
        raw = gitutil._copy_template(self.base / "raw", FILES, True)
        self.assertTrue(self._dirty(raw), "control: without the refresh the copy reads clean, "
                                          "so the refresh proves nothing")

    def test_a_second_call_for_one_file_set_runs_no_init_or_commit(self) -> None:
        gitutil.committed_repo(self.base / "first", FILES)
        with _Spy() as calls:
            gitutil.committed_repo(self.base / "second", FILES)
        self.assertNotIn("init", _verbs(calls))
        self.assertNotIn("commit", _verbs(calls))

    def test_copies_share_no_state(self) -> None:
        one = gitutil.committed_repo(self.base / "one", FILES)
        two = gitutil.committed_repo(self.base / "two", FILES)
        before = self._head(two)
        (one / "c.txt").write_text("c\n", encoding="utf-8")
        gitutil.git(["add", "-A"], one)
        gitutil.git(["commit", "-q", "-m", "more"], one)
        self.assertNotEqual(before, self._head(one))
        self.assertEqual(before, self._head(two))
        fresh = gitutil.committed_repo(self.base / "three", FILES)
        self.assertEqual(before, self._head(fresh), "the template itself was committed to")
        self.assertFalse((fresh / "c.txt").exists())

    def test_an_in_place_write_to_a_tracked_file_reaches_no_other_copy(self) -> None:
        one = gitutil.committed_repo(self.base / "one", FILES)
        with open(one / "a.txt", "w", encoding="utf-8") as fh:
            fh.write("changed in place\n")
        fresh = gitutil.committed_repo(self.base / "fresh", FILES)
        self.assertEqual("one\n", (fresh / "a.txt").read_text(encoding="utf-8"))
        self.assertEqual("one\n", (gitutil._template(FILES, True) / "a.txt").read_text(encoding="utf-8"))

    def test_the_template_lives_under_the_temp_root(self) -> None:
        template = gitutil._template(FILES, True).resolve()
        temp_root = Path(tempfile.gettempdir()).resolve()
        self.assertTrue(template.is_relative_to(temp_root), f"{template} is not under {temp_root}")
        self.assertTrue(gitutil._template_root().is_relative_to(temp_root))

    def test_a_failed_template_build_does_not_poison_the_next_call(self) -> None:
        files = {"fail-once.txt": "x\n"}
        real = gitutil.git
        seen: list = []

        def flaky(args, cwd, *a, **kw):
            if args[0] == "commit" and not seen:
                seen.append(1)
                raise subprocess.CalledProcessError(1, ["git", *args])
            return real(args, cwd, *a, **kw)

        before = sorted(p.name for p in gitutil._template_root().iterdir())
        with mock.patch.object(gitutil, "git", side_effect=flaky):
            with self.assertRaises(subprocess.CalledProcessError):
                gitutil.committed_repo(self.base / "first", files)
            self.assertEqual(before, sorted(p.name for p in gitutil._template_root().iterdir()),
                             "the failed build left its partial directory behind")
            repo = gitutil.committed_repo(self.base / "second", files)
            again = gitutil.committed_repo(self.base / "third", {"other.txt": "o\n"})
        self.assertEqual(["fail-once.txt"], gitutil.git(["ls-files"], repo, text=True).stdout.split())
        self.assertEqual(["other.txt"], gitutil.git(["ls-files"], again, text=True).stdout.split())

    def test_a_different_file_set_gets_its_own_template(self) -> None:
        other = gitutil.committed_repo(self.base / "o", {"z.txt": "z\n"})
        listed = gitutil.git(["ls-files"], other, text=True).stdout.split()
        self.assertEqual(["z.txt"], listed)
        self.assertNotEqual(gitutil._template(FILES, True),
                            gitutil._template({"z.txt": "z\n"}, True))

    def test_an_uncommitted_repo_has_no_commit(self) -> None:
        repo = gitutil.committed_repo(self.base / "e", commit=False)
        r = gitutil.git(["rev-parse", "--verify", "-q", "HEAD"], repo, check=False)
        self.assertNotEqual(0, r.returncode)

    def test_the_template_build_is_confined_from_an_exported_victim(self) -> None:
        victim = self.base / "victim"
        victim.mkdir()
        gitutil.git(["init", "-q", "-b", "main"], victim)
        (victim / "v.txt").write_text("v\n", encoding="utf-8")
        gitutil.git(["add", "-A"], victim)
        gitutil.git(["commit", "-q", "-m", "victim"], victim)
        head = self._head(victim)
        index = (victim / ".git" / "index").read_bytes()
        # the repository and index variables `gitutil` lists, pointed at the victim; the names
        # are taken from that list rather than written out, so no second scrub list exists here
        names = [n for n in gitutil.REPO_LOCATING_GIT_VARS if n in ("GIT_" + "DIR", "GIT_INDEX_" + "FILE")]
        self.assertEqual(2, len(names))
        env = {n: str(victim / ".git" / ("index" if "INDEX" in n else "")).rstrip("/") for n in names}
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import gitutil;"
                "gitutil.committed_repo(sys.argv[2], {'fresh.txt': 'f\\n'})")
        r = subprocess.run([sys.executable, "-B", "-c", code, str(HERE), str(self.base / "c")],
                           env={**os.environ, **env}, capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual(head, self._head(victim))
        self.assertEqual(index, (victim / ".git" / "index").read_bytes())
        listed = gitutil.git(["ls-files"], self.base / "c", text=True).stdout.split()
        self.assertEqual(["fresh.txt"], listed)


class TemplateAdoptionTests(unittest.TestCase):

    def test_the_lane_fixture_runs_no_git_init_or_commit(self) -> None:
        import test_lane_land as lane
        first = lane._LaneFixture("setUp")
        first.setUp()
        first.tearDown()
        second = lane._LaneFixture("setUp")
        with _Spy() as calls:
            second.setUp()
        try:
            verbs = _verbs(calls)
            for banned in ("init", "add", "commit"):
                self.assertNotIn(banned, verbs, f"the lane fixture ran git {banned}: {calls}")
            self.assertLessEqual(len(calls), 3, calls)
            self.assertEqual("main", gitutil.git(["rev-parse", "--abbrev-ref", "main"],
                                                 second.root, text=True).stdout.strip())
        finally:
            second.tearDown()

    def test_the_coverage_gate_base_commit_holds_the_files_written_before_the_copy(self) -> None:
        import json
        import test_transition as trans
        with tempfile.TemporaryDirectory() as d:
            fixture = trans.CoverageGateTests("_repo")
            root = fixture._repo(Path(d))
            base = json.loads((root / "sdlc-studio" / ".local" / "run-state.json")
                              .read_text(encoding="utf-8"))["base_ref"]
            held = gitutil.git(["ls-tree", "-r", "--name-only", base], root, text=True).stdout.split()
            self.assertEqual(6, len(held), held)
            self.assertIn("src/thing.py", held)
            numstat = gitutil.git(["diff", "--numstat", base, "HEAD"], root, text=True).stdout.split()
            self.assertEqual(["4", "0", "src/thing.py"], numstat)

    def test_transition_and_engagement_floor_setups_copy_the_template(self) -> None:
        import test_engagement_floor as floor
        import test_transition as trans
        for helper in (trans._git_repo, floor._init_repo):
            with tempfile.TemporaryDirectory() as d:
                helper(Path(d) / "warm")
            with tempfile.TemporaryDirectory() as d:
                with _Spy() as calls:
                    helper(Path(d) / "again")
            self.assertNotIn("init", _verbs(calls), helper)
            self.assertNotIn("config", _verbs(calls), helper)
        text = (HERE / "test_engagement_floor.py").read_text(encoding="utf-8")
        self.assertEqual(1, len(re.findall(r"def (?:_init_repo|_repo)\(", text)),
                         "a duplicated repository helper is left in test_engagement_floor.py")
        self.assertEqual(123, len(re.findall(r"    def test_", text)))
        trans_text = (HERE / "test_transition.py").read_text(encoding="utf-8")
        self.assertEqual(211, len(re.findall(r"    def test_", trans_text)))


if __name__ == "__main__":
    unittest.main()
