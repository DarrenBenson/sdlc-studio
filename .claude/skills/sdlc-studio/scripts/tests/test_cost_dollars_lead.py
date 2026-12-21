"""US1396: the sprint report leads its cost with US dollars.

A one-line Cost figure sits directly under the Verdict, stating the run's dollars and dollars per
point beside the latest earlier signed run's; the Estimates table opens its cost rows with the
Dollar cost and Dollars per point rows, ahead of the Priced cost row, which calls itself a
fixed-weight comparison unit and no longer the run's headline cost; and the evidence annex lists
the new figure and rule mark one minor version on, with a page signed before the change still
re-deriving its fingerprint.

Every case drives US1091's fixture harness store (`test_meter_reads_true`) through US1123's
priced fixture run (`test_report_usd`): the typed price table, the transcripts the meter reads
and the page `build_report` derives. The expected dollars are formed from the typed prices and
the fixture's own usage, never from the code under test.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py
from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402 - confines the signed-page test's git calls (BG1255)
import test_meter_reads_true as meter  # noqa: E402 - US1091's harness store and workspace
import test_report_usd as usd  # noqa: E402 - US1123's priced fixture run

SKILL = Path(__file__).resolve().parents[2]
ANNEX = SKILL / "reference-evidence-schema.md"
#: The annex version the unit started from, and the one it states.
WAS, NOW = "1.12", "1.13"
PRIOR_RUN, PRIOR_DOLLARS, PRIOR_PER_POINT = "RUN-PRIOR", "$10.00", "$2.50"


def _row(measure: str, value: str) -> dict:
    return {"est_measure": {"key": "est_measure", "value": measure, "source": "x"},
            "est_actual": {"key": "est_actual", "value": value, "source": "x"},
            "est_basis": {"key": "est_basis", "value": "", "source": "x"}}


class DollarsLeadTests(meter._Case):
    # The priced fixture run and its typed price table are US1123's: borrowed, not re-typed,
    # and without the cases that class runs.
    def setUp(self) -> None:
        super().setUp()
        self.sr = meter._live("sprint_report")
        self.prices = meter._live("lib.prices")
        self.table(dt.date.today())

    table = usd.ReportUsdTests.table
    _run = usd.ReportUsdTests._run

    def _earlier(self, root: Path, *, run: str = PRIOR_RUN) -> None:
        """An earlier signed page whose Estimates state `PRIOR_DOLLARS` and its per point."""
        page = {"schema": self.sr.SCHEMA, "report_id": "RPT0001", "run_id": run,
                "generated_at": "2020-01-01T10:00:00Z",
                "sections": [{"key": "estimates", "title": "Estimates", "figures": {},
                              "rows": [_row("Dollar cost", PRIOR_DOLLARS),
                                       _row("Dollars per point", PRIOR_PER_POINT)],
                              "not_measured": None}],
                "signature": {"principal": "Operator <op@example.com>",
                              "signed_at": "2020-01-01T12:00:00Z", "fingerprint": "f"}}
        d = self.sr.report_dir(root)
        d.mkdir(parents=True, exist_ok=True)
        (d / "RPT0001.json").write_text(json.dumps(page), encoding="utf-8")

    def _whole(self) -> float:
        return (usd._dollars(usd.OPUS, meter._parts(usd.MAIN_OPUS))
                + usd._dollars(usd.HAIKU, meter._sum(usd.MAIN_HAIKU, usd.BUILD_1, usd.BUILD_2)))

    @staticmethod
    def _measures(ws, page: dict) -> list[str]:
        return [r["est_measure"]["value"] for r in ws.estimates(page)]

    def test_report_puts_a_dollar_cost_line_under_the_verdict_and_labels_the_weighted_row(
            self) -> None:
        """AC1. MUTANTS: the measure cell showing Priced cost, or a basis naming the Priced cost row; the Cost line left out of the Goal section, or placed after the
        Estimates; the previous run's figures read from the wrong row (its Dollars per point
        shown as its dollars); the run's own dollars read from the Priced cost row; the dollar
        rows left after the Priced cost row, or the Dollars per point row before the Dollar cost
        row; the Priced cost basis still saying headline, or not saying comparison unit; the
        mark not gating the line and the order (the control page, filed without it, keeps both)."""
        ws = self._run()
        self._earlier(ws.root)
        page = ws.page()
        whole = self._whole()
        dollars, per_point = usd._money(whole), usd._money(whole / 4)
        # each run's figures name their basis; the earlier page carries no cost basis mark
        line = (f"{dollars}, {per_point} per point (price-table dollars, complete); previous "
                f"signed run {PRIOR_RUN}: {PRIOR_DOLLARS}, {PRIOR_PER_POINT} per point "
                f"(price-table dollars, complete; filed on another cost basis than this page's)")
        goal = next(s for s in page["sections"] if s["key"] == "goal")
        self.assertEqual(line, goal["figures"]["cost_line"]["value"])
        self.assertEqual("sdlc-studio/reports/RPT0001.json",
                         goal["figures"]["cost_line"]["source"])
        # Directly under the Verdict, in the Markdown twin and in the HTML page.
        md = self.sr.render_markdown(page)
        lines = [ln for ln in md.splitlines() if ln.strip()]
        verdict = next(i for i, ln in enumerate(lines) if ln.startswith("**Verdict:"))
        self.assertEqual(f"**Cost:** {line}", lines[verdict + 1])
        html = " ".join(self.sr.render_html(page).split())
        self.assertRegex(html, r"</div> <p class=\"costline\"><strong>Cost:</strong> "
                               r"<span class=\"mono\">" + re.escape(line))
        self.assertLess(html.index("verdictline"), html.index("costline"))
        self.assertLess(html.index("costline"), html.index("<h2>Estimates</h2>"))
        # The dollars lead the cost rows; the weighted row follows both.
        measures = self._measures(ws, page)
        self.assertEqual(measures.index("Dollar cost") + 1, measures.index("Dollars per point"))
        self.assertLess(measures.index("Dollars per point"), measures.index("Priced cost"))
        self.assertLess(measures.index("Dollar cost"), measures.index("Tokens"))
        basis = ws.row(page, "Priced cost")["est_basis"]["value"]
        self.assertIn("a fixed-weight comparison unit, not the run's cost", basis)
        self.assertNotIn("headline", basis)
        # The row keeps its key for the tools that look it up, and shows another name.
        self.assertEqual("Priced (comparison unit)", self.sr._cell(
            ws.row(page, "Priced cost")["est_measure"]))
        self.assertIn("| Priced (comparison unit) |", md)
        self.assertIn("<th scope=\"row\">Priced (comparison unit)</th>", html.replace(
            "<th scope=\"row\" >", "<th scope=\"row\">"))
        self.assertNotIn("priced cost", (md + html).lower(), "no wording on the page calls the weighted figure a cost")
        self.assertEqual(usd._money(whole), ws.row(page, "Dollar cost")["est_actual"]["value"],
                         "premise: the line states the row's own figure")
        self.assertNotIn("headline", (md + html).lower().replace("headline cost: ", ""),
                         "no figure on the page is called the headline")
        # Control: a page filed without the mark keeps the order and the wording it was signed
        # with, and carries no line.
        old = self.sr.build_report(ws.root, meter.RETRO, cost_lead_rule=False)
        old_goal = next(s for s in old["sections"] if s["key"] == "goal")
        self.assertNotIn("cost_line", old_goal["figures"])
        old_measures = self._measures(ws, old)
        self.assertLess(old_measures.index("Priced cost"), old_measures.index("Dollar cost"))
        self.assertIn("the run's headline cost", ws.row(old, "Priced cost")["est_basis"]["value"])
        self.assertNotIn("**Cost:**", self.sr.render_markdown(old))
        self.assertNotIn("costline", self.sr.render_html(old))

    def test_the_line_names_an_absent_earlier_run(self) -> None:
        """AC1, with no earlier signed run. MUTANTS: the run's own page counted as the earlier
        one; the absent run left out of the sentence."""
        ws = self._run()
        goal = next(s for s in ws.page()["sections"] if s["key"] == "goal")
        self.assertTrue(goal["figures"]["cost_line"]["value"].endswith(
            "; no earlier signed run states its dollars"), goal["figures"]["cost_line"])

    def test_the_cost_by_role_lede_follows_the_rule_mark(self) -> None:
        """BG2063. MUTANTS: the lede printing the weighted wording on a page without the mark;
        the lede keeping the old wording on a page with it; either branch missing from the
        Markdown twin or from the HTML page."""
        ws = self._run()
        new_page = ws.page()
        old_page = self.sr.build_report(ws.root, meter.RETRO, cost_lead_rule=False)
        for page in (new_page, old_page):
            self.assertTrue(any(s["key"] == "cost_roles" for s in page["sections"]),
                            "premise: the page carries a Cost by role section")
        new_pages = (self.sr.render_markdown(new_page), self.sr.render_html(new_page))
        old_pages = (self.sr.render_markdown(old_page), self.sr.render_html(old_page))
        for text in new_pages:
            lede = " ".join(text[text.index("Cost by role"):].split())
            self.assertIn("share of the role's weighted comparison figure", lede)
            self.assertNotIn("share of the role's priced cost", text)
        for text in old_pages:
            self.assertIn("share of the role's priced cost", " ".join(text.split()))
            self.assertNotIn("weighted comparison figure", text)

    def test_annex_records_the_dollar_headline_and_old_pages_still_verify(self) -> None:
        """AC2. MUTANTS: the version left at 1.7; `EVIDENCE_SCHEMA_VERSION` apart from the
        annex's own statement; the rule mark or the `cost_line` figure missing from the annex;
        the mark left off the envelope; the rule hard-wired on in `revalidate`, so a page signed
        before it reads INVALIDATED."""
        sr, ws = self.sr, self._run()
        self.assertNotEqual(WAS, sr.EVIDENCE_SCHEMA_VERSION)
        self.assertEqual(NOW, sr.EVIDENCE_SCHEMA_VERSION)
        annex = ANNEX.read_text(encoding="utf-8")
        self.assertIn(f"> **Annex version {NOW}.**", annex)
        self.assertNotIn(f"Annex version {WAS}", annex)
        self.assertRegex(annex, rf"\| `{sr.COST_LEAD_RULE}` \| rule mark \| "
                                rf"`{sr.COST_LEAD_STATED}` \|")
        self.assertRegex(annex, r"\| `goal` \| `cost_line` \|")
        page = ws.page()
        self.assertEqual(NOW, page["evidence_schema"])
        self.assertEqual(sr.COST_LEAD_STATED, page[sr.COST_LEAD_RULE])
        goal = next(s for s in page["sections"] if s["key"] == "goal")
        for key in goal["figures"]:
            self.assertRegex(annex, rf"\| `goal` \| `{key}` \|", key)

        def git(*argv: str) -> None:
            subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                            "-c", "commit.gpgsign=false", *argv], cwd=ws.root, check=True,
                           capture_output=True, env=gitutil.git_env())
        git("init", "-q", ".")
        git("add", "-A")
        git("commit", "-qm", "the delivered batch")
        # A page filed before the change: no mark, the version it carried, the order it had.
        old = sr.build_report(ws.root, meter.RETRO, cost_lead_rule=False,
                              evidence_schema=WAS)
        self.assertNotIn(sr.COST_LEAD_RULE, old)
        self.assertEqual(WAS, old["evidence_schema"])
        rid = sr.file_report(ws.root, old)
        with contextlib.redirect_stdout(io.StringIO()):
            meter._live("sprint")._write_the_signature(ws.root, rid, "Maya Okafor")
        git("add", "-A")
        git("commit", "-qm", "sign the old page")
        check = sr.revalidate(ws.root, rid)
        self.assertTrue(check["valid"], check["changes"])
        self.assertEqual(old["fingerprint"], sr.read_report(ws.root, rid)["fingerprint"])
        # And a page filed under the mark re-derives too.
        new = sr.build_report(ws.root, meter.RETRO)
        rid2 = sr.file_report(ws.root, new)
        with contextlib.redirect_stdout(io.StringIO()):
            meter._live("sprint")._write_the_signature(ws.root, rid2, "Maya Okafor")
        git("add", "-A")
        git("commit", "-qm", "sign the new page")
        check = sr.revalidate(ws.root, rid2)
        self.assertTrue(check["valid"], check["changes"])


if __name__ == "__main__":
    unittest.main()
