"""US1449: `status.py dashboard` prints the Visual Dashboard from the pillars census."""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("status", SCRIPTS / "status.py")
assert _spec and _spec.loader
status = importlib.util.module_from_spec(_spec)
sys.modules["status"] = status
_spec.loader.exec_module(status)

SKILL = SCRIPTS.parent
SECTIONS = ["SDLC STATUS", "REQUIREMENTS", "CODE", "TESTS", "REVIEWS",
            "BUGS / BACKLOG", "NEXT STEPS"]


def _write(root: Path, rel: str, text: str) -> None:
    p = root / "sdlc-studio" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _tree(root: Path, run: bool = False) -> None:
    _write(root, "prd.md", "# PRD\n")
    _write(root, "trd.md", "# TRD\n")
    _write(root, "tsd.md", "# TSD\n")
    _write(root, "personas.md", "# Personas\n")
    for n, st in ((1, "Done"), (2, "Ready"), (3, "Draft")):
        _write(root, f"epics/EP{n:04d}-x.md", f"# E{n}\n\n> **Status:** {st}\n")
    for n, st in ((1, "Done"), (2, "Ready"), (3, "In Progress")):
        _write(root, f"stories/US{n:04d}-x.md", f"# S{n}\n\n> **Status:** {st}\n")
    _write(root, "test-specs/TS0001-x.md", "# T\n\n> **Status:** Ready\n")
    for n, st in ((1, "Open"), (2, "Open"), (3, "Fixed")):
        _write(root, f"bugs/BG{n:04d}-x.md", f"# B{n}\n\n> **Status:** {st}\n")
    _write(root, "reviews/RV0001-x.md", "# R\n")
    _write(root, "reviews/RV0002-x.md", "# R\n")
    _write(root, "reviews/LATEST.md", "# Latest\n")
    _write(root, ".local/verify-report.json", json.dumps(
        {"stories": {"US0001-x": {"failed": 1, "stale": 0, "manual": 0}}}))
    if run:
        _write(root, ".local/run-state.json", json.dumps(
            {"run_id": "RUN-TEST1", "outcome": "running", "goal": "plan",
             "sprint_goal": "Ship it", "batch": ["US0003"]}))


def _run(*argv: str) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = status.main(list(argv))
    return rc, buf.getvalue()


def _pillars(root: Path) -> dict:
    rc, out = _run("pillars", "--format", "json", "--root", str(root))
    assert rc == 0
    return json.loads(out)


class DashboardRenderTests(unittest.TestCase):
    def test_dashboard_prints_every_section_with_the_pillars_values(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            rc, out = _run("dashboard", "--root", d)
            data = _pillars(root)
        self.assertEqual(rc, 0)
        at = [out.index(s) for s in SECTIONS]
        self.assertEqual(at, sorted(at), "sections out of order")
        req, tests, bugs = data["requirements"], data["tests"], data["bugs"]
        reviews, bl = data["reviews"], data["backlogs"]
        expected = [
            f"Epics: {req['epics']['total']} ({req['epics_ready_pct']}% ready+)",
            f"Stories: {req['stories']['total']} ({req['stories_done_pct']}% done)",
            "PRD: yes", "Personas: yes", "TRD: yes", "TSD: yes",
            f"Test specs: {tests['test_specs']['total']}",
            f"Stories with unverified ACs: {tests['verification']['stories_with_unverified_acs']}",
            f"Bugs: open={bugs['by_status']['Open']} fixed={bugs['by_status']['Fixed']} "
            f"total={bugs['total']}",
            f"Review files: {reviews['review_files']}", "Latest: yes",
            f"Discovery backlog: {bl['discovery']['count']}",
            f"Delivery backlog: {bl['delivery']['count']}",
        ]
        for line in expected:
            self.assertIn(line, out)
        # pin the fixture so the comparison is not two zeros agreeing
        self.assertEqual((req["epics"]["total"], req["stories"]["total"], bugs["total"],
                          reviews["review_files"]), (3, 3, 3, 2))

    def test_dashboard_invents_no_figure_pillars_does_not_compute(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root, run=True)
            _, out = _run("dashboard", "--root", d)
            _, pillars_out = _run("pillars", "--root", d)
            note = _pillars(root)["code"]["note"]
        self.assertEqual(out.splitlines()[0], pillars_out.splitlines()[0])
        self.assertTrue(out.startswith("Run:          RUN-TEST1"))
        self.assertIn(note, out)
        for invented in ("Lint:", "TODO", "▓", "Passing", "coverage:  "):
            self.assertNotIn(invented, out)
        self.assertNotRegex(out, r"\d+% (?!ready\+|done)")

    def test_dashboard_on_an_empty_tree_prints_every_section(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            rc, out = _run("dashboard", "--root", d)
            _, hint = _run("hint", "--root", d, "--format", "json")
        self.assertEqual(rc, 0)
        for s in SECTIONS:
            self.assertIn(s, out)
        self.assertIn("PRD: no", out)
        self.assertIn("Epics: 0 (0% ready+)", out)
        self.assertIn(f"NEXT STEPS\n   {json.loads(hint)['next_command']} - ", out)
        self.assertNotIn("Traceback", out)

    def test_renderer_is_a_pure_function_of_census_and_hint(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            data = status.gather(root)
            hint = status.compute_hint(data, root)
        self.assertEqual(status.render_dashboard(data, hint, None),
                         status.render_dashboard(data, hint, None))
        self.assertIn("Run:          no run open", status.render_dashboard(data, hint, None))


class DashboardRoutingTests(unittest.TestCase):
    def test_status_help_routes_to_the_rendered_dashboard(self) -> None:
        text = (SKILL / "help" / "status.md").read_text(encoding="utf-8")
        self.assertIn("status.py\" dashboard", text)
        self.assertIn("relay the printed text as it stands", text)
        self.assertNotIn("Render the dashboard from that JSON", text)
        self.assertIn("dashboard", status.__doc__)
        helptext = io.StringIO()
        with contextlib.redirect_stdout(helptext), self.assertRaises(SystemExit):
            status.build_parser().parse_args(["--help"])
        self.assertRegex(helptext.getvalue(), r"\bdashboard\b")


class DashboardSuggestedStepTests(unittest.TestCase):
    """US1450: a suggested step names the skill command first, the script form second."""

    WHO = '"<the operator who signs>"'

    def test_signing_step_names_the_skill_command_before_the_script(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            _write(root, "reports/runs/RUN-WAIT0001.json", json.dumps(
                {"schema": 1, "run_id": "RUN-WAIT0001", "outcome": "running",
                 "report": "RPT0001"}))
            rc, out = _run("dashboard", "--root", str(root))
        self.assertEqual(0, rc)
        steps = out.split("NEXT STEPS\n", 1)[1]
        line = next(ln for ln in steps.splitlines() if "sprint sign" in ln)
        skill = f"/sdlc-studio sprint sign {self.WHO}"
        script = f"sprint.py sign {self.WHO}"
        self.assertTrue(line.strip().startswith(skill), line)
        self.assertGreater(line.index(script), line.index(skill))
        self.assertEqual(1, line.count("sprint.py sign"))
        # control: a tree with no run awaiting a signature prints no signing step
        with tempfile.TemporaryDirectory() as d:
            _tree(Path(d))
            _, none = _run("dashboard", "--root", d)
        self.assertNotIn("sprint sign", none)

    def test_suggested_step_agrees_with_hint_and_leads_with_the_skill_command(self) -> None:
        def suggested(root: Path) -> tuple[str, str]:
            _, out = _run("dashboard", "--root", str(root))
            _, hint = _run("hint", "--format", "json", "--root", str(root))
            line = next(ln for ln in out.splitlines() if ln.startswith("SUGGESTED:"))
            return line, json.loads(hint)["next_command"]

        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _write(root, "prd.md", "# PRD\n")
            _write(root, "trd.md", "# TRD\n")
            line, cmd = suggested(root)           # no TSD: a skill-only rung
            self.assertEqual("tsd", cmd)
            self.assertEqual("SUGGESTED: /sdlc-studio tsd", line)
            self.assertNotIn(".py", line)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            line, cmd = suggested(root)
            self.assertEqual(f"SUGGESTED: /sdlc-studio {cmd}", line)

    def test_hint_help_states_skill_form_first(self) -> None:
        text = (SKILL / "help" / "hint.md").read_text(encoding="utf-8")
        self.assertIn("A suggested step names the skill command first and the script form "
                      "second", text)
        for ln in text.splitlines():
            if ".py" in ln and "/sdlc-studio" in ln:
                self.assertLess(ln.index("/sdlc-studio"), ln.index(".py"), ln)
        self.assertIn("sprint sign", text)


class HelpPageTests(unittest.TestCase):
    """BG2064: help/status.md shows only what `status.py dashboard` prints."""

    @staticmethod
    def _page() -> str:
        return (SKILL / "help" / "status.md").read_text(encoding="utf-8")

    def _example(self) -> str:
        page = self._page()
        start = page.index("## Visual Dashboard")
        m = re.search(r"```text\n(.*?)```", page[start:], re.S)
        assert m
        return m.group(1)

    def test_help_example_matches_the_dashboard_sections(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            _, out = _run("dashboard", "--root", str(root))
        def heads(text: str) -> list[str]:
            return [ln.strip() for ln in text.splitlines()
                    if ln.strip() in SECTIONS]
        self.assertEqual(SECTIONS, heads(out))
        self.assertEqual(heads(out), heads(self._example()))

    def test_help_example_shows_no_lint_todo_or_coverage_figure(self) -> None:
        ex = self._example()
        self.assertNotRegex(ex, r"(?i)passing|todos?:|\d+%\s*$|▓|░|tests\)")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            _, out = _run("dashboard", "--root", str(root))
        code = re.search(r"CODE\n(.*?)\n\n", out, re.S)
        assert code
        self.assertIn(code.group(1).splitlines()[-1].strip(), ex)

    def test_help_code_table_lists_only_the_trd(self) -> None:
        page = self._page()
        start = page.index("### 💻 Code (TRD Status)")
        sec = page[start:page.index("### 🧪", start)]
        self.assertNotRegex(sec, r"\| (Lint|TODOs|Type check) \|")
        self.assertIn("| TRD |", sec)
        self.assertIn("run them live", sec.replace("\n", " "))

    def test_help_tables_name_only_lines_the_dashboard_prints(self) -> None:
        page = self._page()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root)
            _, out = _run("dashboard", "--root", str(root))
        for label in ("PRD:", "Personas:", "Review files:", "Latest:",
                      "Bugs:", "Discovery backlog:", "Delivery backlog:"):
            self.assertIn(label, out)
        for gone in ("Feature count", "Exists + feature count", "Count defined",
                     "PRD reviewed", "TRD reviewed", "TSD reviewed",
                     "Epics current", "Stories current", "Open findings"):
            self.assertNotIn(gone, page)
        for kept in ("Review files", "Discovery backlog", "Delivery backlog",
                     "### Bugs and backlog"):
            self.assertIn(kept, page)

    @staticmethod
    def _section(page: str, heading: str) -> str:
        start = page.index(heading)
        nxt = re.search(r"^#{2,3} ", page[start + len(heading):], re.M)
        return page[start:start + len(heading) + nxt.start()] if nxt else page[start:]

    def test_review_and_backlog_sections_claim_only_what_is_printed(self) -> None:
        page = self._page()
        reviews = self._section(page, "### 🔍 Reviews")
        self.assertNotIn("MUST NOT", reviews)
        for para in re.split(r"\n\s*\n", reviews):
            if re.search(r"(?i)stale|staleness|\d+%|percent", para):
                self.assertIn("dashboard", para, para)
                self.assertRegex(para, r"(?i)\bno\b|\bnot\b|neither|only", para)
        bugs = self._section(page, "### Bugs and backlog")
        self.assertNotRegex(bugs, r"(?i)stale|review-state|percent|\d+%")
        self.assertRegex(bugs, r"Discovery backlog \|[^|\n]*RFC[^|\n]*issues")
        self.assertRegex(bugs, r"Delivery backlog \|[^|\n]*epics[^|\n]*stories[^|\n]*bugs")
        fallback = page.index("Fallback when review-state.json is missing")
        self.assertGreater(fallback, page.index("### 🔍 Reviews"))
        self.assertLess(fallback, page.index("### Bugs and backlog"))
        self.assertIn("prints no review percentage or staleness", page.replace("\n", " "))

    def test_help_documents_only_flags_the_dashboard_has(self) -> None:
        page = self._page()
        self.assertNotIn("status --full", page)
        self.assertNotIn("status-cache", page)
        self.assertNotIn("## Caching", page)
        err = io.StringIO()
        with self.assertRaises(SystemExit) as ctx, contextlib.redirect_stderr(err):
            _run("dashboard", "--full")
        self.assertEqual(2, ctx.exception.code)
        self.assertIn("--full", err.getvalue())

    def test_the_page_names_no_dashboard_section_status_py_does_not_print(self) -> None:
        """BG2088 AC1, AC2: every dashboard section the page shows or says the dashboard
        gains is one `status.py dashboard` prints; INTEGRITY has not been one since v1.4.0.
        MUTANT: restore the INTEGRITY example or its 'add an INTEGRITY section' line."""
        page = self._page()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _tree(root, run=True)
            _, out = _run("dashboard", "--root", str(root))
        claimed = set(re.findall(r"\b([A-Z][A-Z /]*[A-Z]) section\b", page))
        for block in re.findall(r"```text\n(.*?)```", page, re.S):
            for ln in block.splitlines():
                m = re.match(r"^[^\w]*([A-Z][A-Z /]{2,}[A-Z])(?:\s{2,}|$)", ln.strip())
                if m:
                    claimed.add(m.group(1).strip())
        self.assertIn("SDLC STATUS", claimed)
        for name in sorted(claimed):
            self.assertIn(name, out, f"the page names a {name} section the dashboard never prints")
        self.assertNotIn("INTEGRITY", out)
        start = page.index("## Index Reconciliation")
        recon = page[start:page.index("\n## ", start)]
        self.assertIn("not part of `status.py dashboard`", recon)
        self.assertIn("/sdlc-studio reconcile", recon)


class ShippedPageClaimTests(unittest.TestCase):
    """BG2088: two more shipped pages state only what their command does."""

    def test_upgrade_reach_rule_names_both_exceptions(self) -> None:
        """AC3: the 'does not lift it out' sentence names the two exceptions BG2032 shipped.
        MUTANT: drop either exception from the bug reach rule paragraph."""
        text = (SKILL / "reference-upgrade.md").read_text(encoding="utf-8")
        start = text.index("**The bug reach rule.**")
        para = " ".join(text[start:text.index("\n\n", start)].split())
        self.assertIn("so stripping both later does not lift it out", para)
        tail = para[para.index("does not lift it out"):]
        self.assertRegex(tail, r"^does not lift it out, except a stripped bug no commit has "
                               r"added yet")
        self.assertRegex(tail, r"a bug at or before `conformance\.adopt_after`")

    def test_report_template_states_a_dollars_column_the_report_fills(self) -> None:
        """AC4: the template's per-unit table has the Dollars column BG2071 claims, filled
        by the `eu_usd` figure sprint_report.py writes.
        MUTANT: drop the Dollars column from either priced-unit table."""
        tpl = (SKILL / "templates" / "core" / "sprint-report.md").read_text(encoding="utf-8")
        heads = re.findall(r"^\| Unit \| Dollars \|.*$", tpl, re.M)
        self.assertEqual(2, len(heads), heads)
        rows = re.findall(r"^\| \{\{unit_id\}\} \| \{\{eu_usd\}\} \|.*$", tpl, re.M)
        self.assertEqual(2, len(rows), rows)
        src = (SCRIPTS / "sprint_report.py").read_text(encoding="utf-8")
        self.assertIn('"eu_usd"', src)


if __name__ == "__main__":
    unittest.main()
