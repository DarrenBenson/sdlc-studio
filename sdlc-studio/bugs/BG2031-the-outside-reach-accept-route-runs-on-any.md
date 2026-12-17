# BG2031: The outside-reach accept route runs on any lanes.accept failure, so a CarryFailed cap REJECT can move the unit

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, changelog.d/BG2031.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py
> **Origin:** regression (US1442)
> **Evidence:** RV0032 CODE-4 (code read, not run; sprint.py unchanged since 7b6f98cf1)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:36Z

## Summary

sprint.py `_accept_outside_reach` takes over on any rc 1 from lanes.accept, not only on REJECT recorded. critic record's CarryFailed (a REJECT at the cap was written, then the carry failed) also exits 1; with the carry failed, `carried_by` is None, so `coverage_state` reads an all-[pre-existing] cap REJECT as approved and the unit moves to Done or Fixed, although the CarryFailed message tells the operator to carry it and at the cap that REJECT is meant to carry (commit d265a243a). Found by reading the code; not run. Needs a carry failure, so rare.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py `_accept_outside_reach`
- .claude/skills/sdlc-studio/scripts/critic.py `coverage_state`
- .claude/skills/sdlc-studio/scripts/lib/lanes.py accept

## Steps to Reproduce

1. Read sprint.py _accept_outside_reach (around 7975) and its rc test.
2. Stub critic record to write an all-pre-existing REJECT at the cap and raise CarryFailed, then run sprint lane accept: the unit moves.

## Proposed Fix

Run the route only when lanes.accept reported REJECT recorded, or refuse it when the REJECT's round is at the cap.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A REJECT at the review cap never moves its unit, whatever exit path the record took
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route
- [ ] **AC2** lane accept after a CarryFailed cap REJECT leaves the unit In Progress and prints the carry instruction
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_carry_failed_cap_reject_does_not_move_the_unit
- [ ] **AC3** Given a cap REJECT whose carry failed, when `critic.coverage_state` reads the unit, then it does not read approved, so `transition.py set <bug> Fixed` and the close's stop-ship predicate refuse it as lane accept does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route

## Impact

On a rare carry failure a unit meant to carry is marked delivered.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
| 2026-12-16 | orchestrator | Affects widened to critic.py, test_critic_carry.py and test_transition.py for the round-1 REJECT (critic.coverage_state still reads a CarryFailed cap REJECT as approved, so transition.py set Fixed moves the unit) |
| 2026-12-16 | orchestrator | AC1's Verify moved to a test that drives every exit route (lane accept, transition.py set Fixed, coverage_state) and AC3 added for the transition route, from BG2031's round-1 REJECT |
