# BG2082: The close's carve-out reader is a hand-rolled CommonMark reader that does not converge: a fuzz still finds fail-open shapes

> **Status:** Open
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** pre-existing (2026-12 (the carve-out since BG1927))
> **Evidence:** sdlc-studio/reviews/verdicts/BG2081/2d5deb34bd20-6c0c8b26.txt; verdicts/BG2080/52a6fc0ae097-e8349ac5.txt
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:12Z

## Summary

gate.py `_fenced_lines` decides which `Verified:` keys sit in code by re-implementing CommonMark's list, quote, fence, HTML and setext rules by hand. Run 3 repaired it shape by shape (BG1971, BG2000, BG2048, BG2049, BG2057, BG2080, BG2081) and each round's reviewer fuzz found new fail-open shapes. The BG2081 review's 605k-shape fuzz against markdown-it's commonmark preset found about 1,800 shapes that were already fail-open at 10952d481, and the BG2080 round-2 repair adds fail-closed under-reads (the shape `-   a`, then a line of two spaces and `+`, then a tab and `>>Verified: {}`: prose in markdown-it, read as code).

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Run the reviewers' differential: generate list/quote/fence/HTML shapes ending in a `Verified:` key, read each with markdown-it (commonmark preset) and with `gate._fenced_lines`, and count keys markdown-it reads as code that the gate excuses.

## Proposed Fix

Read the document with a real CommonMark parser (markdown-it-py, already a soft dependency of the docs lane) and take code-block line ranges from its token map, keeping the hand reader only as a fallback when the parser is absent; or bound the carve-out to the shapes the corpus actually holds and refuse (fail closed) on anything else.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every key the close excuses as sitting in code is one a CommonMark parser reads as code, on every shape a differential fuzz generates.
- [ ] **AC2** The behaviour described is corrected: gate.py `_fenced_lines` decides which `Verified:` keys sit in code by re-implementing CommonMark's list, quote, fence, HTML and setext rules by hand.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run the reviewers' differential: generate list/quote/fence/HTML shapes ending in a `Verified:` key, read each with markdown-it (commonmark preset) and with...
- [ ] **AC4** The proposed fix lands, pinned by a test: Read the document with a real CommonMark parser (markdown-it-py, already a soft dependency of the docs lane) and take code-block line ranges from its token...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
