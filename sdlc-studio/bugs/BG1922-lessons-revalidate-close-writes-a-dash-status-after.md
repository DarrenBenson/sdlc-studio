# BG1922: `lessons revalidate --close` writes a dash Status after a star log's nested star item and a tight bullet after a body ending in `* * *`

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1890 review as a pre-existing gap. `lessons.close_entry` takes the trailing item's marker only when the last line matches `[-*+]\s` at column zero, so a star log whose last line is a nested star item gets a blank line and a dash Status (markdownlint MD004), and a body ending in the thematic break `* * *` matches as a list item and gets a tight bullet (MD032).

## Steps to Reproduce

1. Close a lesson whose body ends in an indented nested star item (four spaces, a star, then text) in a star log, then one ending in `* * *`. 2. The first is written with a dash, the second as a tight bullet.

## Proposed Fix

Take the marker of the nearest top-level item in the list, and treat a thematic break as a paragraph so a blank line precedes the bullet.

## Acceptance Criteria

- [ ] **AC1** A star log ending in a nested star item gets a star Status bullet that passes MD004 and MD032
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogEdgeTests::test_a_nested_star_item_keeps_the_star_marker
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A body ending in `* * *` gets a blank line before the Status bullet
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogEdgeTests::test_a_thematic_break_is_not_a_list_item
  - **Verified:** yes (2026-12-12)

## Impact

A closed lesson log fails markdownlint, which the gate checks.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
