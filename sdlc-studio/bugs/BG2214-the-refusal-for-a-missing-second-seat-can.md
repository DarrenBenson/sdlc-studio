# BG2214: The refusal for a missing second seat can ask for a ruling where another seat could judge without one

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the third qa review of BG2166, sdlc-studio/reviews/verdicts/BG2166/9ee8ef8004ac-47aa6b4c.txt
> **Distinct-from:** BG2166
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:21:20Z

## Summary

On a top-class small change, the refusal that a second seat's approval is owed picks one seat and does not try the others. Where that seat has no review round left it asks for a ruling, although another seat the author did not hold could still judge the code without one. BG2166 corrected the same fault in the refusals for moved code and for a review by the author. The step it names is one the ledger takes, so nothing is stuck: the cost is a ruling nobody needed.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. In a project with its own security seat, take a top-class small change whose author is an engineering builder.
2. Record a security REJECT and a security APPROVE, commit another change, then record a product APPROVE.
3. Run `transition.py set <id> Fixed`: it names the security seat and a ruling, yet a qa APPROVE with no ruling is taken and the unit closes.

## Proposed Fix

Have `_small_change_seat_owed` try every seat the author did not hold and that has not approved, as `_next_review` does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A refusal that asks for a review names a seat with a round left wherever one that can answer it has one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_every_seat_the_author_did_not_hold_is_tried_before_a_ruling
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** By the steps above, the refusal names the qa seat and no ruling, and the unit closes on that seat's approval
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_the_second_seat_owed_is_one_with_a_round_left
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests |
