# BG1839: artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, changelog.d/BG1839.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:24Z

## Summary

The workflow index template holds two tables with an ID column: `## Active Workflows` (ID, Story, Current Phase, Status, Last Updated) and `## Completed Workflows` (ID, Story, Completed, Duration, Sessions). `sdlc_md.find_data_header` (`lib/sdlc_md.py`:~1124) returns the LAST table with an ID column, so `file_finding.append_index_row` inserts a new workflow into the Completed table, whose header has no Status column. A new workflow (created in status Created) is therefore listed as completed, the Active table stays empty, and `reconcile.py detect` immediately reports `index-status-column workflow: no index table declares an exact 'Status' column, so all 1 row(s) parse as Unknown`. Reproduced on current main in a throwaway project: `artifact.py new --type workflow --title "Release flow"` then `reconcile.py detect` gives `drift_items`=1. Related to, but not covered by, the closed BG0066 (which fixed the unbounded row scan, not the choice of table).

## Steps to Reproduce

1. In an empty project run `artifact.py --root . new --type workflow --title "Release flow"`.
2. Open sdlc-studio/workflows/_index.md: the row sits under `## Completed Workflows` with `-- | -- | -- | --` cells.
3. Run `reconcile.py --root . detect`: `index-status-column` drift, and the summary counts stay at 0.

## Proposed Fix

Choose the data table for a new row by the type's status column, not by position: prefer the last table whose header carries a Status column (or the declared status alias) and fall back to the last ID table only when none does, in both `find_data_header` callers on the create path. For workflows that makes the Active table take the row. Add a test beside the other index-placement tests.

## Acceptance Criteria

- [ ] **AC1** Given a project with the shipped workflow index, when artifact.py new --type workflow creates a workflow, then its row is in the table that has a Status column and reconcile.py detect reports no index-status-column drift
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::WorkflowIndexPlacementTests::test_new_workflow_lands_in_the_status_table_and_detect_is_clean
  - **Verified:** yes (2026-12-10)

## Impact

Every workflow created through the tool is mis-filed and the project is born with a drift report it cannot clear without hand-editing the index. Low because workflows are created by `story implement` rather than often by hand and nothing is lost, but the first `detect` after creation is red.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
