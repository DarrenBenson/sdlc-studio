# BG1973: The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:18Z

## Summary

`test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates` (`.claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py` ~235, class LandCommitTimeoutKillsHooksTests) starts a daemon thread, `_interrupt_once_started`, that waits up to 30 seconds for `child.pid` and then sends SIGINT to the whole test process. The test joins it for only 10 seconds. When the child is slow to start (or `_bounded` ends first), the test finishes, the thread survives, and its SIGINT lands in the next test on that worker. It hit `test_lean_release_verify_ceiling` twice under a parallel xdist run during BG1961's land.

## Steps to Reproduce

1. Read .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py ~235-252: deadline 30 s in the thread, `timer.join(10)` in the test, and an unconditional `os.kill(os.getpid(), signal.SIGINT)` after the wait.
2. Run the suite under xdist on a loaded host: an unrelated later test on the same worker fails with KeyboardInterrupt.

## Proposed Fix

Make the timer cancellable: use a `threading.Event` the test sets in a `finally`, have the thread send SIGINT only if the event is unset and the child started, and join without a shorter bound than the thread's own deadline (or fail the test if the thread is still alive).

## Acceptance Criteria

- [ ] **AC1** Given the Ctrl-C test's timer, driven deterministically (an injected short deadline or a child that never starts, no real 30 second wait), when the test ends, then the timer thread has stopped without sending SIGINT, and the existing Ctrl-C test joins its timer for no less than the timer's own deadline, so no later test in the process receives one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_the_ctrl_c_timer_never_fires_after_its_test_ends
  - **Verified:** yes (2026-12-14)

## Impact

A random, hard-to-attribute red on whichever test follows, which wastes gate runs and erodes trust in red results. Medium.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-14 | Claude (orchestrator) | Acceptance criteria tightened at plan from the opening goal panel: each fix covers every path the defect reaches (BG1969 dry runs and whitespace; BG1970 the converse container close, ordered items, comment openers and same-container controls; BG1973 a deterministic timer and the join bound) |
