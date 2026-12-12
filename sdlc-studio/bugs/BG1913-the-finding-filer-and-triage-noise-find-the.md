# BG1913: The finding filer and `triage_noise` find the index data header without the project's status aliases, and `artifact.py` keeps a duplicate row appender

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/triage_noise.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, changelog.d/
> **Severity:** Low
> **Points:** 2

## Summary

Found by the BG1893 builder and review. BG1893 made `artifact.py` find an index's data header with the project's status-column aliases (`conventions.status_aliases`). `file_finding.append_index_row` (`file_finding.py`) and the CR and issue paths in `file_finding.py` and `triage_noise.py` still call `sdlc_md.find_data_header(lines)` with no aliases, and `artifact._append_index_row` duplicates `file_finding.append_index_row`. On an index whose status column is an alias the two creators can pick different tables, and the one that ignores aliases may append to the wrong one. The `file_finding.append_index_row` docstring and the import comment near the top of `artifact.py` still describe the old shared appender.

## Steps to Reproduce

1. In a project whose `conventions.status_column` names `State`, give a bug index a leading Summary-style table that carries an ID column but no Status column, and a data table whose status column is `State`. 2. File a bug with `file_finding.append_index_row` and with `artifact new`. 3. The two paths can choose different tables.

## Proposed Fix

Pass `conventions.status_aliases(root)` at every `find_data_header` call in `file_finding.py` and `triage_noise.py`, make `artifact._append_index_row` call the one shared appender (or the reverse), and correct the two stale comments. Pin the batch appender (`new_batch`) and the `meta_new` alias write with tests.

## Acceptance Criteria

- [ ] **AC1** Every `find_data_header` call in `file_finding.py` and `triage_noise.py` passes the project's status aliases, so an aliased status column picks the same table in every creator
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::AliasedStatusColumnIndexTests::test_the_filer_appends_to_the_table_an_alias_names
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** There is one row appender: `artifact._append_index_row` and `file_finding.append_index_row` no longer duplicate each other
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::OneIndexAppenderTests::test_artifact_and_filer_share_one_row_appender
  - **Verified:** yes (2026-12-12)
- [ ] **AC3** The `new_batch` appender and the `meta_new` alias write each have a test that fails when the alias is dropped
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::AliasedStatusColumnIndexTests::test_batch_and_meta_new_write_into_the_aliased_table
  - **Verified:** yes (2026-12-12)

## Impact

A project that declares a status alias gets its row in a different table depending on which creator ran.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
