# BG1919: The Dollar cost and Dollars per point rows leave `claude -p` lane-run spend unpriced over stamps that hold their subagents

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, changelog.d/
> **Severity:** Medium
> **Points:** 2

## Summary

Found by the BG1738 builder and review. BG1738 adds a lane run's total to the report's token actual when the run's readings hold their subagents. `sprint_report._estimates_section` passes `run_state.delegated_split(...)` to `_usd_rows` only when `not whole`, so over such a run the Tokens row includes the lane runs and the Dollar cost and Dollars per point rows do not. The comment at the `PRICES_RULE` block and the `_usd_rows` docstring still describe the old case. The lane-run clause in the checklist (`sprint_report.py`, the `lane run total(s)` text) and the retro's tagged sentence each survive a mutant.

## Steps to Reproduce

1. Close a run whose stamps hold their subagents and that ran a headless lane. 2. The Tokens row includes the lane total. 3. The Dollar cost row prices fewer tokens than the Tokens row counts, with no mention.

## Proposed Fix

Price the lane-run totals in the Dollar rows (or name them as unpriced with their token count, as `_delegated_reach` does for supplied totals), correct the comment and the docstring, and pin the checklist clause and the retro sentence.

## Acceptance Criteria

- [ ] **AC1** Over a run whose readings hold their subagents, the Dollar cost row prices the lane-run totals the Tokens row adds, or names them as unpriced with their token count
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDollarRowTests::test_the_dollar_row_reaches_the_lane_runs_the_tokens_row_adds
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** The `PRICES_RULE` comment and the `_usd_rows` docstring describe the whole-run case correctly
  - **Verify:** manual read the PRICES_RULE comment and `_usd_rows` docstring in sprint_report.py and confirm each describes the whole-run case
- [ ] **AC3** The checklist lane-run clause and the retro's tagged sentence each have a test that fails when the clause is removed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDollarRowTests::test_the_checklist_and_retro_lane_run_clauses_are_pinned
  - **Verified:** yes (2026-12-13)

## Impact

A signed page states a dollar figure that leaves out spend its own Tokens row counts.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-12 | orchestrator | Affects widened to test_report_usd.py: BG1319 AC3 pinned the run Dollar row to the premium estimate alone over a Codex lane run, which is the omission this bug fixes. Its run-row assertion is re-ruled to expect the lane run at its token rate beside the premium estimate. The unit row is unchanged (found at build) |
| 2026-12-12 | orchestrator | Affects widened to reference-evidence-schema.md, whose rule-mark table must list the lane_run_dollars mark the round-two repair adds |
