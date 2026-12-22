# BG2117: US1444 AC2's Verify line names a boundary-only test, so the weekly corpus-verify reads it red

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/stories/US1444-command-audit-runs-every-shipped-command-example-in.md,changelog.d/BG2117.md
> **Origin:** regression (BG2007 (made the example run boundary-only))
> **Evidence:** Scheduled Lint run 50793941247, corpus-verify job, 21/12 12:43 UTC.
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-21T14:00:33Z

## Summary

The scheduled Lint run 50793941247 (21/12) failed corpus-verify on one new red criterion, US1444::AC2: its Verify line runs `test_command_examples.py`::ExampleRunTests::`test_every_shipped_example_runs_or_is_marked`, which skips outside the boundary suite (BG2007), and a criterion whose only test skipped is red.

## Reach

- sdlc-studio/stories/US1444-command-audit-runs-every-shipped-command-example-in.md
- .github/workflows/lint.yml

## Steps to Reproduce

Read run 50793941247's corpus-verify job: 'NEW: US1444::AC2' with 'verifier exited 0 but every selected test was SKIPPED'.

## Proposed Fix

Re-point US1444 AC2 at a test that runs outside the boundary suite (ExampleParseCheckTests covers the same examples), or have the corpus-verify job set the boundary flag for boundary-only verifiers; prefer the first.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every Done unit's Verify line runs a test that executes in the environment that verifies it.
  - **Verify:** manual the next scheduled Lint run's corpus-verify job reports no red criterion for US1444
- [ ] **AC2** US1444 AC2's Verify line names a test that runs outside the boundary suite.
  - **Verify:** grep -q "ExampleParseCheckTests" sdlc-studio/stories/US1444-command-audit-runs-every-shipped-command-example-in.md
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
