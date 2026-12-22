# BG2121: A repair round briefed at the light tier moves a unit Done that conformance then refuses for want of a full-tier review

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/conformance.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py, tools/test-noise-baseline.json, changelog.d/BG2121.md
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

- [ ] **AC1 (invariant)** A unit `sprint.py lane accept` moves to Done owes nothing `conformance.critiqued_unmet` reports: an APPROVE taken below the depth conformance demands is recorded, the unit is not moved, and the output names the full-tier brief to run. Fails on: a light APPROVE on a unit its band tiers full, with no exemption, moving it Done
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::LaneAcceptDepthTests::test_an_approval_too_shallow_for_conformance_does_not_move_the_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round-two brief `lane land` and `critic.py brief` write for a repair whose Affects gained a file since its full-tier REJECT is at the full tier, the depth conformance would demand; a repair that gained none stays light. Fails on: the light brief for the widened repair, or full for every repair
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::RepairBriefDepthTests::test_a_repair_that_widened_its_affects_is_briefed_full
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A unit held for depth at the round cap still has a route: the full-tier APPROVE that answers the hold is recorded without counting as a further round, and moves the unit. Fails on: a cap refusal leaving only a decision ruling
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::LaneAcceptDepthTests::test_the_full_review_a_depth_hold_asks_for_is_not_refused_by_the_cap
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Groomed for run 4: criteria made executable |
