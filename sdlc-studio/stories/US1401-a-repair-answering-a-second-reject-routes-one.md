# US1401: A repair answering a second REJECT routes one mapped tier up, stays on the session's model and says so when no higher tier is mapped, and `max_same_tier` is read or removed

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0767
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/route.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_route.py, changelog.d/US1401.md
> **Epic:** EP0395
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A repair answering a second REJECT routes one mapped tier up, stays on the session's model and says so when no higher tier is mapped, and max_same_tier is read or removed
**So that** CR0767 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A second REJECT moves the repair up a tier

- **Given** a unit with one REJECT and one with two, and `routing.models` mapping a higher tier or none
- **When** `lane brief --repair`, `lane run` and drive's repair prompt choose its model
- **Then** after `routing.escalation.max_same_tier` REJECTs, two by default, the repair goes one mapped tier up and the brief says why. With no higher tier mapped it stays and says so. Fails on: a route that keeps the role's tier, or one that climbs after a single REJECT
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_route.py::RepairTierTests::test_a_second_reject_moves_the_repair_up_one_mapped_tier
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
