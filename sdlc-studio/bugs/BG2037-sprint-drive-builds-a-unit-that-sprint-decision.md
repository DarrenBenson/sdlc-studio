# BG2037: sprint drive builds a unit that sprint decision defer --block holds Blocked

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2037.md, .claude/skills/sdlc-studio/scripts/lib/drive.py
> **Origin:** gap (sprint drive)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T02:52:55Z

## Summary

RUN-01M9Y2N9 deferred BG1945 with `sprint decision defer --block` (it waits on CR0786's ruling, and the run state lists it in `blocked_units`), but `sprint drive` still started BG1945's build in its wave and then stopped at its land. A held unit is built, spending a builder session on work the ruling may change.

## Reach

- sprint.py drive wave selection
- `run_state` `blocked_units`

## Steps to Reproduce

Defer a unit with sprint decision defer --block, then run sprint drive --harness claude on the wave holding it

## Proposed Fix

Have drive skip a unit listed in the run's `blocked_units`, printing that it is held for a decision

## Acceptance Criteria

- [ ] **AC1 (invariant)** No command that starts a unit's build starts one the run holds Blocked
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: RUN-01M9Y2N9 deferred BG1945 with `sprint decision defer --block` (it waits on CR0786's ruling, and the run state lists it in `blocked_units`), but `sprint...`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Defer a unit with sprint decision defer --block, then run sprint drive --harness claude on the wave holding it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Have drive skip a unit listed in the run's `blocked_units`, printing that it is held for a decision
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
