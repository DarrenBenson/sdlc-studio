# US1442: Builder and reviewer briefs carry the bug's reach, and a finding outside it is filed, not blocking

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, changelog.d/US1442.md, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, .claude/skills/sdlc-studio/scripts/transition.py
> **Epic:** EP0409
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Builder and reviewer briefs carry the bug's reach, and a finding outside it is filed, not blocking
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A bug unit's builder brief quotes its reach and puts every path in it in scope

- **Given** a bug unit with a `## Reach` section listing three paths, and a bug unit without one
- **When** `sprint.py lane brief --units <id>` is printed for each
- **Then** the first brief quotes the Reach verbatim and states that the fix and its tests must cover every path listed; the second says the bug names no reach and tells the builder to name every path the defect reaches in the hand-back. Fails on: a brief that omits any listed path
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BuilderBriefReachTests::test_the_lane_brief_quotes_the_reach_and_scopes_every_path
- **Verified:** yes (2026-12-15)

### AC2: Each review seat's brief judges the unit against its reach

- **Given** the same bug unit with a Reach section
- **When** `critic.py brief --unit <id> --seat engineering`, `--seat product` and `--seat qa` are printed
- **Then** each quotes the Reach and tells the reviewer that a path in the Reach the fix does not cover is a `[new]` or `[gap]` finding on this unit, and that an older defect on a path outside the Reach is `[pre-existing]`, filed with its origin, and does not block
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::ReviewBriefReachTests::test_every_seat_brief_quotes_the_reach_and_the_outside_rule
- **Verified:** yes (2026-12-15)

### AC3: Invariant: A finding outside the reach never blocks the unit

- **Given** a REJECT verdict on a bug unit whose only findings are tagged `[pre-existing]`, recorded through `sprint.py lane accept` and through `critic.py record`
- **When** the unit's coverage is read and the criteria pass
- **Then** the unit is covered and moves to Fixed by either route, and the pre-existing findings are listed for filing, not as blocking; a `[new]` finding on the same verdict still blocks. Fails on: either route holding the unit on a pre-existing finding
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::OutsideReachTests::test_a_pre_existing_finding_blocks_by_neither_route_and_a_new_one_does
- **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
