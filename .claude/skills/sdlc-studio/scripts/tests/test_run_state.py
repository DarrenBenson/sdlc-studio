"""BG0236: the run's session-token baseline - the reading `open_run` stamps so a close can
report what THIS run spent rather than what the session has spent.

The harness transcript is one cumulative meter per session. Without a baseline the second
sprint closed in a session books the first sprint's tokens as its own, and the third books
both; that shipped 341,450 and then 472,691 tokens per point against a measured ~25,000/pt
rate, twice corrected by hand afterwards.

The properties pinned here are the writer's half:

* a FRESH run is stamped with the meter reading and the session it was read from;
* a RE-PLAN of the open run leaves that reading alone (moving it forward mid-run would
  discount everything spent before the re-cut);
* every later write PRESERVES it - `update`, a review round, `close_run`, the archive
  (L-0156: an upsert that rewrites a whole record erases the field it was told to keep);
* an unreadable session leaves it ABSENT rather than zero, and never fails the plan.

The reading half - what a close does with a missing baseline - is pinned in `test_retro.py`
(`TokenCaptureIsAttributedToTheRun`).

Run from the repo root:
    python3 -m unittest discover -s .claude/skills/sdlc-studio/scripts/tests -k run_state
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# gitutil is the TESTS' confined-git helper, so it sits beside this module, not in scripts/.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
import test_meter_reads_true as meter  # noqa: E402 - the harness transcript fixture, shared
import test_session_meter_identity as sessions  # noqa: E402 - a run's sessions under a fixture HOME
from lib import run_state, token_meters  # noqa: E402

#: The process environment with no harness named or signalled, for the whole module: every
#: fixture here that reads the meter means Claude's transcript, and the harness running the suite
#: (Cursor, Copilot, OpenCode) must not choose another reader for it (US0986).
_NO_HARNESS = mock.patch.dict(os.environ)


def setUpModule() -> None:
    _NO_HARNESS.start()
    for name in token_meters.selection_variables():
        os.environ.pop(name, None)


def tearDownModule() -> None:
    _NO_HARNESS.stop()


class TokenBaselineTests(unittest.TestCase):
    """The baseline `open_run` stamps, and everything that must not lose it."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        env = mock.patch.dict(os.environ, {"SDLC_STUDIO_TRANSCRIPTS": str(self.transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.tmp.cleanup)

    def _meter(self, tokens: int, name: str = "s1.jsonl") -> Path:
        """Append `tokens` to a session transcript - the harness meter running on."""
        p = self.transcripts / name
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"message": {"usage": {"input_tokens": tokens}}}) + "\n")
        return p

    def _baseline(self) -> dict | None:
        return run_state.read(str(self.root)).get(run_state.TOKEN_BASELINE)

    def test_run_state_open_run_stamps_the_session_meter_and_its_source(self) -> None:
        src = self._meter(120_000)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        base = self._baseline()
        self.assertEqual(base["tokens"], 120_000)
        self.assertEqual(base["source"], str(src))
        self.assertTrue(base["at"], "the reading is timestamped")

    def test_run_state_replanning_an_open_run_leaves_its_baseline_alone(self) -> None:
        self._meter(100_000)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        self._meter(400_000)                       # the run spends while it is open
        # A mid-run re-cut that KEEPS the open run's work and pulls one more unit in: an
        # overlapping re-plan, which accumulates (a disjoint one is refused - see
        # DisjointBatchIsRefusedTests).
        run_state.open_run(str(self.root), batch=["BG0001", "BG0002"])
        self.assertEqual(self._baseline()["tokens"], 100_000,
                         "a re-plan must not discount what the run has already spent")
        self.assertEqual(run_state.read(str(self.root))["batch"], ["BG0001", "BG0002"])

    def test_run_state_the_next_run_takes_a_fresh_baseline(self) -> None:
        self._meter(100_000)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        self._meter(900_000)                       # the first run's spend
        run_state.close_run(str(self.root), run_state.GOAL_REACHED)
        run_state.open_run(str(self.root), batch=["BG0002"], goal="g2")
        self.assertEqual(self._baseline()["tokens"], 1_000_000,
                         "the second run starts from where the first one left the meter")

    def test_run_state_the_baseline_survives_every_later_write(self) -> None:
        # L-0156: `update` and `close_run` rewrite the whole record. Each is a chance to drop
        # the field, and a dropped baseline reads exactly like a run opened before it existed.
        self._meter(250_000)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        run_state.update(str(self.root), appetite={"minutes": 90, "units": 6})
        self.assertEqual(self._baseline()["tokens"], 250_000, "update dropped it")
        closed = run_state.close_run(str(self.root), run_state.GOAL_REACHED, handoff="HO0001")
        self.assertEqual(self._baseline()["tokens"], 250_000, "the close dropped it")
        self.assertEqual(closed[run_state.TOKEN_BASELINE]["tokens"], 250_000)
        archived = run_state.read_archived(str(self.root), closed["run_id"])
        self.assertEqual(archived[run_state.TOKEN_BASELINE]["tokens"], 250_000,
                         "the archived record carries the baseline too")

    def test_run_state_an_unreadable_session_leaves_the_baseline_absent(self) -> None:
        # No transcript at all: the plan must still open its run, and the baseline must be
        # None rather than 0 - a zero baseline would make the close publish the whole
        # session total as the sprint's own cost, which is the defect.
        with mock.patch.dict(os.environ, {"SDLC_STUDIO_TRANSCRIPTS": str(self.root / "nope")}):
            state = run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        self.assertTrue(state["run_id"], "the run still opens")
        self.assertIsNone(state[run_state.TOKEN_BASELINE])

    def test_run_state_a_session_with_no_usage_yet_leaves_the_baseline_absent(self) -> None:
        # A deliberate false negative, stated where it is made: a transcript that exists but
        # carries no usage has a true baseline of zero, and this refuses to assume it. The
        # sprint then reports NOT ATTRIBUTABLE - a lost measurement, never a wrong one.
        (self.transcripts / "s1.jsonl").write_text('{"type": "meta"}\n', encoding="utf-8")
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        self.assertIsNone(self._baseline())

    def test_run_state_a_run_nobody_opened_has_no_baseline(self) -> None:
        self._meter(700_000)
        run_state.update(str(self.root), goal="g")
        self.assertIsNone(self._baseline(), "no fabricated baseline on a blank record")

    def test_run_state_the_baseline_field_is_declared_in_fields(self) -> None:
        # FIELDS documents the record; a field the module writes but does not list there is
        # a field the next reader of this module does not know exists.
        self.assertIn(run_state.TOKEN_BASELINE, run_state.FIELDS)


class DelegatedSpendIsSuppliedNotMeasured(unittest.TestCase):
    """BG0252: the session transcript records the MAIN THREAD only.

    Measured on one live transcript: 6,624,813 tokens of usage, of which sidechain records
    accounted for zero. So a fan-out sprint's delegated agents are invisible to the meter, and
    the run that published 439,982 had spent at least 1,227,816. A delegated total therefore
    cannot be measured here; it can only be SUPPLIED - each agent reports its own total when it
    finishes - and the record keeps that distinction, exactly as the mutation ledger separates a
    registered claim from a re-run measurement.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _open(self) -> dict:
        return run_state.open_run(str(self.root), batch=["BG0001"], goal="g")

    def test_a_delegated_total_is_recorded_against_the_run_and_marked_supplied(self) -> None:
        self._open()
        rec = run_state.record_delegated_tokens(str(self.root), 198_734, agent="cluster-1")
        self.assertEqual(rec["tokens"], 198_734)
        self.assertEqual(rec["agent"], "cluster-1")
        self.assertEqual(rec["provenance"], run_state.SUPPLIED,
                         "a figure an agent reported is a claim, never a meter reading")
        state = run_state.read(str(self.root))
        self.assertEqual(run_state.delegated_total(state), 198_734)

    def test_delegated_totals_accumulate_rather_than_overwrite(self) -> None:
        # the live shape: four cluster agents finish one after another, each reporting its own
        self._open()
        for n, tokens in enumerate((198_734, 220_109, 163_373, 205_618)):
            run_state.record_delegated_tokens(str(self.root), tokens, agent=f"a{n}")
        state = run_state.read(str(self.root))
        self.assertEqual(len(run_state.delegated_records(state)), 4)
        self.assertEqual(run_state.delegated_total(state), 787_834)

    def test_a_total_nobody_can_attribute_to_a_run_is_not_recorded(self) -> None:
        self.assertIsNone(run_state.record_delegated_tokens(str(self.root), 1_000),
                          "a spend counted against no run cannot be joined to anything later")

    def test_a_non_positive_total_is_refused_rather_than_recorded_as_zero(self) -> None:
        self._open()
        for bad in (0, -5, None, "lots", True):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                run_state.record_delegated_tokens(str(self.root), bad)
        self.assertEqual(run_state.delegated_total(run_state.read(str(self.root))), 0)

    def test_the_records_survive_a_close_and_the_archive(self) -> None:
        # L-0156 again: every whole-record rewrite is a chance to drop the field
        self._open()
        run_state.record_delegated_tokens(str(self.root), 300_000, agent="reviewer")
        run_state.update(str(self.root), appetite={"minutes": 90})
        closed = run_state.close_run(str(self.root), run_state.GOAL_REACHED, handoff="HO0001")
        self.assertEqual(run_state.delegated_total(closed), 300_000)
        archived = run_state.read_archived(str(self.root), closed["run_id"])
        self.assertEqual(run_state.delegated_total(archived), 300_000)

    def test_a_malformed_entry_is_skipped_rather_than_poisoning_the_total(self) -> None:
        self._open()
        run_state.record_delegated_tokens(str(self.root), 100_000)
        run_state.update(str(self.root), **{run_state.DELEGATED: [
            {"tokens": 100_000}, "not a record", {"tokens": "lots"}, {"tokens": 50_000}]})
        state = run_state.read(str(self.root))
        self.assertEqual(run_state.delegated_total(state), 150_000)

    def test_the_delegated_field_is_declared_in_fields(self) -> None:
        self.assertIn(run_state.DELEGATED, run_state.FIELDS)


class ARunIdIsUniqueByConstructionNotByLuck(unittest.TestCase):
    """BG0253: the RUN id was minted with no collision check at all.

    `short_ulid` is 6 timestamp characters - roughly a 17-minute bucket - plus 2 random ones, so
    two mints milliseconds apart collide about once in 1,024, and its own docstring says the
    allocator's glob-retry is the real backstop. The RUN id path never went through one, so the
    commit gate failed at random on an unchanged tree (`'RUN-01KY38CE' == 'RUN-01KY38CE'`), and
    the underlying risk is worse than a flaky test: two runs sharing an identity in the telemetry
    and velocity records.

    The generator cannot provide uniqueness, so the ALLOCATOR does - checked against the runs
    this project has already recorded. That is what makes "two consecutive mints differ" a
    property rather than a 1-in-1,024 bet, and it is the reason these tests drive the generator
    with a CONSTANT: an inequality test that only passes because a random suffix happened to
    differ would also pass a generator returning the same id every time.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _next_run(self) -> str:
        """Close the open run and open the next one, as a cycle boundary does."""
        if run_state.read(str(self.root)).get("run_id"):
            run_state.close_run(str(self.root), run_state.GOAL_REACHED)
        return run_state.open_run(str(self.root), batch=["BG0001"], goal="g")["run_id"]

    def test_a_constant_generator_still_mints_two_different_run_ids(self) -> None:
        from lib import sdlc_md
        with mock.patch.object(sdlc_md, "short_ulid", return_value="AAAA1111"):
            first, second = self._next_run(), self._next_run()
        self.assertEqual(first, "RUN-AAAA1111")
        self.assertNotEqual(second, first,
                            "the second run took an id the first one already holds")

    def test_the_clashing_mint_is_retried_rather_than_extended_immediately(self) -> None:
        """The cheap path first, exactly as `mint_v3_id` does: retry the generator, and only
        extend the suffix when it keeps clashing."""
        from lib import sdlc_md
        with mock.patch.object(sdlc_md, "short_ulid",
                               side_effect=["AAAA1111", "AAAA1111", "BBBB2222"]):
            self.assertEqual(self._next_run(), "RUN-AAAA1111")
            self.assertEqual(self._next_run(), "RUN-BBBB2222")

    def test_an_archived_run_s_id_is_never_minted_again(self) -> None:
        """The archive is the register of every run this project has opened, and it outlives the
        live file - so it, not the live record alone, is what the mint is checked against."""
        from lib import sdlc_md
        with mock.patch.object(sdlc_md, "short_ulid", return_value="AAAA1111"):
            first = self._next_run()
            self._next_run()                      # first is now archived
            third = self._next_run()
        self.assertNotIn(first, {third}, "an archived run's identity was handed out twice")
        self.assertEqual(len({r["run_id"] for r in run_state.archived(str(self.root))}), 2)

    def test_an_ordinary_mint_is_not_disturbed_by_the_check(self) -> None:
        ids = {self._next_run() for _ in range(5)}
        self.assertEqual(len(ids), 5)
        self.assertTrue(all(i.startswith("RUN-") for i in ids))

    # -- the fallback, which was the one candidate nobody checked ---------------------
    def test_the_extended_fallback_is_checked_against_taken_too(self) -> None:
        """The Resolution claims "unique BY CONSTRUCTION, not by luck". It was luck: after 16
        clashes the mint returned `RUN-{new_ulid()[:12]}` with no check at all, so driving BOTH
        generators constant produced a duplicate. Found by the independent review of
        RUN-01KY3MFX."""
        from lib import sdlc_md
        with mock.patch.object(sdlc_md, "short_ulid", return_value="AAAA1111"), \
                mock.patch.object(sdlc_md, "new_ulid",
                                  side_effect=["BBBB2222CCCC"] * 1 + ["DDDD3333EEEE"] * 40):
            first, second = self._next_run(), self._next_run()
        self.assertEqual(first, "RUN-AAAA1111")
        self.assertEqual(second, "RUN-BBBB2222CCCC")
        self.assertNotEqual(second, first)

    def test_both_generators_constant_refuses_rather_than_returning_a_duplicate(self) -> None:
        """When even the extended suffix cannot produce a free id, that is a broken generator,
        not an unlucky one. Handing back a known duplicate would merge two runs' telemetry,
        archive and velocity records - the data problem this allocator exists to prevent - so it
        RAISES and names why."""
        from lib import sdlc_md
        # both generators pinned to the SAME value, so the extended suffix is no escape either
        with mock.patch.object(sdlc_md, "short_ulid", return_value="AAAA1111ZZZZ"), \
                mock.patch.object(sdlc_md, "new_ulid", return_value="AAAA1111ZZZZ"):
            self.assertEqual(self._next_run(), "RUN-AAAA1111ZZZZ")
            with self.assertRaises(RuntimeError) as ctx:
                self._next_run()
        self.assertIn("duplicate", str(ctx.exception))

    def test_the_outgoing_run_is_excluded_even_when_the_archive_missed_it(self) -> None:
        """`open_run` archives the outgoing run before minting, so passing it in is usually
        redundant - and a mutant replacing that line with `pass` killed nothing. It is kept for
        the case the redundancy does not cover: an archive write that did not happen (a
        read-only or full `.local`) leaves the register without the run being replaced, and this
        is then the only thing between the new run and its predecessor's identity. Pinned
        directly, since no path through `open_run` can reach it."""
        from lib import sdlc_md
        with mock.patch.object(sdlc_md, "short_ulid", return_value="AAAA1111"):
            minted = run_state._mint_run_id(str(self.root), {"run_id": "RUN-AAAA1111"})
        self.assertNotEqual(minted, "RUN-AAAA1111",
                            "the outgoing run's identity was handed to its successor")


class SessionTokenReaderTests(unittest.TestCase):
    """`session_tokens` is the ONE meter reader, shared by the baseline stamp and the close.
    Its own contract - cache reads excluded, a stated reason when it cannot read - is pinned
    through `retro.harness_tokens` in `test_retro.py`; what matters here is that the two are
    literally the same function, so they cannot drift apart."""

    def test_run_state_reader_is_the_same_object_retro_exposes(self) -> None:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import retro
        self.assertIs(retro.harness_tokens, run_state.session_tokens)
        self.assertEqual(retro.TRANSCRIPTS_ENV, run_state.TRANSCRIPTS_ENV)


class MalformedTranscriptTests(unittest.TestCase):
    """A malformed transcript record must not abort the plan, and must not produce a short total.

    Found by the adversarial review of RUN-01KY2K5R. The reader summed `int(usage.get(k) or 0)`
    under a clause catching only OSError, so one non-numeric usage value raised TypeError out of
    `session_tokens`, through `_session_baseline` (which also caught only OSError) and out of
    `open_run` - so `sprint plan --write` minted no run at all and wrote no run-state.json. Both
    docstrings claimed otherwise: "Never raises: a plan must not fail because a transcript was
    unreadable", and a documented return shape of {"tokens": None, "reason"}.

    The transcript format is the harness's, not this project's, and it has moved before - the
    reader already probes two shapes. So the clause is the whole family, matching what
    `archived()._index` in the same module learned from its own repairs.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        env = mock.patch.dict(os.environ, {"SDLC_STUDIO_TRANSCRIPTS": str(self.transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.tmp.cleanup)

    def _write(self, *records: str) -> None:
        (self.transcripts / "s1.jsonl").write_text("".join(r + "\n" for r in records),
                                                   encoding="utf-8")

    def test_a_malformed_usage_value_reports_a_reason_instead_of_raising(self) -> None:
        self._write(json.dumps({"message": {"usage": {"input_tokens": ["oops"],
                                                      "output_tokens": 5}}}))
        cap = run_state.session_tokens(str(self.root))          # must not raise
        self.assertIsNone(cap["tokens"])
        self.assertIn("malformed", cap["reason"])

    def test_every_malformed_shape_is_handled_not_just_the_one_that_was_reported(self) -> None:
        """The clause is the family, not the shape that prompted it. A list, a dict and a
        non-numeric string each reach `int()` by a different route."""
        for bad in (["oops"], {"a": 1}, "not-a-number"):
            with self.subTest(bad=bad):
                self._write(json.dumps({"message": {"usage": {"input_tokens": bad}}}))
                cap = run_state.session_tokens(str(self.root))
                self.assertIsNone(cap["tokens"], f"{bad!r} produced a number")

    def test_a_malformed_record_refuses_the_total_rather_than_returning_a_short_one(self) -> None:
        """Skipping the bad record would return a quietly SHORT total, and a short baseline
        inflates the delta measured against it - a wrong number, which is the expensive failure.
        The good record's 900,000 must NOT come back on its own."""
        self._write(json.dumps({"message": {"usage": {"input_tokens": 900000}}}),
                    json.dumps({"message": {"usage": {"input_tokens": ["oops"]}}}))
        cap = run_state.session_tokens(str(self.root))
        self.assertIsNone(cap["tokens"])
        self.assertNotIn("900000", json.dumps(cap))

    def test_a_malformed_record_appended_after_a_memoised_reading_still_refuses(self) -> None:
        """BG1122: a reading resumed from the meter's memo parses the appended bytes by the same
        rule as a whole read, so a malformed value there refuses the total, and the refused
        reading leaves the memo as it was. Mutant: the appended bytes parsed by a rule that
        skips a malformed record, so the 900,000 already held comes back as the total."""
        self._write(json.dumps({"message": {"usage": {"input_tokens": 900000}}}))
        self.assertEqual(run_state.session_tokens(str(self.root))["tokens"], 900000)
        memo = self.root / run_state.METER_MEMO_REL
        held = memo.read_bytes()
        with (self.transcripts / "s1.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"message": {"usage": {"input_tokens": ["oops"]}}}) + "\n")
        cap = run_state.session_tokens(str(self.root))
        self.assertIsNone(cap["tokens"])
        self.assertIn("malformed", cap["reason"])
        self.assertEqual(memo.read_bytes(), held)

    def test_the_plan_still_mints_a_run_and_stamps_no_baseline(self) -> None:
        """The consequence that made this MAJOR: `sprint plan --write` could not open a run."""
        self._write(json.dumps({"message": {"usage": {"input_tokens": ["oops"]}}}))
        rec = run_state.open_run(str(self.root), batch=["BG0001"], goal="g")   # must not raise
        self.assertTrue(rec.get("run_id"))
        self.assertTrue((self.root / "sdlc-studio" / ".local" / "run-state.json").exists(),
                        "the run state was never written, so the run does not exist")
        self.assertIsNone(rec.get(run_state.TOKEN_BASELINE),
                          "an untrustworthy meter must leave the baseline absent, not zero")

    def test_the_baseline_backstop_holds_even_if_the_reader_starts_raising(self) -> None:
        """`_session_baseline`'s own clause, pinned DIRECTLY because nothing else reaches it.

        Reverting it to OSError-only was a SURVIVING mutant: `session_tokens` now returns rather
        than raising, so the backstop is unreachable through the public path and read as coverage
        while pinned by nothing (L-0159). It is kept rather than deleted because it enforces the
        stated contract - a plan must not fail because a transcript was unreadable - against a
        future change to the reader, which is exactly what happened here. So it is tested against
        a reader that DOES raise.
        """
        with mock.patch.object(run_state, "session_tokens",
                               side_effect=TypeError("reader started raising")):
            self.assertIsNone(run_state._session_baseline(str(self.root)))
            rec = run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
            self.assertTrue(rec.get("run_id"), "the plan failed on an unreadable transcript")
            self.assertIsNone(rec.get(run_state.TOKEN_BASELINE))


class DisjointBatchIsRefusedTests(unittest.TestCase):
    """CR0401 / US0326: a `sprint plan --write` against an open run holding a DISJOINT batch is
    refused, not fused. One project holds one run slot; folding a second, unrelated batch into
    the open run strands its goal verdict. An OVERLAPPING re-plan still accumulates."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = str(Path(self.tmp.name))
        (Path(self.root) / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _open_six(self) -> dict:
        return run_state.open_run(self.root, batch=[f"BG{n:04d}" for n in range(1, 7)],
                                  goal="evacuate the homeserver")

    def test_a_disjoint_plan_exits_non_zero_and_leaves_run_state_json_byte_identical(self) -> None:
        self._open_six()
        p = run_state.path(self.root)
        before = p.read_bytes()
        with self.assertRaises(run_state.DisjointBatchError):
            run_state.open_run(self.root, batch=["US0100", "US0101"], goal="a second sprint")
        self.assertEqual(p.read_bytes(), before,
                         "a refused disjoint plan must leave run-state.json byte-identical")

    def test_one_shared_unit_re_plans_and_zero_shared_units_refuses(self) -> None:
        opened = self._open_six()
        # one shared unit (BG0001) -> a genuine re-plan: accumulates, no new flag, same identity
        replanned = run_state.open_run(self.root, batch=["BG0001", "US0200"])
        self.assertEqual(replanned["run_id"], opened["run_id"])
        self.assertEqual(replanned["started_at"], opened["started_at"])
        self.assertIn("US0200", replanned["batch"])
        self.assertEqual(len(replanned["batch"]), 7)          # six accumulated the one new unit
        # zero shared units -> refused
        with self.assertRaises(run_state.DisjointBatchError):
            run_state.open_run(self.root, batch=["CR0400", "CR0401"])

    def test_a_refused_plan_archives_nothing_and_mints_no_run_id(self) -> None:
        opened = self._open_six()
        with self.assertRaises(run_state.DisjointBatchError):
            run_state.open_run(self.root, batch=["US0100"])
        self.assertEqual(run_state.archived(self.root), [],
                         "a refused plan must archive nothing")
        self.assertEqual(run_state.read(self.root)["run_id"], opened["run_id"],
                         "a refused plan must mint no new run id; the run keeps the one it had")

    def test_disjoint_refusal_is_none_for_a_closed_run_so_a_fresh_plan_is_not_blocked(self) -> None:
        # The guard is only against an OPEN run. Once a run is closed (spent), a fresh disjoint
        # batch is a new run, not a refusal - `disjoint_refusal` must return None so the plan pre
        # -check does not block the next sprint.
        self._open_six()
        run_state.close_run(self.root, run_state.GOAL_REACHED)
        self.assertIsNone(run_state.disjoint_refusal(self.root, ["US0100"]),
                          "a fresh plan after a run closed must not be refused as disjoint")


class RefusalNamesTheOpenRunTests(unittest.TestCase):
    """US0327: the refusal identifies the run standing in the way (id, outcome, batch size) and
    states both ways forward as commands, not as advice - and names no third route."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = str(Path(self.tmp.name))
        (Path(self.root) / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _refusal(self) -> run_state.DisjointBatchError:
        opened = run_state.open_run(self.root, batch=[f"BG{n:04d}" for n in range(1, 7)],
                                    goal="g")
        self.run_id = opened["run_id"]
        with self.assertRaises(run_state.DisjointBatchError) as caught:
            run_state.open_run(self.root, batch=["US0100"])
        return caught.exception

    def test_refusal_states_the_open_run_id_outcome_and_batch_size(self) -> None:
        exc = self._refusal()
        text = str(exc)
        self.assertIn(self.run_id, text)                 # the run standing in the way, by id
        self.assertIn(run_state.RUNNING, text)           # its outcome
        self.assertIn("6", text)                         # its batch size
        self.assertEqual(exc.run_id, self.run_id)
        self.assertEqual(exc.outcome, run_state.RUNNING)
        self.assertEqual(exc.batch_size, 6)

    def test_refusal_states_both_ways_forward_as_runnable_commands(self) -> None:
        text = str(self._refusal())
        commands = [ln.strip() for ln in text.splitlines() if "sprint.py" in ln]
        self.assertEqual(len(commands), 2,
                         "exactly two ways forward are named, and no third route")
        joined = "\n".join(commands)
        self.assertIn("close", joined)                   # close the open run
        self.assertTrue(any("plan" in c and "--write" in c for c in commands),
                        "deliberately re-planning it, as a command that runs as printed")
        # each is a command (starts with the tool), not prose advice
        for c in commands:
            self.assertTrue(c.startswith("sprint.py "), c)


class FailedCloseAttemptIsProtectedTests(unittest.TestCase):
    """CR0401 / US0328: a run whose ONLY close artefact is a FAILED close attempt is
    open-and-protected, not absorbable - `close_attempts` is deliberately not in
    `_CLOSE_ARTEFACTS`. Protected is not finished: a truly closed run (ended_at) is still
    replaced."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = str(Path(self.tmp.name))
        (Path(self.root) / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _open_with_failed_close(self) -> dict:
        opened = run_state.open_run(self.root, batch=[f"BG{n:04d}" for n in range(1, 7)],
                                    goal="g")
        # A recorded FAILED close attempt: nine items outstanding, and none of the true close
        # artefacts. The run is still `running`.
        run_state.update(self.root, close_attempts=[{"at": "2026-07-21T09:00:00Z",
                                                     "outstanding": 9, "stages": ["gate"]}])
        state = run_state.read(self.root)
        self.assertIsNone(state.get("sprint_goal_verdict"))
        self.assertIsNone(state.get("ended_at"))
        self.assertIsNone(state.get("handoff"))
        return opened

    def test_a_run_with_only_a_failed_close_attempt_refuses_a_disjoint_batch(self) -> None:
        opened = self._open_with_failed_close()
        with self.assertRaises(run_state.DisjointBatchError):
            run_state.open_run(self.root, batch=["US0100"])
        state = run_state.read(self.root)
        self.assertEqual(state["run_id"], opened["run_id"])
        self.assertEqual(state["batch"], [f"BG{n:04d}" for n in range(1, 7)],
                         "the mid-close run's batch is exactly what it held before")

    def test_close_attempts_protect_the_run_while_ended_at_still_replaces_it(self) -> None:
        # Run one: only a failed close attempt -> refused, everything intact.
        opened = self._open_with_failed_close()
        with self.assertRaises(run_state.DisjointBatchError) as caught:
            run_state.open_run(self.root, batch=["US0100"])
        self.assertEqual(caught.exception.run_id, opened["run_id"])
        self.assertEqual(caught.exception.batch_size, 6)
        self.assertEqual(caught.exception.outstanding, 9)
        self.assertEqual(run_state.read(self.root)["close_attempts"][-1]["outstanding"], 9)
        # Run two, a separate project, carries ended_at: it IS finished, so a disjoint plan
        # archives and replaces it at exit zero.
        other = tempfile.TemporaryDirectory()
        self.addCleanup(other.cleanup)
        oroot = str(Path(other.name))
        (Path(oroot) / "sdlc-studio" / ".local").mkdir(parents=True)
        first = run_state.open_run(oroot, batch=["BG0500"], goal="g")
        run_state.close_run(oroot, run_state.GOAL_REACHED)         # sets ended_at
        replaced = run_state.open_run(oroot, batch=["US0100"], goal="fresh")
        self.assertNotEqual(replaced["run_id"], first["run_id"],
                            "a truly closed run is replaced by a fresh run, never refused")
        self.assertTrue(run_state.read_archived(oroot, first["run_id"]),
                        "the finished run is archived, never silently discarded")

    def test_refusal_names_the_failed_close_attempt_and_its_outstanding_count(self) -> None:
        self._open_with_failed_close()
        with self.assertRaises(run_state.DisjointBatchError) as caught:
            run_state.open_run(self.root, batch=["US0100"])
        text = str(caught.exception)
        self.assertIn("close attempt", text.lower())
        self.assertIn("9", text)                          # the outstanding count it left
        self.assertIn("outstanding", text.lower())


class SlotReleaseTests(unittest.TestCase):
    """BG0527: a recorded goal verdict does not release the run slot.

    `sprint goal-verdict` runs BEFORE the close chain, not as part of it, so a run carrying a
    verdict and nothing else has been JUDGED and not CLOSED. Treating those as one fact opened a
    window - every run passes through it - in which the outcome still said `running`, the units
    were still at Review, and the guard protecting the close had already stood down.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = str(Path(self.tmp.name))
        (Path(self.root) / "sdlc-studio" / ".local").mkdir(parents=True)
        self.addCleanup(self.tmp.cleanup)

    def _judged_not_closed(self) -> dict:
        """A run in the exact live state BG0527 was found in."""
        opened = run_state.open_run(self.root, batch=["US0001", "US0002"], goal="done")
        run_state.update(self.root, sprint_goal_verdict={"verdict": "achieved", "note": "n"})
        state = run_state.read(self.root)
        self.assertEqual(state["outcome"], run_state.RUNNING)
        self.assertIsNone(state.get("ended_at"))
        self.assertIsNone(state.get("handoff"))
        self.assertTrue(state.get("sprint_goal_verdict"))
        return opened

    def test_a_goal_verdict_alone_does_not_release_the_slot(self) -> None:
        """Mutant: put `sprint_goal_verdict` back in `_CLOSE_ARTEFACTS` - this reddens and
        nothing else in the tree does, which was the state of the repository when it was found.
        """
        opened = self._judged_not_closed()
        refusal = run_state.disjoint_refusal(self.root, ["US0100", "US0101"])
        self.assertIsNotNone(refusal, "a judged-but-unclosed run released its slot")
        self.assertEqual(refusal.run_id, opened["run_id"])
        with self.assertRaises(run_state.DisjointBatchError):
            run_state.open_run(self.root, batch=["US0100", "US0101"])
        after = run_state.read(self.root)
        self.assertEqual(after["run_id"], opened["run_id"])
        self.assertEqual(after["batch"], ["US0001", "US0002"],
                         "the judged run's batch is exactly what it held before")

    def test_a_closed_run_still_releases_the_slot(self) -> None:
        """THE POSITIVE CONTROL, and without it the fix is indistinguishable from refusing every
        open run forever. Mutant: refuse whenever the outcome string reads `running` - the
        criterion above still passes while every legitimate next sprint is refused.
        """
        for artefact in ("ended_at", "handoff"):
            with self.subTest(artefact=artefact):
                tmp = tempfile.TemporaryDirectory()
                self.addCleanup(tmp.cleanup)
                root = str(Path(tmp.name))
                (Path(root) / "sdlc-studio" / ".local").mkdir(parents=True)
                first = run_state.open_run(root, batch=["US0001"], goal="done")
                run_state.update(root, sprint_goal_verdict={"verdict": "achieved"},
                                 **{artefact: "2026-08-06T10:00:00Z" if artefact == "ended_at"
                                    else {"id": "HO0001"}})
                self.assertIsNone(run_state.disjoint_refusal(root, ["US0100"]),
                                  f"a run carrying {artefact} is finished and must not block "
                                  f"the run that follows it")
                nxt = run_state.open_run(root, batch=["US0100"], goal="done")
                self.assertNotEqual(nxt["run_id"], first["run_id"])
                self.assertTrue(run_state.read_archived(root, first["run_id"]),
                                "the finished run is archived, never silently discarded")

    def test_an_overlapping_replan_is_still_accepted(self) -> None:
        """Re-planning an open, UNJUDGED run against an overlapping batch is the documented path
        and must not be caught by the repair.

        Mutant: refuse on any open run regardless of overlap - re-planning an in-flight run
        becomes impossible and the fix trades one stranding for another.
        """
        opened = run_state.open_run(self.root, batch=["US0001", "US0002"], goal="done")
        self.assertIsNone(run_state.disjoint_refusal(self.root, ["US0001", "US0500"]),
                          "a batch sharing a unit with the open run is a re-plan, not a rival")
        same = run_state.open_run(self.root, batch=["US0001", "US0500"], goal="done")
        self.assertEqual(same["run_id"], opened["run_id"],
                         "an overlapping re-plan stays on the same run")
        self.assertIn("US0500", same["batch"])

    def test_a_judged_batch_is_frozen_even_to_an_overlapping_replan(self) -> None:
        """Found by an independent seat, and it is the half the first fix missed. Removing
        `sprint_goal_verdict` from `_CLOSE_ARTEFACTS` closed the DISJOINT door and opened the
        OVERLAPPING one: a re-plan sharing a unit accumulated onto the batch the goal verdict had
        already judged, so the verdict came to describe work it never saw - BG0188's own harm,
        arriving by the other door. Before the fix that path minted a fresh run instead.

        Mutant: drop the frozen-batch guard - the judged batch grows silently. An IDENTICAL
        re-plan must still be a no-op, or the guard blocks the ordinary idempotent case.
        """
        opened = self._judged_not_closed()
        same = run_state.open_run(self.root, batch=["US0001", "US0002"], goal="done")
        self.assertEqual(same["run_id"], opened["run_id"],
                         "an identical re-plan of a judged run is a no-op and must be allowed")
        with self.assertRaises(run_state.DisjointBatchError) as caught:
            run_state.open_run(self.root, batch=["US0001", "US0009"], goal="done")
        self.assertIn("JUDGED", str(caught.exception))
        after = run_state.read(self.root)
        self.assertEqual(after["batch"], ["US0001", "US0002"],
                         "the judged batch grew, so its verdict now describes unjudged work")

    def test_the_close_artefacts_are_all_written_by_the_close(self) -> None:
        """The rule behind the list, asserted rather than left to the comment. Every member must
        be an artefact the CLOSE writes; a field written earlier in the run belongs outside it.

        Mutant: add any pre-close field - `sprint_goal_verdict`, `goal_content_review`,
        `token_forecast`, `appetite` - and this reddens naming it. That is the check the original
        list lacked, so nothing objected when a pre-close field was put in it.
        """
        # DERIVED, not enumerated. The first version listed ten field names, and an independent
        # seat showed the criterion's own stated mutant was false for any name the list forgot -
        # `started_at` is written at plan time and slipped straight through. That is the
        # enumeration-exempts-what-it-forgot shape this very criterion exists to prevent,
        # one level up, in the test written to prevent it.
        #
        # So the set is OBSERVED: open a run, do everything a run does before its close, and
        # whatever keys carry a value by then are written before the close by definition.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        obs = str(Path(tmp.name))
        (Path(obs) / "sdlc-studio" / ".local").mkdir(parents=True)
        run_state.open_run(obs, batch=["US0001"], goal="done")
        run_state.update(obs, sprint_goal_verdict={"verdict": "achieved"},
                         close_attempts=[{"at": "2026-08-06T00:00:00Z", "outstanding": 1}])
        pre_close = {k for k, v in run_state.read(obs).items() if v not in (None, [], {}, "")}
        self.assertIn("started_at", pre_close, "the observation captured nothing")
        offenders = sorted(set(run_state._CLOSE_ARTEFACTS) & pre_close)
        self.assertEqual(offenders, [],
                         f"{offenders} are written before the close, so treating them as proof "
                         f"of one releases the run slot while the close is still owed")
        self.assertTrue(run_state._CLOSE_ARTEFACTS,
                        "an empty list would make every run releasable and pass the check above")


class OverAppetiteTests(unittest.TestCase):
    """US0359 / CR0349: an over-appetite batch is recorded with BOTH the standing appetite and
    the accepted one, so raising the ceiling to make a batch fit does not erase the overage."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_both_the_standing_and_accepted_appetite_are_recorded(self) -> None:
        """AC1. A batch of 32 accepted against a standing 8 records both numbers."""
        run_state.record_appetite(self.root, accepted_units=32, accepted_minutes=960,
                                  standing_units=8, standing_minutes=240)
        ap = run_state.read(self.root)["appetite"]
        self.assertEqual(ap["units"], 32)             # the accepted one the breaker stops on
        self.assertEqual(ap["standing_units"], 8)     # the standing one it was measured against
        self.assertTrue(ap["over_appetite"])

    def test_the_plan_does_not_read_as_fitting(self) -> None:
        """AC2. The read-back reports 32 against a standing 8, never 32/32 - the record must not
        say the batch fitted when it was made to fit."""
        run_state.record_appetite(self.root, accepted_units=32, accepted_minutes=960,
                                  standing_units=8, standing_minutes=240)
        over = run_state.appetite_overage(self.root)
        self.assertIsNotNone(over)
        self.assertEqual(over["units"]["accepted"], 32)
        self.assertEqual(over["units"]["standing"], 8)
        self.assertNotEqual(over["units"]["accepted"], over["units"]["standing"])
        self.assertTrue(over["units"]["over"])

    def test_a_within_appetite_run_records_no_overage(self) -> None:
        """AC3. A batch inside the standing appetite records no overage - the field distinguishes
        an accepted overage from an ordinary run, or it means nothing."""
        run_state.record_appetite(self.root, accepted_units=6, accepted_minutes=180,
                                  standing_units=8, standing_minutes=240)
        self.assertFalse(run_state.read(self.root)["appetite"]["over_appetite"])
        self.assertIsNone(run_state.appetite_overage(self.root))

    def test_over_on_the_clock_alone_is_still_an_overage(self) -> None:
        """The overage is per-axis: a batch that fits the unit count but not the minutes was still
        accepted past its standing appetite, and only the axis over is flagged."""
        run_state.record_appetite(self.root, accepted_units=6, accepted_minutes=960,
                                  standing_units=8, standing_minutes=240)
        over = run_state.appetite_overage(self.root)
        self.assertIsNotNone(over)
        self.assertTrue(over["minutes"]["over"])
        self.assertFalse(over["units"]["over"])

    def test_resize_appetite_raises_the_dollar_ceiling_only_with_a_decision(self) -> None:
        """A run at its dollar ceiling has an on-record route on: `resize_appetite` takes a dollar
        ceiling, and a raise (a lifted ceiling, 0, among them) needs a recorded decision, as a
        token-spend raise does; a lowering does not, and a negative is refused. `appetite resize
        --spend-usd` carries it from the command line. MUTANTS: the decision check dropped; the
        raise measured against the new figure; the new ceiling not written; the flag not passed."""
        run_state.open_run(str(self.root), batch=["US0001"], goal="g")
        run_state.update(str(self.root), appetite={"minutes": 60, "units": 3, "spend_usd": 5.0})
        recorded = lambda did: did == "D0001"  # noqa: E731
        for raise_to in (8.0, 0.0):
            with self.assertRaises(run_state.RunStateError) as caught:
                run_state.resize_appetite(self.root, spend_usd=raise_to, reason="more",
                                          recorded=recorded)
            self.assertIn("needs --decision", str(caught.exception))
            self.assertEqual(5.0, run_state.read(self.root)["appetite"]["spend_usd"])
        with self.assertRaises(run_state.RunStateError):
            run_state.resize_appetite(self.root, spend_usd=-1, reason="x", decision="D0001",
                                      recorded=recorded)
        state = run_state.resize_appetite(self.root, spend_usd=8.0, reason="more",
                                          decision="D0001", recorded=recorded)
        self.assertEqual(8.0, state["appetite"]["spend_usd"])
        change = state["appetite_changes"][-1]
        self.assertEqual(("D0001", 5.0, 8.0), (change["decision"], change["from"]["spend_usd"],
                                               change["to"]["spend_usd"]))
        # a lowering is no raise, and needs no decision; a units resize keeps the ceiling
        state = run_state.resize_appetite(self.root, spend_usd=6.0, reason="less")
        self.assertEqual(6.0, state["appetite"]["spend_usd"])
        state = run_state.resize_appetite(self.root, units=4, reason="more units")
        self.assertEqual(6.0, state["appetite"]["spend_usd"])
        # the command line: the flag reaches the same rule
        import sprint  # noqa: PLC0415 - the entry point the operator runs
        (self.root / "sdlc-studio" / "decisions.md").write_text(
            "# Decisions\n\n| ID | Decision |\n| --- | --- |\n| D0001 | raise it |\n",
            encoding="utf-8")
        base = ["appetite", "resize", "--root", str(self.root), "--reason", "more"]
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            refused = sprint.main([*base, "--spend-usd", "9"])
        self.assertEqual(2, refused)
        self.assertEqual(6.0, run_state.read(self.root)["appetite"]["spend_usd"])
        with contextlib.redirect_stdout(io.StringIO()) as out, \
                contextlib.redirect_stderr(io.StringIO()) as err:
            rc = sprint.main([*base, "--spend-usd", "9", "--decision", "D0001"])
        self.assertEqual(0, rc, out.getvalue() + err.getvalue())
        self.assertEqual(9.0, run_state.read(self.root)["appetite"]["spend_usd"])
        self.assertIn("$9.00", out.getvalue())


class BatchMutationTests(unittest.TestCase):
    """`sprint batch drop/add` mutate an OPEN run's approved batch (CR0421 AC1-3).

    The batch chosen on day one bound the close on day five: there was no verb to drop a unit or
    add one, and `Deferred` (a status on the WORK) does not remove a unit from the batch the
    done-gate reads. Drop judges THIS BATCH - it removes the id from `batch` and records the
    change - which is the whole distinction from Deferred.
    """

    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.root = str(Path(self._td.name))

    def tearDown(self) -> None:
        self._td.cleanup()

    def test_drop_removes_unit_and_records_the_change(self) -> None:
        run_state.open_run(self.root, batch=["US0001", "US0002"], goal="g")
        run_state.drop_from_batch(self.root, "US0002", reason="pulled - not started this sprint")
        state = run_state.read(self.root)
        self.assertEqual(state["batch"], ["US0001"], "the dropped unit is gone from the batch")
        changes = state.get("batch_changes") or []
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["action"], "drop")
        self.assertEqual(changes[0]["id"], "US0002")
        self.assertEqual(changes[0]["reason"], "pulled - not started this sprint")
        self.assertTrue(changes[0]["at"], "the drop is timestamped")

    def test_a_drop_keeps_the_review_base_it_is_given_and_no_other(self) -> None:
        """BG1108. A carry at the review cap names the commit its REJECT judged, and the drop
        keeps it for the redelivery's brief. Mutants: the value not stored; a key written when
        none was given, which a reader would take as a recorded commit."""
        run_state.open_run(self.root, batch=["US0001", "US0002"], goal="g")
        run_state.drop_from_batch(self.root, "US0001", reason="carried", review_base="abc123")
        run_state.drop_from_batch(self.root, "US0002", reason="pulled")
        changes = run_state.read(self.root)["batch_changes"]
        self.assertEqual("abc123", changes[0]["review_base"])
        self.assertNotIn("review_base", changes[1])

    def test_a_drop_needs_a_reason(self) -> None:
        run_state.open_run(self.root, batch=["US0001"], goal="g")
        with self.assertRaises(run_state.RunStateError):
            run_state.drop_from_batch(self.root, "US0001", reason="  ")

    def test_dropping_a_unit_not_in_the_batch_is_refused(self) -> None:
        run_state.open_run(self.root, batch=["US0001"], goal="g")
        with self.assertRaises(run_state.RunStateError):
            run_state.drop_from_batch(self.root, "US0099", reason="typo")

    def test_a_drop_needs_an_open_run(self) -> None:
        # No run open: nothing to drop from, and a drop must not fabricate a run.
        with self.assertRaises(run_state.RunStateError):
            run_state.drop_from_batch(self.root, "US0001", reason="r")

    def test_add_appends_to_open_batch_and_records_the_change(self) -> None:
        run_state.open_run(self.root, batch=["US0001"], goal="g")
        run_state.add_to_batch(self.root, "US0002")
        state = run_state.read(self.root)
        self.assertEqual(state["batch"], ["US0001", "US0002"], "the added unit joins the batch")
        changes = state.get("batch_changes") or []
        self.assertEqual([c["action"] for c in changes], ["add"])
        self.assertEqual(changes[0]["id"], "US0002")
        self.assertTrue(changes[0]["at"])

    def test_adding_a_unit_already_in_the_batch_does_not_duplicate_it(self) -> None:
        run_state.open_run(self.root, batch=["US0001"], goal="g")
        run_state.add_to_batch(self.root, "US0001")
        state = run_state.read(self.root)
        self.assertEqual(state["batch"], ["US0001"], "no duplicate id")
        self.assertEqual(len(state.get("batch_changes") or []), 1, "but the call is still recorded")

    def test_drop_releases_the_done_gate_but_deferred_does_not(self) -> None:
        # The done-gate reads `state["batch"]`. Deferring a unit changes its STATUS, not the batch,
        # so it stays gated; dropping removes it from the batch the gate reads. This pins that only
        # a drop mutates batch membership - the WORK-vs-BATCH distinction the CR turns on.
        run_state.open_run(self.root, batch=["US0001", "US0002"], goal="g")
        # "Deferring" US0001 is a status change elsewhere; the batch is unaffected by it.
        run_state.drop_from_batch(self.root, "US0002", reason="out of scope for this batch")
        batch = run_state.read(self.root)["batch"]
        self.assertIn("US0001", batch, "the (would-be Deferred) unit is still in the gated batch")
        self.assertNotIn("US0002", batch, "only the dropped unit left the gated batch")


class BaseRefTests(unittest.TestCase):
    """The commit a run's delivery is measured FROM is stamped when the run opens.

    `sdlc-studio/.local/sprint-base-ref.txt` was written once and never rewritten, so it held a
    sha two weeks older than the run reading it. That ref decides whether a finding is a
    regression this unit caused or something already true: a fortnight early, unrelated work
    reads as new and blocks the review, and a defect the unit really introduced can read as
    pre-existing and be waved through.
    """

    def _repo(self, d):
        root = Path(d)
        (root / "sdlc-studio" / ".local").mkdir(parents=True)
        gitutil.git(["init", "-q"], cwd=root)
        (root / "a.txt").write_text("x", encoding="utf-8")
        gitutil.git(["add", "-A"], cwd=root)
        gitutil.git(["commit", "-qm", "base"], cwd=root)
        return root

    def test_a_fresh_run_records_head_as_its_base_ref(self) -> None:
        """MUTANT: drop the BASE_REF stamp from the fresh-run branch."""
        mod = run_state
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            head = gitutil.git(["rev-parse", "HEAD"], cwd=root,
                               capture_output=True, text=True).stdout.strip()
            mod.open_run(root, batch=["US0001"])
            self.assertEqual(head, mod.base_ref(root),
                             "the run did not record the commit it is measured from")

    def test_a_replan_does_not_move_the_base_ref(self) -> None:
        """MUTANT: stamp the base ref on every open, not only a fresh one.

        Moving it mid-run would silently reclassify every finding raised so far - work already
        judged a regression would become pre-existing because the yardstick moved.
        """
        mod = run_state
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            mod.open_run(root, batch=["US0001"])
            first = mod.base_ref(root)
            (root / "b.txt").write_text("y", encoding="utf-8")
            gitutil.git(["add", "-A"], cwd=root)
            gitutil.git(["commit", "-qm", "more"], cwd=root)
            mod.open_run(root, batch=["US0001", "US0002"])   # a re-plan of the OPEN run
            self.assertEqual(first, mod.base_ref(root),
                             "a re-plan moved the base ref, reclassifying findings already made")

    def test_an_unrecorded_base_ref_reads_empty_not_a_guess(self) -> None:
        """MUTANT: fall back to HEAD when none was recorded.

        A consumer must be able to tell "not recorded" from a sha. The whole defect was a ref
        nobody owned being silently believed, and a fallback to HEAD would make every diff
        empty rather than obviously wrong.
        """
        mod = run_state
        with tempfile.TemporaryDirectory() as d:
            root = self._repo(d)
            self.assertEqual("", mod.base_ref(root),
                             "an unrecorded base ref returned a value rather than nothing")


class GoalClauseEnumerationTests(unittest.TestCase):
    """BG0626: a Sprint Goal's own `(n)` numbering decides where its clauses divide.

    Before this, `goal_clauses` split on every prose comma the moment an Oxford comma appeared
    anywhere in the text. A goal whose author had numbered five commitments came back as fifteen
    fragments, one of them the bare string of an artefact id, and the close's clause panel
    judged fragments nobody had committed to. Across every round this project had recorded, no
    seat had ever answered per clause - the keys are the clause strings, and nobody could
    predict them.
    """

    _FIXTURE = (Path(__file__).resolve().parent / "fixtures" / "stored-sprint-goals.json")

    def _stored(self) -> list[str]:
        return json.loads(self._FIXTURE.read_text(encoding="utf-8"))

    def test_a_numbered_goal_splits_at_its_markers_with_markers_stripped(self) -> None:
        # AC1. The assertion is the TEXT, not the count. A count-only criterion is satisfied by
        # splitting immediately BEFORE each marker, which leaves every clause prefixed `(1) `
        # and defeats the exact-string match the panel depends on.
        goal = ("Framing that is not a commitment. (1) All units land, with evidence, at close. "
                "(2) The bar stays met, measured after. (3) The panel answers, not UNANSWERED.")
        self.assertEqual(
            ["All units land, with evidence, at close",
             "The bar stays met, measured after",
             "The panel answers, not UNANSWERED"],
            run_state.goal_clauses(goal))

    def test_an_unnumbered_oxford_comma_goal_is_unchanged(self) -> None:
        # AC2. The input carries exactly ONE stray marker, which is what the two-markers-to-one
        # guard mutant moves. A goal with no marker at all cannot be moved by loosening that
        # threshold, so a control written that way is unkillable by its own mutant.
        self.assertEqual(
            3, len(run_state.goal_clauses(
                "All units land, the bar stays met, and (1) the lane is green")))
        self.assertEqual(
            3, len(run_state.goal_clauses(
                "All units land, the bar stays met, and the lane is green")))

    def test_out_of_order_markers_are_not_numbering(self) -> None:
        # AC6. The rule commits IN WRITING to two or more markers in ASCENDING order, and none
        # of the stored goals is non-ascending - so without this a careless count-only guard
        # passes every other criterion here.
        for goal in ("A goal. (2) second first. (1) first second.",
                     "A goal. (1) one thing. (1) the same thing again."):
            with self.subTest(goal=goal):
                clauses = run_state.goal_clauses(goal)
                self.assertNotEqual(
                    ["second first", "first second"], clauses,
                    "markers out of order are a coincidence of punctuation, not an enumeration")

    def test_every_stored_goal_splits_at_its_own_numbering(self) -> None:
        # AC3. Measured on a TRACKED fixture: `sdlc-studio/.local/goal-review.json` is
        # gitignored, so a test reading it cannot run in CI or a fresh clone. The property is
        # asserted over whatever the fixture holds rather than a hard-coded total, because the
        # count moved from 41 to 42 while this bug was being written.
        goals = self._stored()
        numbered = [g for g in goals if len(re.findall(r"\((\d+)\)", g)) >= 2]
        # NON-VACUITY, asserted rather than assumed: a property over an unrepresentative fixture
        # is a pass that measures nothing.
        self.assertGreaterEqual(len(goals), 40, "the vendored corpus collapsed")
        self.assertGreaterEqual(len(numbered), 2, "no numbered goal left to measure")
        for goal in goals:
            with self.subTest(goal=goal[:60]):
                clauses = run_state.goal_clauses(goal)
                for c in clauses:
                    self.assertIsNone(
                        re.fullmatch(r"[A-Z]{2,6}\d{3,4}", c),
                        f"a bare artefact id is not a commitment: {c!r}")
        for goal in numbered:
            with self.subTest(numbered=goal[:60]):
                self.assertEqual(
                    len(re.findall(r"\((\d+)\)", goal)),
                    len(run_state.goal_clauses(goal)))


class RunTokenStampTests(unittest.TestCase):
    """US0844: the meter is stamped PER SESSION, and the run total is the sum of same-session
    deltas.

    The single baseline `open_run` stamps is one reading, and `retro.run_attributed_tokens`
    refuses to subtract it from a reading taken in a DIFFERENT session - correctly, because the
    two are different meters. That guard is why RUN-01M2JA6J's sprint total read `not
    attributable`: the run was closed across sessions, which is the normal shape of a long run.
    A stamp per session makes the total a sum of differences of the same meter.
    """

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.transcripts = self.root / "transcripts"
        self.transcripts.mkdir()
        env = mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(self.transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.tmp.cleanup)

    def _meter(self, tokens: int, name: str = "s1.jsonl") -> Path:
        p = self.transcripts / name
        with p.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"message": {"model": "m9",
                                             "usage": {"input_tokens": tokens}}}) + "\n")
        return p

    def test_the_meter_is_stamped_at_open_and_at_report_time(self) -> None:
        """AC1. MUTANT: overwrite the single `TOKEN_BASELINE` at report time instead of
        appending a stamp.

        The delta is then zero and the run reports no cost at all, while a test that only
        checks a stamp exists still passes."""
        src = self._meter(4_271_975)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        stamps = run_state.read(str(self.root))[run_state.TOKEN_STAMPS]
        self.assertEqual(len(stamps), 1, "opening the run did not stamp the meter")
        self.assertEqual(stamps[0]["kind"], "open")
        self.assertEqual(stamps[0]["tokens"], 4_271_975)
        self.assertEqual(stamps[0]["source"], str(src))
        self.assertRegex(stamps[0]["at"], r"^\d{4}-\d{2}-\d{2}T")
        self._meter(10_731_650 - 4_271_975)
        run_state.stamp_tokens(str(self.root), "report")
        stamps = run_state.read(str(self.root))[run_state.TOKEN_STAMPS]
        self.assertEqual([s["kind"] for s in stamps], ["open", "report"],
                         "the report stamp replaced the open one instead of being appended")
        self.assertEqual(stamps[0]["tokens"], 4_271_975,
                         "the open stamp was moved by the second reading")
        self.assertEqual(stamps[-1]["tokens"], 10_731_650)
        total = run_state.run_token_total(run_state.read(str(self.root)))
        self.assertEqual(total["tokens"], 6_459_675,
                         "the run total is not the delta between the two readings")
        self.assertEqual(total["session_count"], 1)
        self.assertEqual(total["sessions"], [str(src)])

    def test_a_legacy_baseline_earlier_than_the_stamps_is_part_of_the_delta(self) -> None:
        """US0844 AC2/AC4's seam: a run OPENED before stamping shipped, then stamped later.

        `session_token_baseline` holds that run's opening reading - same meter, same session,
        recorded by `open_run`. When stamps exist, the total ignored it entirely and measured
        only the stamped window, so a run that opened at 18,869,719 and reported at 21,920,038
        published 90,809: the gap between its last two stamps, understating the run by 97%.

        MUTANT: prefer the stamp list and drop the baseline whenever any stamp exists. The
        headline cost is then the span between whichever stamps happen to exist rather than the
        run's, and it reads as a measurement because every other clause of the row is true.
        Measured on RUN-01M2SPNS, whose PREPARE had stamped twice and whose report priced
        9.6 hours of work at 44 minutes of meter.
        """
        src = str(self._meter(18_869_719))
        st = {run_state.TOKEN_BASELINE: {"tokens": 18_869_719, "source": src,
                                         "at": "2026-09-18T07:20:32Z"},
              run_state.TOKEN_STAMPS: [
                  {"tokens": 21_829_229, "source": src, "kind": "report",
                   "at": "2026-09-18T16:13:48Z", "model": "m9"},
                  {"tokens": 21_920_038, "source": src, "kind": "report",
                   "at": "2026-09-18T16:57:40Z", "model": "m9"}]}
        total = run_state.run_token_total(st)
        self.assertEqual(21_920_038 - 18_869_719, total["tokens"],
                         "the opening reading was dropped, so the total spans the stamps "
                         "rather than the run")
        self.assertEqual(1, total["session_count"])
        self.assertIn(src, total["sessions"])
        # ...and a baseline from a DIFFERENT session is not folded in: it is a reading of
        # another meter, and the difference of two meters is not a spend.
        other = {**st, run_state.TOKEN_BASELINE: {"tokens": 1, "source": "/t/elsewhere.jsonl",
                                                  "at": "2026-09-18T07:20:32Z"}}
        self.assertEqual(21_920_038 - 21_829_229,
                         run_state.run_token_total(other)["tokens"],
                         "a baseline from another session was counted into this one's delta")

    def test_a_run_spanning_sessions_sums_its_stamps_and_names_them(self) -> None:
        """AC2. MUTANT: keep `run_attributed_tokens`' rule that a baseline taken in another
        session makes the whole run not attributable.

        The headline cost row is then UNMEASURED on every run closed across sessions, which is
        the run this story was raised from, and every single-session test still passes."""
        state = {"schema": 1, "run_id": "RUN-X", "started_at": "2026-09-15T05:00:00Z",
                 "batch": ["BG0001"], run_state.TOKEN_STAMPS: [
                     {"tokens": 4_271_975, "source": "/t/s1.jsonl", "kind": "open",
                      "at": "2026-09-15T05:00:00Z", "model": "m9"},
                     {"tokens": 10_731_650, "source": "/t/s1.jsonl", "kind": "handoff",
                      "at": "2026-09-15T13:00:00Z", "model": "m9"},
                     {"tokens": 120_000, "source": "/t/s2.jsonl", "kind": "resume",
                      "at": "2026-09-16T09:00:00Z", "model": "m9"},
                     {"tokens": 900_000, "source": "/t/s2.jsonl", "kind": "report",
                      "at": "2026-09-16T11:00:00Z", "model": "m9"}]}
        total = run_state.run_token_total(state)
        self.assertEqual(total["tokens"], 7_239_675,
                         "the total is not the sum of the two same-session deltas")
        self.assertEqual(total["session_count"], 2)
        self.assertEqual(sorted(total["sessions"]), ["/t/s1.jsonl", "/t/s2.jsonl"])
        self.assertIn("LOWER BOUND", total["basis"],
                      "the figure is not labelled a lower bound")
        self.assertIsNotNone(total["tokens"],
                             "a run closed across sessions read as not attributable")
        # A session carrying ONE stamp covers no delta, and the coverage clause names it.
        state[run_state.TOKEN_STAMPS].append(
            {"tokens": 50_000, "source": "/t/s3.jsonl", "kind": "resume",
             "at": "2026-09-16T12:00:00Z", "model": "m9"})
        partial = run_state.run_token_total(state)
        self.assertEqual(partial["tokens"], 7_239_675)
        self.assertEqual(partial["uncovered"], ["/t/s3.jsonl"],
                         "a session with one reading is not named as covering no delta")

    def test_a_run_holding_two_harnesses_reads_each_on_its_own_terms(self) -> None:
        """US0986 AC4. MUTANTS: the counting-basis rebase applied to another harness's session,
        which refuses the whole total as "an earlier counting basis"; or another harness's
        stamp or baseline handed to the Claude transcript re-derivation.

        The counting bases, and the re-derivation that reconciles them, are the Claude reader's;
        a Cursor reading carries none of them and is read as its stamps stand."""
        def claude(tokens: int, at: str, kind: str) -> dict:
            parts = dict.fromkeys(run_state.TOKEN_COMPONENTS, 0) | {"input": tokens}
            return {"tokens": tokens, "source": "/t/s1.jsonl", "kind": kind, "at": at,
                    "harness": "claude", "priced": tokens, "components": parts,
                    "subagents": True, run_state.METER: run_state.METER_BASIS}

        def cursor(tokens: int, at: str, kind: str) -> dict:
            return {"tokens": tokens, "source": "cursor agent bc-1", "kind": kind, "at": at,
                    "harness": "cursor", "cache_read": 10}
        state = {run_state.TOKEN_STAMPS: [
            cursor(500, "2026-11-04T09:00:00Z", "open"),
            cursor(900, "2026-11-04T10:00:00Z", "handoff"),
            claude(1_000, "2026-11-04T11:00:00Z", "resume"),
            claude(3_000, "2026-11-04T12:00:00Z", "report")]}
        total = run_state.run_token_total(state)
        self.assertEqual(total["tokens"], 2_400, total["reason"])
        self.assertEqual(total["sessions"], ["/t/s1.jsonl", "cursor agent bc-1 (cursor)"])
        only_cursor = {run_state.TOKEN_STAMPS: state[run_state.TOKEN_STAMPS][:2],
                       run_state.TOKEN_BASELINE: cursor(500, "2026-11-04T09:00:00Z", "open")}
        self.assertEqual(run_state._rederivations(  # noqa: SLF001
            only_cursor, claude(1_000, "2026-11-04T11:00:00Z", "resume")), [],
            "a Cursor reading is not re-derived from a Claude transcript")


class SplitDeltaTests(unittest.TestCase):
    """BG1280: a session's per-model delta is booked per model only when it sums to the span."""

    @staticmethod
    def row(model: str, split: dict) -> dict:
        return {"model": model, run_state.BY_MODEL: {
            m: {**dict.fromkeys(run_state.TOKEN_COMPONENTS, 0), "input": n}
            for m, n in split.items()}}

    def booked(self, rows: list[dict], span_input: int) -> dict:
        span = {**dict.fromkeys(run_state.TOKEN_COMPONENTS, 0), "input": span_input}
        out: dict = {}
        run_state._split_delta(rows, span, out)
        return {m: c["input"] for m, c in out.items()}

    def test_a_split_that_covers_less_than_its_readings_is_booked_whole(self) -> None:
        """Readings of 100 and then 200 input whose split names only 100 and then 150 of it.
        Mutant: the guard read as `<=`, which books the split's 50 and loses the other 50 of the
        span. The control: a split that covers its readings, a model new to the span among
        them, is booked per model, the new model's absence from the first reading read as 0."""
        self.assertEqual(self.booked([self.row("a", {"a": 100}), self.row("a", {"a": 150})], 100),
                         {"a": 100})
        self.assertEqual(self.booked([self.row("a", {"a": 100}),
                                      self.row(run_state.SESSION_MODEL_MIXED,
                                               {"a": 150, "b": 50})], 100),
                         {"a": 50, "b": 50})


class CrossRepoMeterTests(unittest.TestCase):
    """A run driven in one repository from a session started in another: the meter looks for the
    session's transcripts under the harness folder named for the run's OWN repository, which the
    session never wrote to. Without a stamp the close reports every cost row NOT MEASURED, so the
    plan has to say so when it opens the run, and name the variable that points the meter at the
    store the session does write to.

    Every fixture runs the shipped `sprint.py plan --write` and `sprint.py close` in a throwaway
    tree, HOME redirected so the harness folder the meter derives for it does not exist."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "home").mkdir()
        env = mock.patch.dict(os.environ, {"HOME": str(self.tmp / "home")})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop(run_state.TRANSCRIPTS_ENV, None)
        # The repository the run lives in: it has no store of its own under the fake HOME.
        self.root = self.tmp / "website"
        bugs = self.root / "sdlc-studio" / "bugs"
        bugs.mkdir(parents=True)
        (self.root / "src").mkdir()
        for n in (1, 2):
            (self.root / "src" / f"bg{n}.py").write_text("", encoding="utf-8")
            (bugs / f"BG000{n}-x.md").write_text(
                f"# BG000{n}: b\n\n> **Status:** Open\n> **Severity:** Medium\n"
                f"> **Affects:** src/bg{n}.py\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
                "### AC1: it behaves\n\n- **Verify:** shell true\n", encoding="utf-8")
        self.sprint = meter._live("sprint")

    def _run(self, *argv: str) -> tuple[int, str]:
        buf = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO("")), \
                contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = self.sprint.main([*argv, "--root", str(self.root)])
        return rc, buf.getvalue()

    def _plan(self) -> tuple[int, str]:
        return self._run("plan", "--bugs", "Open", "--write", "--no-fetch",
                         "--sprint-goal", "every open bug is fixed")

    def _store(self) -> "meter._Transcripts":
        """The session's own store: the folder the harness keeps for the repository the session
        was started in, which is not the run's."""
        tx = meter._Transcripts(self.tmp / "home" / ".claude" / "projects" / "-work-repo")
        tx.main_says("msg_before", meter.MAIN_1)
        return tx

    def test_plan_warns_when_no_token_stamp_can_be_taken(self) -> None:
        """AC1. MUTANTS: no warning (a silent plan); a warning naming no remedy; a warning on
        every plan, a stamped one too (the control below); the plan refusing to open the run."""
        self.assertFalse(run_state._harness_transcript_dir(self.root).exists())  # noqa: SLF001
        rc, out = self._plan()
        self.assertEqual(rc, 0, out)
        state = run_state.read(self.root)
        self.assertTrue(state.get("run_id"), f"the run did not open: {out}")
        self.assertEqual(state.get(run_state.TOKEN_STAMPS), [], "no stamp could be taken")
        said = " ".join(out.split())
        self.assertIn("no session token stamp could be taken", said, out)
        self.assertIn("NOT MEASURED", said, "the warning says what the close will report")
        self.assertIn(f"{run_state.TRANSCRIPTS_ENV}=", said, "the warning names the remedy")
        self.assertIn(str(run_state._harness_transcript_dir(self.root)),  # noqa: SLF001
                      said, "the warning names the store the meter looked in")

        # The control: the same plan with the variable pointing at a store is stamped, silent.
        run_state.update(self.root, outcome="goal-reached")   # spent: the next plan opens afresh
        tx = self._store()
        with mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(tx.dir)}):
            rc, out = self._plan()
        self.assertEqual(rc, 0, out)
        self.assertEqual(len(run_state.read(self.root)[run_state.TOKEN_STAMPS]), 1, out)
        self.assertNotIn("no session token stamp", " ".join(out.split()),
                         "a run whose open was stamped is not warned about")

    def test_a_cross_repository_run_is_priced_from_the_named_store(self) -> None:
        """AC2. MUTANTS: the stamp read from the run's own (absent) store, the variable ignored;
        no closing stamp taken; the Priced cost row left NOT MEASURED."""
        tx = self._store()
        cr = meter._live("test_close_cost_regression")
        with mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(tx.dir)}):
            rc, out = self._plan()
            self.assertEqual(rc, 0, out)
            self.assertNotIn("no session token stamp", " ".join(out.split()), out)
            tx.main_says("msg_work", cr.WORK)
            retros = self.root / "sdlc-studio" / "retros"
            retros.mkdir(parents=True, exist_ok=True)
            (retros / f"{cr.RETRO}-cost.md").write_text(
                cr.RETRO_TEXT.replace("US0101, US0102, US0103", "BG0001, BG0002"),
                encoding="utf-8")
            with cr._chain_green(self.sprint, real=()):
                rc, out = self._run("close", "--retro", cr.RETRO, "--goal-verdict", "achieved",
                                    "--note", "the batch shipped")
        stamps = run_state.read(self.root).get(run_state.TOKEN_STAMPS) or []
        self.assertEqual([s.get("kind") for s in stamps], ["open", "report"], out)
        for s in stamps:
            self.assertEqual(s["source"], str(tx.main),
                             "each stamp is read from the named store, not the run's own")
        self.assertGreater(stamps[1]["priced"], stamps[0]["priced"], "the store grew")
        page = meter._live("sprint_report").build_report(self.root, cr.RETRO)
        rows = next(s for s in page["sections"] if s["key"] == "estimates")["rows"]
        row = next(r for r in rows if r["est_measure"]["value"] == "Priced cost")
        self.assertEqual(row["est_actual"]["value"], meter._priced(meter._parts(cr.WORK)),
                         f"the Priced cost row: {row}")


class TrackedRecordTests(unittest.TestCase):
    """The tracked run record is read as an object or named unreadable, never a traceback."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = run_state.tracked_path(self.root, "RUN-T")
        self.path.parent.mkdir(parents=True)

    def test_a_non_utf8_record_is_named_as_unreadable(self) -> None:
        """AC3. MUTANT: `read_tracked` catches OSError and JSONDecodeError only, so a
        UnicodeDecodeError escapes both it and `signed_record`."""
        self.path.write_bytes(b"\xff\xfe{")
        with self.assertRaises(run_state.RunStateError) as caught:
            run_state.read_tracked(self.root, "RUN-T")
        self.assertIn(str(self.path), str(caught.exception))
        self.assertIsNone(run_state.signed_record(self.root, "RUN-T"))
        self.assertIn(str(self.path), run_state.record_unreadable(self.root, "RUN-T"))

    def test_a_record_that_does_not_parse_is_named_and_one_that_does_is_not(self) -> None:
        """The controls: invalid JSON and an empty file are unreadable, a readable record, an
        absent one and no run id are not."""
        self.path.write_text("", encoding="utf-8")
        self.assertIn(str(self.path), run_state.record_unreadable(self.root, "RUN-T"))
        self.path.write_text("[]", encoding="utf-8")
        self.assertIn("is not an object", run_state.record_unreadable(self.root, "RUN-T"))
        self.path.write_text(json.dumps({"outcome": "running"}), encoding="utf-8")
        self.assertIsNone(run_state.record_unreadable(self.root, "RUN-T"))
        self.path.unlink()
        self.assertIsNone(run_state.record_unreadable(self.root, "RUN-T"))
        self.assertIsNone(run_state.record_unreadable(self.root, None))
        self.assertIsNone(run_state.record_unreadable(self.root, ""))


class DelegatedHarnessTests(unittest.TestCase):
    """A run metered by Claude's main thread and by a harness whose reader holds its subagents'
    spend (opencode) reads its supplied delegated totals by harness: a record tagged to the
    harness whose reading holds its agents is not added, an untagged one still is."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "sdlc-studio" / ".local").mkdir(parents=True)

    @staticmethod
    def _stamps() -> list[dict]:
        claude = "/c/s.jsonl"
        return [
            {"tokens": 1000, "source": claude, "at": "2026-09-23T00:00:00Z", "kind": "open"},
            {"tokens": 5000, "source": claude, "at": "2026-09-23T01:00:00Z", "kind": "report"},
            {"tokens": 100, "source": "oc:1", "harness": "opencode", "subagents": True,
             "basis": "opencode usage", "at": "2026-09-23T00:00:00Z", "kind": "open"},
            {"tokens": 700, "source": "oc:1", "harness": "opencode", "subagents": True,
             "basis": "opencode usage", "at": "2026-09-23T01:00:00Z", "kind": "report"}]

    def _state(self, *records: dict) -> dict:
        return {"run_id": "RUN-X", "outcome": "running",
                run_state.TOKEN_STAMPS: self._stamps(), run_state.DELEGATED: list(records)}

    @staticmethod
    def _record(tokens: int, **extra) -> dict:
        return {"tokens": tokens, "agent": "a", "provenance": run_state.SUPPLIED, **extra}

    def test_the_record_carries_its_harness(self) -> None:
        """AC2. MUTANT: `record_delegated_tokens` writes no harness, so records cannot be split
        by it."""
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        tagged = run_state.record_delegated_tokens(str(self.root), 300, harness=" opencode ")
        plain = run_state.record_delegated_tokens(str(self.root), 200)
        blank = run_state.record_delegated_tokens(str(self.root), 100, harness="  ")
        self.assertEqual("opencode", tagged["harness"])
        self.assertNotIn("harness", plain)
        self.assertNotIn("harness", blank, "a blank harness names none")
        state = run_state.read(str(self.root))
        self.assertEqual("opencode", state[run_state.DELEGATED][0]["harness"])
        self.assertEqual(600, run_state.delegated_total(state))
        self.assertEqual(300, run_state.delegated_total(state, {"opencode"}))
        self.assertEqual(2, len(run_state.delegated_records(state, {"opencode"})),
                         "the untagged records are kept whatever harness is excluded")

    def test_a_record_tagged_to_a_subagent_reading_harness_is_not_added(self) -> None:
        """AC1, over every session's stamps: `_run_tokens_actual` and the page's Tokens figure
        leave the opencode-tagged record out and add the untagged one. (The retro's one-capture
        total is AC6's.) MUTANT: the whole delegated total is added because
        `includes_subagents` is an all() over the meters, so the opencode session's delegated
        spend counts twice."""
        import sprint_report
        state = self._state(self._record(300, harness="opencode"), self._record(200))
        total = run_state.run_token_total(state)
        self.assertFalse(total["includes_subagents"], "premise: Claude's main thread is in it")
        self.assertEqual({"opencode"}, run_state.subagent_readers(total))
        self.assertEqual((4600 + 200, 1), sprint_report._run_tokens_actual(state, total))
        section = sprint_report._cost_section(state, "state", total)
        self.assertEqual(4600 + 200, section["figures"]["tokens_total"]["value"])

    @staticmethod
    def _mixed_stamps(harness: str) -> list[dict]:
        """A mixed run's stamps, 4600 tokens in all, in which `harness`'s reading alone holds
        its subagents: for `claude`, Claude's session holds them beside a Cursor session that
        does not; for another harness, its own session holds them beside a Claude main thread
        that does not."""
        own = harness == run_state.CLAUDE
        other = "cursor" if own else harness
        mine, theirs = ({"subagents": True}, {}) if own else ({}, {"subagents": True})
        return [
            {"tokens": 1000, "source": "/c/s.jsonl", **mine, "at": "2026-09-23T00:00:00Z",
             "kind": "open"},
            {"tokens": 5000, "source": "/c/s.jsonl", **mine, "at": "2026-09-23T01:00:00Z",
             "kind": "report"},
            {"tokens": 100, "source": f"{other}:1", "harness": other, **theirs,
             "basis": f"{other} usage", "at": "2026-09-23T00:00:00Z", "kind": "open"},
            {"tokens": 700, "source": f"{other}:1", "harness": other, **theirs,
             "basis": f"{other} usage", "at": "2026-09-23T01:00:00Z", "kind": "report"}]

    def test_a_lane_run_return_leaves_its_record_untagged(self) -> None:
        """AC4. A lane run's usage under `claude`, `codex` or `opencode` is recorded with no
        harness, and a mixed run in which that harness's reading holds its own subagents adds
        the lane's 1000 tokens to the Estimates row, the page Tokens figure and the retro
        total: no reading holds a lane worktree's session, so dropping the record would count
        the lane nowhere. MUTANTS: the call site tags the lane's harness, every harness or
        every one but `claude`, and `subagent_readers` drops the record."""
        import argparse

        import retro
        import sprint
        import sprint_report
        from lib import lanes
        comps = {"input": 900, "output": 100, "cache_write_5m": 0, "cache_write_1h": 0,
                 "cache_read": 0}
        for harness, model in (("claude", "claude-sonnet-4-5"), ("codex", "gpt-5-codex"),
                               ("opencode", "grok-4.7")):
            with self.subTest(harness=harness), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                (root / "sdlc-studio" / ".local").mkdir(parents=True)
                run_state.open_run(str(root), batch=["BG0001"], goal="g")
                reading = {"tokens": 1000, "components": comps, "model": model,
                           "harness": harness, "source": f"/lane/{harness}.json", "priced": 0}
                with mock.patch.object(lanes, "run_readings", return_value=[(reading, None)]):
                    sprint._lane_run_totals(
                        root, argparse.Namespace(tokens=None, agent=None),
                        [{"unit": "BG0001", "outcome": "delivered"}])
                [record] = run_state.read(str(root))[run_state.DELEGATED]
                self.assertNotIn("harness", record, f"a {harness} lane run is tagged")
                self.assertEqual(f"lane-run-{harness}", record["agent"])
                state = {**run_state.read(str(root)),
                         run_state.TOKEN_STAMPS: self._mixed_stamps(harness)}
                total = run_state.run_token_total(state)
                self.assertEqual({harness}, run_state.subagent_readers(total),
                                 f"premise: {harness} is the mixed run's one subagent reader")
                self.assertEqual((4600 + 1000, 1), sprint_report._run_tokens_actual(state, total))
                section = sprint_report._cost_section(state, "state", total)
                self.assertEqual(5600, section["figures"]["tokens_total"]["value"])
                held = {**state, run_state.TOKEN_BASELINE: {"tokens": 1000,
                                                            "source": "/c/s.jsonl"}}
                cap = {"tokens": 5000, "source": "/c/s.jsonl", "basis": "b"}
                if harness == run_state.CLAUDE:
                    cap["includes_subagents"] = True
                with (mock.patch.object(retro, "retro_units", return_value=[]),
                      mock.patch.object(retro, "_run_covers", return_value=True),
                      mock.patch.object(retro, "harness_tokens", return_value=cap),
                      mock.patch.object(run_state, "read", return_value=held)):
                    got = retro.run_attributed_tokens(str(root), "RETRO0001")
                self.assertEqual(4000 + 1000, got["tokens"])
                self.assertEqual(1000, got["delegated_tokens"])
                self.assertEqual(1, got["delegated_records"])

    def test_a_run_whose_every_reading_holds_its_agents_counts_the_tagged_record_as_supplied(
            self) -> None:
        """The retro says how many delegated totals it did not add: over a run whose readings
        all hold their agents, every supplied record, tagged or not. MUTANT: the tagged record
        left out of that count."""
        import retro
        held = {"run_id": "RUN-X", "outcome": "running", run_state.TOKEN_STAMPS: [
            s for s in self._stamps() if s.get("harness") == "opencode"],
                run_state.DELEGATED: [self._record(300, harness="opencode"), self._record(200)],
                run_state.TOKEN_BASELINE: {"tokens": 100, "source": "oc:1",
                                           "harness": "opencode"}}
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value={
                  "tokens": 700, "source": "oc:1", "harness": "opencode", "basis": "b",
                  "includes_subagents": True}),
              mock.patch.object(run_state, "read", return_value=held)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual(600, got["tokens"], "nothing supplied is added over such a run")
        self.assertIn("so the 2 delegated total(s) supplied are not added", got["basis"])

    def test_the_page_total_leaves_the_tagged_record_out_too(self) -> None:
        """The report page's Tokens figure states the same total as the Estimates row."""
        import sprint_report
        state = self._state(self._record(300, harness="opencode"), self._record(200))
        total = run_state.run_token_total(state)
        section = sprint_report._cost_section(state, "state", total)
        self.assertEqual(4800, section["figures"]["tokens_total"]["value"])

    def _accuracy(self, *flags: str) -> tuple[int, str]:
        """`retro.py accuracy` over this fixture's retro through the shipped entry point, with
        its exit code (argparse's own included) and everything it said."""
        import retro
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            try:
                rc = retro.main(["--root", str(self.root), "accuracy", "--id", "RETRO0001",
                                 *flags])
            except SystemExit as exc:
                rc = exc.code
        return rc, said.getvalue()

    #: The opencode session's own reading at the close (`_stamps`'s 100 then 700), which holds
    #: its subagents, and the baseline it was opened on.
    OPENCODE_CAPTURE = {"tokens": 700, "source": "oc:1", "harness": "opencode", "basis": "b",
                        "includes_subagents": True}
    OPENCODE_BASELINE = {"tokens": 100, "source": "oc:1", "harness": "opencode"}

    def _three_totals(self) -> tuple:
        """The run's total three ways over the recorded delegated totals and `_stamps`'s mixed
        run: `_run_tokens_actual` and the page's Tokens figure over every session's stamps, and
        the retro's accuracy total from a close under opencode, whose one capture is the
        opencode session's own reading, with the supplied totals its dollars leave unpriced."""
        import retro
        import sprint_report
        state = {**run_state.read(str(self.root)), run_state.TOKEN_STAMPS: self._stamps()}
        total = run_state.run_token_total(state)
        page = sprint_report._cost_section(state, "state", total)["figures"]["tokens_total"]
        held = {**state, run_state.TOKEN_BASELINE: self.OPENCODE_BASELINE}
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value=self.OPENCODE_CAPTURE),
              mock.patch.object(run_state, "read", return_value=held)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        unpriced = [r["tokens"] for r in (got["delegated_split"] or {}).get("unpriced") or []]
        return sprint_report._run_tokens_actual(state, total), page["value"], got["tokens"], \
            unpriced

    def test_a_delegated_total_recorded_with_its_harness_is_not_added_twice(self) -> None:
        """AC5. `retro.py accuracy --delegated-tokens 300 --delegated-harness opencode`, in a run
        whose opencode session's reading holds its subagents, records the 300 tagged `opencode`
        and every total leaves it out; the same total without the flag is added as before; a
        harness the meter does not read, or the flag with no total, is refused with nothing
        recorded; and help/sprint.md names the flag beside `--delegated-tokens`. MUTANTS: the
        flag's harness not handed to the record, its choices dropped, its no-total refusal
        dropped, and the recorded line not naming the harness."""
        retros = self.root / "sdlc-studio" / "retros"
        retros.mkdir()
        (retros / "RETRO0001-r.md").write_text("# RETRO0001: r\n\n> **Batch:** BG0001\n",
                                               encoding="utf-8")
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        for flags, why in (
                (("--delegated-tokens", "300", "--delegated-harness", "gemini"), "invalid choice"),
                (("--delegated-tokens", "300", "--delegated-harness", "OpenCode"),
                 "invalid choice"),
                (("--delegated-harness", "opencode"), "--delegated-harness")):
            with self.subTest(flags=flags):
                rc, said = self._accuracy(*flags)
                self.assertEqual(2, rc, said)
                self.assertIn(why, said)
                self.assertIn("nothing was recorded" if why != "invalid choice" else "opencode",
                              said)
        self.assertEqual([], run_state.read(str(self.root)).get(run_state.DELEGATED) or [])
        rc, said = self._accuracy("--delegated-tokens", "300", "--delegated-harness", "opencode")
        self.assertEqual(0, rc, said)
        self.assertIn("delegated total recorded (supplied, not measured): 300 under opencode",
                      said)
        [tagged] = run_state.read(str(self.root))[run_state.DELEGATED]
        self.assertEqual("opencode", tagged["harness"])
        self.assertEqual(((4600, 0), 4600, 600, []), self._three_totals())
        rc, said = self._accuracy("--delegated-tokens", "300")
        self.assertEqual(0, rc, said)
        self.assertNotIn("under", said.splitlines()[0])
        self.assertNotIn("harness", run_state.read(str(self.root))[run_state.DELEGATED][-1])
        self.assertEqual(((4900, 1), 4900, 900, []), self._three_totals(),
                         "the untagged total is added, and none is priced over that reading")
        page = (Path(__file__).resolve().parents[2] / "help" / "sprint.md").read_text(
            encoding="utf-8")
        self.assertTrue(any("--delegated-tokens" in p and "--delegated-harness" in p
                            for p in page.split("\n\n")),
                        "help/sprint.md names --delegated-harness beside --delegated-tokens")

    def _retro_fixture(self) -> None:
        retros = self.root / "sdlc-studio" / "retros"
        retros.mkdir()
        (retros / "RETRO0001-r.md").write_text("# RETRO0001: r\n\n> **Batch:** BG0001\n",
                                               encoding="utf-8")

    def _captured(self) -> str:
        """The capture line `retro.py accuracy --tokens-from-harness` prints."""
        rc, said = self._accuracy("--tokens-from-harness")
        self.assertEqual(0, rc, said)
        [line] = [s for s in said.splitlines() if s.startswith("token actual captured")]
        return line

    def _tag(self, tokens: int, *harness: str) -> None:
        flags = ("--delegated-harness", *harness) if harness else ()
        rc, said = self._accuracy("--delegated-tokens", str(tokens), *flags)
        self.assertEqual(0, rc, said)

    def test_an_own_capture_holding_its_agents_says_a_tagged_total_would_count_twice(
            self) -> None:
        """A close under opencode, whose one capture is the opencode session's own reading and
        holds its subagents, leaves an opencode-tagged total out and says adding it would count
        that spend twice, never that none was supplied; an untagged total and one tagged to
        another harness are added beside it. MUTANTS: the sentence dropped, the tagged total
        held by any capture or by none, the count fixed at one, and the no-supply wording kept
        beside a left-out total."""
        import retro
        self._retro_fixture()
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        run_state.update(str(self.root), **{run_state.TOKEN_STAMPS: self._stamps(),
                                            run_state.TOKEN_BASELINE: self.OPENCODE_BASELINE})
        left = ("The opencode reading already holds delegated agents' spend, so the 1 delegated "
                "total(s) supplied under opencode are not added: adding them would count that "
                "spend twice")
        with (mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value=self.OPENCODE_CAPTURE)):
            none = self._captured()
            self.assertIn("cost 600:", none)
            self.assertIn("so no delegated total was supplied to add", none)
            self.assertNotIn("not added", none, "the control: nothing was left out")
            self._tag(300, "opencode")
            tagged = self._captured()
            self.assertIn("cost 600:", tagged)
            self.assertIn(left, tagged)
            self.assertIn("so no other delegated total was supplied to add", tagged)
            self.assertNotIn("no delegated total was supplied", tagged)
            self._tag(300)
            both = self._captured()
            self.assertIn("cost 900:", both)
            self.assertIn("plus 300 SUPPLIED by 1 delegated agent(s)", both)
            self.assertIn(left, both)
            self._tag(200, "claude")
            added = self._captured()
            self.assertIn("cost 1,100:", added, "Claude's session is not in this capture")
            self.assertIn("plus 500 SUPPLIED by 2 delegated agent(s)", added)
            self.assertNotIn("under claude", added)
            self.assertIn("as the sprint report adds them", added,
                          "the report adds a claude-tagged total too: claude holds no agents")
            self.assertIn(left, added)
            self._tag(100, "opencode")
            self.assertIn(left.replace("the 1 delegated", "the 2 delegated"), self._captured())

    def test_a_capture_of_another_harness_adds_a_tagged_record(self) -> None:
        """AC6. A Claude close beside an opencode session whose stamps hold its subagents, read
        from a real Claude transcript through `retro.py accuracy --tokens-from-harness`: the
        capture is the Claude session's span alone (1,000 to 5,000), which does not read the
        opencode session, so an opencode-tagged 300 is added, named as supplied and unpriced,
        and no sentence calls it already counted. MUTANTS: the tagged total held by a capture of
        another harness, or by a capture that does not hold its subagents."""
        import retro
        self._retro_fixture()
        transcripts = self.root / "transcripts"
        transcripts.mkdir()

        def spend(tokens: int) -> None:
            with (transcripts / "session.jsonl").open("a", encoding="utf-8") as fh:
                fh.write(json.dumps({"message": {"model": "m", "usage": {
                    "input_tokens": tokens, "output_tokens": 0}}}) + "\n")
        env = mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(transcripts),
                                           "SDLC_STUDIO_HARNESS": "claude"})
        env.start()
        self.addCleanup(env.stop)
        spend(1000)
        run_state.open_run(str(self.root), batch=["BG0001"], goal="g")
        state = run_state.read(str(self.root))
        self.assertEqual(1000, state[run_state.TOKEN_BASELINE]["tokens"],
                         "premise: the run opened on the transcript's reading")
        [opened] = state[run_state.TOKEN_STAMPS]
        self.assertFalse(opened["subagents"], "premise: the Claude reading holds no subagent")
        comps = dict(opened["components"], input=5000)
        run_state.update(str(self.root), **{run_state.TOKEN_STAMPS: [
            opened, dict(opened, tokens=5000, priced=5000, components=comps,
                         by_model={"m": comps}, kind="report", at="2099-01-01T00:00:00Z"),
            *[s for s in self._stamps() if s.get("harness") == "opencode"]]})
        spend(4000)
        total = run_state.run_token_total(run_state.read(str(self.root)))
        self.assertEqual((4600, {"opencode"}), (total["tokens"],
                                                run_state.subagent_readers(total)),
                         "premise: the stamps hold both sessions, opencode's with its agents")
        self._tag(300, "opencode")
        line = self._captured()
        self.assertIn("AT LEAST 4,300", line)
        self.assertIn("plus 300 SUPPLIED by 1 delegated agent(s)", line)
        for false in ("already holds", "twice", "not added", "No delegated total was supplied"):
            self.assertNotIn(false, line)
        got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual((4300, 300, 1),
                         (got["tokens"], got["delegated_tokens"], got["delegated_records"]))
        self.assertEqual([300], [r["tokens"] for r in got["delegated_split"]["unpriced"]])
        self._tag(200, "claude")
        line = self._captured()
        self.assertIn("plus 500 SUPPLIED by 2 delegated agent(s)", line,
                      "a capture that holds no subagent holds no claude-tagged total either")
        self.assertNotIn("not added", line)

    def test_a_capture_holding_its_own_agents_adds_a_total_tagged_to_another_harness(
            self) -> None:
        """AC6 over stamps that all hold their subagents: a Claude capture that holds its own
        subagents leaves the untagged and the claude-tagged totals out, as before, and adds the
        opencode-tagged one, whose session it does not read, saying which it added. MUTANTS:
        every total left out over such stamps, and the added one not named."""
        import retro
        stamps = [dict(s, subagents=True) for s in self._stamps()]
        held = {"run_id": "RUN-X", "outcome": "running", run_state.TOKEN_STAMPS: stamps,
                run_state.DELEGATED: [self._record(300, harness="opencode"), self._record(200),
                                      self._record(100, harness="claude")],
                run_state.TOKEN_BASELINE: {"tokens": 1000, "source": "/c/s.jsonl"}}
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value={
                  "tokens": 5000, "source": "/c/s.jsonl", "basis": "b",
                  "includes_subagents": True}),
              mock.patch.object(run_state, "read", return_value=held)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual((4300, 300, 3),
                         (got["tokens"], got["delegated_tokens"], got["delegated_records"]))
        self.assertIn("cost 4,300:", got["basis"])
        self.assertIn("The subagents are already in the reading, so the 2 delegated total(s) "
                      "supplied are not added. It adds 300 SUPPLIED by 1 delegated agent(s) "
                      "tagged to another harness, whose session this reading does not read",
                      got["basis"])
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value={
                  "tokens": 5000, "source": "/c/s.jsonl", "basis": "b"}),
              mock.patch.object(run_state, "read", return_value=held)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual((4400, 400), (got["tokens"], got["delegated_tokens"]),
                         "a capture holding no subagent adds both tagged totals, not the "
                         "untagged one the stamps hold")
        self.assertEqual([300, 100], [r["tokens"] for r in got["delegated_split"]["unpriced"]],
                         "its dollars name only the totals it adds")
        alone = {**held, run_state.DELEGATED: [self._record(300, harness="opencode")]}
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value={
                  "tokens": 5000, "source": "/c/s.jsonl", "basis": "b",
                  "includes_subagents": True}),
              mock.patch.object(run_state, "read", return_value=alone)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual(4300, got["tokens"])
        self.assertNotIn("not added", got["basis"], "nothing this capture holds was supplied")
        mixed = {**held, run_state.TOKEN_STAMPS: self._stamps()}
        with (mock.patch.object(retro, "retro_units", return_value=[]),
              mock.patch.object(retro, "_run_covers", return_value=True),
              mock.patch.object(retro, "harness_tokens", return_value={
                  "tokens": 5000, "source": "/c/s.jsonl", "basis": "b",
                  "includes_subagents": True}),
              mock.patch.object(run_state, "read", return_value=mixed)):
            got = retro.run_attributed_tokens(str(self.root), "RETRO0001")
        self.assertEqual((4500, 500), (got["tokens"], got["delegated_tokens"]),
                         "beside stamps that do not all hold theirs, the claude-tagged total "
                         "this capture holds is left out and the other two are added")
        self.assertIn("so the delegated totals supplied are added, though the sprint report's "
                      "figures over every session's stamps leave out the 1 tagged to a harness "
                      "whose reading holds them, and an agent", got["basis"])
        self.assertIn("The claude reading already holds delegated agents' spend, so the 1 "
                      "delegated total(s) supplied under claude are not added", got["basis"])

    def test_the_dollar_row_leaves_a_tagged_record_out_of_what_it_names_unpriced(self) -> None:
        """The Estimates Dollar cost row names unpriced only the supplied totals its Tokens row
        adds: the tagged record the Tokens row leaves out is not among them. MUTANTS: the split
        read over every record, at the call site or in `delegated_split`."""
        import sprint_report
        state = self._state(self._record(300, harness="opencode"), self._record(200))
        total = run_state.run_token_total(state)
        self.assertEqual([200, 300], sorted(
            r["tokens"] for r in run_state.delegated_split(state)["unpriced"]))
        self.assertEqual([200], [r["tokens"] for r in run_state.delegated_split(
            state, run_state.subagent_readers(total))["unpriced"]])
        head = sprint_report._estimate_row("Priced cost", None, 1, "b", "state", "x", "y")
        with (mock.patch.object(sprint_report, "_priced_row", return_value=head),
              mock.patch.object(sprint_report, "_usd_rows", return_value=[]) as usd_rows):
            sprint_report._estimates_section(state, "state", [], total, None, usd={},
                                             priced_unit_rule=False, cost_forecast_rule=False)
        named = usd_rows.call_args.args[4]
        self.assertEqual([200], [r["tokens"] for r in named["unpriced"]])

    def test_untagged_records_are_added_as_before(self) -> None:
        """AC3. MUTANT: stop adding untagged records, which understates a Claude-only fan-out."""
        import sprint_report
        state = self._state(self._record(300), self._record(200))
        total = run_state.run_token_total(state)
        self.assertEqual((4600 + 500, 2), sprint_report._run_tokens_actual(state, total))
        self.assertEqual(500, run_state.delegated_total(state, run_state.subagent_readers(total)))
        claude_only = {"run_id": "RUN-X", run_state.TOKEN_STAMPS: self._stamps()[:2],
                       run_state.DELEGATED: [self._record(300, harness="opencode")]}
        total = run_state.run_token_total(claude_only)
        self.assertEqual(set(), run_state.subagent_readers(total),
                         "a run Claude alone metered excludes no harness")
        self.assertEqual((4000 + 300, 1), sprint_report._run_tokens_actual(claude_only, total))


class UsdHarnessBillingTests(unittest.TestCase):
    """`run_state.usd` prices a run that mixed harnesses by the harness that read each part."""

    def _table(self, billing: str):
        from lib import prices  # noqa: PLC0415
        shipped = Path(prices.__file__).resolve().parents[2] / "templates" / "model-prices.json"
        return prices.load(path=shipped, pricing={"copilot_billing": billing})

    @staticmethod
    def _split(tokens: int) -> dict:
        comps = dict.fromkeys(run_state.TOKEN_COMPONENTS, 0)
        return {"gpt-6-luna": {**comps, "input": tokens, "output": tokens}}

    def test_mixed_harness_total_is_priced_by_harness(self) -> None:
        """BG1888 AC2. MUTANTS: every part priced from the one table, so the Copilot part's
        shared id keeps its token price; every part priced as Copilot, so the Codex part loses
        its price; only the first part priced; the covered share read from the first part
        alone. The controls: the Codex part alone, and the same two parts under token
        billing."""
        from lib import prices  # noqa: PLC0415
        table = self._table("requests")
        codex_only = run_state.usd(self._split(500), table)
        self.assertIsNotNone(codex_only["usd"], "premise: the table prices the id")
        got = run_state.usd(None, table, by_harness={"copilot": self._split(300),
                                                     "codex": self._split(500)})
        self.assertAlmostEqual(codex_only["usd"], got["usd"])
        self.assertEqual(["gpt-6-luna"], [m["model"] for m in got["models"]])
        [one] = got["unpriced"]
        self.assertIn("the plan bills by request", one["reason"])
        self.assertAlmostEqual(300 * 2 / (300 * 2 + 500 * 2), one["share"])
        self.assertAlmostEqual(500 * 2 / (300 * 2 + 500 * 2), got["covered"])
        alone = run_state.usd(None, table, by_harness={"copilot": self._split(300)})
        self.assertIsNone(alone["usd"])
        tokens = run_state.usd(None, self._table("tokens"),
                               by_harness={"copilot": self._split(300),
                                           "codex": self._split(500)})
        self.assertAlmostEqual(run_state.usd(self._split(800), self._table("tokens"))["usd"],
                               tokens["usd"])
        self.assertEqual([], tokens["unpriced"])
        self.assertEqual(prices.REQUEST_BILLING, table.copilot_billing)

    def test_a_split_without_a_harness_is_priced_as_it_was(self) -> None:
        """MUTANT: a split with no `by_harness` read as empty, so a caller that names none
        reads no split."""
        table = self._table("requests")
        got = run_state.usd(self._split(500), table)
        self.assertIsNotNone(got["usd"])
        self.assertEqual({"usd": None, "reason": "the reading carries no per-model split of "
                                                 "its components"},
                         {k: run_state.usd(None, table)[k] for k in ("usd", "reason")})
        self.assertIsNone(run_state.usd(None, table, by_harness={})["usd"])


class UnmeasuredCloseWarningTests(unittest.TestCase):
    """The close's warning that no closing token reading could be taken names `TRANSCRIPTS_ENV`
    only for a harness that reads transcripts from a folder, and says why the reading was None."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self.transcripts = Path(self.tmp.name) / "transcripts"
        self.transcripts.mkdir()
        env = mock.patch.dict(os.environ, {token_meters.HARNESS_ENV: "claude",
                                           run_state.TRANSCRIPTS_ENV: str(self.transcripts)})
        env.start()
        self.addCleanup(env.stop)

    def _said(self) -> str:
        return " ".join(run_state.unmeasured_close_warning(self.root).split())

    def _other(self, harness: str, reason: str) -> str:
        reading = {"tokens": None, token_meters.HARNESS: harness, "reason": reason}
        with mock.patch.object(run_state, "session_tokens", return_value=reading):
            return self._said()

    def test_the_variable_is_named_only_for_a_transcript_harness(self) -> None:
        """AC1. MUTANTS: the variable named whatever the harness; named for a transcript that was
        found; left out where Claude found no transcript; a harness that could not be chosen
        told to set it."""
        self.assertIn(f"{run_state.TRANSCRIPTS_ENV}=", self._said(),
                      "Claude with no transcript in its folder is told where to point it")
        for harness in ("cursor", "copilot", "opencode", "codex"):
            said = self._other(harness, f"the {harness} reader: no run id")
            self.assertNotIn(run_state.TRANSCRIPTS_ENV, said, harness)
            self.assertIn(f"the {harness} meter", said)
            self.assertIn(f"the {harness} reader: no run id", said, "the reason is kept")
            self.assertIn("NOT MEASURED", said)
        refused = self._other(None, f"{token_meters.HARNESS_ENV} is not set and 2 stores exist")
        self.assertNotIn(run_state.TRANSCRIPTS_ENV, refused)
        self.assertIn("no harness could be chosen", refused)
        self.assertIn("NOT MEASURED", refused)
        (self.transcripts / "s.jsonl").write_text('{"type": "user"}\n', encoding="utf-8")
        self.assertNotIn(run_state.TRANSCRIPTS_ENV, self._said(),
                         "a transcript was found, so naming the folder cannot fix the reading")

    def test_a_transcript_without_usage_is_worded_as_such(self) -> None:
        """AC2. MUTANTS: the usage-less transcript worded as a missing one; a transcript that
        cannot be read worded as one with no usage; the reason dropped."""
        (self.transcripts / "s.jsonl").write_text('{"type": "user"}\n', encoding="utf-8")
        said = self._said()
        self.assertIn("holds no usage record", said)
        self.assertIn("s.jsonl", said)
        self.assertNotIn("no live session transcript was found", said)
        self.assertIn("NOT MEASURED", said)
        (self.transcripts / "s.jsonl").write_text(
            '{"message": {"id": "m", "usage": {"input_tokens": "x"}}}\n', encoding="utf-8")
        bad = self._said()
        self.assertNotIn("holds no usage record", bad)
        self.assertNotIn("no live session transcript was found", bad)
        self.assertIn("could not be read", bad)
        self.assertIn("malformed usage record", bad)


class StaleTranscriptReasonTests(unittest.TestCase):
    """With no run open and the repository's own folder holding only a transcript written long
    ago, `resolve_session` reads nothing and says why. The reason names that file and the
    instant it was last written, as a UTC stamp in the project's one written form, so an
    operator can tell a frozen file from a missing one."""

    #: The frozen file's modification time: seconds and minutes both non-zero, so a format that
    #: drops either one cannot match by coincidence.
    WRITTEN = "2026-07-29T09:07:05Z"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        home = self.tmp / "home"
        # A zone far from UTC, so a reason formatted in local time differs from the UTC one.
        env = mock.patch.dict(os.environ, {"HOME": str(home), "TZ": "Asia/Kolkata"})
        env.start()
        self.addCleanup(env.stop)
        if hasattr(time, "tzset"):
            time.tzset()
            self.addCleanup(time.tzset)
        os.environ.pop(run_state.TRANSCRIPTS_ENV, None)
        self.root = self.tmp / "repo"
        self.root.mkdir()
        self.own = home / ".claude" / "projects" / run_state.harness_project_slug(self.root)
        self.own.mkdir(parents=True)
        self.frozen = self.own / "old-session.jsonl"
        self.frozen.write_text('{"type": "user"}\n', encoding="utf-8")
        then = datetime.strptime(self.WRITTEN, "%Y-%m-%dT%H:%M:%S%z").timestamp()
        os.utime(self.frozen, (then, then))

    def test_the_reason_names_the_last_written_time(self) -> None:
        """AC1. MUTANT: format the time with an hour-only pattern, in local time, or drop the
        clause; each changes the text asserted here."""
        transcript, folder, reason = run_state.resolve_session(self.root)
        self.assertIsNone(transcript, "a frozen transcript is never read as the live session")
        self.assertEqual(folder, self.own)
        self.assertIn(f"the newest in {self.own} is old-session.jsonl, "
                      f"last written {self.WRITTEN}, not within the last "
                      f"{run_state.LIVE_WITHIN_SECONDS // 60} minutes", reason)


class UnmeasuredCloseWarningSentenceTests(unittest.TestCase):
    """The warning's closing sentences and the branch for a meter that raised are worded whole."""

    setUp = UnmeasuredCloseWarningTests.setUp
    _said = UnmeasuredCloseWarningTests._said

    def test_the_variable_sentence_closes_the_warning(self) -> None:
        said = self._said()
        self.assertTrue(said.endswith(
            f"Set {run_state.TRANSCRIPTS_ENV}=<the folder holding the live session's transcript> "
            "on the sprint.py call that closes the run."), said)
        (self.transcripts / "s.jsonl").write_text('{"type": "user"}\n', encoding="utf-8")
        self.assertTrue(self._said().endswith(
            "A reading can be taken once the session has made a model call."), self._said())

    def test_a_meter_that_raises_is_named_by_its_exception(self) -> None:
        with mock.patch.object(run_state, "session_tokens", side_effect=KeyError("x")):
            said = self._said()
        self.assertEqual(said, "warning: no closing token reading could be taken (the meter could "
                               "not be read: KeyError), so this run's cost reads NOT MEASURED.")


class ForkedSessionTests(sessions._Store):
    """BG2254: a forked session's transcript repeats its parent's messages, ids and all. The
    run's total counts each of those calls once."""

    A, C = sessions.SESSION_A, sessions.SESSION_C

    def fork(self) -> None:
        (self.own / f"{self.C}.jsonl").write_bytes((self.own / f"{self.A}.jsonl").read_bytes())
        self.running(self.C)

    def assertCounted(self, *usages: dict) -> None:
        total = self.total()
        ran = meter._sum(*usages)
        self.assertEqual(ran, total["components"])
        self.assertEqual(meter._tokens(ran), total["tokens"])
        self.assertEqual(meter._priced(ran), total["priced"])
        self.assertEqual(ran, {c: sum(m[c] for m in total["by_model"].values()) for c in ran})
        self.assertEqual(meter._tokens(ran), sum(x["tokens"] for x in total["shares"]))

    def test_a_copied_call_is_counted_once_in_the_runs_total(self) -> None:
        """MUTANTS: each session's delta summed as stamped; a call copied from before the run,
        or one the parent's readings have not reached, taken off the fork; the parent's later
        reading of it left counted twice."""
        first, second, third = sessions.FIRST, sessions.SECOND, sessions.THIRD
        self.handed_over()                       # A: msg_first; B: msg_second
        time.sleep(0.02)
        self.says(self.A, "msg_late", sessions.STRANGER)    # after A's last reading
        self.fork()                              # C holds msg_before, msg_first and msg_late
        self.says(self.C, "msg_third", third)
        self.stamp()
        self.assertCounted(first, second, third, sessions.STRANGER)
        self.stamp()
        self.assertCounted(first, second, third, sessions.STRANGER)
        self.running(self.A)                     # A now reads msg_late too
        self.stamp()
        self.assertCounted(first, second, third, sessions.STRANGER)
        closing = self.rs.session_tokens(self.ws.root)
        self.assertEqual(self.total()["tokens"],
                         self.rs.total_closing_on(self.ws.state(), closing)["tokens"])

    def test_a_copy_stays_left_out_when_the_parent_loses_its_record(self) -> None:
        self.handed_over()
        self.says(self.A, "msg_tail", sessions.BEFORE)
        self.running(self.A)
        self.stamp()
        self.fork()
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp()
        path = self.own / f"{self.A}.jsonl"
        kept = [ln for ln in path.read_text(encoding="utf-8").splitlines()
                if '"msg_first"' not in ln]
        path.write_text("".join(f"{ln}\n" for ln in kept), encoding="utf-8")
        self.running(self.C)
        self.says(self.C, "msg_more", sessions.STRANGER)
        self.stamp()
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.THIRD, sessions.STRANGER,
                           sessions.BEFORE)
        path.unlink()
        self.stamp()
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.THIRD, sessions.STRANGER,
                           sessions.BEFORE)

    def reading(self) -> list:
        """Every stamp, and the total over each prefix of them."""
        stamps = [{k: v for k, v in s.items() if k != self.rs.READ_EXTENT}
                  for s in self.ws.state()[self.rs.TOKEN_STAMPS]]
        return [(s, self.rs.run_token_total({**self.ws.state(), self.rs.TOKEN_STAMPS:
                                             stamps[:n + 1]})) for n, s in enumerate(stamps)]

    def parent_stamps_after_the_fork(self) -> None:
        before = self.reading()
        self.running(self.A)
        self.stamp("unit-start")
        self.assertEqual(before, self.reading()[:len(before)])

    def forked_after_late_work(self) -> None:
        self.handed_over()
        time.sleep(0.02)
        self.says(self.A, "msg_late", sessions.STRANGER)
        self.fork()

    def test_a_later_stamp_leaves_a_filed_page_as_it_read(self) -> None:
        report = meter._live("sprint_report")
        self.forked_after_late_work()
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp()
        filed = report.file_report(self.ws.root, self.ws.page())
        end = datetime.now(timezone.utc)
        time.sleep(1.1)         # a stamp records whole seconds, and the window ends here
        window = self.rs.run_token_total(report._metered(self.ws.state(), end))  # noqa: SLF001
        self.parent_stamps_after_the_fork()
        self.assertEqual(window, self.rs.run_token_total(
            report._metered(self.ws.state(), end)))  # noqa: SLF001
        self.assertTrue(report.revalidate(self.ws.root, filed)["valid"])

    def test_a_later_stamp_leaves_a_units_priced_span_as_it_read(self) -> None:
        sprint = meter._live("sprint")
        self.forked_after_late_work()
        opened = self.stamp("unit-start")
        start = self.total()["tokens"]
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp("unit-end")
        unit = self.ws.state()["batch"][0]
        self.rs.update(self.ws.root, unit_actuals={unit: {
            "start_source": opened["source"], "start_tokens": start,
            "tokens": self.total()["tokens"] - start, "open": False}})
        priced = sprint._unit_priced_spans(self.ws.state())  # noqa: SLF001
        self.assertIsNotNone(priced[unit])
        self.parent_stamps_after_the_fork()
        self.assertEqual(priced, sprint._unit_priced_spans(self.ws.state()))  # noqa: SLF001

    def test_the_reports_rows_by_model_add_up_over_a_fork_on_another_model(self) -> None:
        """MUTANT: a session's copies recorded on another session's reading, which a total over
        one model's stamps does not hold."""
        self.forked_after_late_work()
        path = self.own / f"{self.C}.jsonl"
        meter._Transcripts._append(path, [  # noqa: SLF001
            ln.replace(meter.MODEL, "claude-sonnet-5-5") for ln in
            meter._Transcripts._records("msg_third", sessions.THIRD,  # noqa: SLF001
                                        datetime.now(timezone.utc), "/elsewhere")])
        time.sleep(0.02)
        self.stamp()
        self.parent_stamps_after_the_fork()      # the parent now counts msg_late too
        cost = self.section("cost")
        rows = {r["model_name"]["value"]: r["model_tokens"]["value"] for r in cost["rows"]}
        self.assertGreater(len(rows), 1, "premise: the report totals the sessions apart")
        self.assertEqual(cost["figures"]["tokens_total"]["value"], sum(rows.values()), rows)
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.THIRD, sessions.STRANGER)

    def test_copies_that_arrive_later_are_taken_off_too(self) -> None:
        self.handed_over()
        self.says(self.A, "msg_big", sessions.STRANGER)
        self.running(self.A)
        self.stamp()
        self.fork()
        path = self.own / f"{self.C}.jsonl"
        parent = path.read_text(encoding="utf-8").splitlines()
        path.write_text("".join(f"{ln}\n" for ln in parent if '"msg_big"' not in ln),
                        encoding="utf-8")
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp()                              # one copy so far
        with path.open("a", encoding="utf-8") as fh:
            fh.write("".join(f"{ln}\n" for ln in parent if '"msg_big"' in ln))
        self.stamp()
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.THIRD, sessions.STRANGER)

    def test_the_legacy_baseline_does_not_say_how_far_the_parent_was_read(self) -> None:
        """It records a whole second, whose end is past work the parent's readings never saw."""
        self.forked_after_late_work()
        state = self.ws.state()
        self.assertIn(self.rs.TOKEN_BASELINE, state, "premise: the run holds one")
        state[self.rs.TOKEN_BASELINE]["at"] = datetime.now(timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ")
        self.rs.write(self.ws.root, state)
        time.sleep(1.1)                           # the fork is read in a later second
        self.stamp()
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.STRANGER)

    def test_a_run_with_no_fork_records_no_copy(self) -> None:
        self.handed_over()
        self.parent_stamps_after_the_fork()
        self.assertFalse([s for s, _ in self.reading() if self.rs.SESSIONS_COPIED in s])

    def test_a_copy_larger_than_its_original_is_counted_at_the_larger(self) -> None:
        self.handed_over()
        self.fork()
        path = self.own / f"{self.C}.jsonl"
        kept = [ln for ln in path.read_text(encoding="utf-8").splitlines()
                if '"msg_first"' not in ln]
        path.write_text("".join(f"{ln}\n" for ln in kept), encoding="utf-8")
        self.says(self.C, "msg_first", sessions.THIRD)
        self.stamp()
        self.assertCounted(sessions.THIRD, sessions.SECOND)

    def test_a_parent_the_total_takes_nothing_from_holds_no_copy(self) -> None:
        self.handed_over()
        state = self.ws.state()
        state[self.rs.TOKEN_STAMPS] = [s for s in state[self.rs.TOKEN_STAMPS]
                                       if s["kind"] == "handoff"
                                       or Path(s["source"]).stem != self.A]
        state.pop(self.rs.TOKEN_BASELINE, None)
        self.rs.write(self.ws.root, state)
        self.fork()
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp()
        self.assertIn(self.A, " ".join(self.total()["uncovered"]), "premise: A covers no span")
        self.assertEqual(meter._sum(sessions.FIRST, sessions.SECOND, sessions.THIRD),
                         self.total()["components"])

    def test_calls_with_no_id_are_not_merged(self) -> None:
        # the harness writes three records a message, and with no id each counts by itself
        self.handed_over()
        self.says(self.A, None, sessions.STRANGER)
        self.running(self.A)
        self.stamp()
        self.fork()
        self.says(self.C, "msg_third", sessions.THIRD)
        self.stamp()
        self.assertCounted(sessions.FIRST, sessions.SECOND, sessions.THIRD,
                           *[sessions.STRANGER] * 6)
        self.assertNotIn("difference", [r["role"] for r in self.anatomy()["roles"]])


if __name__ == "__main__":
    unittest.main()
