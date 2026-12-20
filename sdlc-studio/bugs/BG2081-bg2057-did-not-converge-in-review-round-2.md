# BG2081: BG2057 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2081.md
> **Origin:** regression (BG2057)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T05:42:26Z

## Summary

BG2057 was rejected at round 2, the review cap, by qa-seat-BG2057-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] round 1's lazy `=` finding is closed only inside a list item that opened at 1 or under a blank line, so two of its own fuzz shapes are still excused at 10952d481 while markdown-it reads the last line as code: `# h\n10) a\n=\n(a)\n   2) ## h\n    Verified: x` (here `10) a` opens under the heading, which sets `misread`, so `lazy_equals` is off and the `=` still closes the list) and `> q\n  =\n*e*\n2) ## h\n       Verified: x` (the same with a backtick span or `&` as the third line) (a lazy `=` in a blockquote paragraph, which `lazy_equals` never handles because it needs an open list). Both are refused at 83980ad5e^ and at 603578563^ (gate.py:1704). The docstring's claim that a run of `=` left of the item above it is paragraph text (gate.py:1605) is FALSE for both; BLOCKING: [regression] the new `lazy_equals` rule (gate.py:1704) assumes the line above is paragraph text, but `in_paragraph` is also true after an item whose content is a link definition or an HTML block, and no lazy line can follow either. `- [a]: b\n=\n\n     Verified: x` (and `- <x>\n=\n\n    Verified: x` with HTML on) is refused at 10952d481^, at 83980ad5e^ and at 603578563^, excused at HEAD, and read as code by markdown-it, which closes the list at the `=`. A 400k-shape differential fuzz (HEAD vs 10952d481^ vs markdown-it commonmark) finds about 110 newly fail-open shapes per 200k, and disabling `lazy_equals` refuses 108 of the 111. The fragment's claim that the key stays code after a lone `=` line (changelog.d/BG2057.md:5) does not hold for these; BLOCKING: [new] AC3 is still not closed on every path: `_LINK_DEFINITION` (gate.py:1381) matches any `[label]:`, including text CommonMark reads as paragraph text because it is no valid definition, so `[a]:\n2) a\n\n     Verified: x`, `[a]: <\n2) a\n\n     Verified: x` and `[a]: b c d\n2) a\n\n     Verified: x` are excused while markdown-it reads line 4 as code (also excused at 83980ad5e^ and 603578563^). The fragment's claim that the text is read as one paragraph whatever it opens with (changelog.d/BG2057.md:3) is FALSE for these; [pre-existing] the alphanumeric siblings of the first finding, `> q\n  =\ntext\n2) ## h\n       Verified: x` and `# h\n10) a\n=\nb\n   2) ## h\n    Verified: x`, are excused at 83980ad5e^ and at HEAD but refused at 603578563^, so BG2000 introduced them. Still unfiled; [gap] the differential test test\_the\_reader\_leaves\_no\_key\_markdown\_it\_reads\_as\_code builds its oracle with `new MD()`, markdown-it's default preset, which has HTML switched off and so is not CommonMark. For example, `<pre>\n2) a\n\n     Verified: x` and `<!-- c -->\n2) a\n\n     Verified: x` read as code there but as no code under the commonmark preset. Its shape list also has no link-definition-item or quote first line, so it misses every blocking shape above. Its first assertion is redundant while KNOWN\_MISREADS is 0; [gap] dropping `depth == list_depth` from `lazy_equals` (gate.py:1705) survives the FencedLines tests. The mutant differs from HEAD only on quoted shapes, where HEAD fails closed, so this is unpinned but harmless

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- changelog.d/BG2057.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2057 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2057 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2057 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] round 1's lazy `=` finding is closed only inside a list item that opened at 1 or under a blank line, so two of its own fuzz shapes are still excused at 10952d481 while markdown-it reads the last line as code: `# h\n10) a\n=\n(a)\n   2) ## h\n    Verified: x` (here `10) a` opens under the heading, which sets `misread`, so `lazy_equals` is off and the `=` still closes the list) and `> q\n  =\n*e*\n2) ## h\n       Verified: x` (the same with a backtick span or `&` as the third line) (a lazy `=` in a blockquote paragraph, which `lazy_equals` never handles because it needs an open list). Both are refused at 83980ad5e^ and at 603578563^ (gate.py:1704). The docstring's claim that a run of `=` left of the item above it is paragraph text (gate.py:1605) is FALSE for both
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: BLOCKING: [regression] the new `lazy_equals` rule (gate.py:1704) assumes the line above is paragraph text, but `in_paragraph` is also true after an item whose content is a link definition or an HTML block, and no lazy line can follow either. `- [a]: b\n=\n\n     Verified: x` (and `- <x>\n=\n\n    Verified: x` with HTML on) is refused at 10952d481^, at 83980ad5e^ and at 603578563^, excused at HEAD, and read as code by markdown-it, which closes the list at the `=`. A 400k-shape differential fuzz (HEAD vs 10952d481^ vs markdown-it commonmark) finds about 110 newly fail-open shapes per 200k, and disabling `lazy_equals` refuses 108 of the 111. The fragment's claim that the key stays code after a lone `=` line (changelog.d/BG2057.md:5) does not hold for these
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC3 is still not closed on every path: `_LINK_DEFINITION` (gate.py:1381) matches any `[label]:`, including text CommonMark reads as paragraph text because it is no valid definition, so `[a]:\n2) a\n\n     Verified: x`, `[a]: <\n2) a\n\n     Verified: x` and `[a]: b c d\n2) a\n\n     Verified: x` are excused while markdown-it reads line 4 as code (also excused at 83980ad5e^ and 603578563^). The fragment's claim that the text is read as one paragraph whatever it opens with (changelog.d/BG2057.md:3) is FALSE for these
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [pre-existing] the alphanumeric siblings of the first finding, `> q\n  =\ntext\n2) ## h\n       Verified: x` and `# h\n10) a\n=\nb\n   2) ## h\n    Verified: x`, are excused at 83980ad5e^ and at HEAD but refused at 603578563^, so BG2000 introduced them. Still unfiled
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** The round 2 REJECT finding no longer holds: [gap] the differential test test\_the\_reader\_leaves\_no\_key\_markdown\_it\_reads\_as\_code builds its oracle with `new MD()`, markdown-it's default preset, which has HTML switched off and so is not CommonMark. For example, `<pre>\n2) a\n\n     Verified: x` and `<!-- c -->\n2) a\n\n     Verified: x` read as code there but as no code under the commonmark preset. Its shape list also has no link-definition-item or quote first line, so it misses every blocking shape above. Its first assertion is redundant while KNOWN\_MISREADS is 0
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC7** The round 2 REJECT finding no longer holds: [gap] dropping `depth == list_depth` from `lazy_equals` (gate.py:1705) survives the FencedLines tests. The mutant differs from HEAD only on quoted shapes, where HEAD fails closed, so this is unpinned but harmless
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC8** BG2057 AC1 still passes: Every finding the round 2 REJECT of BG2000 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests
  - **Verified:** yes (2026-12-20)
- [ ] **AC9** BG2057 AC2 still passes: The round 2 REJECT finding no longer holds: BLOCKING: [regression] the repair's item-first-line rule (gate.py:1740) now excuses a key CommonMark reads as code when the outer item is itself a misread non-1 list opened under paragraph text that starts with a non-alphanumeric character: `*e*\n2) a\n   2) ## h\nb\n\n     Verified: x` (and the same shape opening with a backtick span, a quoted word or a line of `-->`) is excused at e101a7f63 through the carve-out (`_excused` True) and refused at both 60357856384c and the pre-BG2000 parent 603578563^, while markdown-it reads line 6 as an indented code block. CommonMark reads `2) a` as paragraph text, so no list is open. The reader takes it as an item (the pre-existing misread below), and the repair now counts that item's own `a` as paragraph text, so the nested `2) ## h` (three leading spaces) satisfies `continues`, the list stays open across the lazy line and the blank, and the five-column key falls short of four columns past it. Before the repair the nested heading item opened, the lazy line at column 0 closed every list, and the key was code. Found by a 160k-shape differential fuzz (head vs 603578563^ vs markdown-it), the only fail-open change it found. It again contradicts the fragment's claim that where the reader cannot tell it still reads the line as code (changelog.d/BG2000.md:6). A candidate guard that skips the item-line count once `doubt` is set brings back the round-1 shape (four leading spaces) `- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x`, so the fix must cover both shapes, each kept as a control
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC10** BG2057 AC3 still passes: The round 2 REJECT finding no longer holds: [pre-existing] a non-1 ordered item straight under paragraph text that does not start with a letter or digit opens a list in the reader, though CommonMark lets only a list starting at 1 interrupt a paragraph: `*e*\n2) a\n\n     Verified: x` is excused at 603578563^, at 60357856384c and at e101a7f63, while markdown-it reads line 4 as code. Unfiled (BG2056 is the comment-lazy-line family, a different shape) and is the root the regression above builds on
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC11** BG2057 AC4 still passes: BG2000 AC1 still passes: Given `text`, then `2) ## h`, then a seven-column key line, when `_fenced_lines` reads it, then no line is code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_numbered_heading_item_does_not_interrupt_a_paragraph
  - **Verified:** yes (2026-12-20)
- [ ] **AC12** BG2057 AC5 still passes: BG2000 AC2 still passes: Given `- a`, a blank line, a three-space-indented `- ~~~` and a four-column key line, when `_fenced_lines` reads it, then the key line is not code
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_nested_items_fence_ends_with_that_item
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
