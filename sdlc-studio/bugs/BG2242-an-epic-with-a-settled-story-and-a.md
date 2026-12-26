# BG2242: An epic with a settled story and a child epic in an unclosed loop is not listed as owed

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py,.claude/skills/sdlc-studio/scripts/tests/test_close_owed.py,changelog.d/
> **Origin:** regression (BG2199)
> **Evidence:** sdlc-studio/reviews/verdicts/BG2199/6d376b2afbea-35379dca.txt
> **Distinct-from:** BG2199
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T04:06:21Z

## Summary

BG2199 judges a Done epic by its children and passes over links back up a loop. One flag covers the whole walk, so a single settled story clears an epic whose other child is an epic in a loop with no close. The looped epics are still listed, so no debt is hidden. No epic in this repository names a parent epic.

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`

## Steps to Reproduce

1. Make EP0001 with one retro-covered story and a child epic EP0002, and have EP0002 and EP0003 name each other as parent with no other child. 2. Run `close_owed.py`. It lists EP0002 and EP0003 and not EP0001.

## Proposed Fix

Judge each child's own subtree and clear the parent only when every one is settled.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An epic is cleared only where every child it has is settled, whatever shape its epic links make
- [ ] **AC2** An epic with one settled story and a child epic in an unclosed loop is listed as owed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py::LoopedEpicTests::test_a_settled_story_does_not_clear_a_looped_child

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
