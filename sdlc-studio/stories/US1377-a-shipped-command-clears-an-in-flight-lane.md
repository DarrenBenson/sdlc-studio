# US1377: A shipped command clears an in-flight lane marker whose agent never spawned or whose unit is terminal, and resume names it stale

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/resume_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_clear.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/US1377.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A shipped command clears an in-flight lane marker whose agent never spawned or whose unit is terminal, and resume names it stale
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A stale marker is cleared by a command and never waited on

- **Given** one marker whose agent never started, one for a unit already Done or Fixed, and one for a lane at work
- **When** `lane clear --units <id>` is run, and `sprint resume`, `lane brief` and `drive step` read the markers
- **Then** the command clears the first two and says so, and refuses a unit whose worktree holds staged or uncommitted work. The three readers never tell anyone to await a finished unit, and `resume` names a marker with no worktree as stale with the command that clears it. Fails on: a live lane cleared, or a finished unit awaited
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_clear.py::LaneClearTests::test_a_stale_marker_is_cleared_and_a_live_one_is_kept
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2. Sized down from 3: `resume` already shows a finished unit as finished |
