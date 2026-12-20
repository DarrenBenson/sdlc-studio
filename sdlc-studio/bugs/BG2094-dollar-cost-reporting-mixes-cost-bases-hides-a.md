# BG2094: Dollar cost reporting mixes cost bases, hides a partly priced role and offers no on-record raise of a dollar ceiling

> **Status:** Fixed
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/lib/run_state.py,.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py,.claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py, .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, changelog.d/BG2094.md
> **Origin:** gap (US1396-US1398, BG2074)
> **Evidence:** sdlc-studio/reviews/RV0033 CODE leg
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:43Z

## Summary

RV0033 CODE-2, CODE-3, CODE-5: the dollars-per-point median behind the plan budget and the close's over-1.5x issue mixes earlier pages filed under different cost bases; `appetite resize` has no dollars argument and a re-plan that raises the ceiling is refused, so a run at its dollar ceiling has no recorded route on; a role with one unpriced model shows its priced dollars as an ordinary $x.xx and the total row's dollars cell is blank.

## Reach

- `.claude/skills/sdlc-studio/scripts/sprint_report.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`

## Steps to Reproduce

Read the cited functions (RV0033 CODE leg).

## Proposed Fix

Count only pages on the current `page_cost_marks` (or state the mix); add --spend-usd to appetite resize under the --decision rule; mark a partial cell $x.xx+ and total the priced dollars with the same mark.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every dollar figure the plan, close and report state says on what basis it was priced and whether it is complete.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::DollarBasisTests::test_every_dollar_figure_names_its_basis_and_completeness
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: the dollars-per-point median behind the plan budget and the close's over-1.5x issue counts only pages filed under the current `page_cost_marks`, or states the mix of bases it counted (CODE-2).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::DollarBasisTests::test_dollars_per_point_median_counts_only_pages_on_the_current_cost_marks
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: a role with one unpriced model shows its priced dollars marked partial (`$x.xx+`), and the total row's dollars cell totals the priced dollars with the same mark instead of being blank (CODE-5).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py::CostAnatomyTests::test_a_partly_priced_role_is_marked_partial_and_the_total_carries_the_mark
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: a run at its dollar ceiling has an on-record route on: `resize_appetite` (behind `appetite resize`) takes a dollar ceiling, and raising it requires `--decision` as a `--spend` raise does (CODE-3).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::OverAppetiteTests::test_resize_appetite_raises_the_dollar_ceiling_only_with_a_decision
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
