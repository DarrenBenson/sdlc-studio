# BG2038: `reconcile._owned_columns` calls `conventions.status_column`, which has never existed, so status aliases are never kept out of field projection

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG2038.md
> **Origin:** pre-existing (d587865fe)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T03:14:39Z

## Summary

`reconcile._owned_columns` calls `conventions.status_column(repo_root)`, a function that was never defined (`git log -S "def status_column"` on conventions.py is empty). The AttributeError is swallowed, so a configured status alias column is never excluded from field projection, and `project_fields` can write a file field into a column that holds an alias of Status when a literal Status column also exists. Found by BG1976's reviewer and builder in RUN-01M9Y2N9.

## Reach

- `reconcile._owned_columns`
- `reconcile.project_fields`

## Steps to Reproduce

Configure a status alias column beside a literal Status column in an index and run reconcile.py fields; the alias column is projected

## Proposed Fix

Call `conventions.status_aliases` in `_owned_columns` and pin it with a test

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every reconcile writer leaves a status alias column alone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: `reconcile._owned_columns` calls `conventions.status_column(repo_root)`, a function that was never defined (`git log -S "def status_column"` on conventions.py...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Configure a status alias column beside a literal Status column in an index and run reconcile.py fields; the alias column is projected
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Call `conventions.status_aliases` in `_owned_columns` and pin it with a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
