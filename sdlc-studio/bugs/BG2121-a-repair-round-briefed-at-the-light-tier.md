# BG2121: A repair round briefed at the light tier moves a unit Done that conformance then refuses for want of a full-tier review

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (2026-12-22)
> **Evidence:** critic-verdicts.md rows for US1474 64b566bf6afb and US1475 c5bba95572ab read light; conformance.py check names both missing critiqued.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-22T02:02:46Z

## Summary

After 3400202b5 landed, lane land wrote US1474's and US1475's round-two briefs at the light tier. lane accept recorded their APPROVEs and moved both units Done, but conformance judges both as missing a review at the depth their risk band demands, so every later commit's artefact gate refuses. The round cap (2) then refuses the full-tier pass, so the only route left is a decision ruling or reopening the unit.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/conformance.py

## Steps to Reproduce

Land a repair for a unit at the round cap whose first round was full tier; record the light-tier round-two APPROVE with sprint.py lane accept; run conformance.py check: the unit reads missing critiqued.

## Proposed Fix

Make lane land, critic.py brief and lane accept use the tier conformance requires, or have lane accept refuse to move a unit Done on a verdict below that depth.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit that lane accept moves Done is conformant.
- [ ] **AC2** The behaviour described is corrected: After 3400202b5 landed, lane land wrote US1474's and US1475's round-two briefs at the light tier.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Land a repair for a unit at the round cap whose first round was full tier; record the light-tier round-two APPROVE with sprint.py lane accept; run...
- [ ] **AC4** The proposed fix lands, pinned by a test: Make lane land, critic.py brief and lane accept use the tier conformance requires, or have lane accept refuse to move a unit Done on a verdict below that depth.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
