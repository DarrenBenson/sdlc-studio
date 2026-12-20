# BG2049: BG1989 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2049.md
> **Origin:** regression (BG1989)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T11:25:24Z

## Summary

BG1989 was rejected at round 2, the review cap, by qa-seat-BG1989-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] the repair makes the carve-out excuse a key that markdown-it, the round-1 code (b95857b05) and the pre-BG1989 base (b95857b05^) all read as code: `- a\n  > - <3 backticks>\n    > >     Verified: {}\n` and `- a\n  >- <3 backticks>\n    >>     Verified: {}\n` (a fence opened on a list item inside a quote inside an outer item, then a line indented to the outer item's content that adds a second quote marker and four columns) are an indented code block in markdown-it commonmark (tokens: fence [1,2], blockquote [2,3], code\_block [2,3]), but at head `_fenced_lines` omits the key line and `_excused` returns True (fail-open)\, round 1 and the base return False. The same holds with an HTML comment opener (`- a\n  >- <!--\n    >>     Verified: {}\n`) and with `- >\n  >- <3 backticks>\n    >>     Verified: {}\n`. It comes from the new holding-stack handling, where a quote marker left of the inner item's content column pops back to the outer item (gate.py:1611-1623) and the next line no longer opens code. A 150,000-document differential against markdown-it found 5 such new under-reads (head wrong, round 1 right) against 69 fixed\, none of the 10 controls in the new test has a second quote marker on the line after the inner item; BLOCKING: [regression] a second family, `>y\n    #\n    >~~~\n>Verified: {}\n` and `>->\n    -\n    >~~~\n>Verified: {}\n`, involves no list item in the input and is also excused at head but not at round 1 or the base. markdown-it reads the four-space-indented `>~~~` as a fence opener inside the quote, so the key is fence content\, this follows markdown-it's lazy-line handling (the AC names markdown-it as the oracle), and I did not check it against another CommonMark implementation; [regression] counting a tab after a list marker by columns still makes `-\t# h\n  - \n    Verified: yes\n` and `-\ta\n  - \n    Verified: yes\n` read the last line as code where the base and markdown-it read prose (gate.py, the tab-column handling from b95857b05). It fails closed (a genuine close is refused, never excused) and the repair did not touch it, so it is not held, but nothing records it\, file it or fix it inside the unit; [gap] the new test's controls cover no line that, after the inner item, adds quote markers past the outer item's content column, which is the shape of the first regression above (test\_gate.py, test\_a\_list\_inside\_a\_quote\_does\_not\_replace\_the\_item\_holding\_it)

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- changelog.d/BG1989.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG1989 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1989 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG1989 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] the repair makes the carve-out excuse a key that markdown-it, the round-1 code (b95857b05) and the pre-BG1989 base (b95857b05^) all read as code: `- a\n  > - <3 backticks>\n    > >     Verified: {}\n` and `- a\n  >- <3 backticks>\n    >>     Verified: {}\n` (a fence opened on a list item inside a quote inside an outer item, then a line indented to the outer item's content that adds a second quote marker and four columns) are an indented code block in markdown-it commonmark (tokens: fence [1,2], blockquote [2,3], code\_block [2,3]), but at head `_fenced_lines` omits the key line and `_excused` returns True (fail-open)\, round 1 and the base return False. The same holds with an HTML comment opener (`- a\n  >- <!--\n    >>     Verified: {}\n`) and with `- >\n  >- <3 backticks>\n    >>     Verified: {}\n`. It comes from the new holding-stack handling, where a quote marker left of the inner item's content column pops back to the outer item (gate.py:1611-1623) and the next line no longer opens code. A 150,000-document differential against markdown-it found 5 such new under-reads (head wrong, round 1 right) against 69 fixed\, none of the 10 controls in the new test has a second quote marker on the line after the inner item
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a second family, `>y\n    #\n    >~~~\n>Verified: {}\n` and `>->\n    -\n    >~~~\n>Verified: {}\n`, involves no list item in the input and is also excused at head but not at round 1 or the base. markdown-it reads the four-space-indented `>~~~` as a fence opener inside the quote, so the key is fence content\, this follows markdown-it's lazy-line handling (the AC names markdown-it as the oracle), and I did not check it against another CommonMark implementation
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [regression] counting a tab after a list marker by columns still makes `-\t# h\n  - \n    Verified: yes\n` and `-\ta\n  - \n    Verified: yes\n` read the last line as code where the base and markdown-it read prose (gate.py, the tab-column handling from b95857b05). It fails closed (a genuine close is refused, never excused) and the repair did not touch it, so it is not held, but nothing records it\, file it or fix it inside the unit
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] the new test's controls cover no line that, after the inner item, adds quote markers past the outer item's content column, which is the shape of the first regression above (test\_gate.py, test\_a\_list\_inside\_a\_quote\_does\_not\_replace\_the\_item\_holding\_it)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG1989 AC1 still passes: Given the nested shape recorded in BG1970's QA APPROVE, when `_fenced_lines` reads it, then it agrees with markdown-it, or the bug records the variants tried and that none diverged
  - **Verify:** manual rebuild the shape from sdlc-studio/reviews/verdicts/BG1970/e9195814cf38-9a2a1edd.txt and compare gate._fenced_lines with markdown-it-py commonmark

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
