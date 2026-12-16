"""The evidence pack groups its changes by risk class, high first (US1251).

Each test drives `release_cut.py evidence-pack` in a throwaway git repository of its own, whose
units carry a committed `Risk-class` and whose verdict ledger holds the seats' verdicts.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/evidence_pack.py
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gitutil  # noqa: E402
from test_evidence_pack_build import (  # noqa: E402
    LEDGER_HEAD, PACK_REL, report, run_pack, seal, section, signature, unit_file, verdict_row,
    write)

LEDGER = "sdlc-studio/reviews/critic-verdicts.md"
UNITS = (("US0001", "standard", "A standard change"), ("US0002", "high", "A high change"),
         ("US0003", "elevated", "An elevated change"), ("US0004", "high", "Another high change"))


def path_of(unit: str) -> str:
    return f"sdlc-studio/stories/{unit}-unit.md"


def with_class(unit: str, title: str, klass: str | None) -> str:
    text = unit_file(unit, title)
    return text if klass is None else text.replace(
        "> **Points:** 1\n", f"> **Points:** 1\n> **Risk-class:** {klass}\n")


def build(root: Path, units=UNITS, verdicts: str = "") -> str:
    """Commit one signed report delivering `units` (listed in the order given) and run the pack."""
    gitutil.git(["init", "-q"], root)
    for unit, klass, title in units:
        write(root, path_of(unit), with_class(unit, title, klass))
    write(root, LEDGER, LEDGER_HEAD + verdicts)
    seal(root, report("RPT0001", [(u, path_of(u), 1, "delivered") for u, _, _ in units],
                      signature("RPT0001")))
    gitutil.git(["add", "-A"], root)
    gitutil.git(["commit", "-q", "-m", "fixture"], root)
    proc = run_pack(root, "RPT0001")
    assert proc.returncode == 0, proc.stderr
    return (root / PACK_REL).read_text(encoding="utf-8")


def headings(pack: str) -> list[str]:
    return [ln for ln in pack.splitlines() if ln.startswith("#") and not ln.startswith("# ")]


class RiskGroupTests(unittest.TestCase):
    def test_changes_are_grouped_by_class_with_high_first(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            pack = build(Path(d))
            self.assertEqual(headings(pack)[:6], [
                "## High-risk changes", "### US0002: A high change",
                "### US0004: Another high change", "## Elevated-risk changes",
                "### US0003: An elevated change", "## Standard-risk changes"])
            self.assertEqual(sum(ln.startswith("### US0001") for ln in pack.splitlines()), 1)
        with tempfile.TemporaryDirectory() as d:
            pack = build(Path(d), (("US0001", "standard", "S"), ("US0002", "high", "H")))
            self.assertNotIn("Elevated-risk", pack, "a class with no change has no heading")

    def test_a_high_risk_change_states_its_second_seat_verdict(self) -> None:
        rows = (verdict_row("US0002", "APPROVE", "qa-seat", "builder-a", "2026-11-02")
                + verdict_row("US0002", "REJECT", "eng-seat", "builder-a", "2026-11-03")
                + verdict_row("US0001", "APPROVE", "qa-seat", "builder-a", "2026-11-02"))
        with tempfile.TemporaryDirectory() as d:
            pack = build(Path(d), verdicts=rows)
            high = section(pack, "US0002")
            self.assertIn("- Independent review: qa-seat APPROVE (2026-11-02).", high)
            self.assertIn("- Second seat verdict: eng-seat REJECT (2026-11-03).", high)
            self.assertEqual(sum("eng-seat" in ln for ln in high), 1)
            self.assertEqual(sum("qa-seat" in ln for ln in high), 1)
            std = section(pack, "US0001")
            self.assertIn("- Independent review: qa-seat APPROVE (2026-11-02).", std)
            self.assertFalse([ln for ln in std if "Second seat" in ln])

    def test_a_missing_second_seat_verdict_is_stated(self) -> None:
        rows = (verdict_row("US0002", "APPROVE", "qa-seat", "builder-a", "2026-11-02")
                + verdict_row("US0004", "APPROVE", "qa-seat", "builder-a", "2026-11-02")
                + verdict_row("US0004", "APPROVE", "builder-a", "builder-a", "2026-11-03"))
        with tempfile.TemporaryDirectory() as d:
            pack = build(Path(d), verdicts=rows)
            for unit in ("US0002", "US0004"):
                line = [ln for ln in section(pack, unit) if ln.startswith("- Second seat")]
                self.assertEqual(len(line), 1, unit)
                self.assertIn("none recorded", line[0])

    def test_an_unknown_class_reads_standard_and_the_commit_decides(self) -> None:
        units = (("US0001", None, "No class"), ("US0002", "standard", "Edited later"))
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            build(root, units)
            write(root, path_of("US0002"), with_class("US0002", "Edited later", "high"))
            proc = run_pack(root, "RPT0001")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            pack = (root / PACK_REL).read_text(encoding="utf-8")
            self.assertEqual(headings(pack)[:3], [
                "## Standard-risk changes", "### US0001: No class", "### US0002: Edited later"])
            self.assertIn("- Risk class: standard (the unit's committed file records no class).",
                          section(pack, "US0001"))
            self.assertFalse([ln for ln in section(pack, "US0002") if ln.startswith("- Risk class")])


if __name__ == "__main__":
    unittest.main()
