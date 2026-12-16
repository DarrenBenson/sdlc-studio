"""US1462: the retro's cost paragraph and `sprint cost --anatomy` lead with price-table dollars
and name the weighted figure a fixed-weight comparison unit.

Pinned through the shipped entry points over US1397's priced fixture run (`retro._points_lines`)
and US1371's two-model session (`sprint cost --anatomy`, text and JSON). Expected dollars are
formed here from the typed or shipped prices, never read back from the code under test.

Run from the repo root:
    pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/retro.py
from __future__ import annotations

import datetime as dt
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_cost_anatomy_roles_by_model as roles  # noqa: E402 - US1371's two-model session
import test_cost_dollars_per_point as per_point  # noqa: E402 - US1397's priced run
import test_meter_reads_true as meter  # noqa: E402 - the harness transcript fixture
import test_report_usd as usd  # noqa: E402 - US1123's typed table and priced run

SCRIPTS = Path(__file__).resolve().parents[1]
COMPARISON = "a fixed-weight comparison unit, not the run's cost"


class DollarsLeadTests(meter._Case):
    def setUp(self) -> None:
        super().setUp()
        self.prices = meter._live("lib.prices")

    workspace = meter._Case.workspace
    table = usd.ReportUsdTests.table
    run_on = per_point.DollarsPerPointTests.run_on
    _session = roles.CostAnatomyRolesByModelTests._session
    _json = roles.CostAnatomyRolesByModelTests._json

    def test_retro_cost_paragraph_leads_with_dollars_and_reads_an_earlier_retro(self) -> None:
        """AC1. MUTANTS: the weighted line placed before the dollars line; the dollars line not
        saying the weighted figure is a comparison unit; the weighted line not saying it; the
        stated-priced reader no longer matching a paragraph that opens `**Priced cost:`."""
        retro = meter._live("retro")
        self.table(dt.date.today())
        ws = self.run_on(meter.MODEL, "lead")
        whole = usd._dollars(meter.MODEL, meter._parts(per_point.HEAVY))
        cap = retro.run_attributed_tokens(ws.root, meter.RETRO)
        res = retro.accuracy(ws.root, meter.RETRO, sprint_tokens=cap["tokens"], priced=cap)
        lines = retro._points_lines(res)
        self.assertTrue(lines[0].startswith(f"**Cost per point: {usd._money(whole / 4)}**"),
                        lines[0])
        self.assertIn(f"({usd._money(whole)} estimated US dollars", lines[0])
        self.assertIn(f"the weighted figure below is {COMPARISON}", lines[0])
        weighted = lines[1]
        self.assertTrue(weighted.startswith(f"**Priced cost: {cap['priced']:,} "), weighted)
        self.assertIn(f"its weight, {COMPARISON}.", weighted)
        # An earlier retro, written before the change: its paragraph opens `**Priced cost:` with
        # no dollars line and no comparison wording. It is found, and a rewrite that has no
        # reading of its own keeps it verbatim.
        earlier = ("<!-- sdlc:accuracy:begin -->\n"
                   f"**Priced cost: {cap['priced']:,} priced input-equivalent tokens**, 9 per "
                   "point. Each component is its count times its weight.\n\n- input: 5 x1\n"
                   "- output: 2 x5\n\n<!-- sdlc:accuracy:end -->\n")
        begin, end = retro.ACCURACY_BEGIN, retro.ACCURACY_END
        old = earlier.replace("<!-- sdlc:accuracy:begin -->", begin).replace(
            "<!-- sdlc:accuracy:end -->", end)
        found = retro._PRICED_STATED_RE.search(old.split(begin, 1)[1].split(end, 1)[0])
        self.assertIsNotNone(found, "an earlier retro's priced paragraph is still found")
        block = "**Priced cost: not stated.** no reading this time"
        kept = retro._keep_stated_priced(old, f"{begin}\n{block}\n{end}")
        self.assertIn(f"**Priced cost: {cap['priced']:,} priced input-equivalent tokens**, 9", kept)
        self.assertIn("- output: 2 x5", kept)
        self.assertNotIn("not stated", kept)
        # The paragraph this change writes is read the same way.
        new_text = f"{begin}\n" + "\n\n".join(lines[:3]) + f"\n{end}\n"
        self.assertIsNotNone(retro._PRICED_STATED_RE.search(new_text), "the new paragraph is read")

    def test_cost_anatomy_leads_with_dollars_and_the_weights_are_a_comparison_unit(self) -> None:
        """AC2. MUTANTS: a role's dollars left out or summed over every role; the head still
        calling the figures priced cost; the weighted column not named a comparison unit; the
        `TOKEN_WEIGHTS` comment or `PRICED_LABEL` comment saying what a token costs; an
        unpriced model summed in as $0."""
        ws = self._session()
        got = self._json(ws)
        by_role = {r["role"]: r for r in got["roles"]}
        self.assertAlmostEqual(roles._dollars(roles.CHEAP, roles.BUILD_B7),
                               by_role["builder"]["usd"], 9)
        self.assertAlmostEqual(roles._dollars(meter.MODEL, roles.REVIEW_Q1, roles.REVIEW_Q2),
                               by_role["reviewer"]["usd"], 9)
        text = roles._cli(ws)
        head = text.split("\n\n", 1)[0]
        self.assertIn("dollars come from the price table", head)
        self.assertIn(COMPARISON, head)
        self.assertNotIn("priced cost", text.lower())
        block = text.split("Spend by role and model", 1)[1].split("\n\n", 1)[0]
        lines = block.splitlines()
        self.assertIn("dollars come from the price table and lead", lines[0])
        self.assertIn(COMPARISON, lines[0])
        mine = next(i for i, ln in enumerate(lines) if ln.startswith("  dollars of builder: "))
        self.assertEqual(f"  dollars of builder: ${by_role['builder']['usd']:,.2f}", lines[mine])
        self.assertTrue(lines[mine + 1].startswith("  spend of builder on "), "dollars first")
        # The weights are not what a token costs: the source says so where it states them.
        src = (SCRIPTS / "lib" / "run_state.py").read_text(encoding="utf-8")
        weights = src.split("TOKEN_WEIGHTS = {", 1)[0].rsplit("\n\n", 1)[1]
        self.assertNotIn("what one token of each component costs", src)
        self.assertIn("They are not what a token costs", weights)
        label = src.split("PRICED_LABEL = ", 1)[0].rsplit("\n\n", 1)[1]
        self.assertIn("not a cost", label)


if __name__ == "__main__":
    unittest.main()
