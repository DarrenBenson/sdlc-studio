# BG2002: The PRD's Environment Variables table has no row for PATH, which `command_audit` examples now extends, so the PRD refresh test is red

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** sdlc-studio/prd.md, changelog.d/BG2002.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-14T14:28:20Z

## Summary

(regression from US1444) `command_audit.py examples` builds each example's child environment with `PATH` extended by a directory of harness stubs (`command_audit.py` ~1287). The PRD refresh guard reads every environment variable the scripts read and requires a row in the PRD's Environment Variables table for each, and PATH has none, so `tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests` (three tests) is red on the branch tip. US1444's commit did not select that module, so its gate passed. Every later commit that selects it is refused, which blocked US1443's landing.

## Steps to Reproduce

1. On feat/cr0787-whole-defect-scope at 8df5bda33 run `python3 -m pytest -q tools/tests/test_lean_prd_refresh.py -k every_variable`.
2. It fails: the Environment Variables table has no row for PATH.

## Proposed Fix

Add a PATH row to the PRD's Environment Variables table beside the PYTHONPATH row, stating that `command_audit.py examples` extends it, never replaces it, with a directory of stub harness CLIs for each example's child, and that it is otherwise read as the host sets it. Add the PRD revision row the PRD's own guards ask for.

## Acceptance Criteria

- [ ] **AC1** Given the PRD at the branch tip, when `tools/tests/test_lean_prd_refresh.py` runs, then all its tests pass and the table names PATH with how `command_audit` examples uses it
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests
  - **Verified:** yes (2026-12-14)

## Impact

Every commit whose selection includes the PRD refresh tests is refused until this is fixed, so it blocks the rest of the run. Medium: a red commit gate on the run's own branch.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
