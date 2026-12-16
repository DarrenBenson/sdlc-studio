# BG2001: The Ctrl-C lane-land test's timer.stop() call site is unpinned

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py
> **Evidence:** v6.6.2 run, BG1973 review
> **Distinct-from:** BG1973
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:40Z

## Summary

BG1973 AC1 says the existing Ctrl-C test joins its timer for no less than the timer's own deadline. That is pinned only on the `_CtrlCTimer.stop` helper. Replacing `timer.stop()` with `timer.thread.join(10)` in `test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates` (`.claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py`:279) leaves the AC1 Verify green, so a later edit can revert the call site unnoticed.

## Steps to Reproduce

1. In a scratch copy, replace `timer.stop()` at test_lane_land_commit_timeout_group.py:279 with `timer.thread.join(10)`.
2. Run BG1973 AC1's Verify: it passes.

## Proposed Fix

Add a test that reads the Ctrl-C test's source (or wraps `_CtrlCTimer`) and fails when the test does not call `stop()` on its timer.

## Acceptance Criteria

- [ ] **AC1** Given the Ctrl-C test with its `timer.stop()` replaced by a bounded thread join, when the module runs, then a test fails naming the call site
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::CtrlCTimerTests::test_the_ctrl_c_test_stops_its_timer
  - **Verified:** yes (2026-12-16)

## Impact

The flake BG1973 fixed can return through an innocent edit to the test.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
