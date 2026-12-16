# US1452: dashboard --brief prints the documented one-line summary from the same renderer

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0781
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py, changelog.d/US1452.md
> **Epic:** EP0412
> **Points:** 1
> **Depends on:** US1449
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** dashboard --brief prints the documented one-line summary from the same renderer
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0781 delivers it)

## Acceptance Criteria

- **AC1:** Given a populated fixture tree and an empty one, when `status.py dashboard --brief` runs, then it exits 0 and prints exactly one line, byte-identical to `status.py --brief` and `status.py pillars --brief` on the same tree. Fails on: more than one line, or any difference between the three forms
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_dashboard_brief_is_the_same_one_line_as_the_other_brief_forms
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the three brief forms, when the dashboard renderer's one-line form is replaced in the test, then all three print the replacement, so there is one formatter and not two. Fails on: any brief form printing a line the renderer did not produce
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_every_brief_form_comes_from_the_dashboard_renderer
  - **Verified:** yes (2026-12-16)
- **AC3:** Given help/status.md's Brief Mode section, when it is read, then it names `status.py dashboard --brief` and `/sdlc-studio status --brief`, and its sample line has the fields, in the order, the renderer prints. Fails on: either form missing, or a sample field the renderer does not print
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_help_brief_mode_names_the_dashboard_form_and_matches_it
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
