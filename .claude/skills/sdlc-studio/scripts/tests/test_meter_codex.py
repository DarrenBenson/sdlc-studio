"""US1127 (CR0668): a Codex CLI run records its token actual from the store Codex keeps.

`lib/meter_codex.py` reads Codex CLI 0.160.0's state store, `~/.codex/state_5.sqlite`, for the
threads whose working directory is the workspace, and each thread's figure from the last
`token_count` its rollout records. Every test reaches it through the shipped selector,
`run_state.session_tokens`, against a fixture store under a temporary HOME: no test touches the
real `~/.codex`, and `CODEX_HOME` is scrubbed unless a test sets it.

The fixture is built from a session captured on 2026-11-06 (`codex exec --json`, codex-cli
0.160.0), scrubbed of its account identifiers: the `threads` columns the reader reads, as the
build created them, and the rollout's `token_count` event as Codex wrote it.

Pinned here:

* the cached input is split out of `input_tokens`, which includes it, and carried as
  `cache_read`; `tokens` is input + output + cache write (AC1);
* with no `SDLC_STUDIO_HARNESS`, `CODEX_THREAD_ID`, which a real session set in the shell its
  command ran in, chooses Codex, and `codex` is in `token_meters.HARNESSES` (AC2);
* a missing, locked or unreadable store is tokens None with the reason, never zero, and every
  open of the store is read-only (AC3);
* BG1246: `CODEX_HOME` names the store when set, a sibling directory sharing the workspace's
  name as a prefix is not the workspace, a locked store is abandoned within `TIMEOUT_SECONDS` by
  the wall clock, and a read leaves the store's bytes unchanged;
* BG1288: a thread whose working directory is under the lane worktrees (`lanes.RUN_WORKTREES`)
  is left out of the reading, so a lane counts once, through its delegated record; an earlier
  run's lane thread leaves a later run's delegated totals counted; a session in an ordinary
  subdirectory is counted; and only a spawned thread says delegated spend is in the reading;
* BG1280: a reading over threads on two models is named `run_state.SESSION_MODEL_MIXED` and
  carries each model's own components (`run_state.BY_MODEL`), the split summing to the reading.
* a thread that spent tokens, whose rollout is gone and which has not changed since the run's
  first reading, is skipped and named in the basis; the first reading, the one the real
  `open_run` takes, fixes the skipped set for the run, so a rollout pruned during the run makes
  the later reading tokens None and the run total NOT ATTRIBUTABLE, never a wrong figure.

Run from the repo root:
    python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/meter_codex.py
from __future__ import annotations

import contextlib
import json
import os
import sqlite3
import sys

import pytest
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import meter_codex, run_state, token_meters  # noqa: E402

SCRUB = (run_state.TRANSCRIPTS_ENV, *token_meters.selection_variables())
#: The CODEX_ variables a real codex-cli 0.160.0 session set in the shell it ran
#: `env | cut -d= -f1 | sort` in, captured 2026-11-06. A Codex signal must be one of these.
CAPTURED_SESSION_VARIABLES = ("CODEX_CI", "CODEX_PERMISSION_PROFILE",
                              "CODEX_SANDBOX_NETWORK_DISABLED", "CODEX_SESSION_ID",
                              "CODEX_THREAD_ID", "CODEX_VERSION")
#: The captured session's final `token_count`, its `info.total_token_usage` as written.
CAPTURED_USAGE = {"input_tokens": 14524, "cached_input_tokens": 12288,
                  "cache_write_input_tokens": 0, "output_tokens": 5,
                  "reasoning_output_tokens": 0, "total_tokens": 14529}
#: Its `threads.tokens_used`: input + output, the cached input inside it.
CAPTURED_TOKENS_USED = 14529
#: The captured `threads` columns the reader reads, and the spawn edges table, as codex-cli
#: 0.160.0 created them (the account columns `creator_user_id` and `creator_account_id` dropped).
THREADS_DDL = """CREATE TABLE threads (
    id TEXT PRIMARY KEY,
    rollout_path TEXT NOT NULL,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL,
    source TEXT NOT NULL,
    model_provider TEXT NOT NULL,
    cwd TEXT NOT NULL,
    title TEXT NOT NULL,
    tokens_used INTEGER NOT NULL DEFAULT 0,
    cli_version TEXT NOT NULL DEFAULT '',
    model TEXT)"""
EDGES_DDL = """CREATE TABLE thread_spawn_edges (
    parent_thread_id TEXT NOT NULL,
    child_thread_id TEXT NOT NULL PRIMARY KEY,
    status TEXT NOT NULL)"""
THREAD = "01a1b08f-6aa6-7db1-93e7-b71b8ab17ef6"
#: input 14524 less 12288 cached = 2236 uncached, + 5 output + 0 cache write.
TOKENS, CACHED = 2236 + 5 + 0, 12288
#: Slack over `TIMEOUT_SECONDS` for a read of a locked store; SQLite's default wait is 5 s.
MARGIN = 1.5
#: The model the captured session ran on, and a second model a thread may name.
SOL, CODEX_53 = "gpt-6.1-sol", "gpt-5.3-codex"
#: The page that documents each reader's store.
REFERENCE = Path(__file__).resolve().parents[2] / "reference-sprint.md"


def codex_bullet() -> str:
    """The Codex CLI bullet of `reference-sprint.md`, its lines joined."""
    lines = REFERENCE.read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("- **Codex CLI"))
    end = next((i for i in range(start + 1, len(lines)) if not lines[i].startswith("  ")),
               len(lines))
    return " ".join(" ".join(lines[start:end]).split())


def token_count(usage: dict) -> dict:
    """A rollout `token_count` event as the captured session wrote it, rate limits dropped."""
    return {"timestamp": "2026-11-06T11:12:34.856Z", "ordinal": 13, "type": "event_msg",
            "payload": {"type": "token_count", "info": {
                "total_token_usage": usage, "last_token_usage": usage,
                "model_context_window": 475000}}}


def usage(inp: int, out: int) -> dict:
    """A `token_count` total of `inp` input, none of it cached, and `out` output."""
    return {"input_tokens": inp, "cached_input_tokens": 0, "cache_write_input_tokens": 0,
            "output_tokens": out, "reasoning_output_tokens": 0, "total_tokens": inp + out}


class CodexMeterTests(unittest.TestCase):
    """A workspace, a fixture Codex home under a temporary HOME and a scrubbed environment."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.root = base / "repo"
        self.root.mkdir()
        self.home = base / "home"
        self.codex = self.home / ".codex"
        self.codex.mkdir(parents=True)
        self.db = self.codex / meter_codex.STATE_DB
        self.transcripts = base / "transcripts"
        self.transcripts.mkdir()

    def store(self, *threads: tuple, edges: tuple = (), codex: Path | None = None) -> None:
        """The state store in `codex`, by default `~/.codex`, WAL as Codex keeps it, with one
        row per (id, cwd, usage or None, tokens_used[, model]), the model `SOL` unless named,
        and its rollout holding a `session_meta` line and, unless usage is None, the
        `token_count` event."""
        codex = self.codex if codex is None else codex
        codex.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(codex / meter_codex.STATE_DB)
        con.execute("PRAGMA journal_mode=WAL")
        # A second call adds to the store, or replaces a thread's row, as a thread that has
        # grown since the last reading is in Codex's own store.
        for ddl in (THREADS_DDL, EDGES_DDL):
            con.execute(ddl.replace("CREATE TABLE", "CREATE TABLE IF NOT EXISTS", 1))
        for n, (tid, cwd, usage, used, *named) in enumerate(threads):
            rollout = codex / "sessions" / f"rollout-{tid}.jsonl"
            rollout.parent.mkdir(exist_ok=True)
            lines = [{"type": "session_meta", "payload": {"id": tid, "cwd": str(cwd),
                                                          "cli_version": "0.160.0"}}]
            lines += [token_count(usage)] if usage is not None else []
            rollout.write_text("".join(json.dumps(x) + "\n" for x in lines), encoding="utf-8")
            con.execute("INSERT OR REPLACE INTO threads VALUES (?, ?, ?, ?, 'exec', 'openai', ?, "
                        "'OK', ?, '0.160.0', ?)",
                        (tid, str(rollout), 1793963551 + n, 1793963554 + n, str(cwd), used,
                         named[0] if named else SOL))
        con.executemany("INSERT INTO thread_spawn_edges VALUES (?, ?, 'completed')", edges)
        con.commit()
        con.close()

    @contextlib.contextmanager
    def env(self, **values: str):
        """No harness variable and no `CODEX_HOME` but `values`, HOME at the fixture, no Claude
        transcript."""
        with mock.patch.dict(os.environ):
            for v in (*SCRUB, "CODEX_HOME"):
                os.environ.pop(v, None)
            os.environ.update({"HOME": str(self.home), "XDG_DATA_HOME": str(self.home),
                               run_state.TRANSCRIPTS_ENV: str(self.transcripts), **values})
            yield

    def open_run(self, started_at: str) -> None:
        """A run state under the workspace, running since `started_at`."""
        state = run_state.path(self.root)
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text(json.dumps({"run_id": "RUN-X", "started_at": started_at,
                                     "outcome": run_state.RUNNING}), encoding="utf-8")

    def old_and_live(self, started_at: str) -> None:
        """A live thread and an old one that spent tokens, its rollout since removed; the run
        opened at `started_at` (thread rows are updated at 1793963554 + n, 2026-11-06)."""
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("old-thread", self.root, usage(100, 5), 105))
        (self.codex / "sessions" / "rollout-old-thread.jsonl").unlink()
        self.open_run(started_at)

    def test_an_old_thread_whose_rollout_is_gone_is_skipped_and_the_rest_is_read(self) -> None:
        """AC1. Mutants: a missing rollout still refusing the reading, or the old thread's
        tokens counted."""
        self.old_and_live("2026-11-07T00:00:00Z")
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got[token_meters.CACHE_READ]), (TOKENS, CACHED),
                         got.get("reason"))
        self.assertEqual(got["components"]["input"], 2236)

    def test_the_basis_names_each_thread_skipped_for_a_missing_rollout(self) -> None:
        """AC2. Mutants: the skipped thread left unnamed, its count absent, or it kept in
        `threads`."""
        self.old_and_live("2026-11-07T00:00:00Z")
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["threads"], 1)
        self.assertIn("1 thread skipped for a missing rollout", got["basis"])
        self.assertIn("old-thread", got["basis"])
        self.assertNotIn(THREAD, got["basis"].split("skipped")[1])

    def test_a_thread_that_spent_in_this_run_with_no_rollout_is_still_unmetered(self) -> None:
        """AC3. Mutants: a thread updated after the run opened skipped as an old one's."""
        self.old_and_live("2026-11-01T00:00:00Z")
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"])
        self.assertIn("old-thread", got["reason"])
        self.assertIn("rollout-old-thread.jsonl", got["reason"])

    def grow(self, tid: str, usage: dict, used: int) -> None:
        """Thread `tid`'s rollout records `usage` and its row says it changed a minute from now,
        as a thread that spent in the open run is in Codex's own store."""
        rollout = self.codex / "sessions" / f"rollout-{tid}.jsonl"
        rollout.write_text(json.dumps(token_count(usage)) + "\n", encoding="utf-8")
        con = sqlite3.connect(self.db)
        con.execute("UPDATE threads SET tokens_used = ?, updated_at = ? WHERE id = ?",
                    (used, int(time.time()) + 60, tid))
        con.commit()
        con.close()

    def opened_spent_and_closed(self, prune_after_open: bool, old: int = 500) -> dict:
        """A live thread of 1010 tokens and an old one of `old` + 5, its rollout removed before
        the run opens or, with `prune_after_open`, after; then the real `open_run`, the live
        thread growing to 3030, the close stamp and `run_token_total` over the state on disk."""
        self.store(("live", self.root, usage(1000, 10), 1010),
                   ("old-thread", self.root, usage(old, 5), old + 5))
        rollout = self.codex / "sessions" / "rollout-old-thread.jsonl"
        with self.env(SDLC_STUDIO_HARNESS="codex", CODEX_HOME=str(self.codex)):
            if not prune_after_open:
                rollout.unlink()
            run_state.open_run(self.root, batch=["BG0001"], goal="g")
            if prune_after_open:
                rollout.unlink()
            self.grow("live", usage(3000, 30), 3030)
            self.reading = run_state.session_tokens(self.root)
            run_state.stamp_tokens(self.root, "report")
            state = run_state.read(self.root)
        self.assertEqual(state["outcome"], run_state.RUNNING)
        return state

    def test_a_run_opened_beside_an_old_pruned_thread_reports_its_true_spend(self) -> None:
        """AC1 end to end, through the real `open_run`. Mutant: the open-time reading judged
        against a run that is not yet running, so the baseline and the open stamp are tokens
        None and the run total NOT ATTRIBUTABLE."""
        state = self.opened_spent_and_closed(prune_after_open=False)
        self.assertEqual(state[run_state.TOKEN_BASELINE]["tokens"], 1010)
        self.assertEqual([s["tokens"] for s in state[run_state.TOKEN_STAMPS]], [1010, 3030])
        total = run_state.run_token_total(state)
        self.assertEqual(total["tokens"], 2020, total.get("reason"))

    def test_a_rollout_pruned_during_the_run_is_never_a_wrong_number(self) -> None:
        """A thread the open stamp counted, whose rollout goes during the run, makes the later
        reading tokens None and the run total NOT ATTRIBUTABLE, whatever the thread's size.
        Mutant: an old thread skipped at a later reading though an earlier one counted it, which
        gives 1515, or 47985 for an old thread of 50005."""
        for old in (500, 50000):
            with self.subTest(old=old):
                self.setUp()
                state = self.opened_spent_and_closed(prune_after_open=True, old=old)
                self.assertEqual(state[run_state.TOKEN_STAMPS][0]["tokens"], 1010 + old + 5)
                self.assertIsNone(self.reading["tokens"])
                self.assertIn("old-thread", self.reading["reason"])
                total = run_state.run_token_total(state)
                self.assertIsNone(total["tokens"], total)

    def test_an_old_thread_is_judged_against_a_run_only_while_it_runs(self) -> None:
        """With no run running, the reading is the one a run being opened takes, and an old
        thread is judged against the moment of reading; a closed run's start and stamps are not
        read. Mutant: the RUNNING check dropped, so a closed run's stamp, which counted the old
        thread, makes the reading tokens None."""
        self.old_and_live("2026-11-07T00:00:00Z")
        source = f"the Codex state store {self.db} and the rollouts it names"
        run_state.path(self.root).write_text(json.dumps({
            "run_id": "RUN-X", "started_at": "2026-11-07T00:00:00Z", "outcome": run_state.CLOSED[0],
            run_state.TOKEN_STAMPS: [{"tokens": TOKENS + 105, "source": source, "kind": "open",
                                      token_meters.HARNESS: "codex", "basis": "summed"}]}),
            encoding="utf-8")
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got["threads"]), (TOKENS, 1), got.get("reason"))

    def test_an_old_thread_updated_at_the_run_s_start_is_old_and_one_without_a_time_is_not(
            self) -> None:
        """A thread whose `updated_at` equals the run's start has not changed since, and is
        skipped; one whose `updated_at` is not a number is never skipped. Mutants: `>` made `>=`,
        or a value that is not a number taken as old."""
        self.old_and_live("2026-11-07T00:00:00Z")
        con = sqlite3.connect(self.db)
        (updated,) = con.execute("SELECT updated_at FROM threads WHERE id = 'old-thread'").fetchone()
        con.close()
        at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(updated))
        self.open_run(at)
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["tokens"], TOKENS, got.get("reason"))
        con = sqlite3.connect(self.db)
        con.execute("UPDATE threads SET updated_at = 'soon' WHERE id = 'old-thread'")
        con.commit()
        con.close()
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"])
        self.assertIn("rollout-old-thread.jsonl is missing", got["reason"])

    def test_the_run_s_first_reading_fixes_which_threads_are_skipped(self) -> None:
        """A thread the open stamp skipped is skipped at every later reading, its rollout put
        back or not, and one that has changed since the run opened makes the reading tokens None.
        Mutants: a later reading counting a thread its first reading skipped, or skipping one
        that has spent in the run."""
        self.opened_spent_and_closed(prune_after_open=False)
        (self.codex / "sessions" / "rollout-old-thread.jsonl").write_text(
            json.dumps(token_count(usage(500, 5))) + "\n", encoding="utf-8")
        with self.env(SDLC_STUDIO_HARNESS="codex", CODEX_HOME=str(self.codex)):
            got = run_state.session_tokens(self.root)
            self.assertEqual((got["tokens"], got["threads"]), (3030, 1), got.get("reason"))
            self.assertIn(f"1 thread{meter_codex.SKIPPED}old-thread", got["basis"])
            self.grow("old-thread", usage(600, 5), 605)
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"])
        self.assertIn("Codex thread old-thread, skipped by this run's first reading", got["reason"])

    def test_reads_the_captured_session(self) -> None:
        """AC1. Mutants: `input_tokens` booked whole beside the cached input (the cached input
        counted twice), the cached input dropped, `tokens_used` read as the figure, or a thread
        outside the workspace counted."""
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("other", self.root.parent / "elsewhere", CAPTURED_USAGE, 14529))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got[token_meters.CACHE_READ]), (TOKENS, CACHED),
                         got.get("reason"))
        comps = {"input": 2236, "output": 5, "cache_write_5m": 0, "cache_write_1h": 0,
                 "cache_read": 12288}
        self.assertEqual(got["components"], comps)
        self.assertEqual(got["priced"], run_state.price(comps))
        self.assertEqual((got[token_meters.HARNESS], got["selected_by"]),
                         ("codex", token_meters.HARNESS_ENV))
        self.assertEqual((got["threads"], got["model"]), (1, "gpt-6.1-sol"))
        self.assertIn(str(self.db), got["source"])
        self.assertIs(got["includes_subagents"], False)
        self.assertIn("cached", got["basis"])

    def test_a_spawned_thread_and_a_cache_write_are_each_counted_once(self) -> None:
        """AC1. Mutants: a cache write counted inside input and again beside it, a spawned
        thread in the workspace dropped, or a thread that has spent nothing refused."""
        child = {"input_tokens": 3000, "cached_input_tokens": 1000,
                 "cache_write_input_tokens": 500, "output_tokens": 40,
                 "reasoning_output_tokens": 10, "total_tokens": 3040}
        lane = self.root / ".claude" / "worktrees" / "lane"
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("child", lane, child, 3040), ("idle", self.root, None, 0),
                   edges=((THREAD, "child"),))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["components"], {"input": 2236 + 1500, "output": 45,
                                             "cache_write_5m": 500, "cache_write_1h": 0,
                                             "cache_read": 13288}, got.get("reason"))
        self.assertEqual(got["tokens"], 3736 + 45 + 500)
        self.assertEqual(got["threads"], 3)
        self.assertIs(got["includes_subagents"], True)

    def stamped(self, kind: str, at: str) -> dict:
        """One meter reading of the workspace as a run stamps it, at the time `at`."""
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            stamp = run_state._stamp(self.root, kind)
        self.assertIsNotNone(stamp, "the fixture store gave no reading")
        return {**stamp, "at": at}

    def run_actual(self, before: tuple, after: tuple, delegated: tuple) -> tuple[dict, tuple]:
        """The run's meter total and its Tokens actual as `sprint_report` derives it, the store
        holding the threads `before` at the open stamp and `after` at the close, and one
        delegated record per (agent, tokens) in `delegated`."""
        import sprint_report  # noqa: PLC0415 - the report's own reader of the Tokens actual

        self.store(*before)
        opened = self.stamped("open", "2026-11-08T10:00:00Z")
        self.store(*after)
        closed = self.stamped("close", "2026-11-08T11:00:00Z")
        state = {run_state.TOKEN_STAMPS: [opened, closed],
                 run_state.DELEGATED: [{"tokens": t, "agent": a, "unit": "US0001",
                                        "provenance": "harness-output"} for a, t in delegated]}
        total = run_state.run_token_total(state)
        return total, sprint_report._run_tokens_actual(state, total)

    def test_a_lane_worktree_thread_is_counted_once(self) -> None:
        """BG1288 AC1. The workspace's own thread grows 11,000 over the run and a `sprint lane
        run --harness codex` lane's `codex exec` thread, in its worktree under the lane
        worktrees, spends 44,000, which the lane's delegated record also reports. The lane is
        counted once, through its record: the meter's delta is the workspace's 11,000 and says no
        delegated spend is in it. Mutants: the worktree thread summed into the reading as well
        (the observed 99,000), or summed and flagged as holding the delegated spend."""
        lane = self.root / "sdlc-studio" / ".local" / "worktrees" / "lane-us0001"
        total, actual = self.run_actual(
            ((THREAD, self.root, usage(10_000, 1_000), 11_000),),
            ((THREAD, self.root, usage(20_000, 2_000), 22_000),
             ("lane", lane, usage(40_000, 4_000), 44_000)),
            (("lane", 44_000),))
        self.assertEqual((total["tokens"], total["includes_subagents"]), (11_000, False),
                         "the meter's delta leaves the lane's worktree thread out")
        self.assertEqual(actual, (55_000, 1))

    def test_an_earlier_run_s_lane_thread_leaves_the_delegated_totals_counted(self) -> None:
        """BG1288. The store holds an earlier run's lane thread under the lane worktrees, and
        this run's only delegated record is a 30,000-token lane on another harness, so the run
        reads the workspace's 11,000 and the 30,000: 41,000. Mutant: a reading that holds a
        lane-worktree thread from any time says delegated spend is in it, so the report drops
        this run's 30,000 and reads 11,000."""
        lane = self.root / "sdlc-studio" / ".local" / "worktrees" / "lane-us0001"
        old = ("old", lane, usage(40_000, 4_000), 44_000)
        total, actual = self.run_actual(
            ((THREAD, self.root, usage(10_000, 1_000), 11_000), old),
            ((THREAD, self.root, usage(20_000, 2_000), 22_000), old),
            (("claude-lane", 30_000),))
        self.assertEqual(actual, (41_000, 1))
        self.assertEqual((total["tokens"], total["includes_subagents"]), (11_000, False))

    def test_a_subdirectory_session_is_counted_beside_a_delegated_record(self) -> None:
        """BG1288. A Codex session started in an ordinary subdirectory of the workspace, here
        `sdlc-studio/`, which holds the lane worktrees but is not one, spends 5,000 and is
        counted, and the 30,000 of a lane on another harness is added to it: 11,000 + 5,000 +
        30,000 is 46,000. Mutants: a thread off the workspace's own directory taken to hold
        delegated spend (16,000), or a subdirectory thread dropped (41,000), whether every one or
        only those under `sdlc-studio/`."""
        total, actual = self.run_actual(
            ((THREAD, self.root, usage(10_000, 1_000), 11_000),),
            ((THREAD, self.root, usage(20_000, 2_000), 22_000),
             ("sub", self.root / "sdlc-studio", usage(4_000, 1_000), 5_000)),
            (("claude-lane", 30_000),))
        self.assertEqual(actual, (46_000, 1))
        self.assertEqual((total["tokens"], total["includes_subagents"]), (16_000, False))

    def test_a_root_only_reading_holds_no_subagent_spend(self) -> None:
        """BG1288 AC2. Threads whose working directory is the workspace itself, one of them
        named through a link to it, and no spawn edge: the reading says no delegated spend is in
        it. A lane-worktree thread that spends is left out and does not set the flag either.
        Mutants: the flag set for every reading, set for a working directory spelled otherwise
        than the workspace although it is the workspace, or set by a lane-worktree thread. The
        control: a spawn edge naming a counted thread sets it."""
        link = self.root.parent / "link-to-repo"
        link.symlink_to(self.root, target_is_directory=True)
        lane = self.root / "sdlc-studio" / ".local" / "worktrees" / "lane"
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("again", link, usage(1_000, 10), 1_010),
                   ("lane", lane, usage(1_000, 10), 1_010))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["threads"], got["tokens"]), (2, TOKENS + 1_010), got.get("reason"))
        self.assertIs(got["includes_subagents"], False)
        self.store(edges=((THREAD, "again"),))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["threads"], 2, got.get("reason"))
        self.assertIs(got["includes_subagents"], True, "the control: a spawned thread sets it")

    def test_a_two_model_reading_is_split_per_model(self) -> None:
        """BG1280 AC1. Two threads on one model and a third, with a cache write, on another.
        Mutants: the model named `', '.join(sorted(models))`, no split carried, every thread
        booked under the first model's name, or a thread's components booked under another
        thread's model. The control: one model is named as itself, its split the whole."""
        other = {"input_tokens": 3000, "cached_input_tokens": 1000,
                 "cache_write_input_tokens": 500, "output_tokens": 40,
                 "reasoning_output_tokens": 10, "total_tokens": 3040}
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("second", self.root, usage(1_000, 10), 1_010, CODEX_53),
                   ("third", self.root, other, 3040))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
            stamp = run_state._stamp(self.root, "open")
        sol = {"input": 2236 + 1500, "output": 45, "cache_write_5m": 500, "cache_write_1h": 0,
               "cache_read": 13288}
        codex = {"input": 1000, "output": 10, "cache_write_5m": 0, "cache_write_1h": 0,
                 "cache_read": 0}
        self.assertEqual(got["model"], run_state.SESSION_MODEL_MIXED, got.get("reason"))
        self.assertEqual(got[run_state.BY_MODEL], {SOL: sol, CODEX_53: codex})
        self.assertEqual(got["components"], {c: sol[c] + codex[c]
                                             for c in run_state.TOKEN_COMPONENTS})
        self.assertEqual(stamp[run_state.BY_MODEL], {SOL: sol, CODEX_53: codex},
                         "the stamp carries the reader's split, not one it synthesised")
        self.store(("second", self.root, usage(1_000, 10), 1_010, SOL))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["model"], SOL, "the control: one model names itself")
        self.assertEqual(got[run_state.BY_MODEL], {SOL: got["components"]})

    def test_selected_by_the_codex_session_signal(self) -> None:
        """AC2. Mutants: a signal no captured session set (`CODEX_HOME`, say), `codex` left out
        of HARNESSES, or the signal not reaching the scrub list."""
        self.assertIn(token_meters.CODEX, token_meters.HARNESSES)
        self.assertEqual(token_meters.CODEX, "codex")
        signals = token_meters.SIGNALS[token_meters.CODEX]
        self.assertTrue(signals)
        for v in signals:
            self.assertIn(v, CAPTURED_SESSION_VARIABLES, "a signal a real session does not set")
            self.assertIn(v, token_meters.selection_variables())
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED))
        with self.env(CODEX_THREAD_ID=THREAD):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got[token_meters.HARNESS]), (TOKENS, "codex"),
                         got.get("reason"))
        self.assertEqual(got["selected_by"], "the environment (CODEX_THREAD_ID)")
        with self.env(CODEX_HOME=str(self.codex)):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got[token_meters.HARNESS], "codex")
        self.assertIn("the only harness store present", got["selected_by"],
                      "CODEX_HOME signals nothing; the store on disk chose")
        self.db.unlink()
        with self.env(CODEX_HOME=str(self.codex)):
            self.assertEqual(run_state.session_tokens(self.root)[token_meters.HARNESS], "claude")
        with self.env(CODEX_THREAD_ID=THREAD, CLAUDECODE="1"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got["candidates"]), (None, ["claude", "codex"]))

    def test_missing_or_unreadable_store_is_named_and_read_only(self) -> None:
        """AC3. Mutants: a read-write open, a missing store, a locked one or a thread whose
        usage cannot be read booked as zero. How long a lock is waited on is BG1246 AC3's, timed
        by the clock in `test_a_locked_store_is_abandoned_within_the_bound`."""
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"], "a missing store is no reading, never zero")
        self.assertIn(f"no Codex state store sits at {self.db}", got["reason"])

        self.db.write_bytes(b"not a database, " * 64)
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"])
        self.assertIn(f"the Codex state store {self.db} could not be read (DatabaseError)",
                      got["reason"])
        self.db.unlink()

        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED))
        before = self.db.read_bytes()
        real, opens = sqlite3.connect, []

        def spy(database, *args, **kwargs):
            con = real(database, *args, **kwargs)
            try:
                con.execute("CREATE TABLE written_by_the_reader (x)")
                opens.append((str(database), "read-write"))
            except sqlite3.OperationalError:
                opens.append((str(database), "read-only"))
            return con
        with self.env(SDLC_STUDIO_HARNESS="codex"), mock.patch.object(sqlite3, "connect", spy):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["tokens"], TOKENS, got.get("reason"))
        self.assertTrue(opens, "the store was read without being opened")
        for where, how in opens:
            self.assertEqual(how, "read-only", f"{where} was opened for writing")
            self.assertIn("mode=ro", where)
        self.assertEqual(self.db.read_bytes(), before, "the store's bytes changed")

        rollout = self.codex / "sessions" / f"rollout-{THREAD}.jsonl"
        rollout.unlink()
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"], "a thread that spent tokens is never read as zero")
        self.assertIn(f"Codex thread {THREAD}'s rollout {rollout} is missing", got["reason"])
        overlap = {**CAPTURED_USAGE, "total_tokens": 14529 + 12288}
        rollout.write_text(json.dumps(token_count(overlap)) + "\n", encoding="utf-8")
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"], "a total whose parts may overlap is refused")
        self.assertIn("records a total_tokens that is not input_tokens + output_tokens",
                      got["reason"])

        holder = sqlite3.connect(self.db)
        self.addCleanup(holder.close)
        holder.execute("PRAGMA locking_mode=EXCLUSIVE")
        holder.execute("BEGIN EXCLUSIVE")
        with self.env(SDLC_STUDIO_HARNESS="codex"), \
                mock.patch.object(meter_codex, "TIMEOUT_SECONDS", 0.05):
            got = run_state.session_tokens(self.root)
        self.assertIsNone(got["tokens"], "a locked store is no reading, never zero")
        self.assertIn(f"the Codex state store {self.db} could not be read (OperationalError)",
                      got["reason"])
        self.assertLessEqual(meter_codex.TIMEOUT_SECONDS, 2)
        holder.rollback()
        holder.close()

        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.home)
        self.assertIsNone(got["tokens"])
        self.assertIn("holds no thread whose working directory is", got["reason"])


    def test_codex_home_names_the_store(self) -> None:
        """BG1246 AC1. Mutants: `codex_home` reading only HOME, `CODEX_HOME` honoured by the
        reading but not by the store the selection looks for, HOME's store preferred when both
        exist, or an empty `CODEX_HOME` taken for a directory."""
        relocated = self.home.parent / "relocated-codex"
        moved = {**CAPTURED_USAGE, "input_tokens": 20000, "total_tokens": 20005}
        self.store((THREAD, self.root, moved, 20005), codex=relocated)
        self.codex.rmdir()
        with self.env(SDLC_STUDIO_HARNESS="codex", CODEX_HOME=str(relocated)):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["tokens"], 20000 - CACHED + 5, got.get("reason"))
        self.assertIn(str(relocated / meter_codex.STATE_DB), got["source"])
        with self.env(CODEX_HOME=str(relocated)):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got[token_meters.HARNESS]),
                         (20000 - CACHED + 5, "codex"), got.get("reason"))
        self.assertIn("the only harness store present", got["selected_by"])

        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED))
        with self.env(SDLC_STUDIO_HARNESS="codex", CODEX_HOME=str(relocated)):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["tokens"], 20000 - CACHED + 5, "a stale ~/.codex was read instead")
        for unset in ({}, {"CODEX_HOME": ""}):
            with self.env(SDLC_STUDIO_HARNESS="codex", **unset):
                got = run_state.session_tokens(self.root)
            self.assertEqual(got["tokens"], TOKENS, (unset, got.get("reason")))
            self.assertIn(str(self.db), got["source"])
        self.assertIn("`CODEX_HOME`, else `~/.codex`", codex_bullet())

    def test_a_sibling_prefix_workspace_is_not_this_repo_s(self) -> None:
        """BG1246 AC2. Mutant: the workspace boundary read as a bare prefix,
        `startswith(workspace)`, which books `<base>/repo-old`'s thread to `<base>/repo`."""
        sibling = self.root.parent / f"{self.root.name}-old"
        sibling.mkdir()
        other = {**CAPTURED_USAGE, "input_tokens": 30000, "total_tokens": 30005}
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED),
                   ("sibling", sibling, other, 30005))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(self.root)
        self.assertEqual((got["tokens"], got["threads"]), (TOKENS, 1), got.get("reason"))
        with self.env(SDLC_STUDIO_HARNESS="codex"):
            got = run_state.session_tokens(sibling)
        self.assertEqual((got["tokens"], got["threads"]), (30000 - CACHED + 5, 1),
                         "the sibling's own thread is readable, so only the boundary kept it out")

    @pytest.mark.serial_only
    @pytest.mark.boundary_only
    def test_a_locked_store_is_abandoned_within_the_bound(self) -> None:
        """BG1246 AC3. Mutants: `timeout=TIMEOUT_SECONDS` dropped from the store's open, so a
        locked store is waited on for SQLite's default 5 s, or `timeout=0`, so a lock Codex holds
        for a moment is not waited on at all. The wait is timed, never read off the constant."""
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED))
        holder = sqlite3.connect(self.db)
        self.addCleanup(holder.close)
        holder.execute("PRAGMA locking_mode=EXCLUSIVE")
        holder.execute("BEGIN EXCLUSIVE")
        bound = 0.2
        with self.env(SDLC_STUDIO_HARNESS="codex"), \
                mock.patch.object(meter_codex, "TIMEOUT_SECONDS", bound):
            began = time.monotonic()
            got = run_state.session_tokens(self.root)
            waited = time.monotonic() - began
        self.assertIsNone(got["tokens"], "a locked store is no reading, never zero")
        self.assertIn(f"the Codex state store {self.db} could not be read (OperationalError)",
                      got["reason"])
        self.assertLess(waited, bound + MARGIN, f"a lock bounded at {bound} s held {waited:.2f} s")
        self.assertGreaterEqual(waited, bound / 2, "the lock was not waited on at all")

    def test_a_read_leaves_the_store_s_bytes_unchanged(self) -> None:
        """BG1246 AC4. Mutants: the store's open losing `mode=ro`, so the write this test tries
        through each connection the reader opens lands in the store, or the module docstring or
        `reference-sprint.md` keeping 'never opened for writing' with nothing said of the files
        a read creates."""
        self.store((THREAD, self.root, CAPTURED_USAGE, CAPTURED_TOKENS_USED))
        for suffix in ("-wal", "-shm"):
            self.assertFalse(Path(f"{self.db}{suffix}").exists(), "the store was not closed")
        before, listed = self.db.read_bytes(), set(os.listdir(self.codex))
        real, opened = sqlite3.connect, []

        def writer(database, *args, **kwargs):
            con = real(database, *args, **kwargs)
            opened.append(str(database))
            with contextlib.suppress(sqlite3.OperationalError):
                con.execute("CREATE TABLE written_by_the_reader (x)")
            return con
        with self.env(SDLC_STUDIO_HARNESS="codex"), mock.patch.object(sqlite3, "connect", writer):
            got = run_state.session_tokens(self.root)
        self.assertEqual(got["tokens"], TOKENS, got.get("reason"))
        self.assertTrue(opened, "the store was read without being opened")
        self.assertEqual(self.db.read_bytes(), before, "a read changed the store's bytes")
        self.assertLessEqual(set(os.listdir(self.codex)) - listed,
                             {f"{meter_codex.STATE_DB}-wal", f"{meter_codex.STATE_DB}-shm"},
                             "a read left a file beside the store other than SQLite's own")
        for where, text in (("the module docstring", " ".join(meter_codex.__doc__.split())),
                            ("reference-sprint.md", codex_bullet())):
            self.assertNotIn("never opened for writing", text, where)
            for said in ("never written", "`-wal`", "`-shm`"):
                self.assertIn(said, text, f"{where} does not say {said!r}")


NOW = 1796000000.5


class ReferenceSpentRunTests(unittest.TestCase):
    """`_reference` agrees with the run state about which run is open."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.root.mkdir()
        self.db = Path(tmp.name) / "state.sqlite"

    def spent_run(self, **close: object) -> None:
        """A run state still saying `running`, started 2026-11-07, whose first Codex reading
        skipped `old-thread`, and which carries the close artefact `close`."""
        state = run_state.path(self.root)
        state.parent.mkdir(parents=True, exist_ok=True)
        first = {"source": str(self.db), "harness": token_meters.CODEX,
                 "basis": f"Codex{meter_codex.SKIPPED}old-thread"}
        state.write_text(json.dumps({
            "run_id": "RUN-X", "started_at": "2026-11-07T00:00:00Z",
            "outcome": run_state.RUNNING, run_state.TOKEN_BASELINE: first, **close}),
            encoding="utf-8")

    def test_a_spent_run_still_marked_running_is_not_the_open_run(self) -> None:
        """AC1. Mutants: `_reference` testing the outcome string alone, or testing only one
        close artefact."""
        for close in ({"ended_at": "2026-11-08T00:00:00Z"}, {"handoff": {"to": "next"}}):
            with self.subTest(close=close):
                self.spent_run(**close)
                with mock.patch.object(meter_codex, "time") as clock:
                    clock.time.return_value = NOW
                    when, skip = meter_codex._reference(self.root, str(self.db))
                self.assertEqual(when, NOW)
                self.assertIsNone(skip)

    def test_a_running_state_with_no_run_id_is_no_open_run(self) -> None:
        """A running state that never minted a `run_id` is spent as `run_state.is_spent`
        judges it, so the reference is the time now and nothing is skipped, not the recorded
        start. Mutant: `is_spent` dropping its `run_id` test."""
        self.spent_run()
        state = run_state.path(self.root)
        data = json.loads(state.read_text(encoding="utf-8"))
        del data["run_id"]
        state.write_text(json.dumps(data), encoding="utf-8")
        with mock.patch.object(meter_codex, "time") as clock:
            clock.time.return_value = NOW
            when, skip = meter_codex._reference(self.root, str(self.db))
        self.assertEqual((when, skip), (NOW, None))

    def test_a_run_with_no_close_artefact_is_still_the_open_run(self) -> None:
        """A running state with no close artefact keeps its start time and skip set."""
        self.spent_run()
        when, skip = meter_codex._reference(self.root, str(self.db))
        self.assertEqual(when, 1794009600.0)
        self.assertEqual(skip, {"old-thread"})

    def test_a_running_run_whose_only_close_artefact_is_empty_is_open(self) -> None:
        """An empty `ended_at` is no close artefact, as `is_spent` reads it."""
        self.spent_run(ended_at="")
        when, skip = meter_codex._reference(self.root, str(self.db))
        self.assertEqual((when, skip), (1794009600.0, {"old-thread"}))

    def test_no_run_state_at_all_judges_against_now(self) -> None:
        """With no run state file the reference is the time now and nothing is skipped."""
        with mock.patch.object(meter_codex, "time") as clock:
            clock.time.return_value = NOW
            when, skip = meter_codex._reference(self.root, str(self.db))
        self.assertEqual((when, skip), (NOW, None))


if __name__ == "__main__":
    unittest.main()
