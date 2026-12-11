# BG1738: A run whose sessions all run on Claude and hold their subagents drops a claude -p lane run's delegated total

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG1738.md
> **Evidence:** run twenty-five, lane RS repair hand-back and qa probe
> **Created:** 2026-11-24
> **Created-by:** sdlc-studio file
> **Raised-by:** Sam Eriksson (qa); persona; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-24T13:35:41Z

## Summary

When every session reading in a run includes its subagents, retro.py (`whole` at retro.py:2930) and `sprint_report.py` (near 3803) add no supplied delegated total at all. A lane run launched with `sprint lane run --harness claude` is its own `claude -p` session, in no reading, so its tokens reach the run only through its delegated record, which is then dropped: the run's Tokens figure and cost understate it. Base behaves the same. Found by the BG1204 round-one repair builder and confirmed by the qa seat's probe in run twenty-five.

## Steps to Reproduce

1. A run whose Claude session stamps include subagents. 2. A `claude -p` lane run records its delegated total through `sprint lane return`. 3. Read the run's total: the lane run's tokens are missing.

## Proposed Fix

Add a delegated record that no reading can hold (an untagged lane-run record) even when every reading includes its subagents; keep excluding in-session subagent records.

## Acceptance Criteria

- [ ] **AC1** Given a run whose session stamps all include their subagents and a lane-run delegated record (untagged, provenance `lanes.HARNESS_OUTPUT`, as `sprint lane run` writes on return), when `retro.py` captures the run's actual, then its token total includes the lane run's tokens and its basis names the lane-run total as added. Fails on: the lane run's tokens missing from the total.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::LaneRunDelegatedTotalTests::test_lane_run_total_added_when_every_reading_holds_subagents
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given the same run, when `sprint_report.py` composes the page, then `tokens_total` and the Tokens actual include the lane run's tokens and equal the retro's figure. Fails on: the report and the retro disagreeing, or either dropping the lane-run total.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDelegatedTotalTests::test_lane_run_total_added_when_every_reading_holds_subagents
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given the same stamps and an in-session subagent's delegated record (untagged, not a lane run), when either script totals the run, then that record is still left out as already in the reading. Fails on: an in-session subagent's spend counted twice.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::LaneRunDelegatedTotalTests::test_in_session_subagent_record_still_excluded
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-24 | Sam Eriksson (qa) | Filed |
| 2026-11-25 | sdlc-studio | Retitled: was "A Claude-only run whose sessions all hold their subagents drops a claude -p lane run's delegated total" |
| 2026-12-06 | audit ruling | Fixed with US1184 under CR0653 (D0694): the same whole-run branch in retro.py; this bug closes when that story lands. |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
