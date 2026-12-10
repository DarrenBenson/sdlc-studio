# BG1753: A high-risk unit goes Fixed on one seat's round-two APPROVE after the second seat's REJECT

> **Status:** Open
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG1753.md
> **Evidence:** run twenty-six, BG1287: the engineering seat's round-two APPROVE moved it to Fixed and the qa seat's round-two record was refused at the cap
> **Created:** 2026-11-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M87B5M - raised during the run, 2026-11-25T08:32:36Z

## Summary

When a high-risk unit's qa seat approves round one and its engineering second seat rejects it, the repair's round two is recorded first by the rejecting seat, whose APPROVE moves the unit to Fixed alone. The qa seat's round-two verdict on the repaired diff is then refused at the review cap, so the delivered diff carries one seat's judgement, not the two a high-risk unit takes. Seen on BG1287 in run twenty-six.

## Steps to Reproduce

1. A high-risk unit: qa APPROVE at round one (held for the second seat).
2. The engineering second seat REJECTs round one; the builder repairs.
3. The engineering seat's round-two APPROVE is accepted: the unit moves to Fixed.
4. `lane accept` of the qa seat's round-two verdict is refused at the cap.

## Proposed Fix

Hold a high-risk unit's round-two APPROVE until both seats have judged the repaired diff, and give the second seat its round under the cap (per-seat rounds, US1032/US1033, or one shared round both seats record).

## Acceptance Criteria

- [ ] **AC1** A high-risk unit whose qa seat approved round one and whose engineering seat rejected it: after the repair, the engineering seat's round-two APPROVE through `lane accept` is held and the unit is not moved to Fixed, because the qa seat's standing APPROVE judged the diff before the repair. Fails on: the unit moving to Fixed on one seat's round-two APPROVE
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_one_seats_round_two_approve_after_a_repair_is_held
- [ ] **AC2** The qa seat's round-two verdict on the same repaired diff then shares the held round, is not refused at the review cap, and its APPROVE moves the unit to Fixed. Fails on: `lane accept` refusing the qa seat's round-two verdict at the cap
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_the_other_seats_round_two_verdict_shares_the_round_and_moves_the_unit
- [ ] **AC3** A high-risk unit both seats approve at round one, with no REJECT between, still moves to Fixed on the second APPROVE, as today. Fails on: the fix holding a unit no repair touched
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_two_round_one_approves_with_no_repair_still_move_the_unit

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-25 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
