# BG2055: No test pins an `SDLC_VERIFY_TIMEOUT` override above the release gate's 900 s default

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_gate.py, tools/tests/test_remote_gate_release.py, tools/tests/test_lint_workflow_coverage.py, changelog.d/BG2055.md
> **Origin:** regression (BG1998)
> **Evidence:** RUN-01M9Y2N9, BG1998 product verdict 9fa58da1a2ba
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:47:05Z

## Summary

BG1998 raised gate.py's `VERIFY_TIMEOUT` to 900, so every override the suite passes (1, 10, 45, 600) is below the default. The mutant `return min(_positive(os.environ.get(VERIFY_TIMEOUT_ENV), VERIFY_TIMEOUT), VERIFY_TIMEOUT)` caps every override at 900 and survives all ceiling tests, though `test_remote_gate_release.py` killed it before BG1998. The release-gate template tells a slower machine to raise the override. The measured line's criterion and run are also free text no test checks. Raised by BG1998's product review.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

Apply the min() mutant in gate.py `_verify_timeout` and run VerifyTimeoutOverrideTests and test_remote_gate_release.py: both pass.

## Proposed Fix

Add an override above the default (1200) to VerifyTimeoutOverrideTests and to the remote-gate release test, and have the coverage test check that the measured line names a criterion that exists.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An `SDLC_VERIFY_TIMEOUT` override above or below the default is the ceiling the release gate applies.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::VerifyTimeoutOverrideTests::test_an_override_above_the_default_is_the_ceiling
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: BG1998 raised gate.py's `VERIFY_TIMEOUT` to 900, so every override the suite passes (1, 10, 45, 600) is below the default.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::VerifyTimeoutOverrideTests::test_an_override_above_the_default_is_the_ceiling
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Apply the min() mutant in gate.py `_verify_timeout` and run VerifyTimeoutOverrideTests and `test_remote_gate_release.py`: both pass.
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_an_override_above_the_default_reaches_the_release_gate
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Add an override above the default (1200) to VerifyTimeoutOverrideTests and to the remote-gate release test, and have the coverage test check that the measured...
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_measured_line_names_a_criterion_that_exists
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
