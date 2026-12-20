# BG2098: Re-closing a report moves its row to the end of the reports index, out of id order

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG2098.md
> **Origin:** pre-existing (RUN-01MA0PHX re-close (2026-12-17), push gate on c9646f141)
> **Evidence:** push gate red on c9646f141: `tools/tests/test_lean_delegated_reports_disclosed.py`
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA2AYC - raised during the run, 2026-12-17T15:55:52Z

## Summary

`sprint_report._sync_report_index` removes a report's existing row and appends the new row at the end of sdlc-studio/reports/_index.md. When an older run is reopened and re-closed after a later report is filed (run 3's RPT0066 re-closed after run 4's RPT0067), its row lands below the newer one. `test_lean_delegated_reports_disclosed` then fails the push gate ('the reports index lists each report once, in id order'), so a legitimate reopen breaks main until the rows are reordered by hand.

## Reach

- `.claude/skills/sdlc-studio/scripts/sprint_report.py`

## Steps to Reproduce

Close and file RPT000A, then RPT000B; reopen and re-close the run of RPT000A: its row now follows RPT000B in reports/_index.md.

## Proposed Fix

Replace the row in place when it exists, or insert it in report-id order, and pin a re-close of an older report with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The reports index lists each report once, in id order, however often or late a report is re-filed.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportIndexTests::test_the_index_lists_each_report_once_in_id_order_after_any_refile
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: `sprint_report._sync_report_index` replaces a report's existing row in place (or inserts it in report-id order) rather than appending it at the end of sdlc-studio/reports/_index.md.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportIndexTests::test_sync_replaces_an_existing_row_in_place
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: close and file RPT000A, then RPT000B; reopen and re-close the run of RPT000A: its row still precedes RPT000B in reports/_index.md.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportIndexTests::test_reclosing_an_older_report_keeps_its_row_before_a_newer_one
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: a report filed for the first time is still added in id order (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportIndexTests::test_a_new_report_is_added_in_id_order
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
