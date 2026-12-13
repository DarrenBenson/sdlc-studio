# BG1963: Order-, cwd- and timing-dependent tests fail in batch, under load or outside the repo root

> **Status:** Open
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_help_structure.py,.claude/skills/sdlc-studio/scripts/tests/test_status.py,tools/tests/test_test_census.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py,changelog.d/
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:28Z

## Summary

Four test-isolation defects seen across the sweep. (1) `test_help_structure.py::SprintSurfaceTests` appetite test fails in a batch run and passes alone (BG1925 build). (2) `test_status.py::GatherPerformanceTests` has a 3.0s limit that failed at 3.4s under parallel load (BG1924 build). (3) `tools/tests/test_test_census.py::ImportabilityTests` fails in a reviewer environment and at base (BG1885 r3 review). (4) Five tests in `test_gate.py`, including `SurfaceCompletenessTests`, use cwd-relative `.` paths and fail outside the repo root (BG1912 r2 review).

## Steps to Reproduce

1. Run the full suite in one batch and note the appetite test in SprintSurfaceTests failing.
2. Run GatherPerformanceTests under parallel load.
3. Run ImportabilityTests in a clean reviewer environment.
4. Run test_gate.py from a directory other than the repo root: five tests fail.

## Proposed Fix

Find the shared state behind each failure (module reload, wall-clock limit, import path, `.` paths) and remove it: anchor paths on the file's own location, scale or drop the timing limit, fix the import path.

## Acceptance Criteria

- [ ] **AC1** The SprintSurfaceTests appetite test passes in a batch run.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_help_structure.py::SprintSurfaceTests::test_appetite_and_rolling_sections_name_every_recorded_field_and_flag
- [ ] **AC2** GatherPerformanceTests does not depend on a 3.0s wall-clock limit.
  - **Verify:** manual read test_status.py GatherPerformanceTests and confirm it asserts work done, not elapsed seconds
- [ ] **AC3** ImportabilityTests passes in a clean reviewer environment.
  - **Verify:** manual run python3 -m pytest tools/tests/test_test_census.py from a fresh clone and confirm ImportabilityTests passes
- [ ] **AC4** `test_gate.py` passes when run from a directory other than the repo root.
  - **Verify:** manual run python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py from /tmp with an absolute path and confirm all pass

- [ ] **AC5** `DryRunAgreesWithCloseOnReconcileAndValidateTests.test_reconcile_drift_is_previewed_as_carried_not_refused` holds in any test order: it patches `reconcile.detect_all` on the module `lean._live` returns, and the push boundary run of b01672f09 failed it (the real close printed no reconcile known issue), while it passes alone. The test pins the module the close imports for the call.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-13 | orchestrator | AC5 added: the reconcile drift preview test failed at the push boundary of b01672f09 and passes alone |
