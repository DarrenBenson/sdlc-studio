# BG2057: BG2000 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2057.md
> **Origin:** regression (BG2000)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:14:36Z

## Summary

BG2000 was rejected at round 2, the review cap, by qa-seat-BG2000-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] the repair's item-first-line rule (gate.py:1740) now excuses a key CommonMark reads as code when the outer item is itself a misread non-1 list opened under paragraph text that starts with a non-alphanumeric character: `*e*\n2) a\n   2) ## h\nb\n\n     Verified: x` (and the same shape opening with a backtick span, a quoted word or a line of `-->`) is excused at e101a7f63 through the carve-out (`_excused` True) and refused at both 60357856384c and the pre-BG2000 parent 603578563^, while markdown-it reads line 6 as an indented code block. CommonMark reads `2) a` as paragraph text, so no list is open. The reader takes it as an item (the pre-existing misread below), and the repair now counts that item's own `a` as paragraph text, so the nested `2) ## h` (three leading spaces) satisfies `continues`, the list stays open across the lazy line and the blank, and the five-column key falls short of four columns past it. Before the repair the nested heading item opened, the lazy line at column 0 closed every list, and the key was code. Found by a 160k-shape differential fuzz (head vs 603578563^ vs markdown-it), the only fail-open change it found. It again contradicts the fragment's claim that where the reader cannot tell it still reads the line as code (changelog.d/BG2000.md:6). A candidate guard that skips the item-line count once `doubt` is set brings back the round-1 shape (four leading spaces) `- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x`, so the fix must cover both shapes, each kept as a control; [pre-existing] a non-1 ordered item straight under paragraph text that does not start with a letter or digit opens a list in the reader, though CommonMark lets only a list starting at 1 interrupt a paragraph: `*e*\n2) a\n\n     Verified: x` is excused at 603578563^, at 60357856384c and at e101a7f63, while markdown-it reads line 4 as code. Unfiled (BG2056 is the comment-lazy-line family, a different shape) and is the root the regression above builds on

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- changelog.d/BG2000.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2000 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2000 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2000 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] the repair's item-first-line rule (gate.py:1740) now excuses a key CommonMark reads as code when the outer item is itself a misread non-1 list opened under paragraph text that starts with a non-alphanumeric character: `*e*\n2) a\n   2) ## h\nb\n\n     Verified: x` (and the same shape opening with a backtick span, a quoted word or a line of `-->`) is excused at e101a7f63 through the carve-out (`_excused` True) and refused at both 60357856384c and the pre-BG2000 parent 603578563^, while markdown-it reads line 6 as an indented code block. CommonMark reads `2) a` as paragraph text, so no list is open. The reader takes it as an item (the pre-existing misread below), and the repair now counts that item's own `a` as paragraph text, so the nested `2) ## h` (three leading spaces) satisfies `continues`, the list stays open across the lazy line and the blank, and the five-column key falls short of four columns past it. Before the repair the nested heading item opened, the lazy line at column 0 closed every list, and the key was code. Found by a 160k-shape differential fuzz (head vs 603578563^ vs markdown-it), the only fail-open change it found. It again contradicts the fragment's claim that where the reader cannot tell it still reads the line as code (changelog.d/BG2000.md:6). A candidate guard that skips the item-line count once `doubt` is set brings back the round-1 shape (four leading spaces) `- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x`, so the fix must cover both shapes, each kept as a control
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [pre-existing] a non-1 ordered item straight under paragraph text that does not start with a letter or digit opens a list in the reader, though CommonMark lets only a list starting at 1 interrupt a paragraph: `*e*\n2) a\n\n     Verified: x` is excused at 603578563^, at 60357856384c and at e101a7f63, while markdown-it reads line 4 as code. Unfiled (BG2056 is the comment-lazy-line family, a different shape) and is the root the regression above builds on
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** BG2000 AC1 still passes: Given `text`, then `2) ## h`, then a seven-column key line, when `_fenced_lines` reads it, then no line is code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_numbered_heading_item_does_not_interrupt_a_paragraph
  - **Verified:** yes (2026-12-20)
- [ ] **AC5** BG2000 AC2 still passes: Given `- a`, a blank line, a three-space-indented `- ~~~` and a four-column key line, when `_fenced_lines` reads it, then the key line is not code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_nested_items_fence_ends_with_that_item
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
