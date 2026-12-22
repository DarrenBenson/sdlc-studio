# BG2158: A rejected small change that is repaired and approved has no review round left for a second seat

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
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

## Steps to Reproduce

1. Take a high-risk small change outside a run with `review.max_rounds` 2.
2. Record a REJECT, repair it, and record the same seat's APPROVE.
3. Record the second seat's APPROVE: the review cap refuses it.

## Proposed Fix

Count rounds for each seat outside a run, as the cap's purpose is to stop one argument running on.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A second seat's first review is never refused because of another seat's rounds
- [ ] **AC2** The behaviour described is corrected: Outside a run, a high-risk small change needs two seats to approve.
- [ ] **AC3** The proposed fix lands, pinned by a test: Count rounds for each seat outside a run, as the cap's purpose is to stop one argument running on.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
