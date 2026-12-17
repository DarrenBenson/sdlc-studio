"""`loop_guard budget` judges a spend appetite declared in dollars in price-table dollars (US1398).

Each test drives the shipped `loop_guard.py budget` entry point over a fixture run whose session
transcript `SDLC_STUDIO_TRANSCRIPTS` names. Model `m9` is priced by the fixture's own `pricing`
block at $10 per million input tokens, so 750,000 input tokens are $7.50 and 750,000 weighted
tokens: a dollar ceiling wrongly compared with tokens is spent at once.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import loop_guard  # noqa: E402
import sprint  # noqa: E402
from lib import run_state  # noqa: E402

STORY = "# US0001: a unit in flight\n\n> **Status:** In Progress\n> **Points:** 1\n"
PRICED = """\
pricing:
  models:
    m9:
      input: 10.0
      output: 50.0
      cache_read: 1.0
      cache_write_5m: 12.5
      cache_write_1h: 20.0
      effective: 2026-12-01
      source: https://example.test/prices
"""


class SpendUsdTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "proj"
        (self.root / "sdlc-studio" / "stories").mkdir(parents=True)
        (self.root / "sdlc-studio" / "stories" / "US0001-a-unit-in-flight.md").write_text(
            STORY, encoding="utf-8")
        self.tx = Path(tmp.name) / "transcripts"
        self.tx.mkdir()
        env = mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(self.tx)})
        env.start()
        self.addCleanup(env.stop)

    def _use(self, tokens: int, model: str = "m9") -> None:
        usage = {"input_tokens": tokens, "output_tokens": 0, "cache_read_input_tokens": 0}
        with (self.tx / "s1.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({"message": {"model": model, "usage": usage}}) + "\n")

    def _config(self, text: str) -> None:
        (self.root / "sdlc-studio" / ".config.yaml").write_text(text, encoding="utf-8")

    def _open(self, appetite: dict) -> None:
        self._use(1000)
        run_state.open_run(str(self.root), batch=["US0001"], goal="g")
        run_state.update(str(self.root), appetite=appetite)

    def _budget(self, *extra: str, fmt: str = "json") -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = loop_guard.main(["budget", "--root", str(self.root), "--format", fmt, *extra])
        return rc, out.getvalue()

    def _verdict(self, *extra: str) -> tuple[int, dict]:
        rc, out = self._budget(*extra)
        return rc, json.loads(out)

    # -- AC1 -----------------------------------------------------------------------------

    def test_a_dollar_appetite_is_judged_in_price_table_dollars(self) -> None:
        """AC1. MUTANTS: the dollar ceiling compared with weighted tokens (750,000 against 10
        stops at once); `>=` made `>`; the 95 band dropped; the stop's text naming no dollars;
        the run's `spend_usd` ignored; the config key ignored; the flag ignored."""
        self._config(PRICED)
        self._open({"minutes": 0, "units": 0, "spend_usd": 10.0})
        self._use(750_000)
        rc, v = self._verdict()
        self.assertEqual((0, "usd", 75), (rc, v["spend_unit"], v["spend_warning"]), v)
        self.assertAlmostEqual(7.5, v["spend"], places=6)
        rc, text = self._budget(fmt="text")
        self.assertEqual(0, rc, text)
        self.assertIn("$7.50/$10.00 US dollars, priced from the price table", text)
        self.assertIn("WARNING: spend has passed 75% of its appetite: $7.50 of $10.00", text)
        self._use(200_000)
        rc, v = self._verdict()
        self.assertEqual((0, 95), (rc, v["spend_warning"]), v)
        self._use(50_000)
        rc, v = self._verdict()
        self.assertEqual((loop_guard.BUDGET_EXIT, "spend"), (rc, v["reason"]), v)
        rc, text = self._budget(fmt="text")
        self.assertEqual(4, rc, text)
        self.assertIn("appetite SPENT (reason=spend)", text)
        self.assertIn("$10.00/$10.00 US dollars", text)
        self.assertFalse([ln for ln in text.splitlines() if ln.startswith("WARNING")])
        # The flag outranks the run's stamp; with the stamp removed the config key declares it.
        rc, v = self._verdict("--appetite-spend-usd", "100")
        self.assertEqual((0, None), (rc, v["spend_warning"]), v)
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0})
        self.assertEqual((0, 0), (self._verdict()[0], self._verdict()[1]["appetite_spend"]))
        self._config(PRICED + "appetite:\n  spend_usd: 10\n")
        rc, v = self._verdict()
        self.assertEqual((4, "usd", 10.0), (rc, v["spend_unit"], v["appetite_spend"]), v)
        # The flag in dollars outranks a run that stamped only tokens (700,000 is spent here).
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend": 700_000})
        rc, v = self._verdict("--appetite-spend-usd", "100")
        self.assertEqual((0, "usd", 100.0), (rc, v["spend_unit"], v["appetite_spend"]), v)
        # A plan declares it: the flag, then the config key, stamped from the resolved value.
        self.assertEqual(3.5, sprint.resolve_appetite(self.root, cli_spend_usd=3.5)["spend_usd"])
        self.assertEqual(10.0, sprint.resolve_appetite(self.root)["spend_usd"])
        self.assertEqual(0.0, sprint.resolve_appetite(Path(self.tx))["spend_usd"])

    # -- AC2 -----------------------------------------------------------------------------

    def test_a_token_appetite_is_still_read_and_named_as_weighted_tokens(self) -> None:
        """AC2. MUTANTS: the token flag, the run's `spend`, `appetite.spend` or `capacity.spend`
        no longer read; a token line naming no weighted unit; a token line printing dollars."""
        self._config(PRICED)
        self._open({"minutes": 0, "units": 0, "spend": 700_000})
        self._use(750_000)
        for label, args, setup in (
                ("run", (), None),
                ("flag", ("--appetite-spend", "700000"),
                 lambda: run_state.update(str(self.root), appetite={"minutes": 0, "units": 0})),
                ("appetite.spend", (), lambda: self._config(
                    PRICED + "appetite:\n  spend: 700000\n")),
                ("capacity.spend", (), lambda: self._config(
                    PRICED + "capacity:\n  spend: 700000\n"))):
            with self.subTest(label):
                if setup:
                    setup()
                rc, v = self._verdict(*args)
                self.assertEqual((4, "tokens", "spend"), (rc, v["spend_unit"], v["reason"]), v)
                self.assertEqual(750_000, v["spend"])
                rc, text = self._budget(*args, fmt="text")
                self.assertEqual(4, rc, text)
                self.assertIn("750,000/700,000", text)
                self.assertIn("weighted input-equivalent tokens, a fixed-weight comparison "
                              "unit, not dollars", text)
                self.assertNotIn("$", text)
        self._config(PRICED + "capacity:\n  spend: 800000\n")
        rc, text = self._budget(fmt="text")
        self.assertEqual(0, rc, text)
        self.assertIn("WARNING: spend has passed 75% of its appetite: 750,000 of 800,000", text)
        self.assertIn("weighted input-equivalent tokens", text)
        self.assertNotIn("$", text)

    # -- AC3 -----------------------------------------------------------------------------

    def test_an_unpriced_reading_leaves_a_dollar_appetite_unjudged(self) -> None:
        """AC3. MUTANTS: an unpriced model read as $0 (nothing named); an unreadable table
        stopping the breaker; minutes no longer judged beside an unjudged spend; a negative
        run stamp, config key or flag read as a ceiling; a negative plan flag not refused."""
        self._config(PRICED)
        self._open({"minutes": 1, "units": 0, "spend_usd": 0.5})
        run_state.update(str(self.root), started_at="2026-01-01T00:00:00Z")
        self._use(900_000, model="not-in-the-table")
        rc, v = self._verdict()
        self.assertEqual((4, "minutes"), (rc, v["reason"]), v)
        self.assertIsNone(v["spend"])
        self.assertIn("does not price not-in-the-table", v["spend_unread"])
        rc, text = self._budget(fmt="text")
        self.assertIn("spend: NOT JUDGED at this boundary - the price table does not price", text)
        self.assertNotIn("$0", text)
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend_usd": 0.5})
        rc, v = self._verdict()
        self.assertEqual((0, ""), (rc, v["reason"]), v)
        self._config("pricing:\n  models: nonsense\n")
        rc, v = self._verdict()
        self.assertEqual(0, rc, v)
        self.assertIn("the price table cannot be read", v["spend_unread"])
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend_usd": -1})
        rc, v = self._verdict()
        self.assertEqual(0, rc, v)
        self.assertIn("the run's appetite.spend_usd is -1", v["spend_unread"])
        rc, out = self._budget("--appetite-spend-usd", "-2")
        self.assertEqual((2, ""), (rc, out))
        self._config("appetite:\n  spend_usd: -3\n")
        self.assertIn("config appetite.spend_usd is -3", sprint.negative_spend_usd(self.root))
        self.assertIn("--appetite-spend-usd is -1.5",
                      sprint.negative_spend_usd(self.root, -1.5))
        self._config("appetite:\n  spend_usd: 3\n")
        self.assertIsNone(sprint.negative_spend_usd(self.root, 0))
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = sprint.main(["plan", "--root", str(self.root), "--appetite-spend-usd", "-1"])
        self.assertEqual(2, rc)
        self.assertIn("plan refused: --appetite-spend-usd is -1", err.getvalue())

    # -- the plan stamps the dollar ceiling (repair of the QA REJECT) ---------------------

    def _plan(self, *extra: str) -> tuple[int, str]:
        story = self.root / "sdlc-studio" / "stories" / "US0001-a-unit-in-flight.md"
        (self.root / "src").mkdir(exist_ok=True)
        (self.root / "src" / "u1.py").write_text("", encoding="utf-8")
        story.write_text("# US0001: s\n\n> **Status:** Ready\n> **Affects:** src/u1.py\n"
                         "> **Points:** 1\n\n## Acceptance Criteria\n\n### AC1: it behaves\n\n"
                         "- **Given** the state\n- **Verify:** shell true\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = sprint.main(["plan", "--root", str(self.root), "--stories", "Ready",
                              "--skip-personas", "--no-fetch", "--write", *extra])
        return rc, out.getvalue()

    def test_the_plan_stamps_the_dollar_ceiling_and_an_explicit_zero(self) -> None:
        """The stamp is read back by the breaker; `--appetite-spend-usd 0` is unbounded and a
        later config key does not override it; a re-plan may not raise a dollar ceiling.
        MUTANTS: the stamp line deleted; the stamp written only when truthy; the stamped 0 read
        as undeclared; the dollar re-plan guard dropped."""
        self._config(PRICED + "appetite:\n  spend_usd: 1\n")
        rc, out = self._plan("--appetite-spend-usd", "0")
        self._use(750_000)
        self.assertEqual(0, rc, out)
        self.assertEqual(0.0, run_state.read(self.root)["appetite"]["spend_usd"])
        rc, v = self._verdict()
        self.assertEqual((0, 0), (rc, v["appetite_spend"]), v)   # config's $1 does not override
        self._config(PRICED + "appetite:\n  spend_usd: 1\n")
        run_state.path(self.root).unlink()
        rc, out = self._plan("--appetite-spend-usd", "5")
        self.assertEqual(0, rc, out)
        self.assertEqual(5.0, run_state.read(self.root)["appetite"]["spend_usd"])
        self._use(750_000)
        rc, v = self._verdict()
        self.assertEqual((4, "usd", 5.0), (rc, v["spend_unit"], v["appetite_spend"]), v)
        rc, out = self._plan("--appetite-spend-usd", "500")
        self.assertEqual(2, rc, out)
        self.assertIn("plan refused: the re-plan raises the open run's dollar spend", out)
        self.assertEqual(5.0, run_state.read(self.root)["appetite"]["spend_usd"])
        rc, out = self._plan("--appetite-spend-usd", "3")
        self.assertEqual(0, rc, "a lower ceiling is not a raise: " + out)
        self._config(PRICED + "appetite:\n  spend_usd: 100\n")
        # A run that stamped tokens is still judged in tokens while a dollar key sits in config.
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend": 700_000,
                                                   "spend_usd": 0.0})
        rc, v = self._verdict()
        self.assertEqual((4, "tokens"), (rc, v["spend_unit"]), v)


class ReplanTests(unittest.TestCase):
    """BG2073: the dollar ceiling across resize and re-plan."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "proj"
        (self.root / "sdlc-studio" / "stories").mkdir(parents=True)
        (self.root / "sdlc-studio" / "stories" / "US0001-a-unit-in-flight.md").write_text(
            STORY, encoding="utf-8")
        env = mock.patch.dict(os.environ, {run_state.TRANSCRIPTS_ENV: str(Path(tmp.name) / "t")})
        env.start()
        self.addCleanup(env.stop)

    _plan = SpendUsdTests._plan

    def _open(self, appetite: dict) -> None:
        run_state.open_run(str(self.root), batch=["US0001"], goal="g")
        run_state.update(str(self.root), appetite=appetite)

    def test_refusal_names_unbounded(self) -> None:
        """AC2. A raise to 0 is refused naming unbounded; a raise between figures keeps dollars.
        MUTANTS: the after-text printing `$0.00`; the before-text printing `$0.00`."""
        rc, out = self._plan("--appetite-spend-usd", "5")
        self.assertEqual(0, rc, out)
        self.assertEqual((5.0, 0.0), run_state.replan_spend_usd_raise(self.root, 0.0))
        rc, out = self._plan("--appetite-spend-usd", "0")
        self.assertEqual(2, rc, out)
        self.assertIn("($5.00 to unbounded)", out)
        self.assertNotIn("$0.00", out)
        self.assertEqual(5.0, run_state.read(self.root)["appetite"]["spend_usd"])

    def test_resize_carries_and_tokens_decide(self) -> None:
        """AC3. MUTANTS: the resize dropping `spend_usd`; `_usd_declared` returning True for a
        run declaring tokens beside a zero dollar ceiling."""
        self._open({"minutes": 60, "units": 3, "spend_usd": 5.0})
        run_state.resize_appetite(self.root, units=4, reason="more")
        self.assertEqual(5.0, run_state.read(self.root)["appetite"]["spend_usd"])
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend": 700_000,
                                                   "spend_usd": 0.0})
        args = loop_guard.argparse.Namespace(appetite_spend_usd=None, appetite_spend=None)
        self.assertFalse(loop_guard._usd_declared(self.root, args))
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend_usd": 0.0})
        self.assertTrue(loop_guard._usd_declared(self.root, args))

    def test_config_ceiling_is_the_before_value(self) -> None:
        """AC4. MUTANTS: the default ignored (before 0); the held ceiling ignored."""
        self._open({"minutes": 0, "units": 0})
        self.assertEqual((5.0, 50.0), run_state.replan_spend_usd_raise(self.root, 50.0, 5.0))
        self.assertIsNone(run_state.replan_spend_usd_raise(self.root, 3.0, 5.0))
        self.assertIsNone(run_state.replan_spend_usd_raise(self.root, 50.0, 0.0))
        run_state.update(str(self.root), appetite={"minutes": 0, "units": 0, "spend_usd": 8.0})
        self.assertIsNone(run_state.replan_spend_usd_raise(self.root, 6.0, 1.0))
        self.assertEqual((8.0, 9.0), run_state.replan_spend_usd_raise(self.root, 9.0, 100.0))


if __name__ == "__main__":
    unittest.main()
