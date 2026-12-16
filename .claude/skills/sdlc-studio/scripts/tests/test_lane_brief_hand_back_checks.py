"""US1366: `sprint.py lane brief` tells a builder what the land and commit gates will check.

The brief states the self-check's claim-surface rules for the unit (a fragment claim required,
or the fragment path not a surface and the changelog claim on `CHANGELOG`; a `.py` path never a
surface) and prints the command that lists the commit's own test selection. The builder card
names the shared stash stack and the Reading Guide drift. The brief tests drive `sprint.py lane
brief` in-process against a throwaway project; the card test reads this repository's template.
"""
# test-census-subject: .claude/skills/sdlc-studio/scripts/sprint.py
from __future__ import annotations

import contextlib
import io
import os
import re
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import loader  # noqa: E402

critic = loader.load_script("critic")
sprint = loader.load_script("sprint")
from lib import run_state, sdlc_md  # noqa: E402

# parents: [0] tests [1] scripts [2] the shipped skill.
SKILL = Path(__file__).resolve().parents[2]
CARD = SKILL / "templates" / "agents" / "sdlc-builder.md"
BATCH = ("US0101", "US0102")
AFFECTS = {"US0101": "src/app.py, tests/test_app.py, changelog.d/",
           "US0102": "src/app.py, tests/test_app.py, changelog.d/US0102.md"}
SELECTION = "gate.py --root . --suite-decision --staged"


def _project(d: str) -> Path:
    root = Path(d) / "repo"
    stories = root / "sdlc-studio" / "stories"
    stories.mkdir(parents=True)
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    for uid in BATCH:
        (stories / f"{uid}-x.md").write_text(
            f"# {uid}: x\n\n> **Status:** Ready\n> **Affects:** {AFFECTS[uid]}\n"
            "> **Points:** 2\n\n## Acceptance Criteria\n\n### AC1: it holds\n\n"
            "- **Verify:** file src/app.py\n", encoding="utf-8")
    run_state.open_run(root, batch=list(BATCH), goal="g")
    return root


def _brief(root: Path, uid: str) -> str:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = sprint.main(["lane", "brief", "--units", uid, "--root", str(root)])
    if rc != 0:
        raise AssertionError(f"lane brief refused ({rc}): {err.getvalue()}")
    return out.getvalue()


def _listed_surfaces(out: str) -> list[str]:
    found = re.findall(r"- surface: (.*?); ruling: ", out)
    if len(found) != 1:
        raise AssertionError(f"expected one surface list, found {found}:\n{out}")
    return found[0].split("; ")


class LaneBriefHandBackChecksTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        transcripts = Path(self._tmp.name) / "transcripts"
        transcripts.mkdir()
        env = unittest.mock.patch.dict(os.environ,
                                       {run_state.TRANSCRIPTS_ENV: str(transcripts)})
        env.start()
        self.addCleanup(env.stop)
        self.root = _project(self._tmp.name)

    @staticmethod
    def _rules(out: str) -> str:
        lines = [ln for ln in out.splitlines() if ln.startswith("  Claim-surface rules")]
        if len(lines) != 1:
            raise AssertionError(f"expected one rules line:\n{out}")
        return lines[0]

    def test_the_brief_states_the_claim_surface_rules_for_the_unit(self) -> None:
        """AC1. MUTANTS: the fragment rule printed for a unit that names only the directory;
        the directory rule printed for a unit that names its fragment; the `.py` rule dropped;
        the listed surfaces retyped rather than read from `critic.claim_surfaces`."""
        with_fragment, dir_only = _brief(self.root, "US0102"), _brief(self.root, "US0101")
        rules_a, rules_b = self._rules(with_fragment), self._rules(dir_only)
        self.assertIn("changelog.d/US0102.md is required", rules_a)
        self.assertNotIn("is not a surface", rules_a)
        self.assertIn("is not a surface", rules_b)
        self.assertIn("`CHANGELOG`", rules_b)
        self.assertNotIn("is required", rules_b)
        for rules in (rules_a, rules_b):
            self.assertIn("never a claim surface", rules)
            self.assertIn(".py", rules)
        for out, uid in ((with_fragment, "US0102"), (dir_only, "US0101")):
            unit = self.root / "sdlc-studio" / "stories" / f"{uid}-x.md"
            affects = sdlc_md.affects_files(unit.read_text(encoding="utf-8"))
            required, optional = critic.claim_surfaces(affects)
            self.assertEqual([*required, *optional], _listed_surfaces(out))
            self.assertNotIn("src/app.py", _listed_surfaces(out))
        self.assertIn("changelog.d/US0102.md", _listed_surfaces(with_fragment))
        self.assertNotIn("changelog.d/", _listed_surfaces(dir_only))

    def test_the_brief_prints_the_commits_own_selection_command(self) -> None:
        """AC2. MUTANTS: the command dropped; `--staged` dropped from it; the run-every-module
        instruction dropped, so only the unit's own modules are named."""
        for uid in BATCH:
            out = _brief(self.root, uid)
            self.assertEqual(1, out.count(SELECTION), out)
            line = next(ln for ln in out.splitlines() if SELECTION in ln)
            self.assertIn("every module it selects", line)
            self.assertIn("not only", line)

    def test_the_brief_names_the_builder_agent_and_caps_its_hand_back(self) -> None:
        """US1456 AC1. MUTANTS: the hand-back line dropped, or moved off the end; `sdlc-builder`
        unnamed; the `general-purpose` fallback dropped; the three-line cap or the word cap
        dropped; the hand-in folder as the detail's destination dropped."""
        for uid in BATCH:
            lines = _brief(self.root, uid).rstrip("\n").splitlines()
            hand_back = [ln for ln in lines if ln.startswith("  Hand-back:")]
            self.assertEqual(1, len(hand_back), lines)
            self.assertEqual(hand_back[0], lines[-1], "the hand-back line closes the brief")
            line = hand_back[0]
            self.assertIn("spawn the builder as `sdlc-builder`", line)
            self.assertIn("`general-purpose` only on a harness with no agent config", line)
            self.assertIn("at most three lines and about 120 words", line)
            self.assertIn("the unit, the outcome and the hand-in path", line)
            self.assertIn("sdlc-studio/.local/lane/", line)
            self.assertIn("not into its return", line)

    def test_the_builder_card_names_the_shared_stash_and_the_reading_guide_drift(self) -> None:
        """AC3. MUTANTS: the stash rule dropped; the shared-stack reason dropped; the commit
        instead dropped; the `docgen.py reading-guides` instruction dropped."""
        text = " ".join(CARD.read_text(encoding="utf-8").split())
        self.assertIn("Never use `git stash` in a lane worktree", text)
        self.assertIn("shares one stash stack", text)
        self.assertIn("commit work in progress instead", text)
        self.assertIn("docgen.py reading-guides", text)
        self.assertIn("after moving a heading in a reference page", text.lower())


def test_a_labelled_criterion_heading_is_parsed():
    """BG2009: a label between the number and the colon still heads a criterion for the lane."""
    story = ("## Acceptance Criteria\n\n"
             "### AC1 (invariant): the rule holds\n- **Verify:** shell true\n\n"
             "### AC2a (error path) : spaced colon is prose\n\n"
             "### AC3: plain\n- **Verify:** shell false\n")
    blocks = sprint._lane_ac_blocks(story)
    assert [(b["ac"], b["title"], b["verifier"]) for b in blocks] == [
        ("AC1", "(invariant): the rule holds", "shell true"),
        ("AC3", "plain", "shell false")]


if __name__ == "__main__":
    unittest.main()
