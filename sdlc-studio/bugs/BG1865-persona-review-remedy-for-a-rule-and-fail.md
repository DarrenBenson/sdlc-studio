# BG1865: `persona_review` remedy for a rule-and-FAIL hold with no clear seat names no way out

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_review_no_seat_way_out.py
> **Evidence:** QA review of BG1861 (RUN-01M9CSD6), advisory [gap]
> **Distinct-from:** BG1670, BG1861
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T09:35:55Z

## Summary

Since BG1861, a card held by a blocking rule and a FAIL row with no other seat clear ends 'no other seat is clear to review it yet' and stops, where the rule-free branch tells the operator how to lift a seat. The remedy docstring says the line names the way out.

## Steps to Reproduce

Hold every other seat card and give the card a blocking rule and a FAIL row; read persona_review.remedy: it names no way out.

## Proposed Fix

End that line with the same lift-one-first guidance the rule-free branch gives.

## Acceptance Criteria

- [ ] **AC1** A rule-and-FAIL hold with no clear seat names the held seats and how to lift one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_no_seat_way_out.py
  - **Verified:** yes (2026-12-09)

## Impact

The operator is told no review can run and not how to make one possible.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
