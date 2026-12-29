# BG2280: lane run refuses a repair when another seat approves after the REJECT

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** the review of BG2266, 2026-12-29
> **Created:** 2026-12-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MB1EKV - raised during the run, 2026-12-29T18:33:46Z

## Summary

`sprint.py lane run` asks `_reject_answers_landing` whether a REJECT answers the landing, and that reads only the unit's last verdict. Where one seat rejects a landing and another seat then approves it, the refusal says no REJECT answers the landing, while `lane brief --repair` gives the repair (BG2266).

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

On a high-risk unit, land it, record a REJECT from one seat and then an APPROVE from the other, and run `sprint.py lane run --units <id> --repair`. Reproduced in the review of BG2266 by calling the refusal function on a fixture ledger, not through a full `lane run`.

## Proposed Fix

Ask for any unanswered REJECT recorded after the landing, as `_unanswered_rejects` reads them.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `sprint.py lane run` asks `_reject_answers_landing` whether a REJECT answers the landing, and that reads only the unit's last verdict.
- [ ] **AC2** `lane run` takes a repair wherever a seat's REJECT of the landing is unanswered, whatever another seat recorded after it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::TwoSeatRepairTests::test_a_later_approval_by_another_seat_leaves_the_repair_open

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
