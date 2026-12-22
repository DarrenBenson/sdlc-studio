#!/usr/bin/env python3
"""BG1796: the shipped price table carries Anthropic's list of 2026-11-30 for Claude Fable 5.2
and Mythos 5.2, and Haiku 5.5's price for a prompt over 100,000 tokens, and the Claude run meter
prices each Haiku request at the rate its own prompt bills.

BG2135 adds the list's rates for Claude Opus 5.6 and Claude Sonnet 5.6, read on 2026-12-22.

Each figure below is the list as read at https://platform.claude.com/docs/en/about-claude/pricing
on the date given beside it, in US dollars a million tokens. A fixture transcript is priced through the shipped
reader (`run_state.claude_tokens`) and the shipped pricer (`run_state.usd`), as `sprint.py report`
prices a run's dollars."""
# test-census-subject: .claude/skills/sdlc-studio/scripts/lib/prices.py
from __future__ import annotations

import json
import math
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from lib import prices  # noqa: E402
from lib import run_state  # noqa: E402
import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace

SHIPPED = SCRIPTS.parent / "templates" / "model-prices.json"
PAGE = "https://platform.claude.com/docs/en/about-claude/pricing"
#: The list read on 2026-11-30: input, output, five-minute and one-hour cache writes, cache read.
LIST_5_2 = {"input": 8.0, "output": 40.0, "cache_write_5m": 10.0, "cache_write_1h": 16.0,
            "cache_read": 0.2}
HAIKU_BASE = {"input": 0.1, "output": 0.5, "cache_write_5m": 0.125, "cache_write_1h": 0.2,
              "cache_read": 0.01}
HAIKU_LONG = {"input": 0.5, "output": 2.5, "cache_write_5m": 0.625, "cache_write_1h": 1.0,
              "cache_read": 0.05}
HAIKU = "claude-haiku-5-5"
#: The list read on 2026-12-22.
LIST_5_6 = {
    "claude-opus-5-6": {"input": 4.0, "output": 20.0, "cache_write_5m": 5.0,
                        "cache_write_1h": 8.0, "cache_read": 0.2},
    "claude-sonnet-5-6": {"input": 2.0, "output": 10.0, "cache_write_5m": 2.5,
                          "cache_write_1h": 4.0, "cache_read": 0.1},
}


def _usd(components: dict, rates: dict) -> float:
    return sum(components[c] * rates[c] for c in rates) / 1_000_000


def _record(msg_id: str, model: str, comps: dict) -> str:
    """One Claude Code assistant line carrying `comps` as the harness records its usage."""
    usage = {"input_tokens": comps["input"], "output_tokens": comps["output"],
             "cache_creation_input_tokens": comps["cache_write_5m"] + comps["cache_write_1h"],
             "cache_creation": {"ephemeral_5m_input_tokens": comps["cache_write_5m"],
                                "ephemeral_1h_input_tokens": comps["cache_write_1h"]},
             "cache_read_input_tokens": comps["cache_read"]}
    return json.dumps({"type": "assistant", "timestamp": "2026-11-30T10:00:00Z",
                       "message": {"id": msg_id, "model": model, "usage": usage}})


#: A Haiku request whose prompt (input, both cache writes and cache read) is 150,000 tokens.
#: Its input and cache read are 49,000 and either cache write alone leaves it at 99,500, so it
#: crosses the threshold only when both writes are counted.
LONG_REQUEST = {"input": 10_000, "output": 2_000, "cache_write_5m": 50_500,
                "cache_write_1h": 50_500, "cache_read": 39_000}
#: One of 104,000 tokens, 26,000 of each prompt component: leaving any one out reads 78,000.
EVERY_PART_REQUEST = {"input": 26_000, "output": 1_000, "cache_write_5m": 26_000,
                      "cache_write_1h": 26_000, "cache_read": 26_000}
#: One whose prompt is 50,000 tokens.
SHORT_REQUEST = {"input": 5_000, "output": 1_000, "cache_write_5m": 4_000,
                 "cache_write_1h": 1_000, "cache_read": 40_000}
#: One whose prompt is exactly 100,000 tokens: not over the threshold, so the base rate.
EDGE_REQUEST = {"input": 20_000, "output": 500, "cache_write_5m": 0, "cache_write_1h": 0,
                "cache_read": 80_000}


class AnthropicPricesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="bg1796-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "repo"
        self.transcripts = self.tmp / "transcripts"
        self.root.mkdir()
        self.transcripts.mkdir()

    def _meter(self, *lines: str) -> dict:
        """The run meter's reading of a session transcript holding `lines`, and its dollars."""
        (self.transcripts / "session.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        reading = run_state.claude_tokens(self.root, self.transcripts, env={})
        self.assertIsNotNone(reading.get("tokens"), reading.get("reason"))
        return reading

    def test_fable_and_mythos_5_2_are_priced_at_the_list(self) -> None:
        raw = {e["model"]: e for e in json.loads(SHIPPED.read_text(encoding="utf-8"))["models"]}
        table = prices.load()
        for model in ("claude-fable-5-2", "claude-mythos-5-2"):
            with self.subTest(model=model):
                self.assertIn(model, raw, "the shipped table lists the model")
                entry = raw[model]
                self.assertEqual({c: entry[c] for c in LIST_5_2}, LIST_5_2)
                self.assertEqual("2026-11-30", entry["effective"], "dated when re-checked")
                self.assertTrue(entry["source"].startswith(PAGE), "sourced to the list")
                self.assertIsNone(prices.long_context(model, table),
                                  "the list bills the full context window at one rate")
        # The run meter prices a session whose one record is Fable 5.2, not reports it unpriced.
        comps = {"input": 3_000, "output": 7_000, "cache_write_5m": 20_000,
                 "cache_write_1h": 5_000, "cache_read": 900_000}
        reading = self._meter(_record("msg_fable", "claude-fable-5-2", comps))
        got = run_state.usd(reading[run_state.BY_MODEL], prices.load(self.root))
        self.assertEqual([], got["unpriced"], got["reason"])
        self.assertTrue(math.isclose(got["usd"], _usd(comps, LIST_5_2), rel_tol=1e-12),
                        f"{got['usd']!r} != {_usd(comps, LIST_5_2)!r}")
        self.assertEqual(1.0, got["covered"])

    def test_opus_and_sonnet_5_6_are_priced_at_the_list(self) -> None:
        raw = {e["model"]: e for e in json.loads(SHIPPED.read_text(encoding="utf-8"))["models"]}
        table = prices.load()
        for model, rates in LIST_5_6.items():
            with self.subTest(model=model):
                self.assertIn(model, raw, "the shipped table lists the model")
                entry = raw[model]
                self.assertEqual({c: entry[c] for c in rates}, rates)
                self.assertEqual("2026-12-22", entry["effective"], "dated when read")
                self.assertTrue(entry["source"].startswith(PAGE), "sourced to the list")
                self.assertIsNone(prices.long_context(model, table),
                                  "the list bills the full context window at one rate")

    def test_a_session_on_opus_and_sonnet_5_6_is_priced(self) -> None:
        comps = {"input": 3_000, "output": 7_000, "cache_write_5m": 20_000,
                 "cache_write_1h": 5_000, "cache_read": 900_000}
        reading = self._meter(*(_record(f"msg_{model}", model, comps) for model in LIST_5_6))
        got = run_state.usd(reading[run_state.BY_MODEL], prices.load(self.root))
        self.assertEqual([], got["unpriced"], got["reason"])
        want = sum(_usd(comps, rates) for rates in LIST_5_6.values())
        self.assertTrue(math.isclose(got["usd"], want, rel_tol=1e-12), f"{got['usd']!r} != {want!r}")
        self.assertEqual(1.0, got["covered"])

    def test_a_haiku_request_over_100k_prices_at_the_long_rate(self) -> None:
        table = prices.load()
        long = prices.long_context(HAIKU, table)
        self.assertIsNotNone(long, "Haiku 5.5 carries the list's long-context block")
        self.assertEqual(HAIKU_LONG, {c: getattr(long, c) for c in HAIKU_LONG})
        self.assertEqual(HAIKU_BASE, {c: getattr(table.models[HAIKU], c) for c in HAIKU_BASE})
        self.assertEqual(100_001, long.from_prompt_tokens, "over 100,000, not from it")
        self.assertEqual("2026-11-30", long.effective.isoformat())
        self.assertTrue(long.source.startswith(PAGE))
        reading = self._meter(_record("msg_long", HAIKU, LONG_REQUEST),
                              _record("msg_short", HAIKU, SHORT_REQUEST))
        split = reading[run_state.BY_MODEL]
        self.assertEqual(LONG_REQUEST, split[HAIKU + prices.LONG_CONTEXT_ID],
                         "the 150,000-token request is booked under the long-context id")
        self.assertEqual(SHORT_REQUEST, split[HAIKU], "the 50,000-token one under the model")
        got = run_state.usd(split, prices.load(self.root))
        want = _usd(LONG_REQUEST, HAIKU_LONG) + _usd(SHORT_REQUEST, HAIKU_BASE)
        self.assertTrue(math.isclose(got["usd"], want, rel_tol=1e-12), f"{got['usd']!r} != {want!r}")
        self.assertIsNone(got["lower_bound"], "judged per request, so the figure is exact")
        # Judged from the model's total (200,000 tokens) both would bill at the long rate.
        both = _usd(LONG_REQUEST, HAIKU_LONG) + _usd(SHORT_REQUEST, HAIKU_LONG)
        self.assertFalse(math.isclose(got["usd"], both, rel_tol=1e-9))

    def test_a_haiku_request_of_exactly_100k_prices_at_the_base_rate(self) -> None:
        reading = self._meter(_record("msg_edge", HAIKU, EDGE_REQUEST))
        split = reading[run_state.BY_MODEL]
        self.assertEqual(EDGE_REQUEST, split[HAIKU])
        got = run_state.usd(split, prices.load(self.root))
        self.assertTrue(math.isclose(got["usd"], _usd(EDGE_REQUEST, HAIKU_BASE), rel_tol=1e-12))
        self.assertIsNone(got["lower_bound"], "the long id named at zero marks it exact")

    def test_every_prompt_component_counts_toward_the_threshold(self) -> None:
        reading = self._meter(_record("msg_every", HAIKU, EVERY_PART_REQUEST))
        self.assertEqual(EVERY_PART_REQUEST,
                         reading[run_state.BY_MODEL][HAIKU + prices.LONG_CONTEXT_ID])

    def test_the_memo_reading_books_each_request_as_the_whole_read_does(self) -> None:
        (self.root / "sdlc-studio").mkdir()
        lines = (_record("msg_long", HAIKU, LONG_REQUEST), _record("msg_short", HAIKU, SHORT_REQUEST))
        first = self._meter(*lines)[run_state.BY_MODEL]
        self.assertTrue(run_state._memo_path(self.root).is_file(), "a memo was left")  # noqa: SLF001
        again = run_state.claude_tokens(self.root, self.transcripts, env={})[run_state.BY_MODEL]
        self.assertEqual(first, again)
        self.assertEqual(LONG_REQUEST, again[HAIKU + prices.LONG_CONTEXT_ID])

    def test_a_record_with_no_message_id_is_a_total_and_keeps_its_lower_bound(self) -> None:
        line = json.loads(_record("x", HAIKU, LONG_REQUEST))
        del line["message"]["id"]
        # Beside it a short request with an id, which alone would name the long id at zero.
        reading = self._meter(json.dumps(line), _record("msg_short", HAIKU, SHORT_REQUEST))
        split = reading[run_state.BY_MODEL]
        self.assertNotIn(HAIKU + prices.LONG_CONTEXT_ID, split, "nothing judged it per request")
        self.assertEqual({c: LONG_REQUEST[c] + SHORT_REQUEST[c] for c in LONG_REQUEST},
                         split[HAIKU], "the total and the short request, under the model")
        got = run_state.usd(split, prices.load(self.root))
        self.assertIn("lower bound", got["lower_bound"] or "")


def _scaled(comps: dict, n: int) -> dict:
    return {c: v * n for c, v in comps.items()}


class AStampBookedBeforeTheChangeTests(meter._Case):
    """A run opened on a stamp that booked a Haiku request over 100,000 tokens under the model
    (as the meter did before BG1796) and closed on one that books it under the long-context id:
    the run's Haiku spend is priced at the base rate and labelled a lower bound, never at the
    long rate as exact, nor booked to `mixed` and left unpriced. The pre-change open stamp is
    taken with `_booking_table` returning None, which books every request under its model."""

    def _run(self, *, before: bool, short: int, pre_open: str = HAIKU) -> tuple[dict, dict]:
        rs = self.rs
        ws = self.workspace(agents=False)
        ws.tx._append(ws.tx.main, [_record("pre_long", pre_open, LONG_REQUEST)])
        if before:
            with unittest.mock.patch.object(rs, "_booking_table", lambda: None):
                ws.open()
        else:
            ws.open()
        ws.tx._append(ws.tx.main, [_record(f"in_{i}", HAIKU, SHORT_REQUEST)
                                   for i in range(short)])
        self.assertIsNotNone(rs.stamp_tokens(ws.root, "close"))
        total = rs.run_token_total(rs.read(ws.root))
        live = meter._live("lib.prices")
        got = rs.usd(total[rs.BY_MODEL], live.load(ws.root), totalled=total[rs.FROM_TOTAL])
        return total, got

    def _priced_at_base_and_labelled(self, short: int) -> None:
        total, got = self._run(before=True, short=short)
        split = total[self.rs.BY_MODEL]
        self.assertNotIn(self.rs.SESSION_MODEL_MIXED, split, "the span is not booked whole")
        self.assertEqual(_scaled(SHORT_REQUEST, short), split[HAIKU], "the in-run spend alone")
        self.assertNotIn(HAIKU + prices.LONG_CONTEXT_ID, split,
                         "the pre-open request is not booked as in-run long-context spend")
        self.assertIn(HAIKU, total[self.rs.FROM_TOTAL])
        self.assertTrue(math.isclose(got["usd"], short * _usd(SHORT_REQUEST, HAIKU_BASE),
                                     rel_tol=1e-9), got)
        self.assertIn(f"a lower bound for {HAIKU}", got["lower_bound"] or "")

    def test_more_short_requests_than_the_long_one_read_the_base_rate_as_a_lower_bound(self):
        self._priced_at_base_and_labelled(10)

    def test_fewer_short_requests_than_the_long_one_are_not_booked_to_mixed(self) -> None:
        self._priced_at_base_and_labelled(3)

    def test_a_run_opened_after_the_change_stays_exact(self) -> None:
        total, got = self._run(before=False, short=10)
        self.assertEqual(_zero(), total[self.rs.BY_MODEL][HAIKU + prices.LONG_CONTEXT_ID])
        self.assertTrue(math.isclose(got["usd"], 10 * _usd(SHORT_REQUEST, HAIKU_BASE),
                                     rel_tol=1e-9))
        self.assertIsNone(got["lower_bound"])

    def test_a_model_the_old_stamp_never_named_is_booked_per_request(self) -> None:
        """The old stamp names Opus only, so nothing it booked can be misread as Haiku's."""
        rs = self.rs
        ws = self.workspace(agents=False)
        ws.tx._append(ws.tx.main, [_record("pre_opus", meter.MODEL, SHORT_REQUEST)])
        with unittest.mock.patch.object(rs, "_booking_table", lambda: None):
            ws.open()
        ws.tx._append(ws.tx.main, [_record("in_long", HAIKU, LONG_REQUEST)])
        self.assertIsNotNone(rs.stamp_tokens(ws.root, "close"))
        total = rs.run_token_total(rs.read(ws.root))
        self.assertEqual(LONG_REQUEST, total[rs.BY_MODEL][HAIKU + prices.LONG_CONTEXT_ID])
        self.assertNotIn(HAIKU, total[rs.FROM_TOTAL])


def _zero() -> dict:
    return dict.fromkeys(LONG_REQUEST, 0)


if __name__ == "__main__":
    unittest.main()
