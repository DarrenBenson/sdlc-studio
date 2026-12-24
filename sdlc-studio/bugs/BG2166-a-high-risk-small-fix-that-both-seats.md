# BG2166: A high-risk small fix that both seats reject once cannot close without a ruling

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py
> **Origin:** pre-existing (BG2158)
> **Evidence:** driven by the qa reviewer of BG2158 at c7d48b1b2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:55:31Z

## Summary

Outside a run each seat has `review.max_rounds` rounds of its own. When the qa seat rejects and approves, then the product seat rejects, the repair changes the code, so both seats must approve the repaired code. The product seat has a round left and the qa seat has none, so its verdict is refused. The refusal names `--ruling`, which works. The transition's own refusal still prints a brief command whose verdict cannot be recorded.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Outside a run, take a high-risk small change at the default cap of 2.
2. Record a qa REJECT and then a qa APPROVE, then a product REJECT.
3. Repair it, and record the product APPROVE.
4. Record a qa APPROVE of the repaired code: it is refused at the cap.

## Proposed Fix

Let a seat judge code another seat's REJECT made new, or have the transition's refusal name `--ruling` when the seat it asks for has no round left.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The next step a refused transition prints is one the ledger will accept: where the seat it asks for has no round left, it says the verdict needs a ruling, and the record with that ruling is taken; a seat that still has a round is sent to with no mention of one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_the_step_a_refusal_names_is_one_the_ledger_takes
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** A refusal for code that moved, or after a review by the author, names a seat with a round left where any seat the author did not hold has one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_refusal_for_moved_code_or_a_self_review_asks_a_seat_with_a_round .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_every_seat_the_author_did_not_hold_is_tried_before_a_ruling
  - **Verified:** yes (2026-12-24)
- [ ] **AC3** A unit whose own reviewer rejected it at the cap is told the same
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_unit_rejected_at_the_cap_is_sent_back_with_a_ruling
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | The refusal names the ruling; each seat's rounds are counted as before, so critic.py leaves the Affects |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: the refusal for moved code asks too, and a step for no one in particular names a seat with a round left |
| 2026-12-24 | Claude (v6.8 run 5) | Round 2 review: every seat the author did not hold is tried before a ruling is asked for, and a test holds that the author's own is not named |
