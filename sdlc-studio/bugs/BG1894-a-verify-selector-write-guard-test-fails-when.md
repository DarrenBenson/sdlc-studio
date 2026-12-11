# BG1894: A Verify-selector write-guard test fails when pytest runs from the scripts directory because it passes . as the repository root

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1839 review (RUN-01M9G9F2), pre-existing, from BG0570

## Summary

`tests/test_file_finding.py` `VerifySelectorWriteGuardTests.test_one_reader_answers_which_file_a_selector_targets` (~3535 and ~3541) calls `ff.check_verify_selectors(".", ...)`, so the repository root is the working directory. Run from the scripts or tests directory, the second assertion fails (`ValueError not raised` at line 3540); reproduced on main from `scripts/tests`. Other tests in the class use `self._ROOT`.

## Steps to Reproduce

1. `cd .claude/skills/sdlc-studio/scripts/tests && python3 -m pytest test_file_finding.py -k VerifySelectorWriteGuardTests`.
2. One failure at test_file_finding.py:3540.

## Proposed Fix

Pass `self._ROOT` instead of `"."` in the selector-guard calls (lines ~3535, ~3541, ~3575, ~3578).

## Acceptance Criteria

- [ ] **AC1** The selector write-guard tests pass when pytest runs from the scripts directory and from the repository root
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::VerifySelectorWriteGuardTests::test_one_reader_answers_which_file_a_selector_targets
  - **Verified:** yes (2026-12-11)

## Impact

The suite is order- and directory-dependent, so a contributor running tests from the scripts directory sees a false red.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
