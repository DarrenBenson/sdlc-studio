"""US1095, in dollars since US1397: the close compares the run's dollars per point with the median of
the earlier signed runs' Dollars per point (UNMEASURED until three exist), and carries a run over
1.5 times it as a known issue with a per-unit breakdown, whose cause the retro must name.

A cost regression used to be found runs after the run that caused it. Pinned here, through the
shipped entry points in throwaway trees whose meter reads fixture harness transcripts: the close
records one `cost` known issue for a run over 1.5 x the trailing median (strictly over, an
absent Priced/pt cell never read as 0, the run's own row never in its baseline), the retro then
owes a `## Cost` cause, the plan prints the budget beside the token forecast, a configured
baseline stands in below three priced runs, past runs are seeded into COST-BASELINE.md without
touching VELOCITY.md, and an answered cost issue stops neither `sign` nor `boundary`.

Run from the repo root:
    pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
# `sprint sign` moves the Review stories to Done through artifact.close, which calls
# transition.py; no import or load in this module names it.
# test-selection: reaches .claude/skills/sdlc-studio/scripts/transition.py
from __future__ import annotations

import contextlib
import io
import datetime as dt
import json
import os
import sys
import tempfile
import unittest
import unittest.mock
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_meter_reads_true as meter  # noqa: E402 - the harness transcript fixture, shared
import test_report_usd as usd  # noqa: E402 - US1123's typed price table

#: The units, each with its Points: four gate-cleared points in all.
UNITS = {"US0101": 2, "US0102": 1, "US0103": 1}
RETRO = "RETRO0007"
#: US0101's work and US0102's (a subagent's): 3,000,000 priced each, 1,200,000 counted. The
#: cache reads are most of the price and none of the count, so priced and counted tell apart.
WORK = meter._usage(1_000_000, 200_000, 0, 0, 10_000_000)
#: The orchestrator's spend between the units, in no span: 400,000 priced.
ORCHESTRATE = meter._usage(200_000, 20_000, 0, 0, 1_000_000)
SOURCE = "harness (main thread and subagents, once per message)"
HEADER = ("| Retro | Date | Units | Measured | Forecast | Points | Actual (tokens) | Model | Source "
          "| Priced/pt |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
#: Dollars per point the earlier signed runs state; the run costs $6.40 a point (25.60 over 4).
#: Median $4.00, mean $5.44. The run's own page is newest: counted, it displaces RETRO0001 and the
#: median moves to $4.40. RETRO0006's page states NOT MEASURED, so it is no run's figure.
AC1_ROWS = {"RETRO0001": "$3.20", "RETRO0002": "$12.00", "RETRO0003": "$3.60",
            "RETRO0004": "$4.00", "RETRO0005": "$4.40", "RETRO0006": "NOT MEASURED",
            RETRO: "$6.40"}
#: Median $4.00. A NOT MEASURED page read as $0 would displace RETRO0001 and the median fall
#: to $3.80. Without the orchestrator's spend the run is $6.00 a point, exactly 1.5 x.
AC2_ROWS = {"RETRO0001": "$12.00", "RETRO0002": "$3.20", "RETRO0003": "$3.60",
            "RETRO0004": "$4.00", "RETRO0005": "$4.40", "RETRO0006": "NOT MEASURED"}
#: Two runs stating a figure: too few for a median.
TWO_ROWS = {"RETRO0001": "$4.00", "RETRO0002": "$4.00"}
#: Five runs whose median, $8.00, holds a $6.40 run within bounds.
CHEAP_ROWS = {f"RETRO000{n}": "$8.00" for n in range(1, 6)}
COST_BULLET = "- the review rounds re-read the whole diff on every turn\n"

RETRO_TEXT = (
    "# RETRO-0007: cost\n\n> **Date:** 2026-10-20\n> **Batch:** US0101, US0102, US0103\n\n"
    "## Delivered\n\n- US0101, US0102 and US0103 shipped\n\n"
    "## What went well\n\n- the meter read every transcript\n\n"
    "## What was hard / what stalled\n\n- the review rounds ran long\n\n"
    "## Lessons\n\n- a fresh context per review is cheaper\n\n"
    "## Actions raised\n\n| Finding | Disposition |\n| --- | --- |\n"
    "| nothing of note | declined: nothing to raise |\n")


def _out(fn, *args, **kw) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = fn(*args, **kw)
    return rc, buf.getvalue()


@contextlib.contextmanager
def _chain_green(mod, real=("retro-validate",)):
    """Every close-chain step but `real` stubbed green, and the report holds cleared."""
    with contextlib.ExitStack() as stack:
        stack.enter_context(unittest.mock.patch.object(mod, "_report_holds", lambda *a, **k: []))
        for name in mod._CLOSE_CHAIN:
            if name not in real:
                stack.enter_context(unittest.mock.patch.object(
                    mod, "_close_" + name.replace("-", "_"),
                    lambda *a, _n=name, **k: (True, f"{_n} ok", "")))
        yield


class _Case(unittest.TestCase):
    """A tree per call: three Review stories whose gates clear, a retro over them, VELOCITY.md,
    and an open run whose meter reads fixture transcripts. US0101 spans its own work, the
    orchestrator spends between the units, US0102's span is left open for the close to settle,
    and US0103 never enters In Progress."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.rs = meter._live("lib.run_state")
        self.sprint, self.retro = meter._live("sprint"), meter._live("retro")
        self.prices = meter._live("lib.prices")
        usd.ReportUsdTests.table(self, dt.date.today())   # the typed table prices the run
        self.n = 0

    def signed(self, root: Path, rows: dict) -> None:
        """One signed page per row, oldest first, each stating its figure as its Dollars per
        point. The row named for the retro is the run's own earlier page, under its run id."""
        d = root / "sdlc-studio" / "reports"
        d.mkdir(parents=True, exist_ok=True)
        for n, (name, figure) in enumerate(rows.items(), 1):
            run = self.rs.read(root)["run_id"] if name == RETRO else name
            cell = lambda m, v: {"est_measure": {"key": "est_measure", "value": m, "source": "x"},
                                 "est_actual": {"key": "est_actual", "value": v, "source": "x"},
                                 "est_basis": {"key": "est_basis", "value": "", "source": "x"}}
            # filed on the current cost basis, so the dollars baseline counts the page
            marks = dict(meter._live("sprint_report").COST_BASIS_MARKS)
            page = {"schema": "x", "report_id": f"RPT{n + 8000:04d}", "run_id": run, **marks,
                    "generated_at": f"2020-01-0{n}T10:00:00Z",
                    "sections": [{"key": "estimates", "title": "Estimates", "figures": {},
                                  "rows": [cell("Dollar cost", "$99.00"),
                                           cell("Dollars per point", figure)],
                                  "not_measured": None}],
                    "signature": {"principal": "Operator <op@example.com>",
                                  "signed_at": f"2020-01-0{n}T12:00:00Z", "fingerprint": "f"}}
            (d / f"RPT{n + 8000:04d}.json").write_text(json.dumps(page), encoding="utf-8")

    def tree(self, rows: dict, *, orchestrate: bool = True, cost: str = "",
             config: str = "") -> Path:
        self.n += 1
        root = self.tmp / f"t{self.n}" / "repo"
        tx = meter._Transcripts(self.tmp / f"t{self.n}" / "transcripts")
        env = unittest.mock.patch.dict(os.environ, {self.rs.TRANSCRIPTS_ENV: str(tx.dir)})
        env.start()
        self.addCleanup(env.stop)
        stories, local = root / "sdlc-studio" / "stories", root / "sdlc-studio" / ".local"
        stories.mkdir(parents=True)
        local.mkdir(parents=True)
        report = {"stories": {}}
        for uid, pts in UNITS.items():
            (stories / f"{uid}-a.md").write_text(
                f"# {uid}: a\n\n> **Status:** Review\n> **Points:** {pts}\n> **Affects:** src/widget.py\n> **Epic:** EP0001\n\n"
                "## Acceptance Criteria\n\n### AC1: it behaves\n\n- **Verify:** shell true\n",
                encoding="utf-8")
            report["stories"][f"{uid}-a"] = {"failed": 0, "stale": 0, "failures": [],
                                             "ac_count": 1,
                                             "verified_at": "2099-01-01T00:00:00Z"}
        (local / "verify-report.json").write_text(json.dumps(report), encoding="utf-8")
        reviews = root / "sdlc-studio" / "reviews"
        reviews.mkdir(parents=True)
        (reviews / "sprint-review-record.md").write_text(
            "# Sprint-level Reviews\n\n| Base | Reviewer | Author | Verdict | Date | Units | "
            "Findings |\n| --- | --- | --- | --- | --- | --- | --- |\n| - | qa-seat | Claude Opus 5 "
            f"| APPROVE | 2026-09-20 | {' '.join(UNITS)} | none blocking |\n", encoding="utf-8")
        retros = root / "sdlc-studio" / "retros"
        retros.mkdir(parents=True)
        (retros / f"{RETRO}-cost.md").write_text(RETRO_TEXT + cost, encoding="utf-8")
        (retros / "_index.md").write_text(
            "# Retro Registry\n\n| ID | Title | Date |\n| --- | --- | --- |\n"
            f"| [RETRO-0007]({RETRO}-cost.md) | cost | 2026-10-20 |\n", encoding="utf-8")
        (retros / "VELOCITY.md").write_text("# Velocity history\n\n" + HEADER, encoding="utf-8")
        if config:
            (root / "sdlc-studio" / ".config.yaml").write_text(config, encoding="utf-8")
        tx.main_says("msg_before", meter.MAIN_1)
        self.rs.open_run(root, batch=list(UNITS), goal="done")
        self.rs.update(root, sprint_goal="the run costs what its work costs")
        self.rs.record_unit_actual(root, "US0101", "In Progress", False)
        tx.main_says("msg_us0101", WORK)
        self.rs.record_unit_actual(root, "US0101", "Review", True)
        if orchestrate:
            tx.main_says("msg_orchestrate", ORCHESTRATE)
        self.rs.record_unit_actual(root, "US0102", "In Progress", False)
        tx.agent_says("b1", "msg_us0102", WORK)
        self.signed(root, rows)
        return root

    def close(self, root: Path, real=("retro-validate",)) -> tuple[int, str]:
        with _chain_green(self.sprint, real):
            return _out(self.sprint.main, ["close", "--retro", RETRO, "--goal-verdict",
                                           "achieved", "--note", "the batch shipped",
                                           "--root", str(root)])

    def issues(self, root: Path, source: str = "cost") -> list[dict]:
        return [g for g in self.rs.read(root).get(self.rs.CLOSE_KNOWN_ISSUES) or []
                if g.get("source") == source]

    def validate(self, root: Path) -> tuple[int, str]:
        return _out(self.retro.main, ["--root", str(root), "validate", "--id", RETRO])

    def set_cost(self, root: Path, cost: str) -> None:
        (root / "sdlc-studio" / "retros" / f"{RETRO}-cost.md").write_text(
            RETRO_TEXT + cost, encoding="utf-8")


class CloseCostRegressionTests(_Case):
    def test_a_run_over_one_and_a_half_times_the_median_is_a_known_issue(self) -> None:
        """AC1. MUTANTS: the close refusing over the issue; the counted tokens compared in place
        of the dollars ($6.40 a point); the mean of the five ($5.44) for their median; the run's
        own signed page in its own baseline (median $4.40, ratio 1.45);
        a unit with no span given a figure or dropped; the remainder left out."""
        root = self.tree(AC1_ROWS, cost="\n## Cost\n\n" + COST_BULLET)
        rc, out = self.close(root)
        self.assertEqual(0, rc, out)
        cost = self.issues(root)
        self.assertEqual(1, len(cost), out)
        issue = cost[0]
        self.assertEqual(RETRO, issue["retro"])
        self.assertEqual(6.4, issue["per_point"])
        self.assertEqual(4.0, issue["baseline"])
        self.assertEqual(1.6, issue["ratio"])
        self.assertEqual(["RETRO0001", "RETRO0002", "RETRO0003", "RETRO0004", "RETRO0005"],
                         issue["retros"])
        self.assertEqual({"US0101": 3_000_000, "US0102": 3_000_000, "US0103": None},
                         issue["units"])
        self.assertEqual(400_000, issue["remainder"])
        detail = issue["detail"]
        for text in ("$6.40", "$4.00", "1.60 x", "RETRO0001, RETRO0002, RETRO0003, "
                     "RETRO0004, RETRO0005", "US0101 3,000,000", "US0102 3,000,000",
                     "US0103 NOT MEASURED", "unattributed remainder 400,000"):
            self.assertIn(text, detail)
        # Filed as any other known issue is: the report's known-issues section carries it.
        report = self.rs.read(root).get("report")
        self.assertTrue(report, out)
        page = json.loads((root / "sdlc-studio" / "reports" / f"{report}.json").read_text())
        rows = next(s for s in page["sections"] if s["key"] == "known_issues")["rows"]
        self.assertIn(detail, [r["issue_detail"]["value"] for r in rows
                               if r["issue_id"]["value"] == "cost"])
        self.assertIn("sign it with: sprint.py sign", out)

    def test_the_boundary_and_an_absent_cell_record_no_issue(self) -> None:
        """AC2. MUTANTS: `>=` for `>` (the run is exactly 1.5 x: 6,000,000 over 4 points against
        $4.00); a NOT MEASURED page read as $0 (it displaces RETRO0001 and the median falls to
        $3.80, so the run reads 1.58 x)."""
        root = self.tree(AC2_ROWS, orchestrate=False)
        rc, out = self.close(root)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self.issues(root), out)
        self.assertIn("$6.00 per gate-cleared point ($24.00 over 4 point(s), price-table dollars, complete)", out)
        self.assertIn("1.50 x the baseline $4.00 per point, the median of the price-table dollars per point "
                      "of the 5 most recent earlier signed run(s) whose pages state one "
                      "on the current cost basis (RETRO0001, RETRO0002, RETRO0003, RETRO0004, "
                      "RETRO0005); complete: no counted page marks its figure a lower bound: "
                      "within 1.5 x", out)


class RetroCostCauseTests(_Case):
    def test_the_retro_must_name_the_cause_of_a_flagged_run(self) -> None:
        """AC3. MUTANTS: the section demanded of every retro (the in-bounds run's retro, the
        same text, is refused); a `{{placeholder}}` bullet accepted; the demand read from the
        retro's text rather than the run's recorded issue (two runs, one retro text, two
        verdicts)."""
        root = self.tree(AC1_ROWS)
        rc, out = self.close(root)
        self.assertEqual(0, rc, out)
        self.assertEqual(1, len(self.issues(root)), out)
        # The close's own validate step read this close's issue, not a stale record.
        self.assertTrue(any("'## Cost'" in g["detail"] for g in self.issues(root, "retro-validate")),
                        out)
        rc, said = self.validate(root)
        self.assertEqual(1, rc, said)
        self.assertIn("'## Cost' must name the cause", said)
        self.set_cost(root, "\n## Cost\n\n- {{the cause}}\n")
        rc, said = self.validate(root)
        self.assertEqual(1, rc, said)
        self.assertIn("'## Cost' must name the cause", said)
        self.set_cost(root, "\n## Cost\n\n" + COST_BULLET)
        rc, said = self.validate(root)
        self.assertEqual(0, rc, said)

        within = self.tree(CHEAP_ROWS)
        rc, out = self.close(within)
        self.assertEqual(0, rc, out)
        self.assertEqual([], self.issues(within), out)
        rc, said = self.validate(within)
        self.assertEqual(0, rc, said)
        self.assertNotIn("## Cost", said)


class PlanBudgetTests(_Case):
    def plan(self, root: Path) -> tuple[int, str]:
        for n in (1, 2):
            (root / "src").mkdir(exist_ok=True)
            (root / "src" / f"bg{n}.py").write_text("", encoding="utf-8")
            bugs = root / "sdlc-studio" / "bugs"
            bugs.mkdir(parents=True, exist_ok=True)
            (bugs / f"BG000{n}-x.md").write_text(
                f"# BG000{n}: b\n\n> **Status:** Open\n> **Severity:** Medium\n"
                f"> **Affects:** src/bg{n}.py\n> **Points:** 2\n\n## Acceptance Criteria\n\n"
                "### AC1: it behaves\n\n- **Verify:** shell true\n", encoding="utf-8")
        with unittest.mock.patch.object(sys, "stdin", io.StringIO("")):
            return _out(self.sprint.main, ["plan", "--bugs", "Open", "--no-fetch",
                                           "--sprint-goal", "every open bug is fixed",
                                           "--root", str(root)])

    def test_the_plan_prints_the_budget_and_its_basis(self) -> None:
        """AC4. MUTANTS: the budget priced from the forecast's tokens-per-point rate (a different
        basis), or stated in weighted tokens; a budget printed with no M or no rows beside it; the
        configured baseline used without being named."""
        root = self.tree(AC2_ROWS)
        rc, out = self.plan(root)
        self.assertEqual(0, rc, out)
        lines = out.splitlines()
        at = next(i for i, ln in enumerate(lines) if "cost budget:" in ln)
        self.assertLess(next(i for i, ln in enumerate(lines) if "token forecast:" in ln), at)
        self.assertEqual("  cost budget: $24.00 = 4 point(s) x 1.5 x $4.00 per point", lines[at])
        self.assertIn("the median of the price-table dollars per point of the 5 most recent earlier signed "
                      "run(s) whose pages state one on the current cost basis (RETRO0001, RETRO0002, RETRO0003, "
                      "RETRO0004, RETRO0005)", lines[at + 1])

        few = self.tree(TWO_ROWS)
        rc, out = self.plan(few)
        self.assertEqual(0, rc, out)
        self.assertIn("cost budget: UNMEASURED - 2 earlier signed run(s) state a Dollars per "
                      "point on the current cost basis, and 3 are needed for a median", out)


class CloseCostBaselineTests(_Case):
    def test_fewer_than_three_runs_are_unmeasured_whatever_is_configured(self) -> None:
        """AC5 (and BG2074: no configured key is left to stand in). MUTANTS: the configured token baseline standing in below three runs (the project's
        1,000,000 would flag a $6.40 run); a median over two pages; UNMEASURED left unexplained;
        a configured `off` changing the line."""
        why = ("$6.40 per gate-cleared point ($25.60 over 4 point(s), price-table dollars, complete); against its baseline "
               "UNMEASURED - 2 earlier signed run(s) state a Dollars per point on the current cost basis, and 3 are "
               "needed for a median, so no cost issue is recorded")
        for cfg in ("", "cost:\n  baseline_per_point: 1000000\n",
                    "cost:\n  baseline_per_point: off\n"):
            root = self.tree(TWO_ROWS, cost="\n## Cost\n\n" + COST_BULLET, config=cfg)
            rc, out = self.close(root)
            self.assertEqual(0, rc, out)
            self.assertEqual([], self.issues(root), out)
            self.assertIn(why, out)


class CostBaselineSeedTests(_Case):
    def test_a_seeded_run_joins_the_median_and_velocity_is_untouched(self) -> None:
        """AC6. MUTANTS: a VELOCITY row rewritten; the window priced by a second loop summing
        records (each message is three records here, so it triples) rather than the meter's
        once-per-message read; a record outside the window counted; an empty window written as
        0; baseline rows left out of the median (two VELOCITY rows alone use the configured
        baseline)."""
        root = self.tree({})
        for n in (1, 2):   # the token rows the seed joins, as VELOCITY.md holds them
            with (root / "sdlc-studio" / "retros" / "VELOCITY.md").open("a") as f:
                f.write(f"| RETRO000{n} | 2026-10-0{n} | 2 | 0 | 0 | 10 | 4,000,000 | "
                        f"{meter.MODEL} | {SOURCE} | 1,000,000 |\n")
        self.signed(root, TWO_ROWS)
        tx = meter._Transcripts(self.tmp / "past")
        os.environ[self.rs.TRANSCRIPTS_ENV] = str(tx.dir)
        t0 = meter.T0
        tx.main_says("past_before", meter.MAIN_1, at=t0)
        tx.main_says("past_in", meter.MAIN_2, at=t0 + timedelta(hours=2))
        tx.agent_says("p1", "past_agent", meter.AGENT_A, at=t0 + timedelta(hours=3))
        tx.main_says("past_after", WORK, at=t0 + timedelta(hours=9))
        (root / "sdlc-studio" / "stories" / "US0201-p.md").write_text(
            "# US0201: p\n\n> **Status:** Done\n> **Points:** 5\n", encoding="utf-8")
        (root / "sdlc-studio" / "retros" / "RETRO0003-past.md").write_text(
            "# RETRO-0003: past\n\n> **Batch:** US0201\n", encoding="utf-8")
        velocity = (root / "sdlc-studio" / "retros" / "VELOCITY.md").read_bytes()
        baseline = root / "sdlc-studio" / "retros" / "COST-BASELINE.md"

        def add(since, until) -> tuple[int, str]:
            return _out(self.retro.main, ["--root", str(root), "cost-baseline", "add",
                                          "--retro", "RETRO0003", "--since", meter._iso(since),
                                          "--until", meter._iso(until)])

        rc, said = add(t0 + timedelta(hours=4), t0 + timedelta(hours=8))
        self.assertEqual(1, rc, said)
        self.assertIn("no transcript record", said)
        self.assertFalse(baseline.exists(), "an empty window was written")

        rc, said = add(t0 + timedelta(hours=1), t0 + timedelta(hours=4))
        self.assertEqual(0, rc, said)
        priced = meter._priced(meter._sum(meter.MAIN_2, meter.AGENT_A))
        rows = [ln for ln in baseline.read_text(encoding="utf-8").splitlines()
                if ln.startswith("| RETRO0003 |")]
        self.assertEqual(1, len(rows), baseline.read_text(encoding="utf-8"))
        cells = [c.strip() for c in rows[0].strip("|").split("|")]
        self.assertEqual(["RETRO0003", "2026-10-02T10:00:00Z to 2026-10-02T13:00:00Z", "5",
                          f"{priced:,}", f"{round(priced / 5):,}",
                          "input 1, output 5, cache write 5m 1.25, cache write 1h 2.0, "
                          "cache read 0.1"], cells[:6])
        self.assertEqual(velocity, (root / "sdlc-studio" / "retros" / "VELOCITY.md").read_bytes())

        rc, said = add(t0 + timedelta(hours=1), t0 + timedelta(hours=4))
        self.assertEqual(1, rc, said)
        self.assertEqual(1, baseline.read_text(encoding="utf-8").count("| RETRO0003 |"))

        # The seed joins the token baseline the retro tool owns; the plan's dollars baseline
        # reads signed pages alone, so the two signed runs stay too few and it says so.
        self.assertEqual(["RETRO0001", "RETRO0002", "RETRO0003"],
                         [r["id"] for r in self.retro.priced_runs(root)])
        rc, out = PlanBudgetTests.plan(self, root)
        self.assertEqual(0, rc, out)
        self.assertIn("cost budget: UNMEASURED - 2 earlier signed run(s) state a Dollars per "
                      "point on the current cost basis, and 3 are needed for a median", out)


class CostIssueHandOverTests(_Case):
    def test_a_named_cause_stops_neither_sign_nor_boundary(self) -> None:
        """The close hands the issue over and the run is signed. MUTANTS: `boundary` halting on
        every close known issue (the answered run stops); the filter waving through a cost issue
        whose retro names no cause (the run whose retro lost its cause rolls on); `sign` refusing
        a known issue."""
        named = self.tree(AC1_ROWS, cost="\n## Cost\n\n" + COST_BULLET)
        rc, out = self.close(named)
        self.assertEqual(0, rc, out)
        # beside it, a gap for each measured unit no priced return covers (BG1330)
        self.assertEqual(["cost", "unpriced", "unpriced"], [g["source"] for g in
                                    self.rs.read(named).get(self.rs.CLOSE_KNOWN_ISSUES)])
        rc, said = _out(self.sprint.main, ["sign", "--principal", "Darren Benson", "--author",
                                           "Claude Opus 5", "--root", str(named)])
        self.assertEqual(0, rc, said)
        self.assertTrue(self.rs.read(named).get("signature"), said)

        # Both runs close with the cause named, so the cost issue is their only known issue;
        # the second retro then loses its `## Cost` section before the boundary reads it.
        for stops in (False, True):
            root = self.tree(AC1_ROWS, cost="\n## Cost\n\n" + COST_BULLET)
            rc, out = self.close(root)
            self.assertEqual(0, rc, out)
            self.assertEqual(["cost", "unpriced", "unpriced"], [g["source"] for g in
                                        self.rs.read(root).get(self.rs.CLOSE_KNOWN_ISSUES)])
            if stops:
                self.set_cost(root, "")
            self.rs.update(root, cycle={"index": 1, "remaining": 1}, policy={
                "cycles": 2, "sprint_goal": "the run costs what its work costs", "goal": "done",
                "order": "priority", "capacity": {"minutes": 240, "units": 8},
                "queries": [{"kind": "bug", "status": "Open"}], "epics": None,
                "stop_conditions": list(self.sprint.STOP_CAUSES), "skip_personas": False,
                "recorded_at": "2026-10-20T00:00:00Z"})
            with unittest.mock.patch.object(self.sprint, "_boundary_close_down",
                                            lambda *a, **k: (0, "")):
                rc, said = _out(self.sprint.main, ["boundary", "--retro", RETRO, "--no-fetch",
                                                   "--root", str(root)])
            self.assertEqual(stops, "known issue(s)" in said, said)
            self.assertEqual(not stops, "cycle 1 closed and archived" in said, said)


class DollarDocsTests(_Case):
    """BG2074: what US1397 left behind. The criteria, the config and the docs state the baseline
    the close reads, in dollars, and `run_dollars` prices a lane run."""

    ROOT = Path(__file__).resolve().parents[2]

    def test_us1095_criteria_state_dollars(self) -> None:
        """AC2. MUTANTS: AC1, AC2 or AC4 restated in priced tokens or a VELOCITY priced cell; AC4
        naming a configured baseline; a criterion that states no dollars."""
        import re  # noqa: PLC0415
        text = next((self.ROOT.parents[2] / "sdlc-studio" / "stories").glob("US1095-*.md")
                    ).read_text(encoding="utf-8")
        for n in (1, 2, 4):
            ac = re.search(rf"^- \*\*AC{n}:\*\*(.*)$", text, re.MULTILINE).group(1)
            with self.subTest(ac=n):
                self.assertRegex(ac, r"Dollars per point|dollars")
                for stale in ("priced-per-point", "priced tokens", "configured baseline",
                              "priced cell", "priced runs"):
                    self.assertNotIn(stale, ac)

    def test_no_us1095_criterion_names_the_removed_key(self) -> None:
        """AC1. MUTANTS: any US1095 criterion or note naming `cost.baseline_per_point`, or AC5
        naming a configured baseline as the close's basis."""
        text = next((self.ROOT.parents[2] / "sdlc-studio" / "stories").glob("US1095-*.md")
                    ).read_text(encoding="utf-8")
        self.assertNotIn("baseline_per_point", text)
        import re  # noqa: PLC0415
        ac5 = re.search(r"^- \*\*AC5:\*\*(.*)$", text, re.MULTILINE).group(1)
        self.assertIn("dollar_cost_baseline", ac5)
        self.assertNotIn("configured baseline as", ac5)

    def test_the_docs_and_config_state_the_dollar_baseline(self) -> None:
        """AC1 and AC3. MUTANTS: `cost.baseline_per_point` back in the defaults or the reference;
        the reference silent on the dollar baseline; `retro.cost_baseline` or its key back."""
        key = "baseline_per_point"
        for rel in ("reference-config.md", "templates/config-defaults.yaml"):
            self.assertNotIn(key, (self.ROOT / rel).read_text(encoding="utf-8"), rel)
        config = (self.ROOT / "reference-config.md").read_text(encoding="utf-8")
        self.assertIn("`sprint_report.dollar_cost_baseline`", config)
        self.assertIn("UNMEASURED", config)
        for name in ("cost_baseline", "_configured_baseline", "COST_BASELINE_KEY"):
            self.assertFalse(hasattr(self.retro, name), name)
        self.assertTrue(callable(self.retro.priced_runs))   # the live history reader stays
        sprint_report = meter._live("sprint_report")
        self.assertTrue(callable(sprint_report.dollar_cost_baseline))

    def test_run_dollars_folds_in_delegated_lane_runs(self) -> None:
        """AC4. MUTANTS: the delegated branch dropped from `run_dollars`; a lane run priced from
        its token count at a guessed rate; a lane run folded in only without a main-thread
        split. The control: the same run with no lane run prices the meter alone."""
        sr = meter._live("sprint_report")
        lanes = meter._live("lib.lanes")
        root = self.tmp / "dollars" / "repo"
        root.mkdir(parents=True)
        parts = meter._parts(WORK)
        model = usd.OPUS
        run = {"by_model": {model: dict(parts)}, "tokens": 1_000, "includes_subagents": True}
        lane = {"agent": "lane-run", "unit": "US0102", "tokens": 500,
                "provenance": lanes.HARNESS_OUTPUT, self.rs.BY_MODEL: {model: dict(parts)}}
        alone = sr.run_dollars(root, {self.rs.DELEGATED: []}, run, today=dt.date.today())
        both = sr.run_dollars(root, {self.rs.DELEGATED: [lane]}, run, today=dt.date.today())
        each = usd._dollars(model, parts)
        self.assertAlmostEqual(each, alone["usd"])
        self.assertAlmostEqual(2 * each, both["usd"], msg=both)


if __name__ == "__main__":
    unittest.main()
