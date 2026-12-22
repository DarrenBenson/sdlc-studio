"""The evidence pack is described in the versioned evidence annex (US1252).

Each test writes a pack with `release_cut.py evidence-pack` in a throwaway git repository and
reads it against the table under the annex's `## Evidence pack` heading.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/evidence_pack.py
from __future__ import annotations

import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
from test_evidence_pack_build import (  # noqa: E402
    LEDGER_HEAD, PACK_REL, head, report, run_pack, seal, signature, unit_file, verdict_row, write)

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
import release_cut  # noqa: E402
import sprint_report  # noqa: E402

ANNEX = SCRIPTS.parent / "reference-evidence-schema.md"
HEADING = "## Evidence pack"
LEDGER = "sdlc-studio/reviews/critic-verdicts.md"
UNITS = (("US0001", "standard", "A standard change"), ("US0002", "high", "A high change"),
         ("US0003", "elevated", "An elevated change"), ("US0004", None, "An unclassed change"))


def annex_rows() -> list[tuple[list[str], str]]:
    """(code spans of the first column, the Written cell) for each row under the heading."""
    lines = ANNEX.read_text(encoding="utf-8").splitlines()
    start = lines.index(HEADING)
    rows = []
    for ln in lines[start + 1:]:
        if ln.startswith("## "):
            break
        if ln.startswith("|") and not ln.startswith(("| ---", "| Heading")):
            cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
            assert len(cells) == 4 and all(cells), f"a row with no meaning or source: {ln}"
            rows.append((re.findall(r"`([^`]+)`", cells[0]), cells[3]))
    return rows


def pattern(label: str) -> re.Pattern:
    """A row's label as a regex over a pack line, a `<placeholder>` standing for any text."""
    return re.compile("^" + re.sub(r"<[^>]*>", ".+", re.escape(label)) + "$")


def written(root: Path, ticked_all: bool = False, known=(), units=UNITS) -> str:
    gitutil.git(["init", "-q"], root)
    for unit, klass, title in units:
        text = unit_file(unit, title)
        if klass:
            text = text.replace("> **Points:** 1\n", f"> **Points:** 1\n> **Risk-class:** {klass}\n")
        if unit == "US0001" and not ticked_all:
            text += "- [ ] **AC2:** Given more, when built, then it holds.\n"
        write(root, f"sdlc-studio/stories/{unit}-unit.md", text)
    write(root, LEDGER, LEDGER_HEAD + verdict_row("US0002", "APPROVE", "qa-seat", "b", "2026-11-02"))
    seal(root, report("RPT0001", [(u, f"sdlc-studio/stories/{u}-unit.md", 1, "delivered")
                                  for u, _, _ in units], signature("RPT0001"), known))
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "fixture"], root)
    proc = run_pack(root, "RPT0001")
    assert proc.returncode == 0, proc.stderr
    return (root / PACK_REL).read_text(encoding="utf-8")


def pack_labels(pack: str) -> tuple[set[str], set[str]]:
    """(headings, entry labels) the pack carries, the head's stamp line counted as a label.

    A line under the untied known-issues heading is a known-issue entry, not a label."""
    heads = {ln for ln in pack.splitlines() if ln.startswith("#")}
    labels: set[str] = set()
    untied = False
    for ln in pack.splitlines():
        if ln.startswith("#"):
            untied = ln == "## Known issues not tied to one change"
        elif m := re.match(r"^- ([^:]+):", ln):
            if untied:
                assert re.match(r"^- .+: .+\.$", ln), f"an untied entry: {ln}"
            else:
                labels.add(m[1])
    labels |= {"evidence_schema"} if re.search(r"(?m)^evidence_schema: ", pack) else set()
    return heads, labels


class PackAnnexTests(unittest.TestCase):
    def test_the_committed_663_pack_is_current_or_marked(self) -> None:
        """AC1, AC2. MUTANTS: the marker line removed; the stamp and the marker both absent."""
        pack = (SCRIPTS.parent.parent.parent.parent / "sdlc-studio" / "reports"
                / "evidence-pack-6.6.3.md").read_text(encoding="utf-8")
        stamped = re.search(r"(?m)^evidence_schema: \d+\.\d+$", pack) is not None
        marked = re.search(r"(?m)^Layout: this pack is the earlier layout\b", pack) is not None
        self.assertTrue(stamped or marked, "the 6.6.3 pack carries neither the stamp nor a line "
                                           "naming it as the earlier layout")
        if not stamped:
            self.assertNotRegex(pack, r"(?m)^## (High|Elevated|Standard)-risk changes$")

    def test_a_written_pack_conforms_to_the_annex(self) -> None:
        """AC1. MUTANTS: a label or heading the annex lacks; a row no pack carries."""
        rows = annex_rows()
        with tempfile.TemporaryDirectory() as d:
            pack = written(Path(d), known=(("BG0009", "P2", "A flaw no change names"),
                                           ("BG0010", "", "One with no priority")))
        self.assertIn("- BG0009 (P2): A flaw no change names.", pack, "premise: an untied issue")
        self.assertIn("not a label but a known-issue entry", " ".join(ANNEX.read_text(encoding="utf-8").split()),
                      "the annex documents an untied line as a known-issue entry")
        heads, labels = pack_labels(pack)
        self.assertNotIn("BG0009 (P2)", labels)
        listed = [(span, always) for spans, always in rows for span in spans]
        for found in sorted(heads | labels):
            self.assertTrue(any(pattern(span).match(found) for span, _ in listed),
                            f"the pack carries {found!r}, a row the annex lacks")
        for span, always in listed:
            carried = any(pattern(span).match(found) for found in heads | labels)
            if always == "always":
                self.assertTrue(carried, f"the annex lists {span!r} as always written")
        self.assertGreaterEqual(len(listed), 10, "the annex rows were read")
        self.assertIn("Criteria not ticked", labels, "premise: the fixture writes the optional rows")
        self.assertIn("Risk class", labels)
        self.assertIn("Second seat verdict", labels)

    def test_the_pack_states_the_annex_version(self) -> None:
        """AC2. MUTANTS: no stamp; a stamp unequal to the annex; a fresh pack read as stale."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            pack = written(root)
            stamp = re.search(r"(?m)^evidence_schema: (\d+\.\d+)$", pack)
            self.assertTrue(stamp, "the pack states evidence_schema in major.minor form")
            self.assertEqual(stamp[1], sprint_report.EVIDENCE_SCHEMA_VERSION)
            self.assertIn(f"> **Annex version {stamp[1]}.**", ANNEX.read_text(encoding="utf-8"))
            self.assertLess(pack.index("evidence_schema:"), pack.index("Built by"))
            rel = "sdlc-studio/reports/evidence-pack-6.4.0.md"
            gitutil.git(["add", "-A"], root)
            gitutil.git(["commit", "-q", "-m", "pack"], root)
            sha = head(root)
            self.assertIsNone(release_cut._pack_refusal(root, sha, "6.4.0"), "a fresh pack")
            old = re.sub(r"(?m)^evidence_schema: \d+\.\d+\n\n", "", pack)
            # a pack that old held no small-change section either
            old = re.sub(r"(?ms)^## Small changes, outside a run\n.*?(?=^## )", "", old)
            self.assertNotEqual(old, pack)
            (root / rel).write_text(old, encoding="utf-8")
            gitutil.git(["commit", "-qam", "older pack"], root)
            sha = head(root)
            self.assertIsNone(release_cut._pack_refusal(root, sha, "6.4.0"),
                              "a pack written before the stamp still reads")

    def test_the_annex_version_is_raised_for_the_pack(self) -> None:
        """AC3. MUTANTS: the version left at 1.8; the constant apart from the masthead."""
        annex = ANNEX.read_text(encoding="utf-8")
        masthead = re.search(r"> \*\*Annex version (\d+)\.(\d+)\.\*\*", annex)
        self.assertEqual((masthead[1], masthead[2]), ("1", "15"))
        self.assertEqual(sprint_report.EVIDENCE_SCHEMA_VERSION, "1.15")
        heading = annex[annex.index(HEADING):]
        heading = heading[:heading.index("\n| ")]
        self.assertRegex(" ".join(heading.split()),
                         r"a pack written before the stamp carries none and still reads")


class PackAnnexGapTests(unittest.TestCase):
    """BG2067: the annex's issue form, its Changes row and its conditional rows each bind the pack."""

    def written(self, **kwargs) -> str:
        with tempfile.TemporaryDirectory() as d:
            return written(Path(d), **kwargs)

    def test_an_issue_without_a_priority_has_no_parentheses(self) -> None:
        """AC2. MUTANTS: `_issue_text` keeping empty parentheses for a missing priority."""
        pack = self.written(known=(("BG0010", "", "One with no priority"),
                                   ("BG0011", "P3", "One with a priority")))
        lines = pack.splitlines()
        self.assertIn("- BG0010: One with no priority.", lines)
        self.assertIn("- BG0011 (P3): One with a priority.", lines)
        self.assertFalse([ln for ln in lines if ln.startswith("- BG0010") and "(" in ln])
        annex = " ".join(ANNEX.read_text(encoding="utf-8").split())
        self.assertIn("`- <id> (<priority>): <detail>.`, with the priority and its parentheses left out "
                      "when none is recorded", annex)

    def test_a_pack_with_no_delivery_conforms_to_the_annex(self) -> None:
        """AC3. MUTANTS: the `## Changes` row dropped or its condition changed; the heading unwritten."""
        rows = {span: always for spans, always in annex_rows() for span in spans}
        self.assertEqual(rows.get("## Changes"), "when no unit was delivered")
        pack = self.written(units=())
        heads, labels = pack_labels(pack)
        self.assertIn("## Changes", heads)
        self.assertIn("The named reports record no delivered unit.", pack.splitlines())
        for found in sorted(heads | labels):
            self.assertTrue(any(pattern(span).match(found) for span in rows),
                            f"the pack carries {found!r}, a row the annex lacks")
        for span in ("# Evidence pack: release <version>", "evidence_schema",
                     "## Known issues not tied to one change", "## Accountability"):
            self.assertEqual(rows[span], "always")
            self.assertTrue(any(pattern(span).match(f) for f in heads | labels), span)
        self.assertFalse([h for h in heads if h.startswith(("### ", "## High", "## Elevated", "## Standard"))])

    def test_conditional_rows_are_absent_when_their_condition_fails(self) -> None:
        """AC4. MUTANTS: a conditional row written always; a conditional Written cell changed to always."""
        rows = {span: always for spans, always in annex_rows() for span in spans}
        conditional = {"## High-risk changes": "when the class has a change",
                       "## Elevated-risk changes": "when the class has a change",
                       "## Changes": "when no unit was delivered",
                       "Criteria not ticked": "when one is unticked",
                       "Risk class": "when no class is recorded",
                       "Second seat verdict": "for a high-risk unit"}
        for span, cell in conditional.items():
            self.assertEqual(rows.get(span), cell, f"the annex row for {span!r}")
        pack = self.written(ticked_all=True, units=(("US0001", "standard", "A standard change"),))
        heads, labels = pack_labels(pack)
        for span in conditional:
            self.assertFalse(any(pattern(span).match(f) for f in heads | labels),
                             f"{span!r} is written though its condition fails")
        self.assertIn("## Standard-risk changes", heads)
        self.assertEqual(rows["## Standard-risk changes"], "when the class has a change")


if __name__ == "__main__":
    unittest.main()
