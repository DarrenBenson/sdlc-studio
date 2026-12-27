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
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import gitutil  # noqa: E402
import test_sprint_drive as walk  # noqa: E402
import test_sprint_drive_step as step_fixture  # noqa: E402
from lib import lanes, run_state, sdlc_md  # noqa: E402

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


class WorktreeReturnTests(step_fixture._StepFixture):  # noqa: SLF001
    """A return before the landing runs where the lane's work is staged (US1386): the shipped
    `lane return` and `lane land` over a real repository, worktree and hook."""

    NEW = "src/new_check.py"

    def setUp(self) -> None:
        super().setUp()
        self.unit = step_fixture.A
        path = sdlc_md.find_by_id(self.root, self.unit)[0]
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("> **Affects:** ", f"> **Affects:** {self.NEW}, ")
                        .replace("shell true", f"shell test -f {self.NEW}"), encoding="utf-8")
        gitutil.git(["add", "-A", "--", "sdlc-studio"], self.root)
        gitutil.git(["commit", "-qm", "groom"], self.root)

    def stage_test(self, wt: Path) -> None:
        walk._write(wt, self.NEW, "CHECK = 1\n")  # noqa: SLF001
        gitutil.git(["add", "--", self.NEW], wt)

    def returned(self) -> tuple[int, str, str]:
        return self.run_sprint("lane", "return", "--units", self.unit)

    def test_a_staged_lane_is_verified_in_its_worktree(self) -> None:
        wt = self.builder("a1", self.unit, "A = 2\n")
        self.stage_test(wt)
        self.assertFalse((self.root / self.NEW).exists())

        rc, out, err = self.returned()
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"AC1: passed, run in the worktree {wt}", out)

        rc, out, err = self.run_sprint("lane", "land", "--worktree", str(wt), "--units",
                                       self.unit)
        self.assertEqual(0, rc, out + err)
        rc, out, err = self.returned()
        self.assertEqual(0, rc, out + err)
        self.assertIn("AC1: passed, run at the root", out)

    def test_a_lane_with_no_hand_in_is_found_by_the_files_it_stages(self) -> None:
        wt = self.base / "agent-b1"
        gitutil.git(["worktree", "add", "-q", "-b", "agent-b1", str(wt), "main"], self.root)
        self.stage_test(wt)
        rc, out, err = self.returned()
        self.assertEqual(0, rc, out + err)
        self.assertIn(f"run in the worktree {wt}", out)

    def test_two_worktrees_that_could_be_the_lane_s_leave_it_at_the_root(self) -> None:
        for name in ("agent-b1", "agent-b2"):
            wt = self.base / name
            gitutil.git(["worktree", "add", "-q", "-b", name, str(wt), "main"], self.root)
            self.stage_test(wt)
        rc, out, err = self.returned()
        self.assertEqual(1, rc, out + err)
        self.assertIn(f"{self.unit}: blocked (claimed fixed), run at the root: 2 worktrees", out)


if __name__ == "__main__":
    unittest.main()
