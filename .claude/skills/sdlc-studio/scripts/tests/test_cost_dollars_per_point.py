"""US1397: the close's cost check and the plan's cost budget are in US dollars per point, and the
report and the retro state a model's dollars from its own price table entry.

The close compares the run's dollars per gate-cleared point (each model's own components priced
from the table) with the median of the earlier signed runs' Dollars per point, naming them; the
plan prints its budget from the same baseline, in dollars, and says UNMEASURED with the count
when fewer than three runs state one; and for two models whose prices differ, the report's
Dollars per point row and the retro's leading cost line differ with them, neither being the
weighted total at an input price.

Pinned through the shipped entry points in throwaway trees: US1095's close fixture
(`test_close_cost_regression`) and US1123's typed price table and priced fixture run
(`test_report_usd`). The expected dollars are formed here from the typed prices and the
fixture's own usage, never from the code under test.

Run from the repo root:
    pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
# `sprint sign` moves the Review stories to Done through artifact.close, which calls
# transition.py; no import or load in this module names it.
# test-selection: reaches .claude/skills/sdlc-studio/scripts/transition.py
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_close_cost_regression as cc  # noqa: E402 - US1095's close fixture
import test_meter_reads_true as meter  # noqa: E402 - the harness transcript fixture
import test_report_usd as usd  # noqa: E402 - US1123's typed table and priced run

#: Five earlier signed runs' dollars per point: median $2.00, mean $3.40.
EARLIER = {"RUN-E1": "$1.00", "RUN-E2": "$1.50", "RUN-E3": "$2.00", "RUN-E4": "$2.50",
           "RUN-E5": "$10.00"}
BASIS = ("the median of the price-table dollars per point of the 5 most recent earlier signed run(s) whose "
         "pages state one on the current cost basis (RUN-E1, RUN-E2, RUN-E3, RUN-E4, RUN-E5)"
         "; complete: no counted page marks its figure a lower bound")
OLD, NEW = "claude-opus-5", meter.MODEL
#: Neither model's cache read is priced at the weights' tenth of its input price, so the dollars
#: and the weighted total at the input price tell apart.
SKEWED = {OLD: {"input": 5.0, "output": 25.0, "cache_read": 0.9, "cache_write_5m": 6.0,
                "cache_write_1h": 9.0},
          NEW: {"input": 4.0, "output": 20.0, "cache_read": 0.2, "cache_write_5m": 5.0,
                "cache_write_1h": 8.0}}
#: Mostly cache reads, as a long agent session reads.
HEAVY = meter._usage(1_000, 20_000, 0, 0, 5_000_000)


class _Priced(cc._Case):
    plan = cc.PlanBudgetTests.plan

    def tree_with(self, runs: dict) -> Path:
        return self.tree(runs, cost="\n## Cost\n\n" + cc.COST_BULLET)


class DollarsPerPointTests(_Priced):
    def test_close_cost_check_is_in_dollars_per_point(self) -> None:
        """AC1. MUTANTS: the line stated in priced tokens; the run's dollars formed as the
        priced total at the input price; the baseline the mean of the earlier runs ($3.40, so
        the ratio reads 1.88 x) in place of their median; the baseline read from the token
        rows of VELOCITY.md (CHEAP_ROWS, 2,000,000 each) in place of the pages' dollars; the
        runs left unnamed; the issue raised on the token ratio; fewer than three runs still
        forming a median."""
        root = self.tree_with(EARLIER)
        rc, out = self.close(root)
        self.assertEqual(0, rc, out)
        # Four gate-cleared points: US0101 and US0102 each spent WORK, the orchestrator ORCHESTRATE.
        whole = usd._dollars(usd.OPUS, meter._sum(cc.WORK, cc.WORK, cc.ORCHESTRATE))
        self.assertAlmostEqual(25.6, whole)
        line = next(ln for ln in out.splitlines() if "close: cost per point:" in ln)
        self.assertIn("$6.40 per gate-cleared point ($25.60 over 4 point(s), price-table dollars, complete), 3.20 x the "
                      f"baseline $2.00 per point, {BASIS}: OVER 1.5 x", line)
        self.assertNotIn("priced input-equivalent", line)
        issue = self.issues(root)[0]
        self.assertEqual((6.4, 2.0, 3.2, "usd"), (issue["per_point"], issue["baseline"],
                                                   issue["ratio"], issue["unit"]))
        self.assertEqual(list(EARLIER), issue["runs"])
        self.assertIn("RUN-E1, RUN-E2, RUN-E3, RUN-E4, RUN-E5", issue["detail"])

        # Within the bound the line still states dollars: a baseline of $5.00 holds $6.40.
        within = self.tree_with({r: "$5.00" for r in EARLIER})
        rc, out = self.close(within)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self.issues(within), out)
        self.assertIn("1.28 x the baseline $5.00 per point", out)
        self.assertIn(": within 1.5 x", out)

        # Two earlier runs are too few: the line says UNMEASURED and why, and no issue is raised.
        few = self.tree_with({"RUN-E1": "$1.00", "RUN-E2": "$1.00"})
        rc, out = self.close(few)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self.issues(few), out)
        self.assertIn("$6.40 per gate-cleared point ($25.60 over 4 point(s), price-table dollars, complete); against its "
                      "baseline UNMEASURED - 2 earlier signed run(s) state a Dollars per point on the "
                      "current cost basis, "
                      "and 3 are needed for a median", out)

    def test_plan_cost_budget_is_in_dollars_from_the_close_baseline(self) -> None:
        """AC2. MUTANTS: the budget in weighted tokens (the VELOCITY.md rows, 2,000,000 per
        point); the plan reading a baseline of its own (the mean $3.40, or a different window)
        where the close reads the median; the per-point rate printed in tokens; the basis
        dropped from the second line; two runs forming a budget; UNMEASURED left unexplained."""
        root = self.tree_with(EARLIER)
        rc, out = self.plan(root)
        self.assertEqual(0, rc, out)
        lines = out.splitlines()
        at = next(i for i, ln in enumerate(lines) if "cost budget:" in ln)
        self.assertEqual("  cost budget: $12.00 = 4 point(s) x 1.5 x $2.00 per point", lines[at])
        self.assertIn(f"baseline: {BASIS}", lines[at + 1])
        self.assertNotIn("priced input-equivalent", lines[at])
        # The close reads that same baseline, as one sentence.
        closing = self.tree_with(EARLIER)
        rc, said = self.close(closing)
        self.assertEqual(0, rc, said)
        self.assertIn(f"$2.00 per point, {BASIS}", said)

        few = self.tree_with({"RUN-E1": "$1.00", "RUN-E2": "$1.00"})
        rc, out = self.plan(few)
        self.assertEqual(0, rc, out)
        self.assertIn("  cost budget: UNMEASURED - 2 earlier signed run(s) state a Dollars per "
                      "point on the current cost basis, and 3 are needed for a median", out)

    workspace = meter._Case.workspace
    table = usd.ReportUsdTests.table

    def run_on(self, model: str, name: str):
        """An open run whose main thread spent `HEAVY` on `model`, its two stories Done and a
        closing reading stamped."""
        ws = meter._Workspace(self.tmp / name, agents=False)
        env = unittest.mock.patch.dict(os.environ, {self.rs.TRANSCRIPTS_ENV: str(ws.tx.dir)})
        env.start()
        self.addCleanup(env.stop)
        ws.open()
        ws.tx._append(ws.tx.main, [usd._line("m_heavy", HEAVY, model)])
        for f in (ws.root / "sdlc-studio" / "stories").glob("US*.md"):
            f.write_text(f.read_text(encoding="utf-8").replace("Ready", "Done"),
                         encoding="utf-8")
        self.assertIsNotNone(self.rs.stamp_tokens(ws.root, "close"))
        self.assertIsNotNone(self.rs.stamp_cost_roles(ws.root))
        self.rs.update(ws.root, goal="done")
        return ws

    def test_report_and_retro_dollars_per_point_follow_each_models_table_price(self) -> None:
        """AC3. MUTANTS: the dollars formed as the weighted total at one input price; one
        model's table entry used for both; the retro's cost line placed after the weighted
        Priced cost line; the leading line left out; its figure the dollars over the wrong
        points. The control: the two models' tokens are the same."""
        retro = meter._live("retro")
        patch = unittest.mock.patch.dict(usd.PRICES, SKEWED)
        patch.start()
        self.addCleanup(patch.stop)
        self.table(dt.date.today())
        seen = {}
        for model, name in ((NEW, "new"), (OLD, "old")):
            ws = self.run_on(model, name)
            prices = usd.PRICES[model]
            whole = usd._dollars(model, meter._parts(HEAVY))
            page = ws.page()
            self.assertEqual(4, ws.row(page, "Points")["est_actual"]["value"])
            per_point = usd._money(whole / 4)
            measures = [r["est_measure"]["value"] for r in ws.estimates(page)]
            self.assertEqual(per_point, ws.row(page, "Dollars per point")["est_actual"]["value"])
            self.assertLess(measures.index("Dollars per point"), measures.index("Priced cost"))

            cap = retro.run_attributed_tokens(ws.root, meter.RETRO)
            res = retro.accuracy(ws.root, meter.RETRO, sprint_tokens=cap["tokens"], priced=cap)
            lines = retro._points_lines(res)
            lead = next(i for i, p in enumerate(lines) if p.startswith("**Cost per point:"))
            weighted = next(i for i, p in enumerate(lines) if p.startswith("**Priced cost"))
            self.assertLess(lead, weighted)
            self.assertIn(f"**Cost per point: {per_point}**", lines[lead])
            self.assertIn(f"({usd._money(whole)} estimated US dollars", lines[lead])
            # Never the weighted total times an input price.
            at_input = usd._money(cap["priced"] * prices["input"] / 1_000_000 / 4)
            self.assertNotEqual(at_input, per_point)
            self.assertNotIn(at_input, lines[lead])
            self.assertNotIn(at_input, ws.row(page, "Dollars per point")["est_actual"]["value"])
            seen[model] = (per_point, cap["priced"])
        self.assertNotEqual(seen[NEW][0], seen[OLD][0], "two table prices, two dollar figures")
        self.assertEqual(seen[NEW][1], seen[OLD][1], "control: the same weighted tokens")


if __name__ == "__main__":
    unittest.main()
