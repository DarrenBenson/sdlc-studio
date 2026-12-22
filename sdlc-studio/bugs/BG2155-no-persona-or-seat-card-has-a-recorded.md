# BG2155: No persona or seat card has a recorded review, and nothing records that they were deferred

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/reviews/persona-reviews.md
> **Origin:** pre-existing (2026-12, BG2093)
> **Evidence:** five-leg review before v6.8.0, PERSONA-2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:42Z

## Summary

`persona_review.py owed` lists all nine cards as never reviewed. The review before v6.7.0 reported it, and its fix added card text without recording the reviews or a deferral, so each cut prints the same nine lines.

## Reach

- sdlc-studio/personas/seats

## Steps to Reproduce

1. Run `persona_review.py owed`: nine cards are listed.
2. Read BG2093: no deferral is recorded.

## Proposed Fix

Record a review of each card, or one decision that defers them with a date.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A card that judges units has a recorded review or a recorded deferral
- [ ] **AC2** The behaviour described is corrected: `persona_review.py owed` lists all nine cards as never reviewed.
- [ ] **AC3** The proposed fix lands, pinned by a test: Record a review of each card, or one decision that defers them with a date.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
