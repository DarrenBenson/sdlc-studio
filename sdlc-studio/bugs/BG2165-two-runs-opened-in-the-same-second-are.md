# BG2165: Two runs opened in the same second are read back in a random order

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/BG2165.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py
> **Origin:** pre-existing (BG2140)
> **Evidence:** found by the builder of BG2150's repair: `test_a_later_run_does_not_bring_back_a_stale_base` failed about 1 in 4, and 12 of 12 passed once spaced by 1.1 s
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:55:28Z

## Summary

`run_state.archived` sorts runs by start time to the second, then the cycle index, then the run id, and the random part of a run id does not follow time. Two separate runs opened within one second can come back in either order, so a reader that takes the newest archived run naming a unit (`unit_run_base_ref`) can take the older one's base. A person does not open two runs in a second, but a test or a script does: a BG2140 test failed about one time in four until it was spaced.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`

## Steps to Reproduce

1. In a scratch project, open and close two runs over one unit inside the same second, each with its own base.
2. Read `run_state.unit_run_base_ref` for the unit, and repeat ten times.
3. Some of the readings give the first run's base.

## Proposed Fix

Record the start to the microsecond, or an ordinal written when the run is archived, and sort on it before the run id. Records without it keep today's order.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Archived runs read back in the order they were opened, however close together
- [ ] **AC2** The behaviour described is corrected: `run_state.archived` sorts runs by start time to the second, then the cycle index, then the run id, and the random part of a run id does not follow time.
- [ ] **AC3** The proposed fix lands, pinned by a test: Record the start to the microsecond, or an ordinal written when the run is archived, and sort on it before the run id.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
