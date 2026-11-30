#!/usr/bin/env python3
"""BG1796: the shipped price table carries Anthropic's list of 2026-11-30 for Claude Fable 5.2
and Mythos 5.2, and Haiku 5.5's price for a prompt over 100,000 tokens, and the Claude run meter
prices each Haiku request at the rate its own prompt bills.

Each figure below is the list as read at https://platform.claude.com/docs/en/about-claude/pricing
on 2026-11-30, in US dollars a million tokens. A fixture transcript is priced through the shipped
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
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))

from lib import prices  # noqa: E402
from lib import run_state  # noqa: E402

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
LONG_REQUEST = {"input": 10_000, "output": 2_000, "cache_write_5m": 30_000,
                "cache_write_1h": 10_000, "cache_read": 100_000}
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


if __name__ == "__main__":
    unittest.main()
