# US1378: drive step takes a verifier timeout, and a lane accept whose verdict is recorded but whose transition did not run resumes

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_step_accept_resume.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/US1378.md
> **Epic:** EP0390
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** drive step takes a verifier timeout, and a lane accept whose verdict is recorded but whose transition did not run resumes
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The verifier timeout reaches every run of the criteria

- **Given** `drive step --timeout N`, `drive --timeout N` and `lane accept --timeout N`
- **When** each runs the unit's criteria
- **Then** N bounds that run, also above 1,800 seconds, where an outer limit stopped it before. Fails on: a route that drops N, or an outer limit below it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_step_accept_resume.py::TimeoutTests::test_the_timeout_reaches_the_criteria_run_on_every_route
- **Verified:** yes (2026-12-28)

### AC2: An accept that stopped after its verdict was recorded resumes

- **Given** an APPROVE recorded and a criteria run or a transition that then stopped
- **When** the same `lane accept` or `drive step` is run again
- **Then** it says the verdict is already recorded, records no second row, and goes on from the criteria. A different verdict file is refused as it is today. Fails on: a second row, or a refusal of the same verdict
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_step_accept_resume.py::ResumeTests::test_a_recorded_approve_resumes_at_the_criteria
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
