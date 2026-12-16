# BG1997: US1427 AC5's stamps-staged clause is pinned by no Verify

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/stories/US1427-prune-the-exact-duplicate-tests-the-double-run.md
> **Evidence:** v6.6.2 run, BG1981 review
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:21Z

## Summary

US1427 AC5's Then requires that `verify_ac.py stamps --staged` (the stamps-staged lane) passed when the unit was committed. Neither the original Verify nor BG1981's replacement (US1427 story line 106) checks it: the new one checks only the commit message counts and the unchanged noise baseline.

## Steps to Reproduce

1. Read AC5 and its Verify in sdlc-studio/stories/US1427-prune-the-exact-duplicate-tests-the-double-run.md (lines 101-107).
2. `git show 4def93a4b^:sdlc-studio/stories/US1427-prune-the-exact-duplicate-tests-the-double-run.md`: the old Verify checked only the baseline diff and a count ceiling.

## Proposed Fix

Extend AC5's Verify to run `verify_ac.py stamps --staged` against the prune commit 687e93f47 (or check the stamps lane's record for it), or split the clause into its own criterion with `Verify: manual` stating what to check.

## Acceptance Criteria

- [ ] **AC1** Given US1427 AC5, when its Verify runs or is read, then the stamps-staged clause is checked by machine or recorded as manual
  - **Verify:** manual read US1427 AC5: its Verify covers the stamps-staged lane or the clause carries its own manual Verify

## Impact

AC5 reads as verified for a clause nothing checked.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
