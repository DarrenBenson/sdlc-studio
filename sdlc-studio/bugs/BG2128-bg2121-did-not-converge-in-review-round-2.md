# BG2128: BG2121 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/conformance.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py, tools/test-noise-baseline.json, changelog.d/BG2128.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_conformance.py
> **Origin:** regression (BG2121)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:22:05Z

## Summary

BG2121 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] the repair lets `lane accept` move a unit to Done that conformance then refuses for good, which AC1's invariant forbids (conformance.py:580, `depth_owed`). Executed: full-band unit, full REJECT with its row uncommitted, repair committed, light brief, then a file added to the unit's Affects and left uncommitted, then the light APPROVE. At 16a729ef6 the unit is held and the full brief named. At 165c764dc it exits 0 at Done, and `critiqued_unmet` still reports the full-tier review owed after the paperwork commit. `repair_count_pending` never compares the Affects, so `depth_owed` should trust it only when every file declared today is declared at HEAD, the reading the commit hook makes

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/conformance.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py`
- tools/test-noise-baseline.json
- changelog.d/BG2121.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2121 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2121 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2121 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] the repair lets `lane accept` move a unit to Done that conformance then refuses for good, which AC1's invariant forbids (conformance.py:580, `depth_owed`). Executed: full-band unit, full REJECT with its row uncommitted, repair committed, light brief, then a file added to the unit's Affects and left uncommitted, then the light APPROVE. At 16a729ef6 the unit is held and the full brief named. At 165c764dc it exits 0 at Done, and `critiqued_unmet` still reports the full-tier review owed after the paperwork commit. `repair_count_pending` never compares the Affects, so `depth_owed` should trust it only when every file declared today is declared at HEAD, the reading the commit hook makes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::RepairLightReReviewTests::test_a_repair_that_added_an_uncommitted_file_to_its_affects_is_held_for_depth
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** BG2121 AC1 still passes: A unit `sprint.py lane accept` moves to Done owes nothing `conformance.critiqued_unmet` reports: an APPROVE taken below the depth conformance demands is recorded, the unit is not moved, and the output names the full-tier brief to run. Fails on: a light APPROVE on a unit its band tiers full, with no exemption, moving it Done
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::LaneAcceptDepthTests::test_an_approval_too_shallow_for_conformance_does_not_move_the_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** BG2121 AC2 still passes: The round-two brief `lane land` and `critic.py brief` write for a repair whose Affects gained a file since its full-tier REJECT is at the full tier, the depth conformance would demand; a repair that gained none stays light. Fails on: the light brief for the widened repair, or full for every repair
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::RepairBriefDepthTests::test_a_repair_that_widened_its_affects_is_briefed_full
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** BG2121 AC3 still passes: A unit held for depth at the round cap still has a route: the full-tier APPROVE that answers the hold is recorded without counting as a further round, and moves the unit. Fails on: a cap refusal leaving only a decision ruling
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_review_depth.py::LaneAcceptDepthTests::test_the_full_review_a_depth_hold_asks_for_is_not_refused_by_the_cap
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
