# BG2000: The carve-out's code reader over-reads a numbered heading item after a paragraph and a line after a nested item's fence

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2000.md
> **Evidence:** RV0031 PERSONA-1; v6.6.2 run, BG1970 review
> **Distinct-from:** BG1970
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:36Z

## Summary

Two fail-closed over-reads in `gate._fenced_lines`, recorded as `[new]` in BG1970's APPROVE and never filed (BG1971 covers different shapes). An ordered item not numbered 1 that opens with a heading after paragraph text is taken as an item, though CommonMark lets only a list starting at 1 interrupt a paragraph: `_fenced_lines("text\n2) ## h\n       Verified: yes\n")` returns `{3}` where markdown-it reads one paragraph. A line after a nested item's fence that sits outside the nested item but inside the outer one is read as code: `_fenced_lines("- a\n\n   - ~~~\n    Verified: x\n")` returns `{3, 4}` where markdown-it reads line 4 as a paragraph of the outer item. In both, a genuine close is refused, never excused.

## Steps to Reproduce

1. From .claude/skills/sdlc-studio/scripts: `python3 -c "import gate; print(gate._fenced_lines('text\n2) ## h\n       Verified: yes\n'))"` prints `{3}`.
2. `python3 -c "import gate; print(gate._fenced_lines('- a\n\n   - ~~~\n    Verified: x\n'))"` prints `{3, 4}`.
3. Parse both with markdown-it-py's commonmark preset: the first has no code, the second code only on line 3.

## Proposed Fix

Take an ordered item as interrupting a paragraph only when it starts at 1, and end a fence when a line falls below the content column of the item it opened in, keeping the outer item's container; add both shapes to the container table.

## Acceptance Criteria

- [ ] **AC1** Given `text`, then `2) ## h`, then a seven-column key line, when `_fenced_lines` reads it, then no line is code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_numbered_heading_item_does_not_interrupt_a_paragraph
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** Given `- a`, a blank line, a three-space-indented `- ~~~` and a four-column key line, when `_fenced_lines` reads it, then the key line is not code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_nested_items_fence_ends_with_that_item
  - **Verified:** yes (2026-12-20)

## Impact

A stale-stamp author writing either shape has a genuine close refused and pays a needless re-review.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
