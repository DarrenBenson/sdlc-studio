# US1385: A repair agent spawned fresh into a recreated worktree is priced under its own agent id

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py, changelog.d/US1385.md
> **Epic:** EP0390
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A repair agent spawned fresh into a recreated worktree is priced under its own agent id
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A repair agent's spend is its own

- **Given** a landed unit whose worktree was made again under the first agent's name, and a fresh agent working in it
- **When** `lane land` prices the lane and `drive step --after <new id>` is run
- **Then** the new agent's transcript is priced under its own id as a repair, the first agent's figure stays as it was, and `drive step` takes the new id as that worktree's builder. Fails on: the first agent priced twice, or the new one under no id
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::FreshRepairAgentTests::test_a_fresh_repair_agent_is_priced_under_its_own_id
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
