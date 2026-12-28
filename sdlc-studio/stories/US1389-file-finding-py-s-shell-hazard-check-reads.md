# US1389: `file_finding.py`'s shell-hazard check reads the acs and options fields

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py, changelog.d/US1389.md
> **Epic:** EP0390
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** file_finding.py's shell-hazard check reads the acs and options fields
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Criteria and options are checked for shell hazards

- **Given** a filing whose `acs` or `options` entries hold a shell hazard, as text or in a list
- **When** `file_finding.py file` and `artifact.py new` are given it
- **Then** each reports the hazard and the field, as it does for the summary, and a clean list reports nothing. Fails on: a hazard in either field passed over
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py::ListFieldTests::test_hazards_in_criteria_and_options_are_reported
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
