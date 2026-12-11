# BG1882: `meter_codex` reads a finished run whose outcome still says running as open, so a new run inherits its skip set and reports NOT ATTRIBUTABLE

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/meter_codex.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1283 review (RUN-01M9G9F2), new, non-blocking
> **Distinct-from:** BG1283

## Summary

`lib/meter_codex.py` `_reference` (~194) treats any state whose `outcome` is `running` as the open run. `run_state._is_spent` (`run_state.py` ~938) says a run whose outcome still reads `running` but which carries a close artefact (`ended_at`, a handoff) is finished. The two disagree, so after such a run the next run's Codex reading takes the previous run's start time and its first reading's skipped-thread set, and the reading is reported NOT ATTRIBUTABLE.

## Steps to Reproduce

1. Leave a run state with `outcome: running` and `ended_at` set.
2. Take a Codex reading: `_reference` returns that run's start and skip set rather than now and none.

## Proposed Fix

Have `_reference` ask `run_state._is_spent` (or a shared public predicate) whether the run is open, so the meter and the run state agree, pinned by a test with a spent-but-running state.

## Acceptance Criteria

- [ ] **AC1** Given a run state whose outcome is running but which carries `ended_at`, when `meter_codex` judges a missing rollout, then it uses the time now and no inherited skip set, as for no open run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py::ReferenceSpentRunTests::test_a_spent_run_still_marked_running_is_not_the_open_run
  - **Verified:** yes (2026-12-11)

## Impact

A Codex run after an interrupted close is reported unattributable, so its cost is missing from the page for a reason the operator cannot see.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
