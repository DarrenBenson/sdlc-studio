# BG1860: lessons close still breaks MD032 after an ordered list item or an indented continuation line

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_lesson_lifecycle.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py, changelog.d/BG1860.md
> **Evidence:** QA review of BG1146 (RUN-01M9CSD6), advisory [gap], unchanged from base
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:26Z

## Summary

BG1146 puts a blank line before the Status bullet after a paragraph, but treats an ordered item or an indented paragraph continuation as list content and stays tight, so markdownlint still reports MD032 for those bodies.

## Steps to Reproduce

Close a lesson whose body ends in '1. step' or in an indented continuation line, then run markdownlint on the log: MD032.

## Proposed Fix

Stay tight only after an unordered item the Status bullet can continue; add a blank line otherwise.

## Acceptance Criteria

- [ ] **AC1** A close after an ordered item or an indented continuation leaves the log clean under markdownlint
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py
  - **Verified:** yes (2026-12-10)

## Impact

The lesson log fails the repository lint after such a close.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
