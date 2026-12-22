# BG2119: US1480 and US1481 stamp a test their class inherits, so the retired-surface check reads it as deleted

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/tests/test_harness_evidence_runs.py,changelog.d/BG2119.md
> **Origin:** regression (US1480, US1481 (200d22acf))
> **Evidence:** BG2105's land on 21/12 refused on `test_no_stamp_names_a_deleted_test`; reproduced in the small-bugs lane's selection.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-22T00:39:56Z

## Summary

Commit 200d22acf put `test_a_cell_moves_only_on_a_dated_run` on a mixin (`_HarnessRun`) that CopilotRunTests and CodexRunTests inherit. pytest runs the node, but `test_lean_retired_surface`'s stamp check reads only methods defined on the named class, so US1480 AC2 and US1481 AC2 read as naming a deleted test and main is red on that module.

## Reach

- `tools/tests/test_harness_evidence_runs.py`

## Steps to Reproduce

Run `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_stamp_names_a_deleted_test`: it names US1480 AC2 and US1481 AC2.

## Proposed Fix

Define the test on each named class (a thin method calling the shared helper), so every stamped node is a method the class itself defines.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every Verify line names a test method its named class defines.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_stamp_names_a_deleted_test
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** US1480 AC2 and US1481 AC2 still run and pass.
  - **Verify:** pytest tools/tests/test_harness_evidence_runs.py
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | Claude (orchestrator) | Filed |
