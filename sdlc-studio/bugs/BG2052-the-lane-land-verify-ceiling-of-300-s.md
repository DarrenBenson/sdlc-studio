# BG2052: The lane-land verify ceiling of 300 s records no measurement, so a slow criterion reads red at landing

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, tools/tests/test_lint_workflow_coverage.py, changelog.d/BG2052.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py
> **Origin:** pre-existing (2026-12)
> **Evidence:** RUN-01M9Y2N9, BG1998 QA verdicts 6f2bae1a158e and efc3d284390b
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:44:00Z

## Summary

sprint.py `LANE_VERIFY_TIMEOUT = 300` holds the lane-land criteria run to 300 s with no measurement recorded beside it, unlike the release gate's ceiling after BG1998. US1134 AC4 took about 502 s on the gate host at the v6.6.2 release gate, so it would read red at a lane landing where a timeout reads the same as a regression. Raised as pre-existing by BG1998's QA review, rounds 1 and 2.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Read sprint.py `LANE_VERIFY_TIMEOUT` and compare with gate.py's measured `VERIFY_TIMEOUT`.

## Proposed Fix

Derive the lane-land ceiling from the release gate's measured ceiling, or measure its own and record it in the same `measured:` form, pinned by the coverage test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every per-verifier ceiling the tooling applies by default records the measurement it was set from.
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_every_default_verify_ceiling_records_its_measurement
- [ ] **AC2** The behaviour described is corrected: sprint.py `LANE_VERIFY_TIMEOUT = 300` holds the lane-land criteria run to 300 s with no measurement recorded beside it, unlike the release gate's ceiling after...
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_lane_land_ceiling_records_its_measurement
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read sprint.py `LANE_VERIFY_TIMEOUT` and compare with gate.py's measured `VERIFY_TIMEOUT`.
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_lane_land_ceiling_records_its_measurement
- [ ] **AC4** The proposed fix lands, pinned by a test: Derive the lane-land ceiling from the release gate's measured ceiling, or measure its own and record it in the same `measured:` form, pinned by the coverage...
  - **Verify:** pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_lane_land_ceiling_records_its_measurement

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
