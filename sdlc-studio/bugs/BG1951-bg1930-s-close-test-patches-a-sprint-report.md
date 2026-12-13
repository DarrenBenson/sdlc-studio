# BG1951: BG1930's close test patches a `sprint_report` object the close may not import

> **Status:** Fixed
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

`BuildCallersChecklistTests.test_the_close_makes_one_checklist_pass` wraps `checklist` and `build_report` on the `sr` module the test file imported, then calls `sprint._file_the_report`, which imports `sprint_report` at call time from `sys.modules`. When an earlier test on the same worker has left a different `sprint_report` object in `sys.modules` (the reload hazard BG1329 named), the close reads that object, the wraps see nothing, and the test fails `1 != 0`. It failed so in the commit gate of an unrelated change (BG1941, 4162 passed, 1 failed) and passes alone.

## Steps to Reproduce

Run a commit gate whose selection puts a test that leaves another `sprint_report` in `sys.modules` on the same worker before `BuildCallersChecklistTests.test_the_close_makes_one_checklist_pass`, or drop the `sprint_report` entry from `sys.modules` before the close runs: the test fails `1 != 0`.

## Proposed Fix

Pin `sys.modules["sprint_report"]` to the test file's `sr` for the close call, and add a test that drops the entry first to stand in for the reload.

## Acceptance Criteria

- [ ] **AC1** The close test counts the close's checklist passes whatever `sprint_report` object `sys.modules` holds before it runs.
  - **Verify:** pytest -x .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_the_close_counts_its_passes_after_a_reload
  - **Verified:** yes (2026-12-13)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Created via `new` (deterministic) |
