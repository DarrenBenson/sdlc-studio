# BG2272: A unit carried twice stops at the rejoinder when two of its rejections are unanswered

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_from_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the second review of BG2263, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T15:05:29Z

## Summary

A unit with an unanswered REJECT from an earlier run, carried and then added again under a ruling, takes another REJECT. When its repair lands, `sprint.py drive step` stops, because `critic.py brief --rejoinder` finds two unanswered REJECTs and will not choose.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

Carry a unit on a REJECT, add it to a later run under a ruling, take a REJECT there, land the repair and run `drive step`.

## Proposed Fix

Quote the newest REJECT of the current delivery, and name the older one as carried.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: A unit with an unanswered REJECT from an earlier run, carried and then added again under a ruling, takes another REJECT.
- [ ] **AC2** The rejoinder of a unit with several unanswered rejections is cut from the newest of its current delivery
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_from_ledger.py::CarriedTwiceTests::test_the_newest_rejection_is_quoted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
