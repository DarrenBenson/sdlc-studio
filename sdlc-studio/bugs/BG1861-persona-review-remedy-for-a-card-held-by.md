# BG1861: `persona_review` remedy for a card held by a blocking rule and a FAIL row ends on a check that passes while the FAIL still holds

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py
> **Evidence:** QA review of BG1670 (RUN-01M9CSD6), advisory [gap]
> **Distinct-from:** BG1670
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:29Z

## Summary

Since BG1670 a card held by a blocking rule gets the fix-and-check remedy, but when the same card also carries a FAIL row the final check --card exits 0 with blocks=0 while the FAIL still holds the card.

## Steps to Reproduce

Give a card a blocking finding and a recorded FAIL row, follow the printed remedy, then run persona_review.py check --card: exit 0, yet the card is still held.

## Proposed Fix

When a FAIL row also holds the card, append the brief step after the fix-and-check step.

## Acceptance Criteria

- [ ] **AC1** A card held by both a blocking rule and a FAIL row gets a remedy that ends with the brief step
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::RuleAndFailHoldRemedyTests
  - **Verified:** yes (2026-12-09)

## Impact

An operator follows the remedy, sees a clean check, and the card stays held.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
