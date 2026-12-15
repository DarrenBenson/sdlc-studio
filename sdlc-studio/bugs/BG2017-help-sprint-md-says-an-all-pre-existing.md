# BG2017: help/sprint.md says an all-pre-existing REJECT moves the unit, omitting the second seat a top-risk-class bug still waits for

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/help/sprint.md, changelog.d/
> **Origin:** gap (BG2010)
> **Evidence:** RV0032 PRD-4 (help/sprint.md unchanged by 67569a9d9)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:46Z

## Summary

The stop-rule paragraph in help/sprint.md says sprint lane accept takes a REJECT whose findings are all pre-existing as covering the unit and moves the unit once its criteria pass. For a top-risk-class bug that is incomplete: BG2010's fragment and sprint.py (around 7975-8014) hold the bug until the second seat approves, printing that a second seat is owed. reference-review.md states it correctly (the REJECT covers the unit as an APPROVE does).

## Reach

- .claude/skills/sdlc-studio/help/sprint.md stop-rule paragraph (lines 145-149)

## Steps to Reproduce

1. Read help/sprint.md lines 145-149.
2. Read changelog.d/BG2010.md and sprint.py _accept_outside_reach: a top-risk-class bug is held until the second seat approves.

## Proposed Fix

Add a clause to the paragraph: a top-risk-class bug also waits for its second seat's APPROVE.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every shipped page that describes the all-pre-existing REJECT route states the second-seat condition for a top-risk-class bug
  - **Verify:** shell grep -q 'A top-risk-class bug still waits for its second seat' .claude/skills/sdlc-studio/help/sprint.md && grep -q 'a REJECT whose findings are all pre-existing covers the unit as an APPROVE does' .claude/skills/sdlc-studio/reference-review.md
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** help/sprint.md says a top-risk-class bug passed by an all-pre-existing REJECT still waits for its second seat
  - **Verify:** manual read the stop-rule paragraph in .claude/skills/sdlc-studio/help/sprint.md

## Impact

A reader expects the unit to move on the REJECT alone; the tool then says the second seat is owed, so the confusion is short-lived.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
