# BG2158: A rejected small change that is repaired and approved has no review round left for a second seat

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_review_cap.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, changelog.d/BG2158.md
> **Origin:** gap (BG2149)
> **Evidence:** noted by the builder of BG2149 and BG2150; not yet reproduced by a reviewer
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:34:44Z

## Summary

Outside a run, a high-risk small change needs two seats to approve. A REJECT and then an approval from the first seat use both rounds of `review.max_rounds` 2, so the second seat's verdict is refused as over the cap and the unit cannot close without raising the cap.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Take a high-risk small change outside a run with `review.max_rounds` 2.
2. Record a REJECT, repair it, and record the same seat's APPROVE.
3. Record the second seat's APPROVE: the review cap refuses it.

## Proposed Fix

Count rounds for each seat outside a run, as the cap's purpose is to stop one argument running on.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Outside a run, a second seat's first review is never refused because of another seat's rounds: with the default `review.max_rounds`, a high-risk small fix rejected once, repaired and approved by that seat closes once the second seat approves
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_second_seat_records_after_the_first_used_both_rounds
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** Each seat is still held to the cap on its own rounds, and a unit in a run is counted as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_each_seat_keeps_its_own_cap_and_a_run_counts_as_before
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A two-seat approval whose rows hold no record of the code is refused for that reason, never as one seat's approval
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_two_seats_with_no_recorded_code_are_named_for_that
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Raised to Medium: the review of BG2149 reproduced it, and any high-risk small fix rejected once meets it. AC3 takes that review's wrong-reason finding |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: a reviewer who names no seat shares every seat's rounds |
