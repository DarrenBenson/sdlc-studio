# US1416: lane accept's behaviour when a criterion goes red after the move to Fixed is stated and tested, and its output says which

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/sprint.py, changelog.d/US1416.md
> **Epic:** EP0401
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** lane accept's behaviour when a criterion goes red after the move to Fixed is stated and tested, and its output says which
**So that** CR0770 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A criterion red after the move is stated

- **Given** a unit moved to Fixed or Done whose criteria run after the move is red
- **When** `lane accept` ends
- **Then** it exits non-zero, says the status holds and which criterion is red, and the red run is on the record. A green run says what it says today. Fails on: a status left unsaid
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::RedAfterMoveTests::test_a_red_criterion_after_the_move_says_the_status_holds
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
