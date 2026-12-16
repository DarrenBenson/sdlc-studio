# BG2033: The test-noise budget has one line of margin and no zero entries for CR0787's new modules

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/test-noise-baseline.json, tools/tests/test_test_noise.py
> **Origin:** gap (BG2014)
> **Evidence:** RV0032 DELTA-2 (delta review of BG2014)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9WQJZ - raised during the run, 2026-12-15T11:34:41Z

## Summary

After BG2014 a full run under the noise judge printed 103 diagnostic lines against the recorded `_total` of 104, so one more leaked line anywhere turns the push gate and CI's shard judge red. The new modules `test_bug_reach`, `test_finding_origin`, `test_lean_report` and `test_validate_bug_reach` have no entry in tools/test-noise-baseline.json; the judge reports them as no entry, contributing zero, so a module that starts leaking is not named against its own budget.

## Reach

- tools/test-noise-baseline.json module entries and `_total`

## Steps to Reproduce

1. Run the full suite with the noise judge as the push gate does.
2. Read its total (103 of 104) and its no-entry line for the four modules.

## Proposed Fix

Record explicit zero entries for the four modules and lower `_total` to the measured figure in a recorded decision; never raise it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every test module the full run collects has its own noise budget entry
  - **Verify:** pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** tools/test-noise-baseline.json names `test_bug_reach`, `test_finding_origin`, `test_lean_report` and `test_validate_bug_reach` with a budget of 0
  - **Verify:** manual read tools/test-noise-baseline.json for the four entries

## Impact

The next stray print fails a push far from its cause, and a leak in a new module is not attributed to it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
