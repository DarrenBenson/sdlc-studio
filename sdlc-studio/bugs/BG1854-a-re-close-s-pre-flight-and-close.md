# BG1854: A re-close's pre-flight and close --dry-run read the previous attempt's goal panel

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py, changelog.d/BG1854.md
> **Distinct-from:** BG0985, BG0823, BG1128
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:08:14Z

## Summary

US1435's repair clears `close_goal_judgement` only inside `cmd_close`, just before the chain (sprint.py:12400-12403). `close_preflight` runs earlier, through `_report_preflight` (sprint.py:12283) and `close_dry_run` (sprint.py:9267), and builds the checklist through `_checklist_blockers`, which reads whatever panel is on record. A re-close whose seats have since recorded per-clause answers is told goal-judged blocks when it will not. US1435's QA review recorded it as [new] on its APPROVE; it was not filed. The filed verdict and the sign are right.

## Steps to Reproduce

1. Close a run with an UNANSWERED goal panel and a recorded verdict.
2. Record per-clause seat answers, then run `sprint.py close --dry-run`.
3. It lists goal-judged: goal panel silent.

## Proposed Fix

Clear or ignore the recorded goal judgement in the pre-flight the same way the chain does, so the preview reads the panel the close will read.

## Acceptance Criteria

- [ ] **AC1** On a re-close whose previous attempt recorded an UNANSWERED goal panel and whose seats have since recorded per-clause answers, `close --dry-run` does not list `goal-judged: goal panel silent`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::GoalPanelCloseOrderTests::test_a_re_close_dry_run_does_not_read_the_previous_attempts_panel
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** `close_preflight` on that re-close ignores the recorded `close_goal_judgement` in its checklist rows and leaves the run state's recorded judgement unchanged (the pre-flight stays read-only)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::GoalPanelCloseOrderTests::test_a_re_close_preflight_ignores_the_previous_panel_and_writes_nothing
  - **Verified:** yes (2026-12-11)

## Impact

An operator re-closing a run is told a row blocks that the close will clear: advisory noise, no wrong verdict.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
