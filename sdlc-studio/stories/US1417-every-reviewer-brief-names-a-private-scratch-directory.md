# US1417: Every reviewer brief names a private scratch directory, and lane brief --repair creates no worktree for a fresh start

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py, changelog.d/US1417.md
> **Epic:** EP0401
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Every reviewer brief names a private scratch directory, and lane brief --repair creates no worktree for a fresh start
**So that** CR0770 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Each brief names a scratch folder of its own

- **Given** two briefs for two units, or for two seats of one unit
- **When** `critic.py brief` and `lane review` print them
- **Then** each names a different folder for that unit and seat, and the practices tell the reviewer to write nowhere else
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::PrivateScratchTests::test_each_unit_and_seat_is_given_its_own_scratch_folder
- **Verified:** yes (2026-12-28)

### AC2: A fresh repair gets no old worktree

- **Given** a landed unit whose repair goes to a fresh agent, and one whose builder can be resumed
- **When** `lane brief --repair` and `lane run --repair` are run
- **Then** the first makes no worktree and the second makes it again as today
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py::FreshStartTests::test_a_fresh_repair_makes_no_worktree
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
