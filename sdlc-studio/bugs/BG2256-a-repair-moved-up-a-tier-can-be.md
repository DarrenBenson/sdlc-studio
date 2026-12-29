# BG2256: A repair moved up a tier can be built above the tier that reviews it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lanes.py
> **Origin:** gap (US1401)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:35Z

## Summary

A repair answering a second REJECT routes one tier up. Where the review tier is mapped below that, the reviewer is weaker than the author and nothing says so.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lanes.py`

## Steps to Reproduce

Map the review tier to a lower model than the raised repair tier and brief a repair after two REJECTs.

## Proposed Fix

Name it in the review dispatch, and suggest the matching review tier.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A review dispatched for a repair that was raised above the review tier says that the reviewer is a lower tier than the author, and one that is not says nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lanes.py::RaisedRepairTests::test_a_weaker_reviewer_is_named

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
