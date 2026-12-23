# BG2184: The review dispatch says no review is owed while a REJECT from the builder's own seat stands

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2184.md
> **Origin:** pre-existing (2026-12, US1219)
> **Evidence:** BG2146's APPROVE (bec3d2be6293), found by its qa reviewer; 8d7aedbbf prints the same
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T03:38:31Z

## Summary

`sprint.py lane review` never names the seat that built a unit. If a second reviewer at that seat has rejected the unit and two other seats have approved it, the dispatch prints that both approvals are held and no review is owed, while `critic.second_seat_owed` refuses the close because that seat's REJECT stands. Nothing closes on the message, since the gate reads `second_seat_owed`.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Brief a high-risk unit with `sprint.py lane brief --seat engineering`.
2. Record an engineering REJECT, then a qa and a product APPROVE.
3. Run `sprint.py lane review --units <id>`: it says no review is owed. The close refuses on the engineering REJECT.

## Proposed Fix

Offer the builder's seat back, to a reviewer who did not build the unit, when its own REJECT stands, or print the standing REJECT in place of `no review is owed`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The dispatch says no review is owed only when the closing gate would say the same
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane review` never names the seat that built a unit.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Offer the builder's seat back, to a reviewer who did not build the unit, when its own REJECT stands, or print the standing REJECT in place of `no review is owed`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
