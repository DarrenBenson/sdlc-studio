"""BG2236: a run's cost counts each session that ran it once, and no session that did not.

Every case runs over a throwaway HOME whose harness projects store holds the fixture sessions,
each one transcript `<session id>.jsonl`, with `CLAUDE_CODE_SESSION_ID` naming the one running.
Stamps are taken by `run_state.stamp_tokens`, the reading every shipped command takes, and the
figures are read back through `sprint.py cost --anatomy` and the sprint report. Expected spend is
formed here from the fixture's own usages.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/run_state.py
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
import time
import unittest
import unittest.mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace

_usage = meter._usage
#: what a session had spent before the run opened, then one message of each session inside it
BEFORE = _usage(11, 110, 0, 1_100, 11_000)
FIRST = _usage(20, 200, 0, 2_000, 20_000)
SECOND = _usage(30, 300, 0, 3_000, 30_000)
THIRD = _usage(40, 400, 0, 4_000, 40_000)
STRANGER = _usage(900, 9_000, 0, 90_000, 900_000)
SESSION_A, SESSION_B, SESSION_C = "aaaa-1111", "bbbb-2222", "cccc-3333"


class _Store(meter._Case):
    """An open run in a fixture repository, its sessions filed under a throwaway HOME."""

    def setUp(self) -> None:
        super().setUp()
        self.ws = meter._Workspace(self.tmp / "ws", agents=False)
        shutil.rmtree(self.ws.tx.dir)
        home = self.tmp / "home"
        env = unittest.mock.patch.dict(os.environ, {"HOME": str(home)})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(self.rs.TRANSCRIPTS_ENV, None)
        os.environ.pop(self.rs.SESSION_ID_ENV, None)
        self.projects = home / ".claude" / "projects"
        self.own = self.projects / self.rs.harness_project_slug(self.ws.root)

    def says(self, session: str, msg_id: str, usage: dict, at: datetime | None = None,
             folder: Path | None = None) -> Path:
        path = (folder or self.own) / f"{session}.jsonl"
        meter._Transcripts._append(path, meter._Transcripts._records(
            msg_id, usage, at or datetime.now(timezone.utc) - timedelta(milliseconds=2), "/elsewhere"))
        return path

    @staticmethod
    def earlier() -> datetime:
        return datetime.now(timezone.utc) - timedelta(hours=1)

    def running(self, session: str) -> None:
        os.environ[self.rs.SESSION_ID_ENV] = session

    def stamp(self, kind: str = "report") -> dict:
        got = self.rs.stamp_tokens(self.ws.root, kind)
        self.assertIsNotNone(got, "premise: the meter gives a reading")
        return got

    def total(self) -> dict:
        return self.rs.run_token_total(self.ws.state())

    def cost(self, *argv: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = meter._live("sprint").main(["cost", "--anatomy", *argv,
                                             "--root", str(self.ws.root)])
        self.assertEqual(0, rc, out.getvalue())
        return out.getvalue()

    def anatomy(self) -> dict:
        return json.loads(self.cost("--format", "json"))

    def section(self, key: str) -> dict:
        return next(s for s in self.ws.page()["sections"] if s["key"] == key)

    def coverage(self) -> str:
        return self.section("cost")["figures"]["token_coverage"]["value"]

    def open(self) -> None:
        """An open run begun a minute ago, so a record written a second ago falls inside it."""
        self.ws.open()
        self.rs.update(self.ws.root, started_at=(datetime.now(timezone.utc)
                       - timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def handed_over(self) -> None:
        """Session A, begun before the run, opens it and works; session B takes it up."""
        self.says(SESSION_A, "msg_before", BEFORE, self.earlier())
        self.running(SESSION_A)
        self.open()
        self.says(SESSION_A, "msg_first", FIRST)
        self.stamp("handoff")
        self.running(SESSION_B)
        self.says(SESSION_B, "msg_second", SECOND)
        self.stamp()


class RunCostTests(_Store):
    def test_each_session_that_ran_it_is_counted_once_and_no_other(self) -> None:
        """MUTANTS: a session's earlier spend counted (no window-open reading); the newest
        transcript read in place of the named one (the stranger's joins the total)."""
        self.says(SESSION_C, "msg_stranger", STRANGER)
        self.handed_over()
        self.says(SESSION_C, "msg_stranger_2", STRANGER)
        self.stamp()
        total = self.total()
        self.assertEqual(meter._sum(FIRST, SECOND), total["components"])
        self.assertEqual([f"{SESSION_A}.jsonl", f"{SESSION_B}.jsonl"],
                         [Path(s).name for s in total["sessions"]])
        self.assertIsNone(total["floor"])

    def test_a_link_and_its_transcript_are_one_session(self) -> None:
        """A run stamped through a link before the meter recorded real paths, then stamped by
        the transcript's own path. MUTANTS: the sessions grouped by source string (the real
        path's opening reading is added a second time); the sources not made one before they
        are digested (the report reads two sessions)."""
        self.says(SESSION_A, "msg_before", BEFORE, self.earlier())
        self.running(SESSION_A)
        self.open()
        self.says(SESSION_A, "msg_first", FIRST)
        self.stamp("handoff")
        real = self.own / f"{SESSION_A}.jsonl"
        link = self.tmp / "linked" / f"{SESSION_A}.jsonl"
        link.parent.mkdir()
        link.symlink_to(real)
        state = self.ws.state()
        for row in [*state[self.rs.TOKEN_STAMPS], state[self.rs.TOKEN_BASELINE]]:
            row["source"] = str(link)
        self.rs.write(self.ws.root, state)
        self.says(SESSION_A, "msg_second", SECOND)
        # the retro's reading is of the same meter as the baseline named through the link
        retro = meter._live("retro").run_attributed_tokens(self.ws.root, meter.RETRO)
        self.assertEqual(meter._tokens(meter._sum(FIRST, SECOND)), retro.get("measured_tokens"),
                         retro)
        stamp = self.stamp()
        self.assertEqual(str(real.resolve()), stamp["source"], "the real path is recorded")
        total = self.total()
        self.assertEqual(meter._sum(FIRST, SECOND), total["components"])
        self.assertEqual(1, total["session_count"])
        self.assertIn("1 session(s)", self.coverage())
        self.assertEqual(meter._tokens(meter._sum(FIRST, SECOND)),
                         self.section("cost")["figures"]["tokens_total"]["value"])
        # a new run, read through the link and then by its own path: one session
        os.environ[self.rs.TRANSCRIPTS_ENV] = str(link.parent)
        self.assertEqual(str(real.resolve()), self.stamp()["source"])


class SessionIdTests(_Store):
    def test_the_named_session_is_read_wherever_it_is_filed(self) -> None:
        """MUTANTS: the id looked for in the repository's own folder alone; the newest file of
        a named folder preferred to the named one; the id read from the process and not the
        `env` given; an id that is not a plain name joined to a path."""
        other = self.projects / "-another-project"
        named = self.says(SESSION_B, "msg_named", SECOND, folder=other)
        newest = self.says(SESSION_C, "msg_newest", STRANGER)
        os.utime(named, (1, 1))
        self.running(SESSION_B)
        self.open()
        reading = self.rs.session_tokens(self.ws.root)
        self.assertEqual(str(named.resolve()), reading["source"])
        self.assertEqual(str(named.resolve()), self.stamp("handoff")["source"])
        self.assertIn(f"Cost anatomy of {SESSION_B}", self.cost())
        # a folder the operator names: the named transcript in it, over a newer one
        pinned = self.tmp / "pinned"
        inside = self.says(SESSION_B, "msg_pinned", FIRST, folder=pinned)
        later = self.says(SESSION_C, "msg_later", STRANGER, folder=pinned)
        os.utime(inside, (1, 1))
        os.environ[self.rs.TRANSCRIPTS_ENV] = str(pinned)
        self.assertEqual(str(inside.resolve()),
                         self.rs.session_tokens(self.ws.root)["source"])
        del os.environ[self.rs.TRANSCRIPTS_ENV]
        # the id comes from the `env` given
        main, _folder, _why = self.rs.resolve_session(
            self.ws.root, pinned, {self.rs.SESSION_ID_ENV: SESSION_C})
        self.assertEqual(later.resolve(), main)
        # with no such transcript, or an id that is not a name, the search by age is as it was
        for sid in ("dddd-4444", "../-another-project/" + SESSION_B, ""):
            main, _folder, _why = self.rs.resolve_session(
                self.ws.root, None, {self.rs.SESSION_ID_ENV: sid})
            self.assertEqual(newest.resolve(), main, sid)


class CoverageTests(_Store):
    def test_the_report_names_each_session_and_its_share(self) -> None:
        """MUTANTS: the sessions counted and not named; the shares swapped or formed over one
        session; a page without the mark naming them (a signed page would move)."""
        sr = meter._live("sprint_report")
        self.handed_over()
        one, two = (meter._tokens(meter._parts(u)) for u in (FIRST, SECOND))
        line = self.coverage()
        self.assertTrue(line.startswith("2 session(s): "), line)
        portable = self.rs.portable  # the page names each session as its record does
        for session, tokens in ((SESSION_A, one), (SESSION_B, two)):
            name = portable(str((self.own / f"{session}.jsonl").resolve()), self.ws.root)
            self.assertIn(f"{name} {tokens:,} tokens ({round(100 * tokens / (one + two), 1)}%)",
                          line)
        before = sr.build_report(self.ws.root, meter.RETRO, session_shares_rule=False)
        cost = next(s for s in before["sections"] if s["key"] == "cost")
        self.assertEqual("2 session(s)", cost["figures"]["token_coverage"]["value"])
        for page in (before, self.ws.page()):
            check = sr.revalidate(self.ws.root, sr.file_report(self.ws.root, page))
            self.assertTrue(check["valid"], check["changes"])


class LostRecordsTests(_Store):
    def compacted(self, session: str, keep: str) -> None:
        """`session`'s transcript rewritten to hold only the records of message `keep`."""
        path = self.own / f"{session}.jsonl"
        kept = [ln for ln in path.read_text(encoding="utf-8").splitlines() if f'"{keep}"' in ln]
        path.write_text("".join(f"{ln}\n" for ln in kept), encoding="utf-8")
        time.sleep(0.02)  # what is written next is later than the last reading

    def test_a_reading_taken_before_records_went_is_carried_forward(self) -> None:
        """MUTANTS: no re-read at a new stamp (the lost spend vanishes); the lost part carried
        again at the next stamp (counted twice); the floor left off the total, the cost command,
        the report or the checklist; a whole second session called a floor."""
        self.handed_over()
        self.assertIsNone(self.total()["floor"], "a whole session begun inside the run")
        self.says(SESSION_B, "msg_third", THIRD)
        self.stamp()
        self.compacted(SESSION_B, "msg_third")
        fourth = _usage(5, 50, 0, 500, 5_000)
        self.says(SESSION_B, "msg_fourth", fourth)
        spent = meter._sum(FIRST, SECOND, THIRD, fourth)
        # read before any stamp is taken: the held reading carries it, and the table agrees
        held = self.anatomy()
        self.assertEqual(spent, held["total"]["components"])
        rows = {r["role"]: r for r in held["roles"]}
        self.assertEqual(meter._parts(SECOND), rows["carried forward"]["components"])
        self.stamp()
        total = self.total()
        self.assertEqual(spent, total["components"])
        self.assertEqual(spent, {c: sum(m[c] for m in total["by_model"].values())
                                 for c in meter.COMPONENTS})
        # what was carried stays carried: later spend is counted on top of it, once
        fifth = _usage(7, 70, 0, 700, 7_000)
        time.sleep(0.02)
        self.says(SESSION_B, "msg_fifth", fifth)
        for _again in range(2):
            self.stamp()
            total = self.total()
            self.assertEqual(meter._sum(FIRST, SECOND, THIRD, fourth, fifth),
                             total["components"])
        self.assertIn(f"a floor, not the whole: {SESSION_B}.jsonl", total["floor"])
        self.assertIn(total["floor"], total["basis"])
        self.assertIn("a floor, not the whole", self.cost())
        self.assertIn("a floor, not the whole", self.coverage())
        self.assertIn("a floor, not the whole", self.ws.checklist_cost()["detail"])
        self.assertIn("a floor, not the whole", self.ws.close_cost())
        dollars = self.ws.row(self.ws.page(), "Dollar cost")["est_basis"]["value"]
        self.assertIn("a lower bound, a floor", dollars)

    def lose_in_a(self) -> None:
        """A run handed A to B, after which A's transcript loses its counted message."""
        self.handed_over()
        time.sleep(0.02)
        self.says(SESSION_A, "msg_tail", THIRD)
        self.compacted(SESSION_A, "msg_tail")

    def test_a_session_not_being_stamped_is_looked_at_too(self) -> None:
        """MUTANTS: only the stamped session checked; a figure added to the other session; the
        records after its last stamp left unsaid; the amount of them dropped."""
        self.lose_in_a()
        self.stamp()
        total = self.total()
        self.assertEqual(meter._sum(FIRST, SECOND), total["components"], "its figure stands")
        short = f"a floor, not the whole: {SESSION_A}.jsonl no longer holds all"
        self.assertIn(short, total["floor"])
        tail = self.rs.price(meter._parts(THIRD))
        self.assertIn(f"{SESSION_A}.jsonl holds {tail:,} priced tokens", total["floor"])
        for said in (self.cost(), self.ws.checklist_cost()["detail"], self.ws.close_cost()):
            self.assertIn(short, said)
        self.assertIn("a floor, not the whole", self.coverage())
        self.assertIn("a lower bound, a floor",
                      self.ws.row(self.ws.page(), "Dollar cost")["est_basis"]["value"])
        # the tracked record keeps what was found, and names no session file
        text = self.rs.file_tracked(self.ws.root, self.ws.state()).read_text(encoding="utf-8")
        self.assertIn('"short": true', text)
        self.assertNotIn(SESSION_A, text)

    def test_stamps_with_no_extents_are_read_again(self) -> None:
        """MUTANT: a session whose stamps record no file extents passed as whole."""
        self.lose_in_a()
        state = self.ws.state()
        for row in state[self.rs.TOKEN_STAMPS]:
            row.pop(self.rs.READ_EXTENT, None)
        self.rs.write(self.ws.root, state)
        self.stamp()
        self.assertIn("no longer holds all", self.total()["floor"])

    def test_a_session_that_only_wrote_on_is_said_to_have(self) -> None:
        """MUTANTS: records after a whole session's last stamp unsaid; a session that came
        back and counted them still named."""
        self.handed_over()
        time.sleep(0.02)
        self.says(SESSION_A, "msg_on", THIRD)
        self.stamp()
        total = self.total()
        self.assertEqual(meter._sum(FIRST, SECOND), total["components"])
        self.assertIn(f"{SESSION_A}.jsonl holds", total["floor"])
        self.assertNotIn("no longer holds", total["floor"])
        self.running(SESSION_A)
        self.stamp()
        total = self.total()
        self.assertEqual(meter._sum(FIRST, SECOND, THIRD), total["components"])
        self.assertIsNone(total["floor"])

    def test_a_gone_session_could_not_be_checked(self) -> None:
        """MUTANTS: a gone transcript passed as whole; what was found before it went dropped."""
        self.handed_over()
        (self.own / f"{SESSION_A}.jsonl").unlink()
        self.stamp()
        self.assertEqual(f"not known to be whole: {SESSION_A}.jsonl could not be checked: its "
                         f"transcript is gone or cannot be read", self.total()["floor"])
        self.says(SESSION_A, "msg_tail", THIRD)  # shortened, seen, then gone
        self.stamp()
        (self.own / f"{SESSION_A}.jsonl").unlink()
        self.stamp()
        floor = self.total()["floor"]
        for part in ("a floor, not the whole", "no longer holds all", "could not be checked",
                     "priced tokens of records written after"):
            self.assertIn(part, floor)

    def test_a_closing_reading_held_and_not_written_carries(self) -> None:
        """MUTANTS: `total_closing_on` carrying nothing, or looking at no other session."""
        self.lose_in_a()
        self.says(SESSION_B, "msg_more", THIRD)
        self.compacted(SESSION_B, "msg_more")
        got = self.rs.total_closing_on(self.ws.state(), self.rs.session_tokens(self.ws.root))
        self.assertEqual(meter._sum(FIRST, SECOND, THIRD), got["components"])
        self.assertIn(f"{SESSION_A}.jsonl no longer holds all", got["floor"])

    def test_a_run_on_its_legacy_baseline_alone_carries(self) -> None:
        """MUTANT: the legacy-baseline branch carrying nothing."""
        self.says(SESSION_A, "msg_before", BEFORE, self.earlier())
        self.running(SESSION_A)
        self.open()
        self.says(SESSION_A, "msg_first", FIRST)
        state = self.ws.state()
        state[self.rs.TOKEN_BASELINE] = {k: v for k, v in self.stamp().items()
                                         if k not in (self.rs.READ_EXTENT, "kind")}
        state[self.rs.TOKEN_STAMPS] = []
        self.compacted(SESSION_A, "msg_first")
        self.says(SESSION_A, "msg_second", SECOND)
        got = self.rs.run_token_total(state, self.rs.session_tokens(self.ws.root))
        self.assertEqual(meter._sum(SECOND), got["components"])
        self.assertIn("a floor, not the whole", got["floor"])

    def test_the_retro_reading_carries(self) -> None:
        """MUTANT: the retro's reading not carried forward."""
        self.handed_over()
        self.running(SESSION_A)
        self.says(SESSION_A, "msg_on", THIRD)
        self.stamp()
        self.compacted(SESSION_A, "msg_on")
        self.says(SESSION_A, "msg_last", BEFORE)
        got = meter._live("retro").run_attributed_tokens(self.ws.root, meter.RETRO)
        self.assertEqual(meter._tokens(meter._sum(FIRST, THIRD, BEFORE)),
                         got.get("measured_tokens"), got)

    def test_two_other_harness_sessions_of_one_file_name_stay_two(self) -> None:
        """MUTANT: a unit's span ends matched by file name alone, whatever the harness."""
        def row(source: str, kind: str, n: int) -> dict:
            comps = {**dict.fromkeys(self.rs.TOKEN_COMPONENTS, 0), "input": n}
            return {"tokens": n, "source": source, "kind": kind, "at": "2026-01-01T00:00:00Z",
                    self.rs.HARNESS: "copilot", "priced": n, "components": comps,
                    "subagents": True}
        one, two = "/x/s1/events.jsonl", "/x/s2/events.jsonl"
        state = {"batch": ["US0001"], self.rs.TOKEN_STAMPS: [
            row(one, "open", 100), row(one, "unit-start", 150), row(two, "open", 10),
            row(two, "unit-end", 10), row(one, "report", 150)],
            self.rs.UNIT_ACTUALS: {"US0001": {"start_source": one, "start_tokens": 50,
                                              "tokens": 0, "open": False}}}
        spans = meter._live("sprint")._unit_priced_spans
        self.assertEqual({"US0001": None}, spans(state))
        # a span read from one of them is still read
        state[self.rs.TOKEN_STAMPS][3:3] = [row(one, "unit-end", 170)]
        state[self.rs.UNIT_ACTUALS]["US0001"]["tokens"] = 20
        self.assertEqual({"US0001": 20}, spans(state))

    def test_a_tracked_record_names_no_session_file(self) -> None:
        """MUTANT: the newest stamp's file extents filed with the record."""
        self.handed_over()
        stamps = self.ws.state()[self.rs.TOKEN_STAMPS]
        self.assertTrue(any(self.rs.READ_EXTENT in s for s in stamps), "premise")
        text = self.rs.file_tracked(self.ws.root, self.ws.state()).read_text(encoding="utf-8")
        self.assertNotIn(SESSION_A, text)
        self.assertNotIn(SESSION_B, text)


if __name__ == "__main__":
    unittest.main()
