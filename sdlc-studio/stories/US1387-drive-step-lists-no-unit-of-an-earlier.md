# US1387: drive step lists no unit of an earlier closed run as awaiting a verdict

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py, changelog.d/US1387.md
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** drive step lists no unit of an earlier closed run as awaiting a verdict
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A closed run's units are out of the way

- **Given** drive's lane record holding a unit of an earlier run at its review stage
- **When** `drive step --after <reviewer>` is run in a new run
- **Then** only units of the open run's batch are listed as awaiting a verdict, so one awaiting unit needs no `--unit`. Fails on: the earlier unit listed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py::EarlierRunTests::test_a_unit_of_an_earlier_run_is_not_awaited
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
