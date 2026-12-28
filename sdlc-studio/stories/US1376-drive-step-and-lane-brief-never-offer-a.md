# US1376: drive step and lane brief never offer a unit whose Depends on are open, a unit added by batch add included

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_depends.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/US1376.md, tools/test-noise-baseline.json
> **Epic:** EP0390
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** drive step and lane brief never offer a unit whose Depends on are open, a unit added by batch add included
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: No route offers or briefs a unit whose dependencies are open

- **Given** a run whose batch holds a unit with an open `Depends on`, planned or added by `batch add`
- **When** `drive step`, the `drive` walk, `lane brief` and `lane run` come to it
- **Then** none starts it, each names the unit and what it waits on, and once the dependency is Done or Fixed each offers it. A dependency id that no artefact has is named as such. Fails on: any of the four routes starting it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_depends.py::DependsTests::test_no_route_starts_a_unit_whose_dependencies_are_open
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
