# BG1970: The review-currency carve-out excuses a close-owned key that CommonMark reads as code after a list item's heading line or after a fence opened in another container

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/
> **Distinct-from:** BG1891
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:05Z

## Summary

(pre-existing) `gate._fenced_lines` (.claude/skills/sdlc-studio/scripts/gate.py ~1414) under-reads two shapes, so a close-owned key line that is really in a code block is read as prose and excused (fails open; BG1959 round-two reviews, LC-061). (1) A list item whose own first line is an ATX heading or an HTML comment: `- # h` then a line indented six spaces is an indented code block in CommonMark, but the reader treats the item line as paragraph text and the next line as its continuation (`_fenced_lines("- # h\n      key: x\n")` returns an empty set on current main). (2) `_FENCE_CLOSE` (`^[>\s]*`) closes a fence on a fence line in a different container: for `> ```\n> a\n```\nkey: x\n` the third line opens a new top-level fence in CommonMark, so line 4 is code, but the reader closes the quoted fence there and returns `{1, 2, 3}`. The reviews measured 66 and 806 shapes in 150,000 random documents for the two families.

## Steps to Reproduce

1. `cd .claude/skills/sdlc-studio/scripts && python3 -c "import gate; print(sorted(gate._fenced_lines('- # h\n      key: x\n')))"` prints `[]`; CommonMark reads line 2 as code.
2. `python3 -c "import gate; print(sorted(gate._fenced_lines('> \`\`\`\n> a\n\`\`\`\nkey: x\n')))"` prints `[1, 2, 3]`; CommonMark reads line 4 as code.

## Proposed Fix

Treat a list item's line as letting an indented block open when the item's content is an ATX heading, an HTML comment line or empty, as for the same line outside a list. Record the opener's container (quote depth and list column) and close a fence only on a closer in that container; a fence line in another container ends the container and is read afresh. Add both shapes, and their controls, to the `_fenced_lines` table tests.

## Acceptance Criteria

- [ ] **AC1** Given a bullet or ordered list item (`- # h`, `1. # h`) whose first line is an ATX heading, or an item whose first line is a one-line HTML comment, followed by a line indented four columns past the item's content, when `_fenced_lines` reads it, then that line is code and a close-owned key there is not excused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_an_item_opening_with_a_heading_or_comment_lets_code_open
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** Given a fence opened inside a blockquote and a fence line outside that quote, when `_fenced_lines` reads it, then the outer line does not close the quoted fence, and a close-owned key line after it is code and is not excused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_fence_closes_only_in_its_own_container
  - **Verified:** yes (2026-12-14)
- [ ] **AC3** Given a top-level fence and a fence line inside a blockquote (for example a fence, then a quoted fence line, then `key: x`), when `_fenced_lines` reads it, then the quoted line does not close the top-level fence and the key line is code, not excused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_quoted_fence_line_does_not_close_a_top_level_fence
  - **Verified:** yes (2026-12-14)
- [ ] **AC4** Given a fence closed by a fence line in its own container, at top level and inside one blockquote, when `_fenced_lines` reads it, then the key line after the close is prose and stays excused, so the fix does not widen what is read as code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_same_container_close_still_ends_the_fence
  - **Verified:** yes (2026-12-14)

## Impact

The carve-out exists to stop a close-owned key hidden in code from passing as prose; these shapes let one through, so a stale review stamp can be excused. Medium: fails open on a gate.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-14 | Claude (orchestrator) | Acceptance criteria tightened at plan from the opening goal panel: each fix covers every path the defect reaches (BG1969 dry runs and whitespace; BG1970 the converse container close, ordered items, comment openers and same-container controls; BG1973 a deterministic timer and the join bound) |
