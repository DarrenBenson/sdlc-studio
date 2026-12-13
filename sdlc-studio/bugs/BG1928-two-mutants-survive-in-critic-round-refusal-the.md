# BG1928: Two mutants survive in `critic.round_refusal` (the standing set) and `_standing_parallel` (more than one seat against at least one)

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1665 round-2 review. In `critic.py`, `round_refusal` builds `standing = _unanswered_rejects(prior, repo_root)` and uses it in the rejecting-reviewer rule, and `_standing_parallel` tests `len(seats) > 1`. Dropping `standing` from the `rejectors + standing` identity check, or changing `> 1` to `>= 1`, leaves every test green.

## Steps to Reproduce

1. Apply each mutant to critic.py. 2. Run the critic tests: both survive.

## Proposed Fix

Add a test per mutant: a standing unanswered REJECT from another reviewer must refuse a third reviewer, and a single-seat REJECT round is not a parallel round.

## Acceptance Criteria

- [ ] **AC1** A reviewer other than the one whose REJECT stands is refused when the REJECT is in an earlier round of the delivery
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py::StandingRejectTests::test_a_standing_reject_from_an_earlier_round_refuses_a_stranger
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** A round with a REJECT from one seat only is not a standing parallel round
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py::StandingRejectTests::test_one_seat_is_not_a_parallel_round
  - **Verified:** yes (2026-12-13)

## Impact

The parallel-repair rule can regress unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
