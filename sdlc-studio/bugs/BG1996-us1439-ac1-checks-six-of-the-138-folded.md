# BG1996: US1439 AC1 checks six of the 138 folded fragments

> **Status:** Fixed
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

Widened 2026-12-15 (RUN-01M9WQJZ, from the US1447 and BG2034 reviews): the v6.6.3 cut module has the same weakness. test_the_notes_and_pins_name_663 does not pin the notes' count of CR0787's five items in seven stories or the Upgrading from 6.6.2 adopt_after sentence (the US1440 bullet names it too, so deleting the sentence stays green). On the same pages: the What-changes bullet still opens with "An open bug filed with 6.6.3" before the sentence that states the shape rule, and existing-users item 2 does not say that a pre-upgrade bug given a `## Reach` heading is judged, or that the adopt_after cutoff also exempts stories of the same number (reference-upgrade.md). The fix covers these with the 6.6.2 module.

## Steps to Reproduce

1. In a scratch copy, delete the BG0977 sentence from CHANGELOG.md's [6.6.2] section.
2. Run US1439 AC1's Verify: it passes.

## Proposed Fix

Check every fragment deleted in the cut commit (read from `git show --name-status` on the cut or a recorded list) against the 6.6.2 range, rather than a six-item sample; carry the pattern into the next cut module's template.

## Acceptance Criteria

- [ ] **AC1** Given CHANGELOG.md with any one folded 6.6.2 fragment's text removed, when AC1's test runs, then it fails naming the fragment
  - **Verify:** pytest tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_every_folded_fragment_sits_in_the_662_range
  - **Verified:** yes (2026-12-16)

## Impact

A future cut can drop a fragment's text from the CHANGELOG with the cut's own gate green.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-15 | sdlc-studio | Widened to the v6.6.3 cut module's unpinned sentences and two wording gaps the US1447 and BG2034 reviews recorded |
