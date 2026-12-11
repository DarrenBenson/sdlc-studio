# BG1890: lessons revalidate --close appends a dash Status bullet tight under a star or plus list item, which fails markdownlint MD004 and MD032

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, changelog.d/BG1860.md, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1860 review (RUN-01M9G9F2), gap and pre-existing
> **Distinct-from:** BG1146, BG1860

## Summary

`lessons.py` `close_entry` (~1728) writes `- **Status:** ...` straight under the body's last line when that line matches `[-*+]\s`. After a `*` or `+` item the dash starts a new list, so markdownlint reports MD004 (inconsistent marker) and MD032 (no blank line before the new list). `test_lessons_close_ordered_item.py` `test_after_an_unordered_item_stays_tight` pins the tight form for all three markers, so the defect is now locked in. The comment and the BG1860 changelog say the bullet stays tight after any unordered item, which overstates the MD032 rule, and a nested-bullet mutant survives.

## Steps to Reproduce

1. Give a lesson entry a body ending in `* point`.
2. `lessons.py revalidate --close <id>`.
3. markdownlint the log: MD004 and MD032 on the Status line.

## Proposed Fix

Keep the bullet tight only after a `-` item at the same indent (or write the Status bullet with the body's own marker); correct the comment, the changelog fragment and the test; pin the nested-bullet case.

## Acceptance Criteria

- [ ] **AC1** Given a lesson body ending in a star or plus item, when it is closed, then the log passes markdownlint MD004 and MD032
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::CloseStatusBulletTests::test_after_a_star_or_plus_item_the_log_lints_clean
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a body ending in a nested dash item, then the Status bullet is not attached to the nested list
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::CloseStatusBulletTests::test_after_a_nested_item_the_bullet_is_top_level
  - **Verified:** yes (2026-12-11)

## Impact

Closing a lesson can leave the project's lessons log failing the markdown lane.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
