# BG1946: `verify_ac` restamp tests leave the holder-count comparison, the Affects bracket guard and an expression swap unpinned

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1899 review. In `verify_ac.py`'s borrowed-expression check in `verify_story`, changing the holder-count comparison from greater-than to not-equal survives all tests in `test_verify_restamp_on_changed_expression.py`, so a criterion that merely lost a sharer could be restamped with no test failing. FootprintAgreementMutantTests holds no comma inside brackets, so the Affects tokeniser's bracket guard is unpinned in that class. Two criteria that swap their expressions leave every holder count equal and are not restamped, a limit no test or changelog records.

## Steps to Reproduce

Apply the not-equal mutant to the borrowed check in verify_ac.py and run test_verify_restamp_on_changed_expression.py: all tests pass.

## Proposed Fix

Add a case where two criteria shared an expression and one is deleted, a bracketed-comma shape to FootprintAgreementMutantTests, and either restamp or document the expression-swap case with a test.

## Acceptance Criteria

- [ ] **AC1** a criterion that only lost a sharer of its expression is not restamped, and a test fails if the comparison is widened
  - **Verify:** manual a test in test_verify_restamp_on_changed_expression.py fails when the holder-count comparison in verify_story is widened from greater-than to not-equal
- [ ] **AC2** the expression-swap case is either restamped or recorded as a stated limit with a test
  - **Verify:** manual a test in test_verify_restamp_on_changed_expression.py records what happens when two criteria swap their expressions

## Impact

A later change could restamp a criterion that did not change, or miss a swap, with the suite green.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
