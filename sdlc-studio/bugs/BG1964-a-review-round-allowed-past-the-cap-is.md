# BG1964: A review round allowed past the cap is counted as round one of a new delivery, so the carry at the cap never fires

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T16:27:14Z

## Summary

An operator ruling that allows one review round past `review.max_rounds` (D0713, `critic.py record --ruling`) records that round as round 1 of a new delivery. When that round is a REJECT, `critic.carried_to` (critic.py ~2767) reads `rounds_spent(delivery_rounds(...))` as 1, below `review_ceiling`, so the carry at the cap can never answer it, and the close's known-issues check (`sprint.py` ~7250, `WHY_REJECT`) holds the unit as an unanswered delivery REJECT whether or not it is dropped. Found closing RUN-01M9N1TC on BG1884, whose D0713 round three was REJECTED with its blocking finding already filed and fixed as BG1950.

## Steps to Reproduce

Take a unit at the review cap with a round-two REJECT, record an accepted decision authorising one more round, record a round-three REJECT with `critic.py record --ruling <D>`, then drop the unit and run `sprint.py close --dry-run`: the close reports an unanswered delivery REJECT with no findings filed, and no carry is possible.

## Proposed Fix

Count a round recorded under a round ruling against the delivery it extends, so a REJECT in it stands at (or past) the cap and `carry_at_cap` / `carried_to` can answer it by naming the bug that holds its findings.

## Acceptance Criteria

- [ ] **AC1** A REJECT recorded in a round a ruling allowed past the cap stands at the cap, so the unit can be carried naming the bug that holds its findings, and the close counts it answered
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::RulingRoundCarryTests::test_a_ruled_round_reject_can_be_carried
  - **Verified:** yes (2026-12-14)

## Impact

A run cannot close over a unit the operator allowed an extra round and that round rejected, short of a waiver or a further round the operator did not ask for.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
