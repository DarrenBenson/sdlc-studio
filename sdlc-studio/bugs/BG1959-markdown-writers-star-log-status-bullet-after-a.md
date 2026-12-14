# BG1959: Markdown writers: star-log Status bullet after a paragraph or thematic break, and fence reader ignores container boundaries

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py,.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py,.claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:05Z

## Summary

Two Markdown-writer defects. (1) `lessons revalidate --close` still gives a dash Status bullet to a star log whose last column-zero line is a paragraph or thematic break, which markdownlint MD004 can flag (lessons.py ~1769; BG1922 build and review). (2) The fence reader (`sdlc_md.fence_step`, `lib/sdlc_md.py` ~2205) ignores list and blockquote container boundaries, and the BG1927 changelog fragment says blockquote nesting is taken into account, which over-claims: a quote opening after a paragraph or list, and a list then a bare `>` line then a four-space key, are still excused (BG1927 reviews).

## Steps to Reproduce

1. Make a star log whose last column-zero line is a paragraph, then run `lessons revalidate --close`: the Status bullet is a dash.
2. Put a list, a bare `>` line and a four-space close-owned key line in a reviewed file: the key line is excused.

## Proposed Fix

Choose the bullet marker from the log's own list style even after a paragraph or break, and make the fence reader honour container boundaries, or narrow the BG1927 fragment to what the code does.

## Acceptance Criteria

- [ ] **AC1** A star log ending in a paragraph or thematic break gets a star Status bullet.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogMarkerTests::test_star_log_after_paragraph_or_break_gets_a_star_bullet
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** The fence reader and the BG1927 fragment agree on container boundaries.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FenceContainerBoundaryTests::test_list_then_bare_quote_line_then_indented_key_is_not_excused
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
