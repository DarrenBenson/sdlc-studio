# BG1987: US1442 did not converge in review: round 3 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG1987.md
> **Origin:** gap (US1442)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:12:37Z

## Summary

US1442 was rejected at round 3, the review cap, by Claude reviewer (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] A top-risk-class bug whose REJECT holds only `[pre-existing]` findings is held by `sprint.py lane accept` but moved to Fixed by `critic.py record` then `transition.py set`, so AC3 fails on the lane accept route ("Fails on: either route holding the unit on a pre-existing finding"). Probe at 20c972df6 (Affects identical to d265a243a), fixture from test\_lane\_accept with `risk.components: {src/: high}` and `max_rounds: 2`: lane accept returns 1 with "REJECT recorded; nothing was moved" and the bug stays In Progress while `coverage_state` reads `approved`; the record route moves the same bug to Fixed. `_accept_outside_reach` returns early on `critic.second_seat_owed` (sprint.py:7995), and `second_seat_owed` counts this REJECT as "the qa seat's REJECT stands" (critic.py:1140-1143), so the hold never lifts: a second seat's APPROVE is refused at record ("round 2 ... must be recorded by qa-seat") and a repeat all-pre-existing REJECT is held again. The hold prints no reason and lists nothing for filing. The mutant dropping that guard survives test\_brief\_reach and test\_lane\_accept, so no test covers the high-risk case; [gap] `only_pre_existing` says a REJECT with no findings never qualifies (critic.py:2971), but the mutant `return all(...)` without `bool(parsed) and` survives test\_brief\_reach and test\_critic (242 passed). The base `not parsed` refusal in `sprint_covers_independently` is now unpinned too; [gap] the unreadable-run-record branch of `_carried_or_unreadable` (critic.py:3199) is correct (probe: corrupt run-state.json reads `unreviewed`) but untested: making it return False survives test\_brief\_reach; [pre-existing] `transition.py set --status Fixed` on a bug runs no criteria and does not check `second_seat_owed`, so the record route moves a bug with a failing criterion, or a top-class bug with one seat, as an APPROVE already did at afd383dfd; [pre-existing] six `CoverageGateTests` in test\_transition.py fail identically at base and head in this environment

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_critic.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py`
- changelog.d/US1442.md
- `.claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py`
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Read the round 3 REJECT of US1442 in the verdict ledger.

## Proposed Fix

Fix the three findings above in this run, under D0725 (one round past the cap, scoped to them). For AC2: let a qa REJECT holding only `[pre-existing]` findings count as the qa seat having passed, so the owed second seat can record its verdict and `lane accept` moves the bug once that seat approves, with a test running both routes for a top-risk-class bug. The record route's missing criteria check in `transition.py` is older (BG0864, Won't Fix under D0291) and out of scope.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 3 REJECT of US1442 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The round 3 REJECT finding no longer holds: BLOCKING: [new] A top-risk-class bug whose REJECT holds only `[pre-existing]` findings is held by `sprint.py lane accept` but moved to Fixed by `critic.py record` then `transition.py set`, so AC3 fails on the lane accept route ("Fails on: either route holding the unit on a pre-existing finding"). Probe at 20c972df6 (Affects identical to d265a243a), fixture from test\_lane\_accept with `risk.components: {src/: high}` and `max_rounds: 2`: lane accept returns 1 with "REJECT recorded; nothing was moved" and the bug stays In Progress while `coverage_state` reads `approved`; the record route moves the same bug to Fixed. `_accept_outside_reach` returns early on `critic.second_seat_owed` (sprint.py:7995), and `second_seat_owed` counts this REJECT as "the qa seat's REJECT stands" (critic.py:1140-1143), so the hold never lifts: a second seat's APPROVE is refused at record ("round 2 ... must be recorded by qa-seat") and a repeat all-pre-existing REJECT is held again. The hold prints no reason and lists nothing for filing. The mutant dropping that guard survives test\_brief\_reach and test\_lane\_accept, so no test covers the high-risk case
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::TopClassOutsideReachTests
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** The round 3 REJECT finding no longer holds: [gap] `only_pre_existing` says a REJECT with no findings never qualifies (critic.py:2971), but the mutant `return all(...)` without `bool(parsed) and` survives test\_brief\_reach and test\_critic (242 passed). The base `not parsed` refusal in `sprint_covers_independently` is now unpinned too
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::PlaceholderReachTests::test_an_empty_reject_never_counts_as_only_pre_existing
  - **Verified:** yes (2026-12-15)
- [ ] **AC4** The round 3 REJECT finding no longer holds: [gap] the unreadable-run-record branch of `_carried_or_unreadable` (critic.py:3199) is correct (probe: corrupt run-state.json reads `unreviewed`) but untested: making it return False survives test\_brief\_reach
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::CarriedAtCapTests::test_an_unreadable_run_record_holds_the_unit
  - **Verified:** yes (2026-12-15)
- [ ] **AC7** US1442 AC1 still passes: A bug unit's builder brief quotes its reach and puts every path in it in scope
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BuilderBriefReachTests::test_the_lane_brief_quotes_the_reach_and_scopes_every_path
  - **Verified:** yes (2026-12-15)
- [ ] **AC8** US1442 AC2 still passes: Each review seat's brief judges the unit against its reach
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::ReviewBriefReachTests::test_every_seat_brief_quotes_the_reach_and_the_outside_rule
  - **Verified:** yes (2026-12-15)
- [ ] **AC9** US1442 AC3 still passes: Invariant: A finding outside the reach never blocks the unit
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::OutsideReachTests::test_a_pre_existing_finding_blocks_by_neither_route_and_a_new_one_does
  - **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude (orchestrator) | Groomed under D0725: the two [pre-existing] findings left out (the transition criteria gap is BG0864, ruled Won't Fix in D0291; the coverage-module failures are environmental), Affects completed, Verify lines named |
