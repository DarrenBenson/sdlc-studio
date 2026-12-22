"""US1359: the sprint report's Review yield appendix shows what the run's review spend bought.

Rounds per judged unit, the run's REJECTs by the kind of finding they name, the units whose
REJECTs named a regression per hundred judged units, and this run's dollars per point beside the
five most recent earlier signed runs that state one; a figure with nothing to read says so.
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import critic  # noqa: E402
import sprint_report as sr  # noqa: E402
import test_sprint_report as tsr  # noqa: E402 - the fixture run

#: The page's generation time; the fixture run ended an hour before it.
AS_OF = "2026-09-15T14:00:00Z"
LEDGER = "sdlc-studio/reviews/critic-verdicts.md"
NO_ROWS = "no delivery verdict row was recorded in the run"
YIELD_KEYS = ("yield_units", "yield_rounds_per_unit", "yield_rejections",
              "yield_rejections_regression", "yield_rejections_new", "yield_rejections_gap",
              "yield_regressions_caught", "yield_regressions_per_hundred")
ROW_KEYS = ("yield_run", "yield_report", "yield_signed", "yield_usd_per_point",
            "yield_qualifiers", "yield_source")

PLAIN = ("the Dollar cost row over the 34 point(s) of the 11 delivered unit(s); price table "
         "effective 2026-08-01; forecast: the plan's priced forecast at m's input price per "
         "million, price table effective 2026-08-01")
STALE = ("price table effective 2026-07-01 (STALE: its newest price is older than "
         "pricing.stale_after_days)")
FLOOR = ("the Dollar cost row over the 10 point(s) of the 4 delivered unit(s); " + STALE
         + "; a lower bound, as the Dollar cost row says")
NM = sr.NOT_MEASURED

#: The earlier pages: (id, signed at, run, dollars per point, basis). Signing order is not
#: report-id order, so a pick by id takes RPT0031 and leaves out RPT0020. RUN-E3 is signed twice
#: (its later page stands for it); RUN-E6's latest page states none, so the run contributes
#: nothing though its earlier page states $7.60; this run's own page, a page signed at the very
#: moment this one is generated, one signed after it and one with no Estimates row are passed over.
PAGES = (("RPT0031", "2026-09-01T10:00:00Z", "RUN-OLDEST", "$9.99", PLAIN),
         ("RPT0020", "2026-09-02T10:00:00Z", "RUN-E1", "$2.10", PLAIN),
         ("RPT0035", "2026-09-03T10:00:00Z", "RUN-E2", "$3.20", FLOOR),
         ("RPT0022", "2026-09-04T10:00:00Z", "RUN-E3", "$1.00", PLAIN),
         ("RPT0023", "2026-09-05T10:00:00Z", "RUN-E3", "$4.30", PLAIN),
         ("RPT0034", "2026-09-06T10:00:00Z", "RUN-E4", "$5.40", PLAIN),
         ("RPT0025", "2026-09-07T10:00:00Z", "RUN-E5", "$6.50", PLAIN),
         ("RPT0026", "2026-09-08T10:00:00Z", "RUN-E6", "$7.60", PLAIN),
         ("RPT0027", "2026-09-09T10:00:00Z", "RUN-E6", NM, "no point was delivered"),
         ("RPT0028", "2026-09-10T10:00:00Z", tsr.FIX_RUN, "$0.50", PLAIN),
         ("RPT0033", "2026-09-11T10:00:00Z", "RUN-E9", None, None),
         ("RPT0029", AS_OF, "RUN-E7", "$8.80", PLAIN),
         ("RPT0030", "2026-09-16T10:00:00Z", "RUN-E8", "$9.10", PLAIN))

#: The run's delivery verdict rows: (unit, verdict, Issues cell). US0106 and the fixture's other
#: units are never judged. US0101's regression is named again after a failed repair; US0103's
#: `[new]` carries no BLOCKING label; US0104's REJECT names only a pre-existing finding; US0107's
#: row predates the label, so its `[new]` counts by origin alone.
ROWS = (("US0101", "REJECT", "BLOCKING: [regression] the export drops rows (x.py:3)"),
        ("US0101", "REJECT", "BLOCKING: [regression] the export drops rows (x.py:3)"),
        ("US0101", "APPROVE", "none"),
        ("US0102", "REJECT", "BLOCKING: [new] the total is wrong (x.py:9); [gap] the "
                             "docstring's second sentence has no test (x.py:12)"),
        ("US0102", "APPROVE", "[gap] the help line is unpinned (h.md:4)"),
        ("US0103", "REJECT", "BLOCKING: [regression] the sort is unstable (y.py:2); [new] a "
                             "log line is noisy (y.py:5)"),
        ("US0103", "APPROVE", "none"),
        ("US0104", "REJECT", "[pre-existing] the old parser is slow (z.py:1)"),
        ("US0104", "APPROVE", "none"),
        ("US0105", "APPROVE", "none"),
        ("US0107", "REJECT", "[new] the legacy row's defect (w.py:7)"),
        ("US0108", "APPROVE", "none"))

#: This run's own Dollars per point, as a priced close states it.
OWN_BASIS = ("the Dollar cost row over the 99 point(s) of the 23 delivered unit(s); price table "
             "effective 2026-09-01")


def write_page(root: Path, rid: str, signed_at: str, run_id: str, usd, basis) -> None:
    """A signed page whose Estimates state `usd` as its Dollars per point, with `basis`; NOT
    MEASURED carries `basis` as its reason; None writes no such row."""
    rows = []
    if usd is not None:
        actual = ({"key": "est_actual", "value": NM, "source": "x", "reason": basis}
                  if usd == NM else {"key": "est_actual", "value": usd, "source": "x"})
        rows = [{"est_measure": {"key": "est_measure", "value": "Dollars per point",
                                 "source": "x"},
                 "est_actual": actual,
                 "est_basis": {"key": "est_basis", "value": basis or "", "source": "x"}}]
    page = {"schema": sr.SCHEMA, "report_id": rid, "run_id": run_id, "generated_at": signed_at,
            "sections": [{"key": "estimates", "title": "Estimates", "figures": {},
                          "rows": rows, "not_measured": None}],
            "signature": {"principal": "Operator <op@example.com>", "signed_at": signed_at,
                          "fingerprint": "f"}}
    d = sr.report_dir(root)
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{rid}.json").write_text(json.dumps(page), encoding="utf-8")


def write_ledger(root: Path, rows) -> None:
    lines = [f"| {u} | {v} | Rowan Vale | author-session | 2026-09-15 | yb{i:04d} | full "
             f"| {issues} |" for i, (u, v, issues) in enumerate(rows)]
    (root / LEDGER).write_text(tsr.VERDICTS + "\n".join(lines) + "\n", encoding="utf-8")


def priced_estimates(original):
    """`_estimates_section` with this run's Dollars per point appended, as a priced close states
    it: the fixture run's stamps predate the priced meter, so its Estimates carry no dollars."""
    def wrapped(state, state_rel, *args, **kwargs):
        sec = original(state, state_rel, *args, **kwargs)
        sec["rows"].append({
            "est_measure": sr.fig("est_measure", "Dollars per point", state_rel),
            "est_forecast": sr.fig("est_forecast", "not forecast", state_rel),
            "est_actual": sr.fig("est_actual", "$4.20", state_rel),
            "est_ratio": sr.fig("est_ratio", "no ratio", state_rel),
            "est_basis": sr.fig("est_basis", OWN_BASIS, state_rel)})
        return sec
    return wrapped


def section(page: dict) -> dict:
    return next(s for s in page["sections"] if s["key"] == "review_yield")


def values(sec: dict) -> dict:
    return {k: f["value"] for k, f in sec["figures"].items()}


class ReviewYieldTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="review-yield-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp) / "repo"
        self.root.mkdir()
        tsr.fixture_run(self.root)

    def _file(self, root: Path) -> tuple[dict, str, str]:
        """The page `sprint close` would file for the run, its Markdown twin and its HTML."""
        rid = sr.file_report(root, sr.build_report(root, tsr.FIX_RETRO, as_of=AS_OF))
        filed = sr.read_report(root, rid)
        twin = sr._twin_path(root, filed).read_text(encoding="utf-8")
        return filed, " ".join(twin.split()), " ".join(sr.render_html(filed).split())

    def test_the_report_shows_what_the_review_spend_bought(self) -> None:
        """AC1. MUTANTS: blocking new read without the BLOCKING label (3) or without the legacy
        fallback (1); the gap read through `blocking_findings` (0) or from APPROVE rows too (2);
        the pre-existing REJECT left out of the total (5); regressions counted by row (42.9),
        over the REJECTs (33.3) or over every ledger unit; rounds over every ledger unit; six
        earlier runs; pages picked or ordered by report id; the one-page-per-run rule removed or
        applied after the NOT MEASURED drop; the bound taken as `>`; this run's own page taken;
        the qualifier match not anchored at a clause's start, or the lower-bound clause lost;
        this run's row read from another Estimates row; the annex left at 1.1, 1.4, 1.5, 1.6 or 1.7."""
        write_ledger(self.root, ROWS)
        for page in PAGES:
            write_page(self.root, *page)
        with unittest.mock.patch.object(sr, "_estimates_section",
                                        priced_estimates(sr._estimates_section)):
            filed, md, html = self._file(self.root)
        self.assertEqual("1.14", filed["evidence_schema"])
        keys = [s["key"] for s in filed["sections"]]
        self.assertEqual(keys.index("solution_review") + 1, keys.index("review_yield"))
        sec = section(filed)
        self.assertIsNone(sec["not_measured"])
        self.assertEqual({"yield_ledger": LEDGER, "yield_units": 7, "yield_rounds_per_unit": "1.71",
                          "yield_rejections": 6, "yield_rejections_regression": 3,
                          "yield_rejections_new": 2, "yield_rejections_gap": 1,
                          "yield_regressions_caught": 2, "yield_regressions_per_hundred": "28.6",
                          "yield_bugs_filed": 0, "yield_bugs_per_unit": "0.00",
                          "yield_gaps_recorded": 2,
                          "yield_cost_basis": "the 5 most recent runs signed before this page "
                                              "was generated whose latest such page states a "
                                              "dollars per point, the run's own pages left out"},
                         values(sec))
        for key in ("yield_ledger",) + YIELD_KEYS:
            self.assertEqual(LEDGER, sec["figures"][key]["source"], key)
        self.assertEqual(sr.REPORTS_REL, sec["figures"]["yield_cost_basis"]["source"])
        rows = [{k: r[k]["value"] for k in ROW_KEYS} for r in sec["rows"]]
        plain = "price table effective 2026-08-01"
        expect = [("RUN-E1", "RPT0020", "2026-09-02", "$2.10", plain),
                  ("RUN-E2", "RPT0035", "2026-09-03", "$3.20",
                   STALE + "; a lower bound, as the Dollar cost row says"),
                  ("RUN-E3", "RPT0023", "2026-09-05", "$4.30", plain),
                  ("RUN-E4", "RPT0034", "2026-09-06", "$5.40", plain),
                  ("RUN-E5", "RPT0025", "2026-09-07", "$6.50", plain)]
        want = [dict(zip(ROW_KEYS, (*e, f"{sr.REPORTS_REL}/{e[1]}.json"))) for e in expect]
        want.append(dict(zip(ROW_KEYS, ("this run", "this page", "not signed", "$4.20",
                                        "price table effective 2026-09-01",
                                        "this page's Estimates"))))
        self.assertEqual(want, rows)
        for r in sec["rows"][:-1]:
            self.assertEqual(f"{sr.REPORTS_REL}/{r['yield_report']['value']}.json",
                             r["yield_usd_per_point"]["source"])
        # The Markdown twin and the HTML page show each figure, each row and its Source cell.
        for label, line in (("rounds", "Verdict rows per judged unit: 1.71"),
                            ("rejections", "REJECTs: 6, of which 3 name a [regression], 2 a "
                                           "[new] marked BLOCKING and 1 a [gap]"),
                            ("caught", "Units whose REJECTs named a [regression]: 2 of 7, "
                                       "28.6 per hundred judged units"),
                            ("gap", "A [gap] never blocks, so the gap count is of REJECTs "
                                    "that named one beside a blocking finding"),
                            ("ledger", f"Read from {LEDGER}")):
            self.assertIn(line, md, f"twin: {label}")
            self.assertIn(line, html, f"html: {label}")
        for e in expect:
            src = f"{sr.REPORTS_REL}/{e[1]}.json"
            # US1399: each earlier page here carries no cost rule mark, so its Basis cell says so.
            cell = sr.UNRECORDED_BASIS
            self.assertIn(f"| {e[0]} | {e[1]} | {e[2]} | {e[3]} | {e[4]} | {cell} | {src} |", md)
            self.assertIn(f'<th scope="row">{e[0]}</th><td>{e[1]}</td><td>{e[2]}</td>'
                          f'<td class="num">{e[3]}</td><td>{e[4]}</td><td>{cell}</td>'
                          f'<td>{src}</td>', html)
        own = sec["rows"][-1]["yield_basis"]["value"]
        self.assertIn(f"| this run | this page | not signed | $4.20 | price table effective "
                      f"2026-09-01 | {own} | this page's Estimates |", md)

    def test_a_figure_with_nothing_to_measure_says_so(self) -> None:
        """AC2. MUTANTS: the "only N were found" clause dropped; the unmeasured branch removed
        with the divisor floored at one, so zeros print; the reason emptied; the guard widened to
        a zero count, so a judged run with no regression reads NOT MEASURED; the missing ledger
        read as a ledger with no row; a page stating UNMEASURED taken as one stating a figure;
        this run's missing figure given no reason, or its qualifiers no `none stated`."""
        # Run A: two earlier signed runs state a dollars per point; a newer one states the
        # per-unit UNMEASURED marker, which is no figure, so it is passed over.
        write_ledger(self.root, ROWS)
        for page in PAGES[1:3] + (("RPT0040", "2026-09-04T10:00:00Z", "RUN-UM", sr.UNMEASURED,
                                   PLAIN),):
            write_page(self.root, *page)
        filed, md, html = self._file(self.root)
        sec = section(filed)
        self.assertTrue(values(sec)["yield_cost_basis"].endswith("; only 2 were found"))
        self.assertEqual(["RPT0020", "RPT0035", "this page"],
                         [r["yield_report"]["value"] for r in sec["rows"]])
        for text in (md, html):
            self.assertIn("left out; only 2 were found", text)
        # This run's Estimates state no dollars per point: its row says so, never $0.
        own = sec["rows"][-1]
        self.assertEqual((NM, "this page's Estimates state no Dollars per point", "none stated"),
                         (own["yield_usd_per_point"]["value"],
                          own["yield_usd_per_point"].get("reason"),
                          own["yield_qualifiers"]["value"]))

        # Run B: the ledger holds no row for the run's units, and no earlier page.
        b = Path(self.tmp) / "b"
        b.mkdir()
        tsr.fixture_run(b)
        write_ledger(b, ())
        filed, md, html = self._file(b)
        sec = section(filed)
        self.assertIsNone(sec["not_measured"])
        for key in YIELD_KEYS:
            f = sec["figures"][key]
            self.assertEqual((NM, NO_ROWS, LEDGER), (f["value"], f.get("reason"), f["source"]), key)
        self.assertTrue(values(sec)["yield_cost_basis"].endswith("; none was found"))
        line = f"NOT MEASURED - {NO_ROWS}"
        for name, text in (("twin", md), ("html", html)):
            self.assertIn(line, text, name)
            self.assertNotIn("REJECTs: 0", text, name)
            self.assertNotIn("Verdict rows per judged unit: 0", text, name)
            self.assertNotIn(": 0 of 0", text, name)

        # Run B2: no ledger at all.
        b2 = Path(self.tmp) / "b2"
        b2.mkdir()
        tsr.fixture_run(b2)
        (b2 / LEDGER).unlink()
        sec = section(sr.build_report(b2, tsr.FIX_RETRO, as_of=AS_OF))
        self.assertEqual({f"no verdict ledger at {LEDGER}"},
                         {sec["figures"][k].get("reason") for k in YIELD_KEYS})

        # Run C: units judged, none rejected for a regression - a zero is a measurement.
        c = Path(self.tmp) / "c"
        c.mkdir()
        tsr.fixture_run(c)
        write_ledger(c, (("US0101", "APPROVE", "none"),
                         ("US0102", "REJECT", "BLOCKING: [new] the total is wrong (x.py:9)")))
        got = values(section(sr.build_report(c, tsr.FIX_RETRO, as_of=AS_OF)))
        self.assertEqual((2, "1.00", 1, 0, 1, 0, 0, "0.0"), tuple(got[k] for k in YIELD_KEYS))

    def test_a_quoted_tag_behind_an_escaped_semicolon_is_no_finding(self) -> None:
        """MUTANTS: each item split again by `parse_findings` - the `[new]` a regression quotes
        behind an escaped semicolon is then counted as a blocking new finding; the rulings item
        kept among the items - a cell that opens with one then reads each finding's label from
        the item before it, and its labelled `[new]` is lost."""
        cell = r"BLOCKING: [regression] the export drops the quoted \; [new] tag (x.py:3)"
        ruled = "RULINGS: kept as filed; [gap] a (g.py:1); BLOCKING: [new] b (n.py:2)"
        write_ledger(self.root, (("US0101", "REJECT", cell), ("US0101", "APPROVE", "none"),
                                 ("US0102", "REJECT", ruled)))
        stored = [r["issues"] for r in critic.read_verdicts(self.root) if r["unit"] == "US0101"]
        self.assertEqual([critic.ORIGIN_REGRESSION],
                         [f["origin"] for f in critic.parse_findings(stored[0])])
        got = values(section(sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF)))
        self.assertEqual((2, 1, 1, 1), (got["yield_rejections"],
                                        got["yield_rejections_regression"],
                                        got["yield_rejections_new"], got["yield_rejections_gap"]))

    def test_the_look_back_and_the_judged_units_read_as_the_annex_says(self) -> None:
        """MUTANTS: the look-back bounded at the run's end rather than the page's generation, so a
        page signed between the two is lost; the judged units narrowed to delivered ones, so a
        carried unit's REJECT is lost; one earlier run read as "only 1 were found"."""
        tsr.reopen_a_delivered_unit(self.root)   # US0101 is carried, not delivered
        write_ledger(self.root, (("US0101", "REJECT", "BLOCKING: [regression] a (x.py:1)"),
                                 ("US0102", "APPROVE", "none")))
        # The fixture run ended at 13:00; this page is generated at 14:00.
        write_page(self.root, "RPT0041", "2026-09-15T13:30:00Z", "RUN-LATE", "$1.11", PLAIN)
        sec = section(sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF))
        got = values(sec)
        self.assertEqual((2, 1, "50.0"), (got["yield_units"], got["yield_regressions_caught"],
                                          got["yield_regressions_per_hundred"]))
        self.assertEqual(["RPT0041", "this page"],
                         [r["yield_report"]["value"] for r in sec["rows"]])
        self.assertTrue(got["yield_cost_basis"].endswith("; only 1 was found"))


#: US1464. Four judged units and three `[gap]` findings: two on one APPROVE, one on a REJECT
#: that also names a `[new]`. The REJECT's `[pre-existing]` carries no gap.
BUG_ROWS = (("US0101", "REJECT", "BLOCKING: [new] the total is wrong (x.py:9); [gap] the "
                                 "docstring has no test (x.py:12)"),
            ("US0101", "APPROVE", "[gap] the help line is unpinned (h.md:4); [gap] the "
                                  "changelog omits it (c.md:1)"),
            ("US0102", "APPROVE", "none"),
            ("US0103", "REJECT", "[pre-existing] the old parser is slow (z.py:1)"),
            ("US0104", "APPROVE", "none"))
INSIDE, OUTSIDE = "2026-09-15T06:00:00Z", "2026-09-14T06:00:00Z"
MARK = "review_yield_bugs"
MARK_VALUE = "bugs-filed-per-judged-unit-and-gaps-recorded"
GAP_LINE = ("Bugs the run filed: {bugs}, {per} per judged unit; gaps left recorded rather "
            "than filed: {gaps}")


class BugsFiledPerUnitTests(unittest.TestCase):
    """US1464: the Review yield states the bugs the run filed per judged unit, and the gaps."""

    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="yield-bugs-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp) / "repo"
        self.root.mkdir()
        tsr.fixture_run(self.root)

    def _artefact(self, kind: str, uid: str, status: str, stamp: str) -> None:
        d = self.root / "sdlc-studio" / kind
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{uid}-x.md").write_text(
            f"# {uid}: x\n\n> **Status:** {status}\n> **Raised-in-batch:** {stamp}\n",
            encoding="utf-8")

    def _page(self, rows=BUG_ROWS, **rules) -> tuple[dict, str, str]:
        write_ledger(self.root, rows)
        rid = sr.file_report(self.root, sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF,
                                                        **rules))
        filed = sr.read_report(self.root, rid)
        twin = sr._twin_path(self.root, filed).read_text(encoding="utf-8")
        return filed, " ".join(twin.split()), " ".join(sr.render_html(filed).split())

    def _filed_in_the_run(self) -> None:
        """Two bugs filed in the run (one Fixed, one Open), a change request, and a bug filed
        the day before, which no count may take."""
        self._artefact("bugs", "BG9001", "Fixed", f"batch {INSIDE}")
        self._artefact("bugs", "BG9002", "Open", f"none open {INSIDE}")
        self._artefact("bugs", "BG9003", "Open", f"none open {OUTSIDE}")
        self._artefact("change-requests", "CR9001", "Proposed", f"none open {INSIDE}")

    def test_the_yield_states_bugs_filed_per_judged_unit(self) -> None:
        """AC1. MUTANTS: the Fixed bug dropped from the count; the change request counted; a
        bug raised before the window counted; the per-unit figure over every ledger unit or
        to one place; no judged unit read as 0; the line missing from the twin or the page."""
        self._filed_in_the_run()
        filed, md, html = self._page()
        figs = values(section(filed))
        self.assertEqual(4, figs["yield_units"])
        self.assertEqual(2, figs["yield_bugs_filed"])
        self.assertEqual("0.50", figs["yield_bugs_per_unit"])
        self.assertEqual(MARK_VALUE, filed[MARK])
        line = GAP_LINE.format(bugs=2, per="0.50", gaps=3)
        self.assertIn(line, md)
        self.assertIn(line, html)
        self.assertLess(md.index("Units whose REJECTs named"), md.index(line))
        # No judged unit: both read NOT MEASURED, never 0.
        write_ledger(self.root, ())
        rid = sr.file_report(self.root, sr.build_report(self.root, tsr.FIX_RETRO, as_of=AS_OF))
        none = section(sr.read_report(self.root, rid))["figures"]
        for key in ("yield_bugs_filed", "yield_bugs_per_unit", "yield_gaps_recorded"):
            self.assertEqual(NM, none[key]["value"], key)
            self.assertTrue(none[key]["reason"], key)

    def test_a_bug_the_close_files_at_its_closing_instant_is_counted(self) -> None:
        """AC1. MUTANT: the window read half-open, so a bug this run's close stamps at the
        window's closing instant (`<run id> close, <end>`) drops out of the count."""
        self._filed_in_the_run()
        self._artefact("bugs", "BG9004", "Open", f"{tsr.FIX_RUN} close, 2026-09-15T13:00:00Z")
        filed, _md, _html = self._page()
        figs = values(section(filed))
        self.assertEqual(3, figs["yield_bugs_filed"])
        self.assertEqual("0.75", figs["yield_bugs_per_unit"])

    def test_the_yield_states_the_gaps_recorded(self) -> None:
        """AC2. MUTANTS: gaps read from REJECT rows only (1); from APPROVE rows only (2); a
        row counted once whatever its findings (2); the `[pre-existing]` item counted."""
        self._filed_in_the_run()
        filed, md, html = self._page()
        self.assertEqual(3, values(section(filed))["yield_gaps_recorded"])
        self.assertEqual(LEDGER, section(filed)["figures"]["yield_gaps_recorded"]["source"])
        for text in (md, html):
            self.assertIn("gaps left recorded rather than filed: 3", text)

    def test_a_page_signed_before_the_figures_re_derives_as_signed(self) -> None:
        """AC3. MUTANTS: the figures stated whatever the page's mark; the mark read from the
        wrong key; the version left at 1.10; the annex missing a figure or the mark."""
        self._filed_in_the_run()
        old, old_md, old_html = self._page(yield_bugs_rule=False)
        self.assertNotIn(MARK, old)
        figs = section(old)["figures"]
        for key in ("yield_bugs_filed", "yield_bugs_per_unit", "yield_gaps_recorded"):
            self.assertNotIn(key, figs)
        self.assertNotIn("Bugs the run filed", old_md)
        self.assertNotIn("Bugs the run filed", old_html)
        self.assertEqual(old_md, " ".join(sr.render_markdown(old).split()))
        check = sr.revalidate(self.root, old["report_id"])
        self.assertNotIn("yield_bugs", " ".join(map(str, check.get("changes") or [])))
        self.assertTrue(check["valid"], check.get("changes"))
        self.assertEqual("1.14", sr.EVIDENCE_SCHEMA_VERSION)
        annex = (Path(sr.__file__).resolve().parents[1] / "reference-evidence-schema.md"
                 ).read_text(encoding="utf-8")
        for key in ("yield_bugs_filed", "yield_bugs_per_unit", "yield_gaps_recorded"):
            self.assertRegex(annex, rf"\| `review_yield` \| `figures` \| `{key}` \|")
        self.assertRegex(annex, rf"\| `{MARK}` \| rule mark \| `{MARK_VALUE}` \|")
        # A page that carries the mark re-derives as signed too.
        new, *_ = self._page()
        check = sr.revalidate(self.root, new["report_id"])
        self.assertTrue(check["valid"], check.get("changes"))


if __name__ == "__main__":
    unittest.main()
