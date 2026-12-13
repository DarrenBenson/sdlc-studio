# BG1965: The reconcile drift preview test patches the sys.modules reconcile, not the one sprint.py bound, so it fails in some test orders

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, changelog.d/
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-13T18:02:48Z

## Summary

`DryRunAgreesWithCloseOnReconcileAndValidateTests._reconcile` (`test_close_dry_run_nonblocking.py` ~228) patches `detect_all` on `lean._live("reconcile")`, the module `sys.modules` holds when the test runs. `sprint._close_reconcile` calls `reconcile.detect_all` through the module sprint.py bound at its own import. When an earlier test on the same worker has put another `reconcile` in `sys.modules`, the patch misses, the close reads the fixture's real drift (2 items) and `test_reconcile_drift_is_previewed_as_carried_not_refused` fails. It failed twice at the push boundary of the sweep run's sign commit (b01672f09, ad9e05f26) and passes alone; the same reload hazard as BG1329 and BG1951.

## Steps to Reproduce

Put a freshly imported `reconcile` into `sys.modules` after `sprint` is imported, then run `test_reconcile_drift_is_previewed_as_carried_not_refused`: the real close reports `reconcile: 2 known issue(s)` and the test fails.

## Proposed Fix

Patch `detect_all` and `derivable_request_drift` on the `reconcile` that the close's `sprint` module binds (`mod.reconcile`), and add a test that swaps `sys.modules["reconcile"]` first to stand in for the reload.

## Acceptance Criteria

- [ ] **AC1** The reconcile drift preview holds whatever `reconcile` object `sys.modules` holds before it runs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests::test_the_drift_preview_holds_after_a_reload
  - **Verified:** yes (2026-12-13)

## Impact

The push boundary refuses every push while the suite's distribution puts the polluting test first, though nothing in the close is wrong.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
