# US1379: After lane accept records a REJECT, drive step prints the repair brief rather than refusing the unit as recorded

> **Status:** Superseded
> **Superseded-by:** BG2263
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, changelog.d/US1379.md
> **Epic:** EP0390
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** After lane accept records a REJECT, drive step prints the repair brief rather than refusing the unit as recorded
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A REJECT recorded by hand leads to the repair brief

- **Given** a unit whose REJECT was recorded with `lane accept` or `critic.py record`, outside `drive step`
- **When** `drive step --after <reviewer>` is run for it
- **Then** it prints the repair prompt's path, records nothing again, and at the round cap says the unit is carried. Fails on: the refusal as already recorded
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RecordedRejectTests::test_a_reject_recorded_by_hand_leads_to_the_repair_prompt

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2. Sized down from 3: `drive step` already prints the repair brief for a REJECT it records itself |
| 2026-12-28 | Claude (v6.9 run 3) | Superseded by BG2263, which carries the round 3 findings and settles them with a simpler design |
