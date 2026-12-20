"""US1399: the report's dollars-per-point trend marks where the cost basis changed.

Each Review yield row whose cost rule marks differ from the row above names the marks added and
dropped; a row on the same basis carries none; a page filed before any cost rule mark is marked
as an unrecorded basis, its figure shown as it was filed. The evidence annex lists the new row key
and rule mark one minor version on, and a page signed without the new mark re-renders as it was.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import gitutil  # noqa: E402
import test_sprint_report_review_yield as ry  # noqa: E402 - the fixture run and page writers

sr, tsr = ry.sr, ry.tsr
SKILL = Path(__file__).resolve().parents[2]
ANNEX = SKILL / "reference-evidence-schema.md"
#: The annex version the unit started from, and the one it states.
WAS, NOW = "1.11", "1.12"
#: The cost rule marks, typed here and not read from the code under test.
USD = ("usd_cost", "per-model-dollars-and-roles")
LEAD = ("dollar_cost_lead", "dollars-lead-weighted-is-comparison")
LANE = ("lane_run_dollars", "lane-runs-priced-or-named")
MIXED = ("mixed_harness_dollars", "each-harness-at-its-own-prices")
NONE_ABOVE = "-"
UNRECORDED = "unrecorded basis: filed before any cost rule mark, figure as filed"


def page(root: Path, rid: str, day: int, run: str, usd_pp: str, marks=()) -> None:
    """A signed earlier page stating `usd_pp`, carrying each of `marks` as an envelope mark."""
    ry.write_page(root, rid, f"2026-09-{day:02d}T10:00:00Z", run, usd_pp, ry.PLAIN)
    path = sr.report_dir(root) / f"{rid}.json"
    rep = json.loads(path.read_text(encoding="utf-8"))
    rep.update(dict(marks))
    path.write_text(json.dumps(rep), encoding="utf-8")


def changed(*parts: str, unrecorded: bool = False) -> str:
    return ("basis changed" + (" from an unrecorded basis" if unrecorded else "") + ": "
            + "; ".join(parts))


class TrendBasisTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="trend-basis-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp) / "repo"
        self.root.mkdir()
        tsr.fixture_run(self.root)
        ry.write_ledger(self.root, ry.ROWS)

    def _file(self, **rules) -> tuple[dict, str, str]:
        """The page `sprint close` files for the run, its Markdown twin and its HTML."""
        with unittest.mock.patch.object(sr, "_estimates_section",
                                        ry.priced_estimates(sr._estimates_section)):
            rid = sr.file_report(self.root, sr.build_report(
                self.root, tsr.FIX_RETRO, as_of=ry.AS_OF, **rules))
        filed = sr.read_report(self.root, rid)
        twin = sr._twin_path(self.root, filed).read_text(encoding="utf-8")
        return filed, " ".join(twin.split()), " ".join(sr.render_html(filed).split())

    def test_a_row_on_a_new_cost_basis_is_marked_and_names_the_change(self) -> None:
        """AC1. MUTANTS: the cell empty or `-` on a changed row; a mark on a row whose marks
        equal the row above's (RPT0002); the comparison against the first row, not the row above;
        the dropped marks left out of the cell, or the added ones; the control page (filed without
        the mark) gaining the column or the key."""
        page(self.root, "RPT0001", 1, "RUN-A", "$1.00", [USD])
        page(self.root, "RPT0002", 2, "RUN-B", "$2.00", [USD])
        page(self.root, "RPT0003", 3, "RUN-C", "$3.00", [LEAD, USD])
        page(self.root, "RPT0004", 4, "RUN-D", "$4.00", [USD, LEAD, LANE])
        page(self.root, "RPT0005", 5, "RUN-E", "$5.00", [USD, LEAD, MIXED])
        filed, md, html = self._file()
        rows = ry.section(filed)["rows"]
        got = [r["yield_basis"]["value"] for r in rows]
        # This run's page carries whichever of the marks its own envelope states.
        own = [k for k in (USD[0], LANE[0], MIXED[0], LEAD[0]) if k in filed]
        self.assertEqual(["usd_cost", "dollar_cost_lead"], [k for k in own if k in (USD[0], LEAD[0])])
        self.assertEqual([NONE_ABOVE, NONE_ABOVE, changed("added dollar_cost_lead"),
                          changed("added lane_run_dollars"),
                          changed("added mixed_harness_dollars", "dropped lane_run_dollars")],
                         got[:5])
        above = {USD[0], LEAD[0], MIXED[0]}
        parts = ([f"added {', '.join(k for k in own if k not in above)}"]
                 if set(own) - above else []) + (
            [f"dropped {', '.join(k for k in (USD[0], LANE[0], MIXED[0], LEAD[0]) if k in above and k not in own)}"]
            if above - set(own) else [])
        self.assertEqual(changed(*parts), got[5], "this run's row against the row above")
        self.assertEqual(NOW, filed["evidence_schema"])
        self.assertEqual("marks-where-the-cost-basis-changed", filed["trend_basis"])
        # The cells reach both twins, in a Basis column.
        self.assertIn("| Qualifiers | Basis | Source |", md)
        self.assertRegex(html, r"<th scope=\"col\">Basis</th>")
        self.assertIn(f"| {changed('added dollar_cost_lead')} |", md)
        self.assertIn(f"<td>{changed('added dollar_cost_lead')}</td>", html)
        # Control: a page filed without the mark keeps its six columns and no key.
        old, old_md, old_html = self._file(trend_basis_rule=False)
        self.assertNotIn("trend_basis", old)
        self.assertTrue(all("yield_basis" not in r for r in ry.section(old)["rows"]))
        self.assertNotIn("| Qualifiers | Basis |", old_md)
        self.assertNotIn("<th scope=\"col\">Basis</th>", old_html)
        self.assertIn("| Run | Report | Signed | Dollars per point | Qualifiers | Source |", old_md)
        self.assertEqual(old_md, " ".join(sr.render_markdown(old).split()),
                         "a page signed without the mark re-renders to its twin")

    def test_a_page_with_no_cost_rule_mark_is_marked_unrecorded(self) -> None:
        """AC2. MUTANTS: a markless page read as the row above's basis (no mark), or as the
        current one; its figure re-priced; the row after it not naming the change from the
        unrecorded basis; only the first markless page marked."""
        page(self.root, "RPT0001", 1, "RUN-A", "$9.99")
        page(self.root, "RPT0002", 2, "RUN-B", "$8.88")
        page(self.root, "RPT0003", 3, "RUN-C", "$7.77", [USD])
        filed, md, _html = self._file()
        rows = ry.section(filed)["rows"]
        self.assertEqual([UNRECORDED, UNRECORDED,
                          changed("added usd_cost", unrecorded=True)],
                         [r["yield_basis"]["value"] for r in rows[:3]])
        self.assertEqual(["$9.99", "$8.88", "$7.77"],
                         [r["yield_usd_per_point"]["value"] for r in rows[:3]],
                         "each earlier figure is shown as its page filed it")
        self.assertIn(f"| {UNRECORDED} |", md)

    def test_annex_lists_the_basis_mark_under_a_raised_version(self) -> None:
        """AC3. MUTANTS: the version left at 1.9; the constant apart from the masthead; the row
        key or the rule mark missing from the annex; a page row key the annex lacks."""
        page(self.root, "RPT0001", 1, "RUN-A", "$1.00", [USD])
        filed, _md, _html = self._file()
        annex = ANNEX.read_text(encoding="utf-8")
        self.assertNotEqual(WAS, sr.EVIDENCE_SCHEMA_VERSION)
        self.assertEqual(NOW, sr.EVIDENCE_SCHEMA_VERSION)
        self.assertEqual(NOW, filed["evidence_schema"])
        self.assertRegex(annex, rf"> \*\*Annex version {re.escape(NOW)}\.\*\*")
        self.assertNotIn(f"Annex version {WAS}.", annex)
        keys = {k for r in ry.section(filed)["rows"] for k in r}
        self.assertIn("yield_basis", keys)
        for key in keys:
            self.assertRegex(annex, rf"\| `review_yield` \| `rows` \| `{key}` \|",
                             f"the annex lists the row key {key}")
        rule = re.search(r"\| `trend_basis` \| rule mark \| `marks-where-the-cost-basis-changed` \| (.+) \|",
                         annex)
        self.assertIsNotNone(rule, "the rule mark and its value are listed")
        self.assertIn("yield_basis", rule[1])

    def test_revalidate_reads_the_trend_basis_mark(self) -> None:
        """AC2. MUTANTS: the `trend_basis_rule` line dropped from `revalidate`'s re-derivation
        (a page signed with the mark re-derives without the column); the rule passed true for a
        page signed without the mark (a page that re-derives with a column it never had)."""
        for cmd in (["init", "-q", "."], ["config", "user.email", "t@example.com"],
                    ["config", "user.name", "t"], ["add", "-A"],
                    ["-c", "commit.gpgsign=false", "commit", "-qm", "the delivered batch"]):
            gitutil.git(cmd, self.root, check=False)
        for rules in ({}, {"trend_basis_rule": False}):
            filed, _md, _html = self._file(**rules)
            self.assertEqual("trend_basis" in filed, not rules)
            with unittest.mock.patch.object(sr, "_estimates_section",
                                            ry.priced_estimates(sr._estimates_section)):
                v = sr.revalidate(self.root, filed["report_id"])
            self.assertTrue(v["valid"], f"{rules or 'with the mark'}: {v.get('moved')}")

    def test_a_wrong_valued_mark_is_not_counted(self) -> None:
        """AC3. MUTANTS: `page_cost_marks` counting a mark by its key, not its stated value."""
        page(self.root, "RPT0001", 1, "RUN-A", "$1.00", [USD])
        page(self.root, "RPT0002", 2, "RUN-B", "$2.00", [(USD[0], "some-other-value")])
        filed, _md, _html = self._file()
        rows = ry.section(filed)["rows"]
        self.assertEqual([NONE_ABOVE, UNRECORDED],
                         [r["yield_basis"]["value"] for r in rows[:2]])
        self.assertEqual((USD[0],), sr.page_cost_marks({USD[0]: USD[1]}))
        self.assertEqual((), sr.page_cost_marks({USD[0]: "some-other-value"}))

    def test_the_annex_states_the_cell_as_written(self) -> None:
        """AC4. MUTANTS: the first-row rule left as `-`; the cell text shortened to
        `unrecorded basis`."""
        row = re.search(r"\| `review_yield` \| `rows` \| `yield_basis` \| (.+) \|",
                        ANNEX.read_text(encoding="utf-8"))
        self.assertIsNotNone(row)
        cell = " ".join(row[1].split())
        self.assertIn(f"`{UNRECORDED}`", cell)
        self.assertIn("wins on the first row", cell)
        self.assertLess(cell.index("wins on the first row"), cell.index("`-` on the first row"),
                        "an unrecorded basis is stated before the `-` rule it overrides")


if __name__ == "__main__":
    unittest.main()
