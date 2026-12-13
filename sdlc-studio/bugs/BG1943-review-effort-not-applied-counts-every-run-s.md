# BG1943: `review_effort_not_applied` counts every run's review records, not the run's own

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

Found by the BG1696 review. `lanes.review_effort_not_applied` builds its `asked` set from every `review-runs/*/*.json` with no `run_id` filter, then intersects it with `effort_not_applied(root, run_id, ...)`. A stamped review from an earlier run therefore marks a unit as asked in this run, so the report can list a unit as having its review effort not applied when this run asked for none. Also unpinned: the `record_review` wiring from `sprint drive` is not on the `Verify` lines, and the `_dispatch_effort` docstring describes the builder only.

## Steps to Reproduce

1. Leave a stamped record for unit X under another run id. 2. In a later run review X with no effort flag and an `inherit` stamp. 3. The report lists X.

## Proposed Fix

Read `asked` only from records whose `run_id` is the run's, and cover the drive wiring and the docstring.

## Acceptance Criteria

- [ ] **AC1** A stamped review record of another run does not mark a unit as asked in this run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReviewEffortRunScopeTests::test_another_runs_record_is_not_asked_here
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** `sprint drive` writes a review record that the report reads, with a test, and the `_dispatch_effort` docstring covers reviewers
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReviewEffortRunScopeTests::test_drive_records_the_review_effort_it_carried
  - **Verified:** yes (2026-12-13)

## Impact

A signed page can state a review effort that was never asked of this run.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-13 | orchestrator | Affects widened to sprint_report.py, whose `_dispatch_effort` docstring AC2 asks to cover the reviewer (builder found it outside Affects) |
