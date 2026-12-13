"""The three branches of `sprint_report._stamp_harness` and its use on the page.

`CopilotRunWordingTests` pins the wording a copilot-metered run gets, but it patches the token
total's `meters` and passes stamps that all name one harness with a count, so three branches
behind it changed without a test failing: the legacy baseline as a reading, the filter that
keeps only readings carrying a count, and the page naming the harness from the metered window
rather than from every stamp the record holds.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sprint_report as sr  # noqa: E402
from lib import run_state  # noqa: E402
import test_sprint_report as tsr  # noqa: E402

STAMPS, BASELINE = run_state.TOKEN_STAMPS, run_state.TOKEN_BASELINE
COPILOT = {"harness": "copilot", "tokens": 900}
CLAUDE = {"harness": "claude", "tokens": 900}
IN_WINDOW, AFTER_WINDOW = "2026-07-16T01:00:00Z", "2026-07-17T09:00:00Z"
WINDOW_END = "2026-07-16T12:00:00Z"


class StampHarnessBranchTests(unittest.TestCase):

    def test_a_legacy_baseline_alone_names_its_harness(self) -> None:
        # No stamp at all: the baseline is the only reading, and it is not Claude's.
        self.assertEqual("copilot", sr._stamp_harness({BASELINE: COPILOT}))

    def test_a_legacy_baseline_of_another_harness_than_the_stamps_gives_none(self) -> None:
        self.assertEqual("", sr._stamp_harness({STAMPS: [dict(CLAUDE)], BASELINE: COPILOT}))

    def test_a_claude_baseline_names_no_other_harness(self) -> None:
        self.assertEqual("", sr._stamp_harness({BASELINE: CLAUDE}))

    def test_a_countless_stamp_is_not_a_reading(self) -> None:
        # A countless Claude stamp beside a counted copilot one: only the copilot one reads.
        got = sr._stamp_harness({STAMPS: [{"harness": "claude"}, dict(COPILOT)]})
        self.assertEqual("copilot", got)

    def test_a_run_whose_only_copilot_stamp_is_countless_names_none(self) -> None:
        self.assertEqual("", sr._stamp_harness(
            {STAMPS: [{"harness": "copilot", "tokens": None}, dict(CLAUDE)]}))
        self.assertEqual("", sr._stamp_harness({STAMPS: [{"harness": "copilot"}]}))

    def test_a_countless_baseline_is_not_a_reading(self) -> None:
        self.assertEqual("", sr._stamp_harness({BASELINE: {"harness": "copilot"}}))

    def test_a_stamp_of_another_harness_after_the_window_leaves_the_remedy(self) -> None:
        def remedy(after: dict | None) -> str:
            with tempfile.TemporaryDirectory() as d:
                root = Path(d)
                tsr.UnpricedUnitIsAGapTests._run(self, root)
                path = root / "sdlc-studio" / ".local" / "run-state.json"
                state = json.loads(path.read_text(encoding="utf-8"))
                state[STAMPS] = [{**COPILOT, "at": IN_WINDOW}] + (
                    [{**after, "at": AFTER_WINDOW}] if after else [])
                path.write_text(json.dumps(state), encoding="utf-8")
                real = run_state.run_token_total
                bare = lambda *a, **k: {**real(*a, **k), "meters": []}  # noqa: E731
                with mock.patch.object(run_state, "run_token_total", bare):
                    secs = {s["key"]: s for s in sr.build_report(
                        root, "RETRO0001", window_end=WINDOW_END)["sections"]}
            return next(r["eu_priced"]["reason"] for r in secs["estimates"]["unit_rows"]
                        if r["unit_id"]["value"] == "US0102")

        alone, later = remedy(None), remedy(dict(CLAUDE))
        self.assertIn("--tokens N", alone)
        self.assertNotIn("--agent", alone)
        self.assertEqual(alone, later)


class StampHarnessOrderTests(unittest.TestCase):
    """The single-harness rule holds whichever harness reads first, and a count of 0 reads."""

    def test_two_harnesses_name_none_in_either_order(self) -> None:
        # The non-Claude stamp first puts copilot at the head of the named list, so only the
        # one-harness rule, not the Claude check, keeps it from being named.
        self.assertEqual("", sr._stamp_harness({STAMPS: [dict(COPILOT), dict(CLAUDE)]}))
        self.assertEqual("", sr._stamp_harness({STAMPS: [dict(CLAUDE), dict(COPILOT)]}))
        self.assertEqual("", sr._stamp_harness({STAMPS: [dict(COPILOT)], BASELINE: CLAUDE}))

    def test_a_zero_token_stamp_is_a_reading(self) -> None:
        zero = {"harness": "copilot", "tokens": 0}
        self.assertEqual("copilot", sr._stamp_harness({STAMPS: [dict(zero)]}))
        self.assertEqual("copilot", sr._stamp_harness({BASELINE: dict(zero)}))
        # A zero-count Claude stamp still reads, so it makes the run mixed.
        self.assertEqual("", sr._stamp_harness(
            {STAMPS: [dict(COPILOT), {"harness": "claude", "tokens": 0}]}))


if __name__ == "__main__":
    unittest.main()
