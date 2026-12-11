# BG1893: `find_data_header` files a workflow row in the wrong table when the status column is aliased through `conventions.status_column`

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1839 review (RUN-01M9G9F2), pre-existing
> **Distinct-from:** BG1839

## Summary

`lib/sdlc_md.py` `find_data_header` (~1135) prefers the last ID table that has a Status column, judged by `"status" in lowered`. A project that names its status column through `conventions.status_column` (for example `State`) has no literal `status` header, so the Active table is not preferred and `artifact.py new --type workflow` appends the row to the last ID table, the Completed one. A substring mutant on the comparison survives, and the docstring omits the `triage_noise` and `reconcile` callers.

## Steps to Reproduce

1. Set `conventions.status_column: [State]` and give the workflow index an Active table headed `| ID | ... | State |` above a Completed table without it.
2. `artifact.py new --type workflow --title X`: the row lands in Completed.

## Proposed Fix

Let `find_data_header` take the project's status-column aliases (as `reconcile` reads them) and match any of them exactly; update the docstring's caller list; pin the alias and the substring cases.

## Acceptance Criteria

- [ ] **AC1** Given a workflow index whose Active table names its status column by a declared alias, when a workflow row is added, then it lands in the Active table
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::FindDataHeaderAliasTests::test_an_aliased_status_column_is_preferred
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a header cell that merely contains the word status (such as Status note), then it is not taken as the status column
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::FindDataHeaderAliasTests::test_a_substring_status_header_is_not_the_status_column
  - **Verified:** yes (2026-12-11)

## Impact

On a project with an aliased status column a new workflow is filed as completed and drops out of the active list.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
