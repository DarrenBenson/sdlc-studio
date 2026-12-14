# BG1996: US1439 AC1 checks six of the 138 folded fragments

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/tests/test_lean_release_cut_v662.py
> **Evidence:** v6.6.2 run, US1439 review
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:18Z

## Summary

AC1's test samples six phrases (`FOLDED`, `tools/tests/test_lean_release_cut_v662.py`:54-61) and checks only those for having reached the 6.6.2 section, so dropping any other fragment's text passes: deleting the BG0977 sentence "`status.py --brief` now exists." from CHANGELOG.md survived alone. The cut itself is right (all 138 deleted fragments appear verbatim in the 6.6.2 range).

## Steps to Reproduce

1. In a scratch copy, delete the BG0977 sentence from CHANGELOG.md's [6.6.2] section.
2. Run US1439 AC1's Verify: it passes.

## Proposed Fix

Check every fragment deleted in the cut commit (read from `git show --name-status` on the cut or a recorded list) against the 6.6.2 range, rather than a six-item sample; carry the pattern into the next cut module's template.

## Acceptance Criteria

- [ ] **AC1** Given CHANGELOG.md with any one folded 6.6.2 fragment's text removed, when AC1's test runs, then it fails naming the fragment
  - **Verify:** pytest tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_every_folded_fragment_sits_in_the_662_range

## Impact

A future cut can drop a fragment's text from the CHANGELOG with the cut's own gate green.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
