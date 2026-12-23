"""`release_cut.py evidence-pack` writes one release's evidence pack from committed records.

Every test drives the shipped entry point in a throwaway git repository holding its own signed
report JSON, stories and verdict ledger; none reads this repository's real reports.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/evidence_pack.py
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import sprint_report  # noqa: E402 - the fingerprint `sprint sign` stamps, the one digest

RELEASE_CUT = SCRIPTS / "release_cut.py"
PACK_REL = "sdlc-studio/reports/evidence-pack-6.4.0.md"
RUNS_REL = "sdlc-studio/reports/runs"

LEDGER_HEAD = ("# Critic Verdicts\n\n"
               "| Unit | Verdict | Reviewer | Author | Date | Brief | Tier | Source | Issues |\n"
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")

US0001 = """# US0001: Widgets carry a colour

> **Status:** Done
> **Points:** 3

## Acceptance Criteria

- [x] **AC1:** Given a widget, when it is drawn, then it carries its colour.
  - **Verify:** pytest tests/test_widget.py::ColourTests::test_colour
- [ ] **AC2:** Given a grey widget, when it is drawn, then it is grey.
  - **Verify:** pytest tests/test_widget.py::ColourTests::test_grey
"""

US0002 = """# US0002: Gadgets report their size

> **Status:** Done
> **Points:** 2

## Acceptance Criteria

- **AC1:** Given a gadget, when asked, then it reports its size.
  - **Verify:** pytest tests/test_gadget.py::SizeTests::test_size
  - **Verified:** yes (2026-11-01)
- **AC2:** Given an empty gadget, when asked, then it reports zero.
  - **Verify:** pytest tests/test_gadget.py::SizeTests::test_zero
"""


def unit_file(unit: str, title: str) -> str:
    return (f"# {unit}: {title}\n\n> **Status:** Done\n> **Points:** 1\n\n"
            "## Acceptance Criteria\n\n"
            f"- [x] **AC1:** Given {title.lower()}, when built, then it holds.\n"
            f"  - **Verify:** pytest tests/test_{unit.lower()}.py\n")


def verdict_row(unit: str, verdict: str, reviewer: str, author: str, date: str,
                source: str = "-") -> str:
    return (f"| {unit} | {verdict} | {reviewer} | {author} | {date} | abcdef123456 | full "
            f"| {source} | none |\n")


def fig(key: str, value, source: str = "sdlc-studio/reports/runs/RUN-X.json") -> dict:
    return {"key": key, "value": value, "source": source}


def signature(rid: str, principal: str = "Dana Reviewer",
              signed_at: str = "2026-11-10T09:00:00Z", **extra) -> dict:
    """A signature block; `report` stamps the report's own fingerprint on it, as `sprint sign`
    does, unless one is given."""
    return {"principal": principal, "signed_at": signed_at, "report": rid,
            "fingerprint": "", **extra}


def run_of(rid: str) -> str:
    """The run a fixture report belongs to: one run per report."""
    return f"RUN-{rid}"


def report(rid: str, units, sig, known=()) -> dict:
    """A schema-2 report: `units` as (unit, path, points, outcome), `known` as (id, priority,
    detail). Its fingerprint is the digest of its figures, and a signature that carries none
    is stamped with it, as `sprint sign` stamps the report it signs."""
    delivered = [{"unit_id": fig("unit_id", u, path), "unit_points": fig("unit_points", pts, path),
                  "unit_outcome": fig("unit_outcome", outcome), "unit_rounds": fig("unit_rounds", 1)}
                 for u, path, pts, outcome in units]
    issues = [{"issue_id": fig("issue_id", i), "issue_priority": fig("issue_priority", p),
               "issue_detail": fig("issue_detail", d)} for i, p, d in known]
    data = {"schema": 2, "report_id": rid, "run_id": run_of(rid), "signature": sig,
            "sections": [
                {"key": "delivered", "title": "Delivered to plan", "figures": {},
                 "not_measured": None, "rows": delivered},
                {"key": "known_issues", "title": "Known issues handed over", "figures": {},
                 "not_measured": None, "rows": issues}]}
    data["fingerprint"] = sprint_report.fingerprint(data)
    if isinstance(sig, dict) and not sig.get("fingerprint"):
        data["signature"] = {**sig, "fingerprint": data["fingerprint"]}
    return data


def write(root: Path, rel: str, body: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")


def write_report(root: Path, data: dict) -> None:
    write(root, f"sdlc-studio/reports/{data['report_id']}.json", json.dumps(data, indent=2) + "\n")


def run_record_rel(rid: str) -> str:
    return f"{RUNS_REL}/{run_of(rid)}.json"


def seal(root: Path, data: dict) -> None:
    """Write a report and the tracked run record `sprint sign` leaves beside it: the record holds
    the same signature, or none for an unsigned report."""
    write_report(root, data)
    record = {"run_id": data["run_id"]}
    if data.get("signature"):
        record["signature"] = dict(data["signature"])
    write(root, run_record_rel(data["report_id"]), json.dumps(record, indent=2) + "\n")


def edit_json(root: Path, rel: str, change) -> None:
    """Apply `change` to the JSON file at `rel` in place."""
    data = json.loads((root / rel).read_text(encoding="utf-8"))
    change(data)
    write(root, rel, json.dumps(data, indent=2) + "\n")


S1 = "sdlc-studio/stories/US0001-widgets-carry-a-colour.md"
S2 = "sdlc-studio/stories/US0002-gadgets-report-their-size.md"
B3 = "sdlc-studio/bugs/BG0003-a-dropped-fix.md"
S4 = "sdlc-studio/stories/US0004-an-unsigned-unit.md"
S5 = "sdlc-studio/stories/US0005-an-unnamed-report-s-unit.md"


def project(root: Path, rpt1_known=(), rpt2_known=(), rpt1_sig=None, rpt2_sig=None) -> None:
    """A committed project: RPT0001 and RPT0002 signed, RPT0003 unsigned, RPT0004 signed but
    never named on the command line."""
    gitutil.git(["init", "-q"], root)
    write(root, S1, US0001)
    write(root, S2, US0002)
    write(root, B3, unit_file("BG0003", "A dropped fix"))
    write(root, S4, unit_file("US0004", "An unsigned unit"))
    write(root, S5, unit_file("US0005", "An unnamed report's unit"))
    write(root, "sdlc-studio/reviews/critic-verdicts.md", LEDGER_HEAD
          + verdict_row("US0001", "REJECT", "eng-seat", "builder-a", "2026-11-01")
          + verdict_row("US0001", "APPROVE", "eng-seat", "builder-a", "2026-11-02")
          + verdict_row("US0001", "APPROVE", "builder-a", "builder-a", "2026-11-02")
          + verdict_row("US0001", "APPROVE", "qa-seat", "builder-a", "2026-11-03")
          + verdict_row("US0005", "APPROVE", "eng-seat", "builder-b", "2026-11-04"))
    seal(root, report("RPT0001", [
        ("US0001", S1, 3, "delivered"),
        ("BG0003", B3, 2, "dropped - carried at the review cap: BG0009")],
        rpt1_sig or signature("RPT0001"), rpt1_known))
    seal(root, report("RPT0002", [("US0002", S2, 2, "delivered")],
                      rpt2_sig or signature("RPT0002", "Lee Operator", "2026-11-12T16:30:00Z"),
                      rpt2_known))
    seal(root, report("RPT0003", [("US0004", S4, 1, "delivered")], None))
    seal(root, report("RPT0004", [("US0005", S5, 1, "delivered")], signature("RPT0004")))
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "fixture"], root)


def run_pack(root: Path, *reports: str, version: str = "6.4.0") -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-B", str(RELEASE_CUT), "--root", str(root), "evidence-pack",
         "--version", version, "--reports", ",".join(reports)],
        cwd=str(root), capture_output=True, text=True, env=gitutil.git_env())


def snapshot(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
            if p.is_file() and ".git" not in p.relative_to(root).parts}


def section(pack: str, unit: str) -> list[str]:
    """The lines of one unit's entry, from its heading to the next heading."""
    lines = pack.splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith(f"### {unit}:"))
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    return lines[start:end]


def passed_ids(entry: list[str]) -> list[str]:
    """The criterion ids listed under an entry's `Criteria passed:` line."""
    at = next(i for i, ln in enumerate(entry) if ln.startswith("- Criteria passed:"))
    out = []
    for ln in entry[at + 1:]:
        if not ln.startswith("  - "):
            break
        out.append(ln[4:].split(":", 1)[0])
    return out


class BuildPackTests(unittest.TestCase):
    def test_pack_lists_delivered_units_of_signed_reports(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            before = snapshot(root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            after = snapshot(root)
            changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            self.assertEqual(changed, [PACK_REL], "the pack is the one file the build writes")
            pack = (root / PACK_REL).read_text(encoding="utf-8")
            headings = [ln for ln in pack.splitlines() if ln.startswith("### ")]
            self.assertEqual(headings, ["### US0001: Widgets carry a colour",
                                        "### US0002: Gadgets report their size"])
            self.assertNotIn("BG0003", pack, "a dropped unit is not a delivered change")
            self.assertNotIn("US0005", pack, "a report not named contributes nothing")
            self.assertNotIn("US0004", pack)
            self.assertTrue(pack.startswith("# Evidence pack: release 6.4.0\n"))
            self.assertIn(PACK_REL, proc.stdout)

    def test_unsigned_or_unknown_report_is_refused(self) -> None:
        for bad, says in (("RPT0003", "not signed"), ("RPT0099", "no committed report")):
            with self.subTest(report=bad), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                project(root)
                before = snapshot(root)
                proc = run_pack(root, "RPT0001", bad)
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn(bad, proc.stderr)
                self.assertIn(says, proc.stderr)
                self.assertNotIn("RPT0001", proc.stderr, "only the refused report is named")
                self.assertEqual(snapshot(root), before, "a refusal writes no pack")
                self.assertFalse((root / PACK_REL).exists())

    def test_a_delegated_signature_is_disclosed_with_its_decision(self) -> None:
        """US1292 AC2: a change from a report signed under delegation says so on its Accountable
        line and names the decision; a change from the report the operator signed says nothing
        of delegation."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root, rpt1_sig=signature("RPT0001", delegated=True, decision="D0123"))
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            pack = (root / PACK_REL).read_text(encoding="utf-8")
            held = {rid: json.loads((root / run_record_rel(rid)).read_text(encoding="utf-8"))[
                "signature"]["fingerprint"] for rid in ("RPT0001", "RPT0002")}
            lines = {unit: [ln for ln in section(pack, unit) if ln.startswith("- Accountable:")]
                     for unit in ("US0001", "US0002")}
            self.assertEqual(lines["US0001"], [
                "- Accountable: Dana Reviewer, whose signature on its report was entered under "
                "delegation, authorised by decision D0123, on 2026-11-10 over fingerprint "
                f"{held['RPT0001']}."])
            self.assertEqual(lines["US0002"], [
                "- Accountable: Lee Operator, who signed its report on 2026-11-12 over "
                f"fingerprint {held['RPT0002']}."])

    def test_a_delegation_the_run_record_does_not_hold_refuses_the_pack(self) -> None:
        """US1292: the disclosure is the run record's, so a report whose own signature drops or
        changes the delegation, or a delegated signature naming no decision, is no evidence."""
        for label, rpt1_sig, rel, change, says in (
                ("dropped from the report", signature("RPT0001", delegated=True,
                                                      decision="D0123"),
                 "sdlc-studio/reports/RPT0001.json",
                 lambda data: [data["signature"].pop(k) for k in ("delegated", "decision")],
                 "disagree on delegation"),
                ("another decision on the report", signature("RPT0001", delegated=True,
                                                             decision="D0123"),
                 "sdlc-studio/reports/RPT0001.json",
                 lambda data: data["signature"].update(decision="D0999"),
                 "disagree on delegation"),
                ("no decision", signature("RPT0001", delegated=True), None, None,
                 "names no authorising decision")):
            with self.subTest(label), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                project(root, rpt1_sig=rpt1_sig)
                if rel:
                    edit_json(root, rel, change)
                    gitutil.git(["commit", "-qam", "edited after signing"], root)
                before = snapshot(root)
                proc = run_pack(root, "RPT0001", "RPT0002")
                self.assertNotEqual(proc.returncode, 0, proc.stdout)
                self.assertIn("RPT0001", proc.stderr)
                self.assertIn(says, proc.stderr)
                self.assertNotIn("RPT0002", proc.stderr, "only the refused report is named")
                self.assertEqual(snapshot(root), before, "a refusal writes no pack")


class SignedReportIsVerifiedTests(unittest.TestCase):
    """BG1524: a report is evidence only when its figures still re-derive the fingerprint its
    committed run record signed, and that run record holds a signature that agrees with the
    report's on who signed. The untouched project is the passing control beside each refusal."""

    def refused(self, edit, *named: str) -> subprocess.CompletedProcess:
        """Commit `edit` over a signed project, build over both signed reports, and assert the
        build refuses, writes nothing and names each of `named`."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            self.assertEqual(run_pack(root, "RPT0001", "RPT0002").returncode, 0,
                             "the untouched project builds")
            (root / PACK_REL).unlink()
            edit(root)
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-qm", "edited after signing"], root)
            before = snapshot(root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertEqual(snapshot(root), before, "a refusal writes no pack")
            self.assertFalse((root / PACK_REL).exists())
            for text in named:
                self.assertIn(text, proc.stderr)
            return proc

    def test_a_report_edited_after_signing_refuses_the_pack(self) -> None:
        def figure(data: dict) -> None:
            data["sections"][0]["rows"][0]["unit_points"]["value"] = 9

        def restamped(data: dict) -> None:
            # The figure moved and both fingerprints on the report were re-stamped to match it:
            # only the run record still holds what was signed.
            figure(data)
            data["fingerprint"] = data["signature"]["fingerprint"] = (
                sprint_report.fingerprint(data))

        for label, change in (("a figure", figure), ("a figure, re-stamped", restamped)):
            with self.subTest(label):
                proc = self.refused(
                    lambda root, change=change: edit_json(
                        root, "sdlc-studio/reports/RPT0001.json", change),
                    "RPT0001", "no longer re-derives its signed fingerprint")
                self.assertNotIn("RPT0002", proc.stderr, "only the edited report is named")

    def test_an_edited_principal_refuses_the_pack(self) -> None:
        proc = self.refused(
            lambda root: edit_json(root, "sdlc-studio/reports/RPT0002.json",
                                   lambda data: data["signature"].update(principal="Kim Other")),
            "RPT0002", "disagree on principal", "'Kim Other'", "'Lee Operator'")
        self.assertNotIn("RPT0001", proc.stderr, "only the edited report is named")

    def test_a_signature_the_run_record_does_not_hold_refuses_the_pack(self) -> None:
        """The report's own signature re-pointed at another fingerprint, its figures untouched,
        and a run record that signs another report: neither is the run's signature of it."""
        for label, rel, change, says in (
                ("re-pointed fingerprint", "sdlc-studio/reports/RPT0002.json",
                 lambda data: data["signature"].update(fingerprint="feedfacefeedface"),
                 "disagree on fingerprint"),
                ("re-dated", "sdlc-studio/reports/RPT0002.json",
                 lambda data: data["signature"].update(signed_at="2026-11-30T09:00:00Z"),
                 "disagree on signed_at"),
                ("another report signed", run_record_rel("RPT0002"),
                 lambda rec: rec["signature"].update(report="RPT0009"),
                 "signs RPT0009, not RPT0002")):
            with self.subTest(label):
                proc = self.refused(lambda root, rel=rel, change=change: edit_json(
                    root, rel, change), "RPT0002", says)
                self.assertNotIn("RPT0001", proc.stderr, "only the edited report is named")

    def test_a_report_with_no_signature_in_the_run_record_refuses_the_pack(self) -> None:
        rel = run_record_rel("RPT0002")
        for label, edit in (
                ("no signature", lambda root: edit_json(root, rel,
                                                        lambda rec: rec.pop("signature"))),
                ("an empty signature", lambda root: edit_json(
                    root, rel, lambda rec: rec.update(signature={}))),
                ("no run record", lambda root: (root / rel).unlink()),
                # The report itself, reached through a run id that leaves the runs folder,
                # would carry the very signature it is checked against.
                ("a run id outside the runs folder", lambda root: edit_json(
                    root, "sdlc-studio/reports/RPT0002.json",
                    lambda data: data.update(run_id="../RPT0002")))):
            with self.subTest(label):
                proc = self.refused(edit, "RPT0002", "unsigned in the run record")
                self.assertNotIn("RPT0001", proc.stderr, "only the unsigned report is named")


def head(root: Path) -> str:
    return gitutil.git(["rev-parse", "HEAD"], root, text=True).stdout.strip()


def shown(root: Path, rev: str, rel: str) -> dict:
    """The JSON file at `rel` as commit `rev` holds it."""
    return json.loads(gitutil.git(["show", f"{rev}:{rel}"], root, text=True).stdout)


def accountable(pack: str, unit: str) -> list[str]:
    return [ln for ln in section(pack, unit) if ln.startswith("- Accountable:")]


class MalformedReportRefusalTests(unittest.TestCase):
    """BG1572: a signed report whose body the signature check cannot read is refused by name,
    as every other check in the pack refuses, and never stops the build with a traceback."""

    def built_over(self, change) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            edit_json(root, "sdlc-studio/reports/RPT0001.json", change)
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-qm", "malformed after signing"], root)
            before = snapshot(root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(snapshot(root), before, "a refusal writes no pack")
            return proc

    @staticmethod
    def sections_as_text(data: dict) -> None:
        data["sections"] = "truncated"

    @staticmethod
    def rows_as_text(data: dict) -> None:
        data["sections"][0]["rows"] = ["truncated", 7]

    def test_a_report_the_signature_check_cannot_parse_is_refused_not_raised(self) -> None:
        for label, change in (("sections", self.sections_as_text), ("rows", self.rows_as_text)):
            with self.subTest(label):
                proc = self.built_over(change)
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertIn("refused", proc.stderr)
                self.assertNotIn("Traceback", proc.stderr)

    def test_a_truncated_signature_block_gives_no_traceback(self) -> None:
        def truncated(data: dict) -> None:
            data["signature"] = {"signed_at": data["signature"]["signed_at"]}
            self.rows_as_text(data)

        proc = self.built_over(truncated)
        self.assertNotEqual(proc.returncode, 0)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertIn("RPT0001", proc.stderr)

    def test_the_refusal_names_the_report_and_the_field(self) -> None:
        proc = self.built_over(self.sections_as_text)
        self.assertIn("RPT0001: the report's sections cannot be read", proc.stderr)
        self.assertNotIn("RPT0002", proc.stderr, "only the malformed report is named")

    def test_a_malformed_row_is_refused_naming_the_section_and_the_row(self) -> None:
        """BG1879: the refusal names the section and the row the derivation cannot read, and
        keeps the exception detail after them."""
        def second_row_as_text(data: dict) -> None:
            data["sections"][0].setdefault("rows", [{}, {}])
            data["sections"][0]["rows"][1] = "truncated"

        proc = self.built_over(second_row_as_text)
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        key = self.first_section_key()
        self.assertRegex(
            proc.stderr,
            rf"RPT0001: the report's sections cannot be read to re-derive its signed "
            rf"fingerprint: section {key} rows\[1\] \(AttributeError: [^)]+\)")
        self.assertNotIn("RPT0002", proc.stderr)

    def test_a_malformed_section_is_refused_naming_the_section(self) -> None:
        def second_section_as_text(data: dict) -> None:
            data["sections"].append("truncated")

        proc = self.built_over(second_section_as_text)
        count = self.section_count()
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn(f"signed fingerprint: section #{count} (AttributeError: ", proc.stderr)
        self.assertNotIn("rows[", proc.stderr)

    def test_a_malformed_figure_set_is_refused_naming_the_section_alone(self) -> None:
        def figures_as_text(data: dict) -> None:
            data["sections"][0]["figures"] = ["truncated"]

        proc = self.built_over(figures_as_text)
        key = self.first_section_key()
        self.assertIn(f"signed fingerprint: section {key} (AttributeError: ", proc.stderr)
        self.assertNotIn("rows[", proc.stderr)

    def test_the_first_unreadable_row_is_the_one_named(self) -> None:
        def two_bad_rows(data: dict) -> None:
            data["sections"][0]["rows"] = [{}, "first", "second"]

        proc = self.built_over(two_bad_rows)
        self.assertIn("rows[1] (", proc.stderr)
        self.assertNotIn("rows[2]", proc.stderr)

    def test_unit_rows_are_named_as_such(self) -> None:
        def bad_unit_row(data: dict) -> None:
            data["sections"][0]["unit_rows"] = ["truncated"]

        proc = self.built_over(bad_unit_row)
        self.assertIn("unit_rows[0] (", proc.stderr)

    def test_a_sections_value_that_is_not_a_list_is_named_as_sections(self) -> None:
        proc = self.built_over(self.sections_as_text)
        self.assertIn("signed fingerprint: sections (AttributeError: ", proc.stderr)

    @staticmethod
    def _sections() -> list:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            return json.loads((root / "sdlc-studio/reports/RPT0001.json").read_text())["sections"]

    def first_section_key(self) -> str:
        return re.escape(str(self._sections()[0]["key"]))

    def section_count(self) -> int:
        return len(self._sections())

    def test_a_malformed_signature_field_is_refused_naming_the_field(self) -> None:
        """BG1877: the refusal names the field as a field, then keeps the detail after it."""
        for field, bad in (("signed_at", ["2026-11-03"]), ("principal", {"name": "dana"}),
                           ("fingerprint", [1, 2]), ("report", {"id": "RPT0001"})):
            with self.subTest(field):
                proc = self.built_over(lambda data, f=field, v=bad: data["signature"].update({f: v}))
                self.assertEqual(proc.returncode, 2, proc.stderr)
                self.assertNotIn("Traceback", proc.stderr)
                self.assertIn(f"RPT0001: field {field} could not be read: ", proc.stderr)
                self.assertNotIn("RPT0002", proc.stderr, "only the malformed report is named")


class SealedSignatureTests(unittest.TestCase):
    """A run record is as editable as the report it signs, so the signature of record is the one
    the record held when it first signed the report: the seal commit. A later commit that
    rewrites the record's signature refuses the pack, naming the report and the seal commit; one
    that leaves it alone still builds, over the sealed signature."""

    def forged(self, edits) -> tuple[subprocess.CompletedProcess, str]:
        """Seal the project, build it once as the control, then commit `edits` (path, change)
        in one later commit and build again: the refusal and the seal commit."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            sealed = head(root)
            control = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(0, control.returncode, control.stderr)
            (root / PACK_REL).unlink()
            for rel, change in edits:
                edit_json(root, rel, change)
            gitutil.git(["commit", "-qam", "rewritten after the seal"], root)
            before = snapshot(root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertEqual(before, snapshot(root), "a refusal writes no pack")
            self.assertFalse((root / PACK_REL).exists())
            return proc, sealed

    def test_figures_and_signature_rewritten_after_the_seal_refuse_the_pack(self) -> None:
        """The figure moves to 13, both fingerprints on the report are re-stamped to it and the
        run record's signature fingerprint is set to agree, so every check at the build revision
        passes: only the seal commit still holds what was signed."""
        forged = {}

        def report_change(data: dict) -> None:
            data["sections"][0]["rows"][0]["unit_points"]["value"] = 13
            forged["fp"] = data["fingerprint"] = data["signature"]["fingerprint"] = (
                sprint_report.fingerprint(data))

        def record_change(rec: dict) -> None:
            rec["signature"]["fingerprint"] = forged["fp"]

        proc, sealed = self.forged([("sdlc-studio/reports/RPT0001.json", report_change),
                                    (run_record_rel("RPT0001"), record_change)])
        self.assertIn("RPT0001: its run record", proc.stderr)
        self.assertIn(f"sealed at {sealed[:12]}", proc.stderr)
        self.assertIn("differs on fingerprint from the one sealed", proc.stderr)
        self.assertNotIn("RPT0002", proc.stderr, "only the rewritten report is named")

    def test_a_principal_rewritten_after_the_seal_refuses_the_pack(self) -> None:
        def change(data: dict) -> None:
            data["signature"]["principal"] = "Kim Other"

        proc, sealed = self.forged([("sdlc-studio/reports/RPT0002.json", change),
                                    (run_record_rel("RPT0002"), change)])
        self.assertIn("RPT0002: its run record", proc.stderr)
        self.assertIn(f"sealed at {sealed[:12]}", proc.stderr)
        self.assertIn("differs on principal from the one sealed", proc.stderr)
        self.assertNotIn("Kim Other", proc.stdout)
        self.assertNotIn("RPT0001", proc.stderr, "only the rewritten report is named")

    def test_commits_after_the_seal_that_leave_the_signature_alone_still_build(self) -> None:
        """A story, the verdict ledger and the run record's other fields each change in a later
        commit: the pack builds, and each accountable line names the principal and fingerprint
        the seal commit's run record holds."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            sealed = head(root)
            held = {rid: shown(root, sealed, run_record_rel(rid))["signature"]
                    for rid in ("RPT0001", "RPT0002")}
            write(root, S2, US0002.replace("report their size", "report their size in mm"))
            gitutil.git(["commit", "-qam", "a story after the seal"], root)
            ledger = root / "sdlc-studio/reviews/critic-verdicts.md"
            write(root, "sdlc-studio/reviews/critic-verdicts.md", ledger.read_text(
                encoding="utf-8") + verdict_row("US0002", "APPROVE", "qa-seat", "builder-c",
                                                "2026-11-13"))
            gitutil.git(["commit", "-qam", "the ledger after the seal"], root)
            edit_json(root, run_record_rel("RPT0001"),
                      lambda rec: rec.update(closed_at="2026-11-14T09:00:00Z"))
            gitutil.git(["commit", "-qam", "the run record's other fields after the seal"], root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(0, proc.returncode, proc.stderr)
            pack = (root / PACK_REL).read_text(encoding="utf-8")
            self.assertIn("in mm", pack, "the build read the later story")
            self.assertIn("qa-seat APPROVE (2026-11-13)", "\n".join(section(pack, "US0002")),
                          "the build read the later ledger")
            self.assertEqual(accountable(pack, "US0001"), [
                f"- Accountable: {held['RPT0001']['principal']}, who signed its report on "
                f"2026-11-10 over fingerprint {held['RPT0001']['fingerprint']}."])
            self.assertEqual(accountable(pack, "US0002"), [
                f"- Accountable: {held['RPT0002']['principal']}, who signed its report on "
                f"2026-11-12 over fingerprint {held['RPT0002']['fingerprint']}."])

    def test_the_seal_is_read_from_the_history_of_the_revision_built(self) -> None:
        """Two branches each sealed their own signature of RPT0001: Dana Reviewer's on the
        checked-out branch, Kim Other's on `side`. Built at `side`, the pack reads side's seal,
        never the checked-out branch's, and names Kim Other."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            gitutil.git(["init", "-q"], root)
            gitutil.git(["commit", "-q", "--allow-empty", "-m", "start"], root)
            gitutil.git(["branch", "side"], root)
            gitutil.git(["checkout", "-q", "side"], root)
            project(root, rpt1_sig=signature("RPT0001", "Kim Other"))
            gitutil.git(["checkout", "-q", "-"], root)
            project(root)
            for rev, principal in (("HEAD", "Dana Reviewer"), ("side", "Kim Other")):
                with self.subTest(rev=rev):
                    proc = subprocess.run(
                        [sys.executable, "-B", str(RELEASE_CUT), "--root", str(root),
                         "evidence-pack", "--version", "6.4.0", "--reports", "RPT0001",
                         "--rev", rev],
                        cwd=str(root), capture_output=True, text=True, env=gitutil.git_env())
                    self.assertEqual(0, proc.returncode, proc.stderr)
                    pack = (root / PACK_REL).read_text(encoding="utf-8")
                    self.assertTrue(accountable(pack, "US0001")[0].startswith(
                        f"- Accountable: {principal}, who signed"), pack)
                    (root / PACK_REL).unlink()

    def test_a_seal_naming_the_report_in_lower_case_is_found(self) -> None:
        """The run record's signature names its report as the run record check reads it, case
        and spaces aside, so a record signing ` rpt0001` is sealed and builds as before."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root, rpt1_sig=signature(" rpt0001"))
            proc = run_pack(root, "RPT0001")
            self.assertEqual(0, proc.returncode, proc.stderr)

    def test_the_seal_is_the_first_commit_whose_record_signs_the_report(self) -> None:
        """Before the signing commit the run record was unreadable, removed, a list and signed
        another report: none is the seal, so the project builds. A later re-dating of the signature
        on both is refused, naming the signing commit. A history git cannot read refuses rather
        than trusting the record at the build revision."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            rel = run_record_rel("RPT0001")
            gitutil.git(["init", "-q"], root)
            write(root, rel, "{not json\n")
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-qm", "an unreadable record"], root)
            (root / rel).unlink()
            gitutil.git(["commit", "-qam", "the record removed"], root)
            write(root, rel, "[]\n")
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-qm", "a record that is a list"], root)
            write(root, rel, json.dumps({"run_id": run_of("RPT0001"), "signature": {
                "principal": "Kim Other", "signed_at": "2026-11-01T09:00:00Z",
                "report": "RPT0009", "fingerprint": "feedfacefeedface"}}) + "\n")
            gitutil.git(["commit", "-qam", "a record signing another report"], root)
            project(root)
            sealed = head(root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(0, proc.returncode, proc.stderr)
            (root / PACK_REL).unlink()
            for path in (rel, "sdlc-studio/reports/RPT0001.json"):
                edit_json(root, path, lambda data: data["signature"].update(
                    signed_at="2026-11-20T09:00:00Z"))
            gitutil.git(["commit", "-qam", "re-dated"], root)
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertIn(f"sealed at {sealed[:12]}", proc.stderr)
            self.assertIn("differs on signed_at from the one sealed", proc.stderr)
            import evidence_pack  # noqa: PLC0415 - in process, to fail the history read alone
            data = json.loads((root / "sdlc-studio/reports/RPT0001.json").read_text(
                encoding="utf-8"))
            real = evidence_pack._git
            with unittest.mock.patch.object(
                    evidence_pack, "_git",
                    lambda r, *a: None if a[:1] == ("log",) else real(r, *a)):
                held, why = evidence_pack._verified_signature(root, head(root), "RPT0001", data)
            self.assertEqual({}, held)
            self.assertIn(f"no commit in the history of its run record {rel}", why)
            held, why = evidence_pack._verified_signature(
                root, sealed, "RPT0001", shown(root, sealed, "sdlc-studio/reports/RPT0001.json"))
            self.assertEqual(("", "Dana Reviewer"), (why, held["principal"]))

    def resign(self, root: Path, signed_at: str | None, reopen=None,
               message: str = "signed again") -> str:
        """Commit RPT0001 signed again at `signed_at` on both its report and its run record,
        first appending to the record's `reopened` list an entry naming `reopen` when one is
        given, as `sprint reopen` records it (a `reopen` that is not text is appended as it
        is); the new commit. With `signed_at` None the signature is left alone, as a re-close
        filed before `sprint sign` carries the pre-reopen signature forward."""
        def record_change(rec: dict) -> None:
            if reopen is not None:
                entry = reopen if not isinstance(reopen, str) else {
                    "at": "2026-11-15T09:00:00Z", "run_id": run_of("RPT0001"),
                    "from_outcome": "goal-reached", "report": reopen, "reason": "a late fix"}
                rec["reopened"] = [*rec.get("reopened", []), entry]
            if signed_at is not None:
                rec["signature"]["signed_at"] = signed_at

        edit_json(root, run_record_rel("RPT0001"), record_change)
        if signed_at is not None:
            edit_json(root, "sdlc-studio/reports/RPT0001.json",
                      lambda data: data["signature"].update(signed_at=signed_at))
        gitutil.git(["commit", "-qam", message], root)
        return head(root)

    def accepts(self, root: Path, day: str) -> None:
        """The pack over RPT0001 builds and names Dana Reviewer as signing on `day`."""
        proc = run_pack(root, "RPT0001")
        self.assertEqual(0, proc.returncode, proc.stderr)
        pack = (root / PACK_REL).read_text(encoding="utf-8")
        self.assertTrue(accountable(pack, "US0001")[0].startswith(
            f"- Accountable: Dana Reviewer, who signed its report on {day}"), pack)
        (root / PACK_REL).unlink()

    def test_a_report_signed_again_after_a_recorded_reopen_builds(self) -> None:
        """The run record records a reopen naming RPT0001 (in any case, spaces aside) and signs it
        again, in the same commit or in a later one after a commit that records the reopen with
        the pre-reopen signature carried forward: the first signature made after the reopen is
        the seal, so the pack builds and names the new date. A reopen recorded with no signature
        made after it leaves the report with no seal, and the pack is refused."""
        for named, split in (("RPT0001", False), (" rpt0001 ", False), ("RPT0001", True)):
            with self.subTest(named=named, split=split), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                project(root)
                if split:
                    self.resign(root, None, reopen=named, message="re-closed, not yet signed")
                    proc = run_pack(root, "RPT0001")
                    self.assertNotEqual(0, proc.returncode, proc.stdout)
                    self.assertIn("could be read as signing RPT0001 after its last recorded "
                                  "reopen", proc.stderr)
                    self.resign(root, "2026-11-20T09:00:00Z")
                else:
                    self.resign(root, "2026-11-20T09:00:00Z", reopen=named)
                self.accepts(root, "2026-11-20")

    def test_the_seal_follows_the_last_of_two_recorded_reopens(self) -> None:
        """Two reopens naming RPT0001, each recorded before its own re-signing: the second
        re-signing builds, and a later rewrite is refused naming the second re-signing as the
        seal, not the first."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            self.resign(root, None, reopen="RPT0001", message="first reopen")
            self.resign(root, "2026-11-20T09:00:00Z")
            self.accepts(root, "2026-11-20")
            self.resign(root, None, reopen="RPT0001", message="second reopen")
            second = self.resign(root, "2026-11-22T09:00:00Z")
            self.accepts(root, "2026-11-22")
            self.resign(root, "2026-11-25T09:00:00Z", message="re-dated after the second seal")
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertIn(f"sealed at {second[:12]}", proc.stderr)

    def test_a_reopen_entry_that_is_not_a_mapping_names_no_report(self) -> None:
        """A `reopened` entry that is text naming RPT0001, not a mapping, records no reopen of
        it: the re-signing beside it is refused against the first seal, with no traceback. A
        mapping entry added after it then counts, and the re-signing with it builds."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            first = head(root)
            self.resign(root, "2026-11-20T09:00:00Z", reopen=["RPT0001"])
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertIn(f"sealed at {first[:12]}", proc.stderr)
            self.resign(root, "2026-11-22T09:00:00Z", reopen="RPT0001")
            self.accepts(root, "2026-11-22")

    def test_a_rewrite_after_the_post_reopen_seal_refuses_the_pack(self) -> None:
        """A re-signing with no recorded reopen is refused against the first seal. After a
        recorded reopen and its re-signing, a later re-dating with no further reopen is refused
        naming the post-reopen seal, and so is one that deletes the reopen entry again, against
        the first seal."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            first = head(root)
            self.resign(root, "2026-11-18T09:00:00Z", message="re-dated with no reopen")
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertIn(f"sealed at {first[:12]}", proc.stderr)
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            first = head(root)
            resealed = self.resign(root, "2026-11-20T09:00:00Z", reopen="RPT0001")
            self.assertEqual(0, run_pack(root, "RPT0001").returncode)
            (root / PACK_REL).unlink()
            self.resign(root, "2026-11-25T09:00:00Z", message="re-dated after the re-seal")
            before = snapshot(root)
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertEqual(before, snapshot(root), "a refusal writes no pack")
            self.assertIn(f"sealed at {resealed[:12]}, the first commit whose run record "
                          "signed RPT0001 after its last recorded reopen:", proc.stderr)
            self.assertIn("differs on signed_at from the one sealed", proc.stderr)
            edit_json(root, run_record_rel("RPT0001"), lambda rec: rec.pop("reopened"))
            gitutil.git(["commit", "-qam", "the reopen entry deleted"], root)
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertIn(f"sealed at {first[:12]}", proc.stderr)

    def test_a_reopen_naming_another_report_does_not_move_this_reports_seal(self) -> None:
        """The run record records a reopen naming RPT0002, not RPT0001, and RPT0001 is signed
        again in the same commit: RPT0001's seal stays the first commit that signed it, so the
        re-signing is refused naming that commit."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            first = head(root)
            self.resign(root, "2026-11-20T09:00:00Z", reopen="RPT0002")
            proc = run_pack(root, "RPT0001")
            self.assertNotEqual(0, proc.returncode, proc.stdout)
            self.assertIn(f"sealed at {first[:12]}, the first commit whose run record "
                          "signed RPT0001: the signature", proc.stderr)
            self.assertIn("differs on signed_at from the one sealed", proc.stderr)

class CommittedOnlyTests(unittest.TestCase):
    def test_working_tree_edits_do_not_change_the_pack(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            self.assertEqual(run_pack(root, "RPT0001", "RPT0002").returncode, 0)
            first = (root / PACK_REL).read_bytes()
            (root / PACK_REL).unlink()
            # Dirty the unit's file, the verdict ledger and the report, uncommitted.
            write(root, S1, US0001.replace("- [x] **AC1:**", "- [ ] **AC1:**")
                  .replace("- [ ] **AC2:**", "- [x] **AC2:**")
                  .replace("Widgets carry a colour", "A dirty title"))
            with (root / "sdlc-studio/reviews/critic-verdicts.md").open("a", encoding="utf-8") as fh:
                fh.write(verdict_row("US0002", "APPROVE", "dirty-seat", "builder-c", "2026-11-09"))
            write_report(root, report("RPT0002", [("US0002", S2, 9, "delivered"),
                                                  ("US0005", S5, 1, "delivered")],
                                      signature("RPT0002", "Someone Else")))
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual((root / PACK_REL).read_bytes(), first)
            self.assertFalse((root / "sdlc-studio/.local").exists(),
                             "the build needs and makes no local state")
            # A report only the working tree holds is unknown to the committed record.
            write_report(root, report("RPT0006", [("US0005", S5, 1, "delivered")],
                                      signature("RPT0006")))
            proc = run_pack(root, "RPT0001", "RPT0006")
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("RPT0006", proc.stderr)
            self.assertEqual((root / PACK_REL).read_bytes(), first)


class UnitEntryTests(unittest.TestCase):
    def test_entry_has_change_criteria_and_independent_reviewer(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            self.assertEqual(run_pack(root, "RPT0001", "RPT0002").returncode, 0)
            pack = (root / PACK_REL).read_text(encoding="utf-8")

            one = section(pack, "US0001")
            self.assertIn("- What changed: Widgets carry a colour (3 points).", one)
            self.assertEqual(passed_ids(one), ["AC1"], "only the ticked criterion passed")
            self.assertIn("  - AC1: Given a widget, when it is drawn, then it carries its colour. "
                          "Verify: `pytest tests/test_widget.py::ColourTests::test_colour`", one)
            self.assertIn("- Criteria not ticked: AC2.", one)
            review = [ln for ln in one if ln.startswith("- Independent review:")]
            self.assertEqual(review, ["- Independent review: eng-seat APPROVE (2026-11-02); "
                                      "qa-seat APPROVE (2026-11-03)."])

            two = section(pack, "US0002")
            self.assertIn("- What changed: Gadgets report their size (2 points).", two)
            self.assertEqual(passed_ids(two), ["AC1"], "a Verified yes line ticks a criterion")
            self.assertIn("  - AC1: Given a gadget, when asked, then it reports its size. "
                          "Verify: `pytest tests/test_gadget.py::SizeTests::test_size`", two)
            self.assertIn("- Criteria not ticked: AC2.", two)
            self.assertIn("- Independent review: none recorded.", two)


def read_span(tail: str) -> str | None:
    """The content of the one CommonMark code span `tail` must be whole, or None when it is not
    one: an opening backtick run, the content up to the first backtick run of the same length,
    and nothing after that run. One space is stripped from each side of the content when it both
    begins and ends with one and is not all spaces, as CommonMark reads a span."""
    opening = re.match(r"`+", tail)
    if not opening:
        return None
    n = opening.end()
    close = next((m for m in re.finditer(r"`+", tail[n:]) if len(m.group()) == n), None)
    if close is None or n + close.end() != len(tail):
        return None
    content = tail[n:n + close.start()]
    if content.startswith(" ") and content.endswith(" ") and content.strip(" "):
        content = content[1:-1]
    return content


#: (criterion, its Verify text, the span the pack renders it as): a plain line, an inner span,
#: a text that begins with a backtick, one that ends with one, one holding a double run after a
#: single one, so the fence is one longer than the longest run, not the first, one holding a
#: triple run, and one holding a run of four ahead of a triple run, so the fence is neither
#: capped at three or four backticks nor sized by the last run.
SPAN_CASES = (
    ("AC1", "pytest tests/test_widget.py::ColourTests::test_colour",
     "`pytest tests/test_widget.py::ColourTests::test_colour`"),
    ("AC2", "manual run `widget --draw` and read its colour",
     "``manual run `widget --draw` and read its colour``"),
    ("AC3", "`widget --draw` prints the colour",
     "`` `widget --draw` prints the colour ``"),
    ("AC4", "manual the install gives `pip install widget`",
     "`` manual the install gives `pip install widget` ``"),
    ("AC5", "manual `a` then ``b`` both draw",
     "```manual `a` then ``b`` both draw```"),
    ("AC6", "manual a fence ```py block``` in the guide",
     "````manual a fence ```py block``` in the guide````"),
    ("AC7", "manual ````x```` then ```y``` both draw",
     "`````manual ````x```` then ```y``` both draw`````"),
)


class VerifySpanTests(unittest.TestCase):
    """A Verify line renders as one code span that reads back as the Verify text whole, for each
    Verify text in SPAN_CASES: one with no backtick, one that begins with a backtick, one that
    ends with one, and ones whose longest backtick run is one, two, three and four long."""

    def test_each_verify_line_reads_back_whole_as_one_code_span(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            write(root, S1, "# US0001: Widgets carry a colour\n\n> **Status:** Done\n"
                  "> **Points:** 3\n\n## Acceptance Criteria\n\n" + "".join(
                      f"- [x] **{ac}:** Given widget case {ac}, when drawn, then it holds.\n"
                      f"  - **Verify:** {verify}\n" for ac, verify, _ in SPAN_CASES))
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-q", "-m", "verify lines holding backticks"], root)
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            entry = section((root / PACK_REL).read_text(encoding="utf-8"), "US0001")
            self.assertEqual(passed_ids(entry), [ac for ac, _, _ in SPAN_CASES])
            for ac, verify, rendered in SPAN_CASES:
                with self.subTest(ac):
                    line = next(ln for ln in entry if ln.startswith(f"  - {ac}:"))
                    self.assertTrue(line.startswith(
                        f"  - {ac}: Given widget case {ac}, when drawn, then it holds. Verify: "),
                        line)
                    tail = line.split(" Verify: ", 1)[1]
                    self.assertEqual(tail, rendered)
                    self.assertEqual(read_span(tail), verify, "the span reads back whole")

    def test_the_reader_refuses_a_line_that_is_not_one_span(self) -> None:
        self.assertEqual(read_span("`a b`"), "a b")
        self.assertEqual(read_span("`` `a` ``"), "`a`")
        self.assertEqual(read_span("`  `"), "  ", "an all-space span keeps its spaces")
        self.assertEqual(read_span("`a``b`"), "a``b", "a longer run inside does not close it")
        self.assertIsNone(read_span("plain"))
        self.assertIsNone(read_span("`manual gives `pip``"), "the base's nested span")
        self.assertIsNone(read_span("``a``b``"), "a span with text after it")


class IndependenceAuthorityTests(unittest.TestCase):
    """The pack's independent reviewers are the ones the project's one authority,
    `critic.independence`, calls independent: never a self-review or the pre-gate sentinel."""

    def test_self_review_and_pre_gate_rows_are_not_independent(self) -> None:
        sys.path.insert(0, str(SCRIPTS))
        import critic  # noqa: PLC0415 - the authority the fixture rows are judged by
        rows = (("ctx-seat", "builder-b", f"self-review:{S2}"),
                ("old-seat", "pre-gate", "-"),
                ("qa-seat", "builder-b", "-"))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            with (root / "sdlc-studio/reviews/critic-verdicts.md").open("a", encoding="utf-8") as fh:
                for reviewer, author, source in rows:
                    fh.write(verdict_row("US0002", "APPROVE", reviewer, author, "2026-11-05",
                                         source))
            gitutil.git(["commit", "-qam", "more verdicts"], root)
            self.assertEqual([critic.independence(r, a, s)[0] for r, a, s in rows],
                             [False, False, True], "the fixture holds two rows the authority "
                             "refuses and one it accepts")
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            two = section((root / PACK_REL).read_text(encoding="utf-8"), "US0002")
            self.assertEqual([ln for ln in two if ln.startswith("- Independent review:")],
                             ["- Independent review: qa-seat APPROVE (2026-11-05)."])


class SeatSpellingTests(unittest.TestCase):
    """One reviewing seat recorded under two spellings that `critic.same_identity` reads as one
    identity is one reviewer, shown by its latest verdict; two seats stay two."""

    def test_two_spellings_of_one_seat_are_one_reviewer(self) -> None:
        sys.path.insert(0, str(SCRIPTS))
        import critic  # noqa: PLC0415 - the authority the two spellings are judged by
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            with (root / "sdlc-studio/reviews/critic-verdicts.md").open("a", encoding="utf-8") as fh:
                fh.write(verdict_row("US0002", "REJECT", "QA\\_Seat", "builder-b", "2026-11-05"))
                fh.write(verdict_row("US0002", "APPROVE", "qa_seat", "builder-b", "2026-11-06"))
                fh.write(verdict_row("US0002", "APPROVE", "eng-seat", "builder-b", "2026-11-07"))
            gitutil.git(["commit", "-qam", "two spellings of one seat"], root)
            self.assertTrue(critic.same_identity("QA\\_Seat", "qa_seat"))
            proc = run_pack(root, "RPT0001", "RPT0002")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            two = section((root / PACK_REL).read_text(encoding="utf-8"), "US0002")
            self.assertEqual([ln for ln in two if ln.startswith("- Independent review:")],
                             ["- Independent review: qa_seat APPROVE (2026-11-06); "
                              "eng-seat APPROVE (2026-11-07)."])

    def test_added_and_planned_delivered_units_are_listed_and_the_rest_are_not(self) -> None:
        """The outcome strings are the ones `sprint_report` writes (BG1814): an added unit is
        `added - <reason>; delivered`, and only the text after its last `; ` decides it."""
        rows = [("US0010", "delivered"),
                ("US0011", "delivered - discharged after it was carried at the cap"),
                ("US0012", "added - found in review; delivered"),
                ("US0013", "added - found in review; carried, not delivered"),
                ("US0014", "added - delivered by hand last week; carried, not delivered"),
                ("US0015", "added - not delivered; delivered"),
                ("US0016", "dropped - it was delivered elsewhere; delivered"),
                ("US0017", "carried - delivered next run"),
                ("US0018", "carried, not delivered"),
                ("US0019", "added - found late; a reason with a semicolon; delivered")]
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            project(root)
            units = []
            for unit, outcome in rows:
                rel = f"sdlc-studio/stories/{unit}-unit-{unit.lower()}.md"
                write(root, rel, unit_file(unit, f"Unit {unit.lower()}"))
                units.append((unit, rel, 1, outcome))
            seal(root, report("RPT0006", units, signature("RPT0006")))
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-q", "-m", "an added-units report"], root)
            proc = run_pack(root, "RPT0006")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            pack = (root / PACK_REL).read_text(encoding="utf-8")
            headings = [ln.split(":")[0] for ln in pack.splitlines() if ln.startswith("### ")]
            self.assertEqual(headings, ["### US0010", "### US0011", "### US0012", "### US0015",
                                        "### US0019"])


class UnreadablePlaceTests(unittest.TestCase):
    """`_unreadable_place` names where the fingerprint's figure walk first fails, one form per
    branch, called directly so each place is pinned without a signed report around it."""

    def test_each_branch_names_its_place(self) -> None:
        import evidence_pack

        fig = {"n": {"value": 1}}
        cases = (
            ("sections not a list", {"sections": "truncated"}, "sections"),
            ("section not a mapping", {"sections": [{"key": "a", "figures": fig}, "truncated"]},
             "section #1"),
            ("keyed section", {"sections": [{"key": "a", "figures": ["truncated"]}]},
             "section a"),
            ("keyless mapping", {"sections": [{"key": "a"}, {"figures": fig}]}, "section #1"),
            ("keyless section with rows", {"sections": [{"rows": [{}, fig]}]},
             "section #0 rows[1]"),
            ("keyless section with figures and rows",
             {"sections": [{"figures": fig, "rows": [fig]}]}, "section #0"),
            ("rows not a list", {"sections": [{"key": "a", "rows": "truncated"}]},
             "section a rows"),
            ("unit_rows not a list", {"sections": [{"key": "a", "rows": [fig], "unit_rows": 7}]},
             "section a unit_rows"),
            ("one row", {"sections": [{"key": "a", "rows": [{}, "truncated", "x"]}]},
             "section a rows[1]"),
            ("one unit row", {"sections": [{"key": "a", "rows": [fig], "unit_rows": ["x"]}]},
             "section a unit_rows[0]"),
            ("falsy rows", {"sections": [{"key": "a", "rows": {}, "unit_rows": 0}]}, ""),
            ("nothing fails", {"sections": [{"key": "a", "figures": fig, "rows": [fig]}]}, ""),
        )
        for label, report, place in cases:
            with self.subTest(label):
                self.assertEqual(evidence_pack._unreadable_place(report), place)

    def test_a_falsy_key_still_names_the_section_by_its_key(self) -> None:
        import evidence_pack

        for key in ("", 0):
            with self.subTest(key=key):
                report = {"sections": [{"key": key, "figures": ["truncated"]}]}
                self.assertEqual(evidence_pack._unreadable_place(report), f"section {key}")


class RepeatedUnitHeadingTests(unittest.TestCase):
    """BG2190: a unit that two of the named reports delivered has an entry under each, and no two
    entries of a section share a heading, which markdownlint refuses (MD024)."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        project(self.root)
        seal(self.root, report("RPT0006", [("US0001", S1, 3, "delivered")], signature("RPT0006")))
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "-m", "US0001 delivered again"], self.root)

    def _pack(self, *reports: str) -> str:
        proc = run_pack(self.root, *reports)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return (self.root / PACK_REL).read_text(encoding="utf-8")

    @staticmethod
    def _headings(pack: str, unit: str) -> list[str]:
        return [ln for ln in pack.splitlines() if ln.startswith(f"### {unit}:")]

    def test_a_unit_two_reports_delivered_names_its_report_in_each_heading(self) -> None:
        """MUTANTS: no heading names its report; only the second does; both name the same one."""
        pack = self._pack("RPT0001", "RPT0002", "RPT0006")
        got = self._headings(pack, "US0001")
        self.assertEqual([h.rsplit(" (", 1)[-1] for h in got], ["RPT0001)", "RPT0006)"], got)
        for part in pack.split("\n## "):
            heads = [ln for ln in part.splitlines() if ln.startswith("### ")]
            self.assertEqual(len(heads), len(set(heads)), heads)

    def test_a_unit_one_report_delivered_keeps_its_plain_heading(self) -> None:
        """MUTANT: every heading names its report, or every heading of a pack that repeats one."""
        once = self._headings(self._pack("RPT0001", "RPT0002"), "US0001")
        both = self._pack("RPT0001", "RPT0002", "RPT0006")
        self.assertEqual(1, len(once))
        self.assertNotIn("RPT", once[0])
        self.assertNotIn("RPT", self._headings(both, "US0002")[0])
        self.assertEqual([f"{once[0]} (RPT0001)", f"{once[0]} (RPT0006)"],
                         self._headings(both, "US0001"))

    def test_a_pack_stamped_before_1_15_is_rebuilt_with_the_headings_it_had(self) -> None:
        """MUTANTS: the rebuild names the reports at every version; or at none."""
        import evidence_pack  # noqa: PLC0415
        for annex, named in (((1, 14), 0), ((1, 15), 2)):
            with self.subTest(annex=annex):
                got = self._headings(evidence_pack.build_pack(
                    self.root, "6.4.0", ["RPT0001", "RPT0006"], annex=annex), "US0001")
                self.assertEqual(2, len(got))
                self.assertEqual(named, sum("RPT" in h for h in got), got)


class SmallChangeSectionTests(unittest.TestCase):
    """BG2147: a fix that took the small-change path is on no report, so the pack lists it in a
    section of its own."""

    HEADING = "## Small changes, outside a run"
    UNCOVERED = "No run report records that change and no signature covers it"
    RELEASES = "sdlc-studio/reports/releases.jsonl"

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        project(self.root)

    def _commit(self, message: str) -> str:
        gitutil.git(["add", "-A"], self.root)
        gitutil.git(["commit", "-q", "--allow-empty", "-m", message], self.root)
        return head(self.root)

    def _bug(self, uid: str, status: str, base: str | None, extra: str = "") -> None:
        field = f"> **Small-change:** {base}\n" if base else ""
        write(self.root, f"sdlc-studio/bugs/{uid}-a-small-fix.md",
              f"# {uid}: A small fix\n\n> **Status:** {status}\n{field}\n## Summary\n\n"
              f"s{extra}\n")

    def _small(self, uid: str, status: str = "Fixed", review: bool = True) -> tuple[str, str]:
        """Take `uid` down the path to `status` in its own commits: `(base, closing commit)`."""
        base = head(self.root)
        self._bug(uid, "In Progress", base)
        self._commit(f"start {uid}")
        if review:
            ledger = self.root / "sdlc-studio/reviews/critic-verdicts.md"
            ledger.write_text(ledger.read_text(encoding="utf-8") + verdict_row(
                uid, "APPROVE", "qa-seat", "builder-a", "2026-11-20"), encoding="utf-8")
        self._bug(uid, status, base)
        return base, self._commit(f"close {uid}")

    def _release(self, version: str, previous: str | None, tag: str | None = None) -> None:
        path = self.root / self.RELEASES
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        write(self.root, self.RELEASES, old + json.dumps(
            {"version": version, "date": "2026-11-15", "previous": previous, "reports": []}) + "\n")
        self._commit(f"release {version}")
        if tag:
            gitutil.git(["tag", tag], self.root)

    def _pack(self) -> str:
        proc = run_pack(self.root, "RPT0001", "RPT0002")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return (self.root / PACK_REL).read_text(encoding="utf-8")

    def _section(self, pack: str) -> str:
        self.assertEqual(1, pack.count(self.HEADING), pack)
        return pack.split(self.HEADING, 1)[1].split("\n## ", 1)[0]

    def test_a_small_change_since_the_last_release_is_listed(self) -> None:
        """AC1. MUTANTS: no section; the closing commit is the newest one to touch the file; the
        working tree is read; a unit a run delivered, or one not yet closed, is listed."""
        self._release("6.3.0", None, "v6.3.0")
        base, closed = self._small("BG0010")
        self._small("BG0011", review=False)
        self._small("BG0012", status="In Progress")
        self._small("BG0013", status="Won't Fix")
        self._bug("BG0014", "Fixed", None)
        self._bug("BG0010", "Verified", base, extra=" and a later note")
        self._commit("verify BG0010")
        self._bug("BG0012", "Fixed", base)      # an uncommitted close is not read
        pack = self._pack()
        said = self._section(pack)
        self.assertIn(self.UNCOVERED, said)
        self.assertIn("since release 6.3.0", said)
        self.assertEqual(["### BG0010: A small fix", "### BG0011: A small fix"],
                         [ln for ln in said.splitlines() if ln.startswith("### ")])
        self.assertEqual(section(pack, "BG0010")[2:4], [
            f"- Commit: closed at `{closed[:12]}`, its change measured from `{base[:12]}`.",
            "- Independent review: qa-seat APPROVE (2026-11-20)."])
        self.assertIn("- Independent review: none recorded.", section(pack, "BG0011"))
        self.assertLess(pack.index("-risk changes\n"), pack.index(self.HEADING))
        self.assertLess(pack.index(self.HEADING), pack.index("## Known issues not tied"))

    def test_none_an_older_one_and_an_older_pack(self) -> None:
        """AC2. MUTANTS: an empty section is left out; every small change ever closed is listed;
        an older pack is compared with the section in it; the check drops the section for a
        current pack too."""
        import release_cut  # noqa: PLC0415 - the tag check's own reader of the pack

        base, _closed = self._small("BG0010")
        self._release("6.3.0", None, "v6.3.0")
        self._bug("BG0010", "Verified", base)
        self._commit("verify BG0010")
        pack = self._pack()
        self.assertIn("None: no change took the small-change path to a delivered status since "
                      "release 6.3.0.", self._section(pack))
        self.assertNotIn("BG0010", pack)
        sha = self._commit("the pack")
        self.assertIsNone(release_cut._pack_refusal(self.root, sha, "6.4.0"), "a fresh pack")
        whole = f"{self.HEADING}{self._section(pack)}\n"
        self.assertIn(whole, pack)
        for stamp in ("evidence_schema: 1.14\n\n", ""):
            older = re.sub(r"evidence_schema: \d+\.\d+\n\n", stamp, pack).replace(whole, "")
            write(self.root, PACK_REL, older)
            sha = self._commit("an earlier pack")
            self.assertIsNone(release_cut._pack_refusal(self.root, sha, "6.4.0"), stamp)
        # control: a pack under the current annex with the section cut out is stale
        write(self.root, PACK_REL, pack.replace(whole, ""))
        sha = self._commit("a pack that hides the section")
        self.assertIn("reads differently", release_cut._pack_refusal(self.root, sha, "6.4.0"))

    def test_a_projects_own_status_is_read_from_its_committed_config(self) -> None:
        """A unit that moves from a status only this project declares to Fixed closes there.
        MUTANT: the config is not read, so the declared status is unknown and `Done` is not."""
        write(self.root, "sdlc-studio/.config.yaml", "status_vocab:\n  bug: [Fixed in lab]\n")
        self._release("6.3.0", None, "v6.3.0")
        base, _first = self._small("BG0010", status="Fixed in lab")
        closed = self._small("BG0010")[1]
        said = section(self._pack(), "BG0010")
        self.assertEqual(1, sum(ln.startswith("- Commit:") for ln in said), said)
        self.assertIn(closed[:12], "\n".join(said))

    def test_the_pack_reads_the_same_before_and_after_the_cut_records_it(self) -> None:
        """MUTANT: the newest record is always the previous release, so a pack built before the
        cut goes stale when the cut records its own version."""
        import release_cut  # noqa: PLC0415

        self._release("6.3.0", None, "v6.3.0")
        self._small("BG0010")
        self.assertIn("### BG0010", self._section(self._pack()))
        self._commit("the pack")
        self._release("6.4.0", "v6.3.0")
        self.assertIsNone(release_cut._pack_refusal(self.root, head(self.root), "6.4.0"))

    def test_an_untagged_or_unreadable_previous_release(self) -> None:
        """MUTANTS: a release with no tag is read as no release; one that cannot be placed, or a
        damaged record, builds a pack that leaves the changes unsaid. Control: no release record
        at all lists the change over the whole history."""
        self._small("BG0010")
        self.assertIn("in the project's history", self._section(self._pack()))
        self._release("6.2.0", None)
        self._small("BG0011")
        said = self._section(self._pack())
        self.assertIn("### BG0011", said)
        self.assertNotIn("BG0010", said)
        # a tag with no leading v is the release's own, so a change after its record and before
        # its tag shipped in it. MUTANT: only `v6.2.0` is looked for.
        gitutil.git(["tag", "6.2.0"], self.root)
        self._small("BG0012")
        said = self._section(self._pack())
        self.assertIn("### BG0012", said)
        self.assertNotIn("BG0011", said)
        kept = (self.root / self.RELEASES).read_text(encoding="utf-8")
        for text, says in ((kept + '{"version": "6.4.0", "previous": "v9.9.9"}\n', "9.9.9"),
                           (kept + "not json\n", "cannot be read")):
            write(self.root, self.RELEASES, text)
            self._commit("a record")
            (self.root / PACK_REL).unlink(missing_ok=True)
            proc = run_pack(self.root, "RPT0001")
            self.assertNotEqual(proc.returncode, 0, proc.stdout)
            self.assertIn(says, proc.stderr)
            self.assertFalse((self.root / PACK_REL).exists())

    def test_every_close_since_the_release_is_named_and_none_before_it(self) -> None:
        """A bug closed before the release, then reopened and closed on the path twice after it:
        one entry that names both later closes. MUTANTS: only the last, or the first, close is
        named; the unit is skipped as old; the close before the release is named."""
        self._small("BG0010")
        self._release("6.3.0", None, "v6.3.0")
        twice = [self._small("BG0010"), self._small("BG0010")]
        said = section(self._pack(), "BG0010")
        self.assertEqual([f"- Commit: closed at `{closed[:12]}`, its change measured from "
                          f"`{base[:12]}`." for base, closed in twice],
                         [ln for ln in said if ln.startswith("- Commit:")])
        self.assertNotIn("reopened", "\n".join(said))
        next((self.root / "sdlc-studio/bugs").glob("BG0010*")).unlink()
        self._commit("remove BG0010's file")
        said = "\n".join(section(self._pack(), "BG0010"))
        self.assertIn("the unit's file was removed", said)
        self.assertNotIn("reopened", said)

    def test_a_small_change_after_a_signed_run_is_listed_as_unsigned(self) -> None:
        """MUTANT: a unit in a named report is left out, so the change made after its signature
        reads as covered by it. A story, so MUTANT: only bugs are listed."""
        self._release("6.3.0", None, "v6.3.0")
        base = head(self.root)
        write(self.root, S2, US0002.replace("> **Points:** 2",
                                            f"> **Points:** 2\n> **Small-change:** {base}"))
        closed = self._commit("reopened, changed and closed on the path in one commit")
        pack = self._pack()
        self.assertGreater(pack.count("### US0002"), 1, "the run's delivery and the small change")
        said = self._section(pack)
        self.assertIn(f"closed at `{closed[:12]}`", said)
        self.assertIn("its signature covers that delivery, not this change", said)

    def test_a_small_change_later_reopened_or_taken_by_a_run_is_still_listed(self) -> None:
        """MUTANTS: units are chosen by their status, or their field, at the release commit."""
        self._release("6.3.0", None, "v6.3.0")
        base, closed = self._small("BG0010")
        self._bug("BG0010", "Open", base)
        self._commit("reopen BG0010")
        _base, taken = self._small("BG0011")
        self._bug("BG0011", "In Progress", None)
        self._commit("a run takes BG0011 and clears the field")
        said = self._section(self._pack())
        self.assertIn(f"closed at `{closed[:12]}`, its change measured from `{base[:12]}`", said)
        self.assertIn("reopened: it is Open in this release", said)
        self.assertIn(f"closed at `{taken[:12]}`", said)
        self.assertIn("reopened: it is In Progress in this release", said)
        self._bug("BG0011", "Fixed", None)
        self._commit("an unreported run delivers BG0011")
        self.assertIn(f"closed at `{taken[:12]}`", self._section(self._pack()))


if __name__ == "__main__":
    unittest.main()
