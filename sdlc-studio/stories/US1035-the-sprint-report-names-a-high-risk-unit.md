# US1035: The sprint report names a high-risk unit only one seat reviewed

> **Status:** Superseded
> **Superseded by:** US1152
> **Delivers:** CR0622
> **Created:** 2026-10-09
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_plan_risk_flag.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py
> **Epic:** EP0284
> **Points:** 3
> **Depends on:** US1034
> **Persona:** Maya Okafor

## User Story

**As** a team lead signing a sprint report for work agents built and reviewed
**I want** the report's review-attribution row to name any high-risk unit that only one seat reviewed, and the seat it was owed
**So that** a skipped second lens is in front of me when I sign, rather than a rule nobody followed

## Acceptance Criteria

Rewritten 2026-12-01 (D0678) against the delivered design (US1152 to US1154, CR0696): a high-risk unit is one of the top `Risk-class`, and `sprint plan` names its second seat. The story stays Superseded by US1152; the criteria record what holds at HEAD.

- **AC1:** Given a unit whose `Risk-class` is high and a `risk.components` map, when `sprint plan` runs, then it lists the unit's class and names the second seat, a seat other than the first review seat
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_risk_flag.py::PlanShowsClassTests::test_plan_lists_class_per_unit_and_second_seat
- **AC2:** Given a high-class unit that only one seat has approved, when its second APPROVE is owed, then the land says a second seat is owed and names the seat that has approved, and the unit does not move
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairSeatTests::test_a_first_delivery_still_owes_two_seats

## Notes

- The points threshold (`review.second_seat.points`) and `critic.py seats` of the original criteria are not built (D0511, D0678).
- A sprint report row naming a high-class unit that one seat reviewed is not delivered; it is not in scope here.

## Triage (2026-10-21)

Kept (D0387). To plan it:

- Depends on US1034: moot, both are Superseded (D0678)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-09 | sdlc-studio | Created via `new` (deterministic) |
| 2026-10-09 | Claude Opus 5.5 (engineering seat) | Groomed from the D0355 breakdown G10 after the refine panel's review |
| 2026-10-21 | Claude Opus 5.5 | Triage, 2026-10-21 (D0387, D0388): kept and groomed - fields, criteria or notes corrected on the triage's evidence; see the Triage section where present |
| 2026-12-01 | Dani Okafor (engineering) | US1279: criteria rewritten against the delivered Risk-class (D0678) |
