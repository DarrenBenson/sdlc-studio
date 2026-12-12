# BG1914: `row_from_header` fills only an exact `status` header, so an aliased State column gets `--` instead of the created status

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1893 review as a pre-existing gap. `sdlc_md.row_from_header` fills the status cell only when the header is exactly `status` (`sdlc_md.py`, the `hl == "status"` branch). An index whose status column is a project alias such as `State` gets `--` in a new row, although `find_data_header` now locates that index by its alias.

## Steps to Reproduce

1. Declare `conventions.status_column: State` and give an index a `State` column. 2. Create an artefact with `artifact new`. 3. The new row's State cell reads `--`.

## Proposed Fix

Give `row_from_header` the project's status aliases (or the resolved status column) and fill an aliased column with the created status.

## Acceptance Criteria

- [ ] **AC1** `row_from_header` writes the created status into a header that is one of the project's status aliases
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RowFromHeaderTests::test_an_aliased_status_column_gets_the_created_status
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** An exact `Status` header still fills as before, and an unrelated column named like an alias in another table does not
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RowFromHeaderTests::test_an_exact_status_header_still_fills
  - **Verified:** yes (2026-12-12)

## Impact

A project with an aliased status column has every new row read `--`, so reconcile reports drift on rows the tool itself wrote.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
