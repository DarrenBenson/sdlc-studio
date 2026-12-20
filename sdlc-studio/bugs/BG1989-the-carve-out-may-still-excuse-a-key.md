# BG1989: The carve-out may still excuse a key in one deeply nested quote and fence shape recorded in BG1970's APPROVE

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG1989.md
> **Evidence:** RV0031 PERSONA-1
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:55Z

## Summary

BG1970's QA APPROVE (sdlc-studio/reviews/verdicts/BG1970/e9195814cf38-9a2a1edd.txt) records a `[regression]`: a list item opening with a heading (`- # h`), then a two-space-indented quote holding a nested item that opens a quoted backtick fence, then an unindented quote opening a tilde fence, then the quoted `Verified` key line and a quoted tilde closer. The reviewer found CommonMark and the base read the key as code while head does not, so `_close_owned_change_only` excuses a no-to-yes change (fail-open). It was 1 of 11 minimised shapes in 400,000 generated and was recorded, not held. Neither RV0031's PERSONA leg (360 variants against markdown-it) nor this drafting (24 variants) reproduced it from the prose, so the exact input must be recovered first.

## Steps to Reproduce

1. Read the ISSUES line of sdlc-studio/reviews/verdicts/BG1970/e9195814cf38-9a2a1edd.txt.
2. Rebuild the shape and compare `gate._fenced_lines` with markdown-it-py's commonmark preset; if no variant diverges, record the finding as not reproduced and close it.

## Proposed Fix

Recover the exact shape from the reviewer's generator; if it reproduces, pin it in the container table and make the reader keep the outer quote's container when the nested fence opens; if it does not, close this bug as not reproduced with the variants tried.

## Acceptance Criteria

- [ ] **AC1** Given the nested shape recorded in BG1970's QA APPROVE, when `_fenced_lines` reads it, then it agrees with markdown-it, or the bug records the variants tried and that none diverged
  - **Verify:** manual rebuild the shape from sdlc-studio/reviews/verdicts/BG1970/e9195814cf38-9a2a1edd.txt and compare gate._fenced_lines with markdown-it-py commonmark

## Impact

If real, a stale Verified stamp in that shape is excused at close; the notes' claim that a key inside a code fence is no longer excused would then be slightly too strong.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
