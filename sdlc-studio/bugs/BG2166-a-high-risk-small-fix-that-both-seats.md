# BG2166: A high-risk small fix that both seats reject once cannot close without a ruling

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py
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

- [ ] **AC1 (invariant)** The next step a refused transition prints is one the ledger will accept
- [ ] **AC2** The behaviour described is corrected: Outside a run each seat has `review.max_rounds` rounds of its own.
- [ ] **AC3** The proposed fix lands, pinned by a test: Let a seat judge code another seat's REJECT made new, or have the transition's refusal name `--ruling` when the seat it asks for has no round left.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
