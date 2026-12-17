# BG2056: The carve-out reader excuses a key after a non-1 item that follows a lazy line under an unclosed comment item

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2056.md
> **Origin:** pre-existing (2026-12)
> **Evidence:** RUN-01M9Y2N9, BG2000 round-1 repair differential against markdown-it
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:01:16Z

## Summary

After an unclosed HTML comment opened on a list item and a lazy `text` line, a non-1 ordered item such as `2) ## h` opens a new list in CommonMark (markdown-it), but gate.py's carve-out reader treats it as a paragraph continuation, so an indented key line after it is excused where CommonMark reads it as code. Example: `- <!-- c`, `text`, `2) ## h`, then a key indented seven spaces. A differential against markdown-it (30k shapes, two seeds) found 2 and 6 such shapes at the base and after BG2000's repair alike, so it predates BG2000. Found by BG2000's repair differential.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

Run gate's `_fenced_lines` over the four-line example and compare with markdown-it: markdown-it reads the key as indented code, the reader excuses it.

## Proposed Fix

Treat a lazy continuation line under an unclosed comment as ending the paragraph for the non-1 item rule, matching CommonMark, and add the family to the differential pins.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The carve-out reader excuses no key line that CommonMark reads as code.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: After an unclosed HTML comment opened on a list item and a lazy `text` line, a non-1 ordered item such as `2) ## h` opens a new list in CommonMark...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run gate's `_fenced_lines` over the four-line example and compare with markdown-it: markdown-it reads the key as indented code, the reader excuses it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Treat a lazy continuation line under an unclosed comment as ending the paragraph for the non-1 item rule, matching CommonMark, and add the family to the...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
