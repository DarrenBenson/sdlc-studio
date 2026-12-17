# BG2094: Dollar cost reporting mixes cost bases, hides a partly priced role and offers no on-record raise of a dollar ceiling

> **Status:** Open
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/lib/run_state.py,.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py,.claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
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
- [ ] **AC2** The behaviour described is corrected: RV0033 CODE-2, CODE-3, CODE-5: the dollars-per-point median behind the plan budget and the close's over-1.5x issue mixes earlier pages filed under different...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read the cited functions (RV0033 CODE leg).
- [ ] **AC4** The proposed fix lands, pinned by a test: Count only pages on the current `page_cost_marks` (or state the mix); add --spend-usd to appetite resize under the --decision rule; mark a partial cell $x.xx+...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
