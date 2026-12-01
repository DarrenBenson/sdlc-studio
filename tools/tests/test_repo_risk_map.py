"""US1364: in this repository only the gate files are high risk (D0672).

D0520 (US1313) declared the component map `risk.components` in `sdlc-studio/.config.yaml`, keyed
by the repository-relative paths a unit's Affects names, so the criteria's `scripts/gate.py` is
`.claude/skills/sdlc-studio/scripts/gate.py` here. D0672 keeps the high class, and so a second
review seat, only for `gate.py` and the hooks under `.githooks`; `critic.py`, `transition.py`,
`sprint.py` and `verify_ac.py` fall to the elevated class of the rest of the skill's scripts,
and everything else is standard. This module reads the repository's own config, so it lives
here, where nothing installs.

Run from the repo root:
    python3 -m unittest discover -s tools/tests
"""
# test-census-subject: sdlc-studio/.config.yaml
from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / ".claude" / "skills" / "sdlc-studio" / "scripts"

sys.path.insert(0, str(SCRIPTS))
import critic  # noqa: E402
from lib import risk_class  # noqa: E402

SKILL_SCRIPTS = ".claude/skills/sdlc-studio/scripts"

#: The gate files D0672 keeps high, each a path the tree holds today. HAND-MAINTAINED ON PURPOSE:
#: this list is the assertion D0672 makes, not a mirror of a set the tree owns.
HIGH = (f"{SKILL_SCRIPTS}/gate.py", ".githooks/pre-push", ".githooks/pre-commit",
        ".githooks/commit-msg")
#: The rest of the skill's scripts, the four D0672 moves down among them. `sprint_report.py`
#: shares the stem of `sprint.py`, so a prefix that matched a sibling path would misread it.
ELEVATED = tuple(f"{SKILL_SCRIPTS}/{name}" for name in
                 ("critic.py", "transition.py", "sprint.py", "verify_ac.py", "refine.py",
                  "sprint_report.py", "lib/risk_class.py"))
#: Everything else, including the skill's own pages and this repository's CI guards.
STANDARD = ("docs/evidence.md", ".claude/skills/sdlc-studio/help/sprint.md",
            "tools/gate_timing.py", "sdlc-studio/.config.yaml")

_BUG = ("# BG9999: a gate passes work it never judged\n\n> **Status:** Open\n"
        "> **Severity:** High\n> **Affects:** {affects}\n\n## Summary\n\nA summary.\n")


class RepoRiskMapTests(unittest.TestCase):

    def test_only_the_gate_files_are_high(self) -> None:
        """AC3. Mutants: one of the four scripts D0672 moves down left high; gate.py or .githooks
        mapped below high or left out; a misspelt class, which the reader keeps as standard with
        a note; a prefix naming a path the tree no longer holds. A bug's class is the map's, so a
        bug touching gate.py reads high and the same bug touching critic.py reads elevated.
        US1313 AC1, re-stated under D0672, names this test too."""
        rmap = risk_class.load_map(REPO)
        self.assertTrue(rmap.declared, "sdlc-studio/.config.yaml declares no risk.components")
        self.assertEqual((), rmap.notes, "the map reads with notes, so an entry is not honoured")
        self.assertEqual({f"{SKILL_SCRIPTS}/gate.py", ".githooks"},
                         {p for p, c in rmap.components.items() if c == "high"},
                         "the map's high entries are not exactly gate.py and .githooks")
        for prefix in rmap.components:
            with self.subTest(prefix=prefix):
                self.assertTrue((REPO / prefix).exists(),
                                f"the map names {prefix}, which this tree does not hold")
        for expected, paths in (("high", HIGH), ("elevated", ELEVATED), ("standard", STANDARD)):
            for path in paths:
                with self.subTest(path=path):
                    self.assertEqual(expected, rmap.classify([path])[0],
                                     f"{path} is not classed {expected}")
        for affects, expected in ((f"{SKILL_SCRIPTS}/gate.py", "high"),
                                  (f"{SKILL_SCRIPTS}/critic.py", "elevated")):
            with self.subTest(bug=affects):
                self.assertEqual(expected, critic.unit_risk_class(
                    REPO, _BUG.format(affects=affects)))

    def test_a_bug_touching_a_gate_reads_high(self) -> None:
        """US1313 AC2, re-stated under D0672. A bug carries no Risk-class stamp, so its class is
        the map's. Mutants: gate.py mapped below high, or no map at all, which reads every unit
        here as standard. The same bug touching only another script, or only a page, is the
        control on each side."""
        gate_bug = _BUG.format(affects=f"{SKILL_SCRIPTS}/gate.py, "
                                       f"{SKILL_SCRIPTS}/tests/test_gate.py")
        self.assertEqual("high", critic.unit_risk_class(REPO, gate_bug))
        self.assertEqual("elevated", critic.unit_risk_class(
            REPO, _BUG.format(affects=f"{SKILL_SCRIPTS}/refine.py")))
        self.assertEqual("standard", critic.unit_risk_class(
            REPO, _BUG.format(affects="docs/evidence.md")))


if __name__ == "__main__":
    unittest.main()
