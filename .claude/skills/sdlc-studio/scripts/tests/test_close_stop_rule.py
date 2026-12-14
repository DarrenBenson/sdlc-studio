"""A run's close hands its Low follow-ups to the backlog and plans only Medium and higher next.

The signed report's Known issues handed over section names where each row goes: the next run
takes every row above Low, a close gap and a carried unit included, and a Low finding waits in
the backlog for the next planned sweep. `sprint plan --worklist RPT<n>` plans the next run's
items and names the Low ones it left; `--include-low` takes them too. The release bar is not
moved: an open Low still ships, an open Medium still does not.

Every test builds a throwaway project and reads nothing of this repository's corpus.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

_SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_SCRIPTS))
import sprint_report  # noqa: E402

_REPO = Path(__file__).resolve().parents[5]
_KNOWN_ISSUES = _REPO / "tools" / "known_issues.py"


def _w(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def _bug(root: Path, bid: str, severity: str, status: str = "Open") -> None:
    _w(root, f"src/{bid.lower()}.py", "x = 1\n")
    _w(root, f"sdlc-studio/bugs/{bid}-x.md",
       f"# {bid}: the {severity.lower()} one\n\n> **Status:** {status}\n"
       f"> **Severity:** {severity}\n> **Points:** 1\n> **Affects:** src/{bid.lower()}.py\n\n"
       f"## Acceptance Criteria\n\n### AC1: it works\n\n- **Verify:** shell true\n")


def _report(root: Path, rid: str, issue_ids: list[str]) -> None:
    """A signed report's JSON of record, holding only what the plan reads."""
    rows = [{"issue_id": {"key": "issue_id", "value": i, "source": "fixture"},
             "issue_priority": {"key": "issue_priority", "value": "Medium", "source": "fixture"},
             "issue_detail": {"key": "issue_detail", "value": "d", "source": "fixture"}}
            for i in issue_ids]
    _w(root, f"sdlc-studio/reports/{rid}.json", json.dumps(
        {"schema": 1, "report_id": rid, "run_id": "RUN-A",
         "signature": {"principal": "the operator", "signed_at": "2026-10-01T00:00:00Z",
                       "report": rid, "fingerprint": "f"},
         "sections": [{"key": "known_issues", "title": "Known issues handed over",
                       "figures": {}, "rows": rows}]}))


def _plan(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", str(_SCRIPTS / "sprint.py"), "plan", *args, "--no-fetch",
         "--skip-personas", "--root", str(root)],
        cwd=root, env=gitutil.git_env(), capture_output=True, text=True, timeout=300)


def _ids(rows: list[dict]) -> list[str]:
    return [r["issue_id"]["value"] if isinstance(r["issue_id"], dict) else r["issue_id"]
            for r in rows]


class HandoverSplitTests(unittest.TestCase):
    """AC1."""

    def _section(self, root: Path, handover_rule: bool) -> dict:
        found = ["BG0001", "BG0002", "BG0003", "BG0004"]
        ledger = [{"id": "US0009", "rel": "sdlc-studio/stories", "dropped": False,
                   "delivered": False, "added": False}]
        # The window reader is replaced: which findings fall in the run is not this unit's rule.
        # The module is pinned for the call so a copy another test left cannot hide the wrap.
        with mock.patch.dict(sys.modules, {"sprint_report": sprint_report}), \
                mock.patch.object(sprint_report, "_open_findings",
                                  return_value=(list(found), list(found))):
            return sprint_report._known_issues_section(
                root, {"run_id": "RUN-A", "batch": []}, "state.json", ledger,
                "2026-10-01T00:00:00Z", "2026-10-02T00:00:00Z", handover_rule=handover_rule)

    def test_the_report_separates_next_run_items_from_low_backlog_items(self) -> None:
        """MUTANTS: (1) `is_low` never true - the Low rows are handed to the next run; (2) the
        Low rows kept in rank order before the carried unit - the next run's list is split;
        (3) every row named `next run` - the backlog list is empty; (4) the page context reads
        no `issue_handover` - both Low rows are drawn under the next run's heading; (5) the rule
        applied to a page filed without it - its rows move and the signed page reads changed."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for bid, sev in (("BG0001", "Low"), ("BG0002", "Medium"), ("BG0003", "High"),
                             ("BG0004", "Low")):
                _bug(root, bid, sev)
            sec = self._section(root, handover_rule=True)
            rows = sec["rows"]
            self.assertEqual(["BG0003", "BG0002", "US0009", "BG0001", "BG0004"], _ids(rows))
            where = {r["issue_id"]["value"]: r["issue_handover"]["value"] for r in rows}
            self.assertEqual({"BG0003": "next run", "BG0002": "next run", "US0009": "next run",
                              "BG0001": "backlog, next planned sweep",
                              "BG0004": "backlog, next planned sweep"}, where)
            # Each row keeps its severity beside where it goes.
            self.assertEqual(["High", "Medium", "carried unit", "Low", "Low"],
                             [r["issue_priority"]["value"] for r in rows])
            self.assertIn("3 handed to the next run, 2 Low left in the backlog for the next "
                          "planned sweep", sec["figures"]["findings_scan"]["value"])

            _scope, lists, flags = sprint_report.render_context({"sections": [sec]})
            self.assertEqual(["BG0003", "BG0002", "US0009"], _ids(lists["issues_next_run"]))
            self.assertEqual(["BG0001", "BG0004"], _ids(lists["issues_backlog"]))
            self.assertEqual(["Low", "Low"],
                             [r["issue_priority"] for r in lists["issues_backlog"]])
            self.assertTrue(flags["known_issues_next_run_rows"])
            self.assertTrue(flags["known_issues_backlog_rows"])

            # A page filed before the rule re-derives with its rows and order as signed.
            old = self._section(root, handover_rule=False)
            self.assertEqual(["BG0003", "BG0002", "BG0001", "BG0004", "US0009"],
                             _ids(old["rows"]))
            self.assertFalse(any("issue_handover" in r for r in old["rows"]))
            self.assertNotIn("backlog", old["figures"]["findings_scan"]["value"])
            _scope, lists, flags = sprint_report.render_context({"sections": [old]})
            self.assertEqual(5, len(lists["issues_next_run"]))
            self.assertFalse(flags["known_issues_backlog_rows"])

    def test_a_new_page_carries_the_rule_mark_and_its_rederivation_keeps_it(self) -> None:
        """MUTANT: drop the mark from the envelope, or its read on re-derivation - a signed page
        under the rule re-derives without it, so its rows lose `issue_handover`."""
        self.assertEqual("handover_split", sprint_report.HANDOVER_RULE)
        source = (_SCRIPTS / "sprint_report.py").read_text(encoding="utf-8")
        self.assertIn("**({HANDOVER_RULE: HANDOVER_LOW_TO_BACKLOG} if handover_rule else {})",
                      source)
        self.assertIn("handover_rule=basis.get(HANDOVER_RULE) == HANDOVER_LOW_TO_BACKLOG",
                      source)


def _slice(name: str, start: str, stop: str) -> str:
    """The Known issues part of a shipped page template, so it renders without the figures the
    rest of the page names."""
    text = sprint_report.template_path(name).read_text(encoding="utf-8")
    head = text.index(start)
    return text[head:text.index(stop, head + len(start))]


class HandoverPageTests(unittest.TestCase):
    """AC1 on the drawn page: both templates list each handover under its own heading."""

    NEXT, LOW = "For the next run", "Low, left in the backlog for the next planned sweep"

    def _pages(self, handover_rule: bool) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for bid, sev in (("BG0001", "Low"), ("BG0002", "Medium")):
                _bug(root, bid, sev)
            sec = HandoverSplitTests._section(self, root, handover_rule)  # type: ignore[arg-type]
        report = {"sections": [sec],
                  **({sprint_report.HANDOVER_RULE: sprint_report.HANDOVER_LOW_TO_BACKLOG}
                     if handover_rule else {})}
        md = _slice(sprint_report.MD_TEMPLATE, "## Known issues handed over", "\n## ")
        html = _slice("reports/sprint-report.html", "<h2>Known issues handed over</h2>",
                      "</section>")
        return [sprint_report._render(report, md, None, markdown=True),
                sprint_report._render(report, html, None)]

    def test_both_templates_draw_the_next_run_and_the_low_backlog_under_their_own_headings(
            self) -> None:
        """MUTANTS: (1) the page flag never set - one table, no heading; (2) the template's
        backlog block repeats the next run's list - BG0001 is drawn under the next run;
        (3) the old-page table drawn under the rule too - every row is drawn twice."""
        for page in self._pages(handover_rule=True):
            nxt, low = page.index(self.NEXT), page.index(self.LOW)
            self.assertLess(nxt, low, page)
            self.assertIn("BG0002", page[nxt:low], page)
            self.assertNotIn("BG0001", page[nxt:low], page)
            self.assertIn("BG0001", page[low:], page)
            self.assertNotIn("BG0002", page[low:], page)
            self.assertEqual(1, page.count("BG0001"), page)
            self.assertIn("Low", page[low:], page)

    def test_a_page_filed_before_the_rule_keeps_its_one_table(self) -> None:
        """MUTANT: the split drawn whatever the page's mark - a signed page gains headings."""
        for page in self._pages(handover_rule=False):
            self.assertNotIn(self.NEXT, page, page)
            self.assertNotIn(self.LOW, page, page)
            self.assertEqual(1, page.count("BG0001"), page)
            self.assertEqual(1, page.count("BG0002"), page)


class WorklistStopRuleTests(unittest.TestCase):
    """AC2 and AC3."""

    def test_the_default_plan_leaves_low_items_and_include_low_takes_them(self) -> None:
        """MUTANTS: (1) drop the Low filter - BG0001 is in the default batch; (2) ignore
        `--include-low` - BG0001 is not planned with it; (3) drop the line naming what was left
        - the operator is not told BG0001 waits; (4) drop the only-Low refusal - an empty batch
        is planned, or the Low item is; (5) the notice reads no severity - it offers the Low
        item as next-run work."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _bug(root, "BG0001", "Low")
            _bug(root, "BG0002", "Medium")
            _report(root, "RPT0001", ["BG0001", "BG0002"])

            plain = _plan(root, "--worklist", "RPT0001")
            self.assertEqual(0, plain.returncode, plain.stdout + plain.stderr)
            self.assertIn("batch: 1 unit(s)", plain.stdout, plain.stdout)
            self.assertIn("BG0002", plain.stdout)
            self.assertNotIn("BG0001", plain.stdout, "a Low item was in the default batch")
            self.assertIn("left 1 Low item(s) wait for the next planned sweep: BG0001",
                          plain.stderr, plain.stderr)

            notice = _plan(root, "--bugs", "Open")
            line = next((ln for ln in notice.stderr.splitlines() if "RPT0001" in ln), "")
            self.assertIn("handed over 1 open item(s): BG0002 - plan them with", line, line)
            self.assertIn("1 Low item(s) wait for the next planned sweep: BG0001", line, line)

            every = _plan(root, "--worklist", "RPT0001", "--include-low")
            self.assertEqual(0, every.returncode, every.stdout + every.stderr)
            self.assertIn("batch: 2 unit(s)", every.stdout, every.stdout)
            for uid in ("BG0001", "BG0002"):
                self.assertIn(uid, every.stdout)

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _bug(root, "BG0001", "Low")
            _report(root, "RPT0001", ["BG0001"])
            only = _plan(root, "--worklist", "RPT0001")
            self.assertNotEqual(0, only.returncode, "a Low-only report was planned:\n"
                                + only.stdout)
            self.assertIn("it hands over nothing still open at Medium or higher - 1 Low "
                          "item(s) wait for the next planned sweep: BG0001", only.stderr)
            taken = _plan(root, "--worklist", "RPT0001", "--include-low")
            self.assertEqual(0, taken.returncode, taken.stdout + taken.stderr)
            self.assertIn("batch: 1 unit(s)", taken.stdout, taken.stdout)

    @unittest.skipUnless(_KNOWN_ISSUES.is_file(), "the release bar ships with the repository only")
    def test_the_release_bar_still_admits_low_and_refuses_medium(self) -> None:
        """AC3 pins the bar this story leaves alone. MUTANT: bar Low too - the Low-only corpus
        is refused."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _w(root, "docs/known-issues.md", "# Known issues\n\n## The bar v6.5 is held to\n")
            _bug(root, "BG0001", "Low")

            def bar() -> subprocess.CompletedProcess:
                return subprocess.run([sys.executable, "-B", str(_KNOWN_ISSUES), "bar",
                                       "--root", str(root)], env=gitutil.git_env(),
                                      capture_output=True, text=True, timeout=120)
            low = bar()
            self.assertEqual(0, low.returncode, low.stdout + low.stderr)
            _bug(root, "BG0002", "Medium")
            medium = bar()
            self.assertEqual(1, medium.returncode, medium.stdout + medium.stderr)
            self.assertIn("BG0002", medium.stdout + medium.stderr)


if __name__ == "__main__":
    unittest.main()
