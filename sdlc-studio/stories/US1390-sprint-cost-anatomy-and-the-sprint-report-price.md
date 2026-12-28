# US1390: sprint cost --anatomy and the sprint report price every session of a run handed over under D0682

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, changelog.d/US1390.md
> **Epic:** EP0390
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** sprint cost --anatomy and the sprint report price every session of a run handed over under D0682
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Every session of a run is priced by role

- **Given** a run whose stamps name three sessions, handed over twice
- **When** `sprint.py cost --anatomy` is run, and the report is written at the close
- **Then** each session's records inside the run's window are priced once, roles are summed over them, and the total agrees with the run's token total. A session whose transcript is gone is named and left out, and `--session` still reads this session alone. Fails on: only the newest session priced, or a missing one passed over in silence
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py::HandedOverRunTests::test_every_session_the_run_names_is_priced_once
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
