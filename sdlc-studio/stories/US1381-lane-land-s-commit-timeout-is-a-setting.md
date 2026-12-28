# US1381: lane land's commit timeout is a setting that scales with the modules the commit selects

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py, changelog.d/US1381.md
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** lane land's commit timeout is a setting that scales with the modules the commit selects
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: One setting bounds every commit a lane makes

- **Given** `sprint.commit_timeout_s` set, unset, and set to something that is not a positive number
- **When** `lane land` commits, `drive` commits paperwork, and drive waits on a landing
- **Then** each uses the setting, with 1,800 seconds as the default and a warning for a value it cannot use, and the refusal of a stopped commit names the setting. Fails on: any of them keeping its own number
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::CommitTimeoutSettingTests::test_every_commit_a_lane_makes_reads_the_setting
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
