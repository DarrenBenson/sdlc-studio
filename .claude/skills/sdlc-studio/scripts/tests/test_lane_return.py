"""`sprint lane return` reads a unit's landing state before it returns and prices it.

Every case drives `sprint.py lane return` through `sprint.main` against a throwaway project with
an open run, one bug whose one criterion is `shell true`, and hand-written landings and lane run
records under `sdlc-studio/.local/`: a landing whose `commit.log` records no commit was refused
by the commit hook, and a lane run record that staged nothing is a no-op session.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
from lib import lanes, run_state  # noqa: E402

sprint = loader.load_script("sprint")

UNIT = "BG0001"
COMMITTED = "[main 1a2b3c4] fix(BG0001): the landing\n 1 file changed\n"
REFUSED = "pre-commit: a lane refused the commit\n"


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class LaneReturnLandingStateTests(unittest.TestCase):
    """A return requires the latest landing to have committed, and prices the build session."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = root = Path(self._tmp.name).resolve()
        empty = root / "no-transcripts"
        empty.mkdir()
        self.env = unittest.mock.patch.dict(os.environ, {
            run_state.TRANSCRIPTS_ENV: str(empty), "HOME": str(root / "home"),
            "XDG_DATA_HOME": str(root / "home" / "share"),
            "CLAUDE_CONFIG_DIR": str(root / "home" / "claude")})
        self.env.start()
        self.addCleanup(self.env.stop)
        _write(root, "src/fix.py", "X = 1\n")
        _write(root, f"sdlc-studio/bugs/{UNIT}-x.md",
               f"# {UNIT}: b\n\n> **Status:** Open\n> **Severity:** Low\n"
               f"> **Affects:** src/fix.py\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
               f"### AC1: it behaves as recorded\n\n- **Verify:** shell true\n")
        run_state.open_run(root, batch=[UNIT], goal="g")
        self.run_id = run_state.read(root)["run_id"]
        self.sessions = 0

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def land(self, name: str, log: str) -> None:
        """A landing of the unit kept as `name`, its `commit.log` holding `log`; each one newer
        than the last, as `sprint lane land` keeps them."""
        keep = self.root / "sdlc-studio" / ".local" / "lane" / "landed" / name
        _write(keep, f"{UNIT}-claims.json", "[]\n")
        _write(keep, "commit-msg.txt", f"fix({UNIT}): the landing\n")
        _write(keep, "commit.log", log)
        stamp = time.time() + len(list(keep.parent.iterdir()))
        os.utime(keep, (stamp, stamp))

    def session(self, inputs: int, staged: list[str]) -> Path:
        """A metered lane run record of the unit, `inputs` input tokens, that staged `staged`."""
        self.sessions += 1
        usage = {"input": inputs, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0,
                 "output": 10, "reasoning": 0}
        record = {"unit": UNIT, "run_id": self.run_id, "harness": "claude", "metered": True,
                  "usage_model": "claude-haiku-5-5", "usage": usage, "staged": staged}
        return _write(self.root / lanes.RUN_RECORDS / UNIT,
                      f"2026121{self.sessions}T000000000000Z-0000000{self.sessions}.json",
                      json.dumps(record))

    def lane_return(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = sprint.main(["lane", "return", "--units", UNIT, "--root", str(self.root)])
        return rc, out.getvalue()

    def priced(self) -> list[int]:
        return sorted(r["tokens"] for r in run_state.read(self.root).get(run_state.DELEGATED)
                      or [] if r.get("unit") == UNIT)

    def test_lane_return_reports_only_the_latest_briefs_landed_delivery(self) -> None:
        """AC1. A first build refused at its landing, its repair landed: the return reports the
        repair's delivery and prices only the session that built it, not the no-op before.
        MUTANTS: the refusal read from the first landing rather than the latest (the return
        refused); every session priced (two figures); the no-op priced over the build; the
        refusal check removed (a later refused repair returned)."""
        self.session(900, [])
        self.land("lane-bg0001-a", REFUSED)
        self.session(2000, ["src/fix.py"])
        self.land("lane-bg0001-b", COMMITTED)
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertIn(f"{UNIT}: fixed", out)
        self.assertEqual([2010], self.priced())
        # a further repair session refused at its landing is no landed delivery: no return, and
        # the delivery already priced stands alone
        self.session(4000, ["src/fix.py"])
        self.land("lane-bg0001-c", REFUSED)
        rc, out = self.lane_return()
        self.assertEqual(2, rc, out)
        self.assertEqual([2010], self.priced())

    def test_lane_return_refuses_a_unit_whose_latest_repair_land_was_refused(self) -> None:
        """AC3. The builder's landing committed, the repair's was refused: the return refuses,
        naming the refused landing, and records nothing. MUTANTS: the refusal check removed (exit
        0, `fixed`); the earliest landing read as the latest (exit 0)."""
        self.session(2000, ["src/fix.py"])
        self.land("lane-bg0001-a", COMMITTED)
        self.land("lane-bg0001-b", REFUSED)
        rc, out = self.lane_return()
        self.assertEqual(2, rc, out)
        self.assertIn("lane-bg0001-b", out)
        self.assertIn("refused", out)
        self.assertNotIn(f"{UNIT}: fixed", out)
        self.assertEqual([], self.priced())
        # positive control: the repair lands, and the same return goes through
        self.land("lane-bg0001-c", COMMITTED)
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertEqual([2010], self.priced())

    def test_lane_return_prices_from_the_latest_lane_run_record(self) -> None:
        """AC4. A first no-op session (staged nothing) and the session that built the unit: the
        return prices the build. Two sessions that both staged work are both priced, and a lone
        no-op session is still priced. MUTANTS: only the first record read (900 + 10); the no-op
        kept beside the build (two figures); a repair session dropped beside its builder's."""
        self.session(900, [])
        self.session(2000, ["src/fix.py"])
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertEqual([2010], self.priced())
        self.assertIn("2,010 tokens", out)
        self.assertNotIn("910 tokens", out)
        # a repair session that staged work adds to its builder's
        self.session(3000, ["src/fix.py"])
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertEqual([2010, 3010], self.priced())

    def test_a_lone_no_op_session_is_still_priced(self) -> None:
        """A unit whose only session staged nothing is priced from it: nothing later built it.
        MUTANT: every no-op passed over (nothing priced)."""
        self.session(900, [])
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertEqual([910], self.priced())

    def test_a_record_keeping_no_staged_list_is_never_passed_over(self) -> None:
        """A record with no `staged` list, one written before the list was kept, is priced
        beside a later session that staged work: it cannot be shown a no-op. MUTANT: a record
        with no list read as having staged nothing (only the later session priced)."""
        old = self.session(900, [])
        record = json.loads(old.read_text(encoding="utf-8"))
        del record["staged"]
        old.write_text(json.dumps(record), encoding="utf-8")
        self.session(2000, ["src/fix.py"])
        rc, out = self.lane_return()
        self.assertEqual(0, rc, out)
        self.assertEqual([910, 2010], self.priced())

    def test_a_several_unit_return_refuses_any_unit_whose_landing_was_refused(self) -> None:
        """AC3 across units. A return naming two units, the second's latest landing refused,
        refuses and names that unit, whatever the first's state. MUTANT: only the first named
        unit checked (exit 0)."""
        _write(self.root, "sdlc-studio/bugs/BG0002-y.md",
               "# BG0002: c\n\n> **Status:** Open\n> **Severity:** Low\n"
               "> **Affects:** src/fix.py\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
               "### AC1: it behaves as recorded\n\n- **Verify:** shell true\n")
        self.land("lane-bg0001-a", COMMITTED)
        keep = self.root / "sdlc-studio" / ".local" / "lane" / "landed" / "lane-bg0002-a"
        _write(keep, "BG0002-claims.json", "[]\n")
        _write(keep, "commit.log", REFUSED)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = sprint.main(["lane", "return", "--units", f"{UNIT},BG0002",
                              "--root", str(self.root)])
        self.assertEqual(2, rc, out.getvalue())
        self.assertIn("BG0002's latest landing (lane-bg0002-a)", out.getvalue())


def _bug(uid: str, verify: str, status: str = "Open", extra: str = "") -> str:
    return (f"# {uid}: b\n\n> **Status:** {status}\n> **Severity:** Low\n"
            f"> **Affects:** src/fix.py\n> **Points:** 2\n{extra}\n## Acceptance Criteria\n\n"
            f"### AC1: it behaves as recorded\n\n- **Verify:** {verify}\n")


class NamedWorktreeTests(unittest.TestCase):
    """`lane return` judges at the root, or in the one linked worktree `--worktree` names
    (BG2262). Each fixture is a real repository: a committed bug, `src/fix.py` and its real
    `git worktree add` trees."""

    GREP = "shell grep -q GOOD src/fix.py"

    def setUp(self) -> None:
        self.fresh()

    def fresh(self, verify: str = GREP, root_text: str = "BAD\n", extra: str = "") -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = base = Path(tmp.name).resolve()
        self.root = root = base / "repo"
        (base / "no-transcripts").mkdir()
        _write(base, "gitconfig", "[user]\n\tname = t\n\temail = t@t\n")
        env = unittest.mock.patch.dict(os.environ, {
            run_state.TRANSCRIPTS_ENV: str(base / "no-transcripts"), "HOME": str(base / "home"),
            "XDG_DATA_HOME": str(base / "home" / "share"),
            "XDG_CONFIG_HOME": str(base / "home" / "config"),
            "CLAUDE_CONFIG_DIR": str(base / "home" / "claude"),
            "GIT_CONFIG_GLOBAL": str(base / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1"})
        env.start()
        self.addCleanup(env.stop)
        _write(root, ".gitignore", "sdlc-studio/.local/\n__pycache__/\n.pytest_cache/\n")
        _write(root, "src/fix.py", root_text)
        _write(root, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, verify, extra=extra))
        self.git(root, "init", "-q", "-b", "main")
        self.commit(root, "base")
        run_state.open_run(root, batch=[UNIT], goal="g")

    def git(self, cwd: Path, *args: str) -> str:
        return gitutil.git(list(args), cwd, text=True).stdout

    def commit(self, cwd: Path, message: str) -> None:
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-q", "-m", message)

    def tree(self, name: str, fix: str | None = None, hand_in: str | None = None) -> Path:
        """A linked worktree at `name`, staging `fix` as src/fix.py and a hand-in naming
        `hand_in`."""
        path = self.base / name
        self.git(self.root, "worktree", "add", "-q", "-b", name, str(path))
        if fix is not None:
            _write(path, "src/fix.py", fix)
            self.git(path, "add", "src/fix.py")
        if hand_in:
            _write(path, f"sdlc-studio/.local/lane/{hand_in}-claims.json", "[]\n")
        return path

    def run_return(self, *args: str, root: Path | None = None) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = sprint.main(["lane", "return", "--units", UNIT,
                              "--root", str(root or self.root), *args])
        return rc, out.getvalue(), err.getvalue()

    def snapshot(self) -> dict:
        """Every file under the root's sdlc-studio/, .local included: run state, agent events,
        verify report and artefacts."""
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in sorted((self.root / "sdlc-studio").rglob("*"))
                if p.is_file() and p.suffix != ".lock" and p.name != "outside-text.json"}   # a read cache

    def test_no_worktree_is_judged_unless_it_is_named(self) -> None:
        """AC1. Each worktree the rejections name disagrees with the root, and the return says
        what the root says. MUTANT: any of them judged in the unit's place (the outcome flips)."""
        #  whose work, worktree name, hand-in, landed, root's fix.py, the tree's fix.py
        table = (
            ("its lane run worktree", f"lane-{UNIT.lower()}", None, False, "BAD", "GOOD"),
            ("its builder's hand-in", "agent-a1", UNIT, False, "BAD", "GOOD"),
            ("left over, unit landed since", "agent-a1", UNIT, True, "GOOD", "BAD"),
            ("left over lane run, landed since", f"lane-{UNIT.lower()}", None, True, "BAD", "GOOD"),
            ("a sibling's repair worktree", "lane-bg0002", "BG0002", True, "GOOD", "BAD"),
            ("another lane sharing the file", "agent-b1", None, False, "BAD", "GOOD"),
        )
        for label, name, hand_in, landed, at_root, in_tree in table:
            with self.subTest(label):
                self.fresh(root_text=f"{at_root}\n")
                self.tree(name, f"{in_tree} staged\n", hand_in)
                if landed:
                    keep = self.root / "sdlc-studio" / ".local" / "lane" / "landed" / "lane-x"
                    _write(keep, f"{UNIT}-claims.json", "[]\n")
                    _write(keep, "commit.log", COMMITTED)
                rc, out, err = self.run_return()
                green = at_root == "GOOD"
                self.assertEqual(0 if green else 1, rc, out + err)
                self.assertIn(f"{UNIT}: {'fixed' if green else 'blocked'}", out)
                self.assertIn("ran at the root", out)
                self.assertNotIn(str(self.base / name), out + err)
                self.assertEqual(0 if green else 1, err.count("--worktree <path>"), err)

    def test_a_staged_lane_is_verified_in_the_worktree_named(self) -> None:
        """AC2. A test staged in the worktree and absent from the root is found, by the
        worktree's own artefact, for every unit named, and each return says where it ran."""
        node = "shell python3 tests/test_new.py"
        self.fresh(verify=node)
        _write(self.root, "sdlc-studio/bugs/BG0002-y.md", _bug("BG0002", node))
        self.commit(self.root, "second")
        path = self.tree("agent-a1")
        _write(path, "tests/test_new.py", "assert True\n")
        self.git(path, "add", "tests")
        rc, out, err = self.run_return()
        self.assertEqual(1, rc, out + err)
        rc, out, err = self.run_return("--worktree", str(path), "--units", UNIT, "BG0002")
        self.assertEqual(0, rc, out + err)
        for uid in (UNIT, "BG0002"):
            self.assertRegex(out, f"(?m)^{uid}: fixed .*ran in {re.escape(str(path))}, a look")
        _, out, _ = self.run_return("--worktree", str(path), "--format", "json")
        self.assertEqual(str(path), json.loads(out)[0]["ran_in"])
        # the worktree's artefact is the one judged, and a red one still blocks
        _write(path, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, "shell false"))
        rc, out, err = self.run_return("--worktree", str(path))
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"{UNIT}: blocked (claimed fixed), ran in {path}", out)
        self.assertNotIn("--worktree <path>", err)
        # a landing the hook refused stops a return at the root, never the look
        keep = self.root / "sdlc-studio" / ".local" / "lane" / "landed" / "lane-x"
        _write(keep, f"{UNIT}-claims.json", "[]\n")
        _write(keep, "commit.log", REFUSED)
        self.assertEqual(2, self.run_return()[0])
        _write(path, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, node))
        self.assertEqual(0, self.run_return("--worktree", str(path))[0])

    def test_a_worktrees_artefact_unlocks_no_shell_the_root_refuses(self) -> None:
        """The root's copy is stamped external and the worktree's is not: its shell line stays
        unrun. MUTANT: only the worktree's copy asked (exit 0)."""
        self.fresh(extra="> **Provenance:** external\n")
        path = self.tree("agent-a1", "GOOD\n")
        _write(path, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, self.GREP))
        rc, out, err = self.run_return("--worktree", str(path))
        self.assertEqual(1, rc, out + err)
        self.assertIn("shell execution disabled", out)

    def test_a_path_that_is_no_worktree_is_refused(self) -> None:
        """AC3. Exit 2, the reason said, and nothing under sdlc-studio/ written."""
        self.fresh(root_text="GOOD\n")
        good = self.tree("agent-a1")
        other = self.tree("agent-a2")
        gone = self.tree("agent-gone")
        swapped = self.tree("agent-swapped")
        shutil.rmtree(gone)
        shutil.rmtree(swapped)
        swapped.mkdir()
        self.git(swapped, "init", "-q")
        plain = self.base / "plain"
        plain.mkdir()
        elsewhere = self.base / "elsewhere"
        elsewhere.mkdir()
        self.git(elsewhere, "init", "-q")
        inside = self.root / "nested"
        self.git(self.root, "worktree", "add", "-q", "-b", "nested", str(inside))
        shutil.rmtree(inside)
        inside.mkdir()          # a listed path now holding a directory of the root checkout
        refused = {"missing": self.base / "none", "plain": plain, "another repository": elsewhere,
                   "the root": self.root, "a directory inside a worktree": good / "src",
                   "removed": gone, "replaced by another repository": swapped,
                   "replaced by a plain directory": inside, "empty": ""}
        before = self.snapshot()
        for label, path in refused.items():
            with self.subTest(label):
                cwd = os.getcwd()
                os.chdir(good)          # an empty path must not read as the current directory
                try:
                    rc, out, err = self.run_return("--worktree", str(path))
                finally:
                    os.chdir(cwd)
                self.assertEqual(2, rc, out + err)
                self.assertIn("is not a linked worktree", err)
                self.assertEqual("", out)
        rc, out, err = self.run_return("--worktree", str(good), "--worktree", str(other))
        self.assertEqual(2, rc, out + err)
        self.assertIn("name one --worktree", err)
        # from a linked worktree as the root: the main one is not linked, and itself is the root
        for label, path in (("the main worktree", self.root), ("itself", good)):
            with self.subTest(label):
                rc, out, err = self.run_return("--worktree", str(path), root=good)
                self.assertEqual(2, rc, out + err)
                self.assertIn("is not a linked worktree", err)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(0, self.run_return("--worktree", str(good))[0])

    def test_a_return_from_a_worktree_settles_nothing(self) -> None:
        """AC4. Green or red, nothing under sdlc-studio/ changes: the lane stays in flight, its
        span open, no agent finish, total or verify report, and the status as it was. The return
        at the root is the one that records. MUTANT: the early return removed."""
        self.fresh()
        run_state.record_lane_start(self.root, UNIT, "engineering")
        run_state.record_unit_actual(self.root, UNIT, run_state.UNIT_START_STATUS, False)
        path = self.tree("agent-a1", "GOOD\n")
        before = self.snapshot()
        rc, out, err = self.run_return("--worktree", str(path), "--tokens", "500")
        self.assertEqual(0, rc, out + err)
        self.assertIn("nothing recorded", out)
        self.assertIn("WARNING --tokens not recorded", err)
        self.assertEqual(before, self.snapshot())
        # a finished unit red in the worktree writes no verify report either
        _write(self.root, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, self.GREP, "Fixed"))
        _write(path, "src/fix.py", "BAD\n")
        before = self.snapshot()
        rc, out, err = self.run_return("--worktree", str(path))
        self.assertEqual(1, rc, out + err)
        self.assertEqual(before, self.snapshot())
        # positive control: the same red at the root is recorded, and offers no worktree
        rc, out, err = self.run_return()
        self.assertEqual(1, rc, out + err)
        self.assertNotIn("--worktree <path>", err)
        self.assertEqual([], run_state.lanes_in_flight(self.root))
        self.assertTrue((self.root / "sdlc-studio" / ".local" / "verify-report.json").exists())



class NamedWorktreeEdgeTests(unittest.TestCase):
    """The three edges of a look in a named worktree (BG2265)."""

    GREP = NamedWorktreeTests.GREP
    # the sibling's repository and driver, not its cases, which subclassing would run twice
    fresh, git, commit = NamedWorktreeTests.fresh, NamedWorktreeTests.git, NamedWorktreeTests.commit
    tree, run_return = NamedWorktreeTests.tree, NamedWorktreeTests.run_return

    def test_a_root_copy_that_is_not_utf8_unlocks_no_shell(self) -> None:
        """MUTANT: the root's copy read as empty text when it cannot be decoded, so its external
        stamp is missed and the worktree's shell line runs."""
        self.fresh()
        path = self.tree("agent-a1", "GOOD\n")
        (self.root / "sdlc-studio" / "bugs" / f"{UNIT}-x.md").write_bytes(
            f"# {UNIT}: b\n\n> **Provenance:** external\n\n".encode() + b"\xff\n")
        rc, out, err = self.run_return("--worktree", str(path))
        self.assertEqual(1, rc, out + err)
        self.assertIn("shell execution disabled", out)

    def test_the_three_edges(self) -> None:
        """MUTANTS: the root's stamp asked only when its copy has criteria; a return inside a
        linked worktree said to run at the root; the worktree's top searched for a project kept
        below it."""
        head = f"# {UNIT}: b\n\n> **Status:** Open\n> **Provenance:** external\n"
        for label, body in (("no criteria", ""),
                            ("ungroomed", "\n## Acceptance Criteria\n\n- [ ] {{criterion}}\n")):
            with self.subTest(label):
                self.fresh()
                path = self.tree("agent-a1", "GOOD\n")
                _write(self.root, f"sdlc-studio/bugs/{UNIT}-x.md", head + body)
                _write(path, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, self.GREP))
                rc, out, err = self.run_return("--worktree", str(path))
                self.assertEqual(1, rc, out + err)
                self.assertIn("shell execution disabled", out)
        with self.subTest("run inside a linked worktree"):
            self.fresh()
            path = self.tree("agent-a1", "GOOD\n")
            rc, out, err = self.run_return(root=path)
            self.assertEqual(0, rc, out + err)
            self.assertIn(f"ran at {path}", out)
            self.assertNotIn("ran at the root", out)
            self.assertNotIn("nothing recorded", out)
        with self.subTest("a project below its repository's top"):
            self.fresh()
            mono = self.base / "mono"
            project = mono / "proj"
            _write(mono, ".gitignore", "sdlc-studio/.local/\n")
            _write(project, "src/fix.py", "BAD\n")
            _write(project, f"sdlc-studio/bugs/{UNIT}-x.md", _bug(UNIT, self.GREP))
            self.git(mono, "init", "-q", "-b", "main")
            self.commit(mono, "base")
            run_state.open_run(project, batch=[UNIT], goal="g")
            path = self.base / "mono-wt"
            self.git(mono, "worktree", "add", "-q", "-b", "mono-wt", str(path))
            _write(path, "proj/src/fix.py", "GOOD\n")
            rc, out, err = self.run_return("--worktree", str(path), root=project)
            self.assertEqual(0, rc, out + err)
            self.assertIn(f"ran in {path / 'proj'}, a look", out)


if __name__ == "__main__":
    unittest.main()
