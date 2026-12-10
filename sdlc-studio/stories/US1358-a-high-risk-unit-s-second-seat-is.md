# US1358: A high-risk unit's second seat is owed at round one only, so a repair is re-reviewed by the seat whose REJECT stands

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_second_seat_brief.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, changelog.d/US1358.md
> **Epic:** EP0387
> **Points:** 3
> **Depends on:** US1355, US1357
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** a repair of a high-risk unit to be briefed to the seat whose REJECT stands, and only that seat
**So that** a seat whose APPROVE stands is not paid to review the repair again

## Acceptance Criteria

### AC1: a repair land briefs only the rejecting seat

- **Given** a fixture high-risk story US0101 whose round 1 holds a product-seat REJECT and a qa-seat
  APPROVE held for the second seat, and a repair worktree
- **When** `sprint.py lane land` lands the repair
- **Then** it writes the product seat's brief and no qa brief, and its line names the qa APPROVE
  that stands
- **Fails on:** HEAD, where every land writes the qa seat's brief, whichever seat's REJECT stands
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairSeatTests::test_a_repair_land_briefs_only_the_rejecting_seat
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane land`

### AC2: the rejecting seat's APPROVE moves the unit on the standing APPROVE

- **Given** the landed repair of AC1
- **When** `sprint.py lane accept --unit US0101 --verdict <product's round-2 APPROVE> --reviewer
  <the same product reviewer>` runs
- **Then** the story moves to Done, with no second brief written and the qa APPROVE counted as the
  second seat
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_second_seat_brief.py::RepairSeatTests::test_the_rejecting_seat_s_approve_moves_the_unit_on_the_standing_approve
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane accept`

### AC3: a first delivery still owes two seats

- **Given** a fixture high-risk story with no recorded verdict
- **When** it is landed and the qa seat's APPROVE is accepted
- **Then** the land writes the qa brief and the accept holds the APPROVE for the second seat, as at
  HEAD
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairSeatTests::test_a_first_delivery_still_owes_two_seats
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane land`, `sprint.py lane accept`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
