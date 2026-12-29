# BG2275: Drive can end a wave with a waiting unit never started

> **Status:** Fixed
> **Distinct-from:** BG1784
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_depends.py
> **Origin:** pre-existing (before 2026-12-26)
> **Created:** 2026-12-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-29T01:03:04Z

## Summary

`_run_wave` reads whether a unit is running at the top of its loop and holds a waiting unit's place while one is. If the running unit finishes before the exit check at the bottom, the loop ends without the pass that would have let the next unit start. The unit is reported as not started though nothing holds it. Seen once under load in `test_a_unit_that_can_never_start_holds_nothing_behind_it`, which passed alone.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py

## Steps to Reproduce

Make the last running thread end between the `running` read and the `any(t.is_alive())` check, with a unit waiting on a dependency and another behind it sharing its file: the one behind is never started.

## Proposed Fix

End the loop only when `running` was already false at the top of the pass.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A wave ends only when no unit was running at the top of the pass, so a waiting unit that nothing holds is always started
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_depends.py::WaveEndTests::test_a_unit_freed_as_the_last_one_ends_is_started

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
| 2026-12-29 | Claude (v6.9 run 4) | Groomed for the run |
