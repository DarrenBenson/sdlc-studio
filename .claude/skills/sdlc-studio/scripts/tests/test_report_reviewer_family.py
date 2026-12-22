"""The sprint report states reviews, upheld rejections and escapes for each reviewer model family.

The `reviewer_family` section reads each delivery verdict row's `reviewer-model` token through
`lib/model_family.py` and counts, per family, the run's reviews, the REJECTs no supersession
retires as recorded in error, and the later bugs `retro.py seats` charges to the family's
approvals. A row naming no model is `unknown`, never a guessed family. The section also counts the
high-risk units a different family reviewed, out of how many, by each unit's latest verdict.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint_report.py
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import critic  # noqa: E402
import sprint_report as sr  # noqa: E402
import test_evidence_annex_report as annex  # noqa: E402 - reads the annex as a consumer does
import test_evidence_schema_stamp as stamp  # noqa: E402 - the annex masthead's version
import test_sprint_report as tsr  # noqa: E402 - the fixture run
from lib import run_state  # noqa: E402

DAY = "2026-09-15"  # the fixture run's one day, and its retro's Date
VERDICTS = "sdlc-studio/reviews/critic-verdicts.md"
LENA, SAM, DANI = "Lena Marsh (product)", "Sam Eriksson (qa)", "Dani Okafor (engineering)"
CLAUDE, GPT, GROK = "claude-opus-5-5", "gpt-5", "grok-4.7"
KEYS = ("rf_family", "rf_reviews", "rf_upheld", "rf_escapes")
FIGURES = ("rf_rows", "rf_unknown", "rf_high_risk", "rf_high_risk_same", "rf_high_risk_unknown")
CONFIG = "risk:\n  components:\n    src/payments: high\n"


def source(reviewer: str | None, author: str | None = None, harness: str = "claude-code") -> str:
    """A delivery row's Source cell as the writer records it; none for a row that predates it."""
    if reviewer is None:
        return ""
    return " ".join([f"harness:{harness}", f"reviewer-model:{reviewer}"]
                    + ([f"author-model:{author}"] if author else []))


def section(page: dict) -> dict:
    return next(s for s in page["sections"] if s["key"] == "reviewer_family")


def table(sec: dict) -> dict:
    """Each row of the section by family: (reviews, upheld, escapes)."""
    return {r["rf_family"]["value"]: (r["rf_reviews"]["value"], r["rf_upheld"]["value"],
                                      r["rf_escapes"]["value"]) for r in sec["rows"]}


def values(sec: dict) -> dict:
    return {k: f["value"] for k, f in sec["figures"].items()}


class ReviewerFamilyReportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="reviewer-family-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp)
        tsr.fixture_run(self.root)
        with (self.root / "sdlc-studio" / ".config.yaml").open("a", encoding="utf-8") as fh:
            fh.write(CONFIG)
        self.units = ["US0101", "US0102", "US0103", "US0104"]
        self.edit_state(batch=self.units)

    # --- the fixture ------------------------------------------------------------------------

    def edit_state(self, **fields) -> None:
        st = self.root / "sdlc-studio" / ".local" / "run-state.json"
        state = json.loads(st.read_text(encoding="utf-8"))
        state.update(fields)
        st.write_text(json.dumps(state, indent=2), encoding="utf-8")

    def ledger(self, rows: list[tuple]) -> None:
        """The delivery ledger, one row per `(unit, verdict, reviewer, source[, author])`; a row
        with no `source` is written in the eight-cell shape that predates the column. The run's
        rows are then frozen, as the close freezes them, so a row a supersession retires later
        stays in the run's rows, marked."""
        lines = []
        for i, (uid, verdict, who, src, *rest) in enumerate(rows):
            author = rest[0] if rest else "author-session"
            cells = [uid, verdict, who, author, DAY, f"bf{i:04d}", "full"]
            if src:
                cells.append(src)
            cells.append("one issue" if verdict == "REJECT" else "none")
            lines.append("| " + " | ".join(cells) + " |")
        head = tsr.VERDICTS.replace("| Tier | Issues |", "| Tier | Source | Issues |").replace(
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        (self.root / VERDICTS).write_text(head + "\n".join(lines) + "\n", encoding="utf-8")

    def freeze(self) -> None:
        """PREPARE's freeze, through the shipped writer: the rows live now are the run's."""
        sr.freeze_review_rows(self.root)

    def supersede(self, unit: str, verdict: str, reviewer: str) -> None:
        critic.record_supersession(self.root, unit, DAY, "recorded against the wrong unit",
                                   "Operator Pat", "operator session", reviewer=reviewer,
                                   verdict=verdict)

    def high(self, *units: str) -> None:
        """Tag each unit as a high-risk story, as `sprint plan` reads the tag."""
        for uid in units:
            path = next((self.root / "sdlc-studio" / "stories").glob(f"{uid}-*.md"))
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace("\n> **Points:**", "\n> **Risk-class:** high\n"
                                         "> **Points:**", 1), encoding="utf-8")

    def bug(self, bid: str, escaped: str) -> None:
        """A bug created on the retro's day that records the unit it escaped through."""
        (self.root / "sdlc-studio" / "bugs" / f"{bid}-a-later-defect.md").write_text(
            f"# {bid}: a later defect\n\n> **Status:** Open\n> **Affects:** scripts/a.py\n"
            f"> **Escaped-via:** {escaped}\n> **Created:** {DAY}\n\n## Summary\n\nIt escaped.\n",
            encoding="utf-8")

    def build(self) -> dict:
        return sr.build_report(self.root, tsr.FIX_RETRO)

    # --- the criteria -----------------------------------------------------------------------

    def test_each_family_states_reviews_upheld_rejections_and_escapes(self) -> None:
        """AC1. MUTANTS: the superseded REJECT counted as upheld; the escape charged to the
        other family; one total for all reviewers; the escape read from the author's family."""
        self.ledger([("US0101", "APPROVE", LENA, source(CLAUDE, GPT), DANI),
                     ("US0102", "REJECT", SAM, source(GPT, CLAUDE), DANI),
                     ("US0102", "APPROVE", SAM, source(GPT, CLAUDE), DANI),
                     ("US0103", "REJECT", SAM, source(GPT, CLAUDE), DANI),
                     ("US0103", "APPROVE", LENA, source(CLAUDE, GPT), DANI)])
        self.supersede("US0103", "REJECT", SAM)
        self.bug("BG0301", "US0101")
        self.freeze()
        sec = section(self.build())
        # openai: two rows, one REJECT upheld (US0102); US0103's REJECT was retired before the
        # freeze, so it is no row of the run. anthropic: two rows and the escape of BG0301,
        # charged to US0101's APPROVE.
        self.assertEqual({"anthropic": (2, 0, 1), "openai": (2, 1, 0)}, table(sec))
        self.assertEqual(4, values(sec)["rf_rows"])
        md = sr.render_markdown(self.build())
        self.assertIn("| anthropic | 2 | 0 | 1 |", md)
        self.assertIn("| openai | 2 | 1 | 0 |", md)
        self.assertNotIn("{{", md)
        self.assertIn("<td class=\"num\">2</td><td class=\"num\">1</td>",
                      sr.render_html(self.build()))

    def test_rows_with_no_model_are_counted_as_unknown(self) -> None:
        """AC2. MUTANTS: rows with no model dropped from the table; folded into a named family;
        `reviewer-model:unknown` read as a named family; the unknown row left out of the sum."""
        self.ledger([("US0101", "APPROVE", LENA, source(CLAUDE, GPT), DANI),
                     ("US0102", "REJECT", SAM, "", DANI),
                     ("US0102", "APPROVE", SAM, "", DANI),
                     ("US0103", "APPROVE", LENA, source("unknown", GPT), DANI),
                     ("US0104", "REJECT", SAM, source(GPT, CLAUDE), DANI)])
        self.freeze()
        sec = section(self.build())
        got = table(sec)
        self.assertEqual({"anthropic": 1, "openai": 1, "unknown": 3},
                         {fam: n[0] for fam, n in got.items()})
        self.assertEqual(1, got["unknown"][1], "the unknown family's one REJECT is upheld")
        self.assertEqual(5, sum(n[0] for n in got.values()))
        self.assertEqual(len(critic.read_verdicts(self.root)), values(sec)["rf_rows"])
        self.assertIn("3 of 5 verdict row(s) name no model", values(sec)["rf_unknown"])
        self.assertIn("| unknown | 3 | 1 | 0 |", sr.render_markdown(self.build()))

    def test_the_annex_catalogues_the_reviewer_family_section(self) -> None:
        """AC3. MUTANTS: the section, a figure key or a row key left out of the annex; the
        section listed as conditional or out of page order; the constant or the masthead left at
        1.13; the page's section in another place than the annex lists it."""
        sections = annex.keyed("Report sections", "Section")
        row = sections["reviewer_family"]
        self.assertEqual(("Reviews by model family", "appendix", "always", "-"),
                         (row["Title"], row["Placement"], row["Emitted"], row["Absent when"]))
        order = list(sections)
        self.assertEqual(order.index("review_yield") + 1, order.index("reviewer_family"))
        note = " ".join(" ".join(annex._block("Report sections")).split())
        self.assertIn("one filed before the builder wrote a `reviewer_family` section carries "
                      "none", note)
        self.ledger([("US0101", "APPROVE", LENA, source(CLAUDE, GPT), DANI)])
        self.high("US0101")
        page = self.build()
        keys = [s["key"] for s in page["sections"]]
        self.assertEqual(keys.index("review_yield") + 1, keys.index("reviewer_family"))
        self.assertIn("reviewer_family", sr.APPENDIX)
        sec = section(page)
        emitted = {("reviewer_family", "figures", k) for k in sec["figures"]}
        emitted |= {("reviewer_family", "rows", k) for r in sec["rows"] for k in r}
        catalogued = {k for k in annex.figure_keys() if k[0] == "reviewer_family"}
        self.assertEqual({("reviewer_family", "figures", k) for k in FIGURES}
                         | {("reviewer_family", "rows", k) for k in KEYS}, catalogued)
        self.assertEqual(emitted, catalogued)
        self.assertEqual(stamp.masthead_version(), sr.EVIDENCE_SCHEMA_VERSION)
        self.assertGreaterEqual(tuple(map(int, sr.EVIDENCE_SCHEMA_VERSION.split("."))), (1, 14))
        self.assertEqual(sr.EVIDENCE_SCHEMA_VERSION, page[run_state.EVIDENCE_SCHEMA])

    def test_the_report_counts_cross_family_reviews_of_high_risk_units_and_no_figure_without_any(
            self) -> None:
        """AC4. MUTANTS: an unknown family counted as different; a unit counted once per round
        (US0101 and US0102 each hold two rows); the first verdict read in place of the latest;
        a standard unit counted; a `0 of 0` line printed for a run with no high-risk unit."""
        self.ledger([("US0101", "REJECT", SAM, source(CLAUDE, CLAUDE), DANI),
                     ("US0101", "APPROVE", LENA, source(GPT, CLAUDE), DANI),
                     ("US0102", "REJECT", SAM, source(GPT, CLAUDE), DANI),
                     ("US0102", "APPROVE", LENA, source(CLAUDE, CLAUDE), DANI),
                     ("US0103", "APPROVE", LENA, source("unknown", CLAUDE), DANI),
                     ("US0104", "APPROVE", LENA, source(GPT, CLAUDE), DANI)])
        self.high("US0101", "US0102", "US0103")
        self.freeze()
        sec = section(self.build())
        got = values(sec)
        self.assertEqual(("1 of 3", "US0102", "US0103"),
                         (got["rf_high_risk"], got["rf_high_risk_same"],
                          got["rf_high_risk_unknown"]))
        md = sr.render_markdown(self.build())
        self.assertIn("High-risk units reviewed by a different family: 1 of 3. Same family: "
                      "US0102.", md)
        self.assertIn("Family unknown: US0103.", md)
        with self.subTest("a run with no high-risk unit prints no figure"):
            self.high()
            for path in (self.root / "sdlc-studio" / "stories").glob("US01*.md"):
                path.write_text(path.read_text(encoding="utf-8").replace(
                    "> **Risk-class:** high\n", ""), encoding="utf-8")
            page = self.build()
            fig = section(page)["figures"]["rf_high_risk"]
            self.assertEqual(sr.NOT_MEASURED, fig["value"])
            self.assertIn("no high-risk unit", fig["reason"])
            for text in (sr.render_markdown(page), sr.render_html(page)):
                block = text[text.index("Reviews by model family"):]
                self.assertNotIn("0 of 0", block[:block.index("Rulings")])
                self.assertIn("NOT MEASURED - the run's judged units hold no high-risk unit",
                              text)

    def test_a_single_model_harness_reads_unknown_and_the_report_still_builds(self) -> None:
        """AC5. MUTANTS: an unlisted model guessed into a vendor's family; the report refusing
        to build; the high-risk unit counted as different; the plain statement left out."""
        grok = source(GROK, GROK, harness="copilot")
        self.ledger([("US0101", "REJECT", SAM, grok, DANI),
                     ("US0101", "APPROVE", SAM, grok, DANI),
                     ("US0102", "APPROVE", LENA, grok, DANI)])
        self.high("US0101")
        self.freeze()
        page = self.build()
        sec = section(page)
        self.assertEqual({"unknown": (3, 1, 0)}, table(sec))
        got = values(sec)
        self.assertEqual(("0 of 1", "none", "US0101"),
                         (got["rf_high_risk"], got["rf_high_risk_same"],
                          got["rf_high_risk_unknown"]))
        self.assertIn("3 of 3 verdict row(s) name no model the family table lists",
                      got["rf_unknown"])
        for text in (sr.render_markdown(page), sr.render_html(page)):
            text = " ".join(text.split())
            self.assertIn("never as a guessed family", text)
            self.assertIn("a harness with one model and no tier map reads unknown throughout",
                          text)
            self.assertNotIn("{{", text)
        self.assertEqual(1, len(re.findall(r"\| unknown \|", sr.render_markdown(page))))


    def test_nothing_recorded_after_the_signature_moves_a_figure(self) -> None:
        """The section reads the rows frozen at PREPARE and replays the readings that move after
        the run, so a signed page stays valid. MUTANTS: a row re-filtered by a supersession
        recorded after the freeze (an APPROVE, then a REJECT); the escapes re-read from a bug
        filed after it; the high-risk units re-read from a changed Risk-class or component map."""
        self.ledger([("US0101", "APPROVE", LENA, source(CLAUDE, GPT), DANI),
                     ("US0102", "REJECT", SAM, source(GPT, CLAUDE), DANI),
                     ("US0102", "APPROVE", SAM, source(GPT, CLAUDE), DANI),
                     ("US0103", "APPROVE", LENA, source(CLAUDE, GPT), DANI)])
        self.high("US0101", "US0102")
        self.bug("BG0301", "US0101")
        self.freeze()
        signed = self.build()
        want = section(signed)
        self.assertEqual({"anthropic": (2, 0, 1), "openai": (2, 1, 0)}, table(want))
        self.assertEqual("2 of 2", values(want)["rf_high_risk"])

        def again() -> dict:
            page = sr.build_report(self.root, tsr.FIX_RETRO, as_of=signed["generated_at"],
                                   window_end=signed["window_end"], run_id=signed["run_id"],
                                   filed=signed)
            return section(page)

        with self.subTest("a REJECT superseded after the signature"):
            self.supersede("US0102", "REJECT", SAM)
            self.assertEqual(want, again())
        with self.subTest("an APPROVE superseded after the signature"):
            self.supersede("US0101", "APPROVE", LENA)
            self.assertEqual(want, again())
        with self.subTest("a later bug charged to an approval of the run"):
            self.bug("BG0302", "US0102")
            self.assertEqual(want, again())
        with self.subTest("a Risk-class and a component map changed"):
            self.high("US0103")
            cfg = self.root / "sdlc-studio" / ".config.yaml"
            cfg.write_text(cfg.read_text(encoding="utf-8").replace(
                "src/payments: high", "src/payments: standard"), encoding="utf-8")
            self.assertEqual(want, again())
        with self.subTest("an unsigned page replays its own section"):
            page = sr.build_report(self.root, tsr.FIX_RETRO, as_of=signed["generated_at"],
                                   window_end=signed["window_end"], run_id=signed["run_id"],
                                   filed_reviewer_family=want)
            self.assertEqual(want, section(page))


if __name__ == "__main__":
    unittest.main()
