# BG2030: breakdown and goal-review brief re-derive a worklist without --include-low, and the brief tracebacks on an all-Low report

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py, changelog.d/BG2030.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_refine.py
> **Origin:** gap (US1443)
> **Evidence:** RV0032 CODE-3 (sprint.py and refine.py unchanged since 7b6f98cf1; the traceback for a not-last-signed report predates the delta)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:32Z

## Summary

--include-low exists only on sprint plan. sprint breakdown --worklist RPT, goal-review brief --brief-worklist RPT and refine's worklist read (sprint.py around 1461, 6295, 15318; refine.py around 1224) re-derive the report's ids without it, so after plan --worklist RPT --include-low they describe a smaller batch than the one planned. When the report hands over only Low items, goal-review brief dies with an uncaught ValueError from `report_worklist_ids` (sprint.py around 4859). Verified with `last_signed_report` and `_is_low` stubbed, not on a real signed report.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py breakdown --worklist
- .claude/skills/sdlc-studio/scripts/sprint.py goal-review brief --brief-worklist
- .claude/skills/sdlc-studio/scripts/refine.py worklist read
- .claude/skills/sdlc-studio/scripts/sprint.py `report_worklist_ids`

## Steps to Reproduce

1. Plan a worklist with --include-low, then run sprint breakdown --worklist on the same report: the Low units are missing.
2. Run sprint goal-review brief --brief-worklist on a report that hands over only Low items: a ValueError traceback.

## Proposed Fix

Add --include-low to breakdown and goal-review brief (or carry the plan's choice in run state), and catch ValueError in goal-review brief to print a refusal.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every command that reads a report's worklist derives the same batch the plan took, and refuses rather than tracebacks
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_worklist_readers_take_low_items_with_the_plan .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_goal_review_brief_refuses_an_all_low_report
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** breakdown and goal-review brief take the Low items when the plan took them
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_worklist_readers_take_low_items_with_the_plan
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** goal-review brief on an all-Low report prints a refusal and exits non-zero with no traceback
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_goal_review_brief_refuses_an_all_low_report
  - **Verified:** yes (2026-12-16)

## Impact

Downstream commands disagree with the plan about the batch, and one crashes instead of refusing.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
