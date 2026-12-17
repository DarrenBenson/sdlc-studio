# BG2059: BG2031 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, changelog.d/BG2059.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (BG2031)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:27:56Z

## Summary

BG2031 was rejected at round 2, the review cap, by qa-seat-BG2031-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the carry instruction the repair prints (sprint.py:8017-8021) sends the operator down a route that still moves the unit, breaking AC1: it says to file the findings as a bug and drop the unit with `sprint batch drop`, but does not give the drop reason `carried_to` and `carried_by` honour (the `CARRIED_REASON` form, `carried at the review cap: <bug>`, with the bug on disk, critic.py:2891-2899). Shown by execution in the author's fixture: after a CarryFailed cap REJECT, a hand drop with reason `carried by hand: findings filed as BG0999` leaves `carried_by` None and `carry_owed_unmet` False (the batch no longer holds the unit), so `coverage_state` reads approved and `_set_fixed()` exits 0 with the bug moving to Fixed. The control with reason `carried at the review cap: BG0999` and that bug on disk reads unreviewed and `set Fixed` refuses (rc 1, In Progress). The fix: name that exact reason in the instruction (and in critic's CarryFailed text at critic.py:2597-2601, which says the same), and pin it with a test that follows the printed instruction and then asserts `set Fixed` refuses; [gap] AC3 names the close's stop-ship predicate, but no test drives it after a CarryFailed: it refuses only by construction, because sprint.py:7308 reads `coverage_state`. The transition route and `coverage_state` are exercised, so this is a missing test, not wrong code

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py`
- changelog.d/BG2031.md
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_transition.py`

## Steps to Reproduce

1. Read the round 2 REJECT of BG2031 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2031 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2031 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::CapRejectInvariantTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] the carry instruction the repair prints (sprint.py:8017-8021) sends the operator down a route that still moves the unit, breaking AC1: it says to file the findings as a bug and drop the unit with `sprint batch drop`, but does not give the drop reason `carried_to` and `carried_by` honour (the `CARRIED_REASON` form, `carried at the review cap: <bug>`, with the bug on disk, critic.py:2891-2899). Shown by execution in the author's fixture: after a CarryFailed cap REJECT, a hand drop with reason `carried by hand: findings filed as BG0999` leaves `carried_by` None and `carry_owed_unmet` False (the batch no longer holds the unit), so `coverage_state` reads approved and `_set_fixed()` exits 0 with the bug moving to Fixed. The control with reason `carried at the review cap: BG0999` and that bug on disk reads unreviewed and `set Fixed` refuses (rc 1, In Progress). The fix: name that exact reason in the instruction (and in critic's CarryFailed text at critic.py:2597-2601, which says the same), and pin it with a test that follows the printed instruction and then asserts `set Fixed` refuses
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] AC3 names the close's stop-ship predicate, but no test drives it after a CarryFailed: it refuses only by construction, because sprint.py:7308 reads `coverage_state`. The transition route and `coverage_state` are exercised, so this is a missing test, not wrong code
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** BG2031 AC1 still passes: A REJECT at the review cap never moves its unit, whatever exit path the record took
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route
  - **Verified:** yes (2026-12-17)
- [ ] **AC5** BG2031 AC2 still passes: lane accept after a CarryFailed cap REJECT leaves the unit In Progress and prints the carry instruction
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_carry_failed_cap_reject_does_not_move_the_unit
  - **Verified:** yes (2026-12-17)
- [ ] **AC6** BG2031 AC3 still passes: Given a cap REJECT whose carry failed, when `critic.coverage_state` reads the unit, then it does not read approved, so `transition.py set <bug> Fixed` and the close's stop-ship predicate refuse it as lane accept does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
