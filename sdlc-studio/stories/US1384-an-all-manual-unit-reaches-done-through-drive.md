# US1384: An all-manual unit reaches Done through drive step, its Verified markers written from the recorded verdict

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/critic.py, changelog.d/US1384.md, .claude/skills/sdlc-studio/help/sprint.md
> **Epic:** EP0390
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** An all-manual unit reaches Done through drive step, its Verified markers written from the recorded verdict
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A manual criterion is marked from the recorded approval

- **Given** a unit whose criteria are all manual, one with some, and an APPROVE recorded for each
- **When** `lane accept` or `drive step` finishes it
- **Then** each manual criterion gains a `Verified:` line naming the verdict and its date, and the unit reaches Done or Fixed. A REJECT, a verdict on an older diff, or a criterion with no Verify line marks nothing. Fails on: a marker with no approval behind it, or an executable criterion marked without its run
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::ManualCriteriaTests::test_manual_criteria_are_marked_from_the_recorded_approval
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
