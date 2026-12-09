# BG1850: `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:07:50Z

## Summary

BG1817's product-seat review recorded as [new] on its APPROVE that `close_review_currency` dates the anchor from the earlier of its last commit and its mtime (sprint.py:6665), while the gate dates it from the still-earlier prose commit (gate.py `_anchor_prose_commit`). In the reviewer's probe the gate counted US0001 stale while `close_review_currency` returned `self_caused`=True, so the close's gate step skipped the lane (sprint.py:8951). It was not filed.

## Steps to Reproduce

1. Write a review anchor P, change US0001, stamp it through a close and sign, then let a close create US0002.
2. `gate.py --only review-current` counts 1 naming US0001; `close_review_currency` returns self_caused=True.

## Proposed Fix

Date the close's view of the anchor from the same prose commit the gate uses, so its stale set is a superset of the gate's as its comment claims.

## Acceptance Criteria

- [ ] **AC1** `close_review_currency` reports an artefact stale whenever the review-current gate does

## Impact

A close can report the review-current lane as its own doing and skip it while the gate reads the review stale.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
