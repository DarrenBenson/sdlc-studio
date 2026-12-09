# BG1856: help/refine.md says the Done-epic exception holds for refine add --into, but only apply allows it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/help/refine.md
> **Evidence:** QA review of BG0964 (RUN-01M9CSD6), advisory [gap]
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:14Z

## Summary

The BG0964 section in help/refine.md states the Done-epic exception after both the apply and add examples, so it reads as covering both verbs. refine.py:884 passes `allow_done` only for apply; add --into refuses a Done epic (refine.py:1001).

## Steps to Reproduce

Read help/refine.md lines 62-64, then run refine add --into against a Done epic the request already decomposed into: it is refused.

## Proposed Fix

Scope the sentence to refine apply, and say refine add --into refuses a Done epic.

## Acceptance Criteria

- [ ] **AC1** help/refine.md scopes the Done-epic exception to refine apply and says add --into refuses a Done epic
  - **Verify:** shell grep -n 'Done' .claude/skills/sdlc-studio/help/refine.md | grep -q 'apply'
  - **Verified:** yes (2026-12-09)

## Impact

A reader follows the help to add a story to a Done epic and is refused.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
