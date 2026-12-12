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
**I want** a repair of a high-risk unit to be briefed to the seat whose REJECT stands and to every other seat that judged the delivery before it
**So that** the unit is delivered on two seats' judgement of the repaired code, not on an APPROVE of code the repair changed (D0711)

## Acceptance Criteria

### AC1: a repair land briefs every seat that judged the delivery

- **Given** a fixture high-risk story US0101 whose round 1 holds a product-seat REJECT and a qa-seat
  APPROVE held for the second seat, and a repair worktree
- **When** `sprint.py lane land` lands the repair
- **Then** it writes the product seat's brief at `<unit>-qa.txt` and then the qa seat's brief at
  `<unit>-qa-seat.txt`, each brief's risk-class section says the qa seat judged the diff before
  the repair, and the unit's line names the qa seat's brief as briefed again (D0711)
- **Fails on:** the land writing the product seat's brief alone and naming the qa APPROVE as
  standing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_a_repair_land_briefs_every_seat
- **Verified:** yes (2026-12-12)
- **Caller:** `sprint.py lane land`

### AC2: a pre-REJECT APPROVE no longer counts, so the unit moves once both seats approve the repair

- **Given** the landed repair of AC1
- **When** `sprint.py lane accept --unit US0101 --verdict <product's round-2 APPROVE> --reviewer
  <the same product reviewer>` runs, and then `sprint.py lane accept` of the qa seat's APPROVE
  answering the brief the land saved for it
- **Then** the product APPROVE is recorded and held, since the qa APPROVE of round 1 judged the
  diff before the REJECT and no longer counts (D0711); the qa APPROVE shares round 2 and moves
  the story to Done, with no further brief written
- **Fails on:** the product seat's round-two APPROVE moving the story on the qa APPROVE of round 1
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_second_seat_brief.py::RepairSeatTests::test_a_repair_moves_the_unit_once_every_seat_briefed_on_it_approves
- **Verified:** yes (2026-12-12)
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
| 2026-12-12 | sdlc-studio | AC1 and AC2 rewritten to D0711 by BG1753: a repair briefs every seat that judged the delivery, and an APPROVE given before the REJECT no longer counts; Verify lines moved to the tests that hold it |
