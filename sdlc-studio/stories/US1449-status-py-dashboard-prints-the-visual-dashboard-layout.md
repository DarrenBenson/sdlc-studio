# US1449: status.py dashboard prints the Visual Dashboard layout with the values pillars computes, and status routes to it

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0781
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py, .claude/skills/sdlc-studio/reference-scripts-surface.md, changelog.d/US1449.md
> **Epic:** EP0412
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** status.py dashboard prints the Visual Dashboard layout with the values pillars computes, and status routes to it
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0781 delivers it)

## Acceptance Criteria

- **AC1:** Given a fixture tree with a PRD, a TRD, a TSD, personas, epics, stories, bugs and a review file, when `status.py dashboard` runs, then it exits 0 and prints the help/status.md Visual Dashboard layout: the SDLC STATUS banner, then REQUIREMENTS, CODE, TESTS, REVIEWS, BUGS / BACKLOG and NEXT STEPS in that order, each figure (epic and story totals and percentages, PRD, personas, TRD, TSD, test-spec count, stories with unverified ACs, open, fixed and total bugs, review files and latest, discovery and delivery backlog counts) equal to the value `status.py pillars --format json` returns on the same tree. Fails on: a section missing or out of order, or any printed figure that differs from the JSON
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_prints_every_section_with_the_pillars_values
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the same tree with a run open, when the dashboard prints, then the run line `status.py pillars` prints heads it, and the CODE section states that lint, type-check and coverage are run live (the `code.note` pillars returns) instead of printing a lint verdict, a TODO count or a coverage bar, which pillars does not compute. Fails on: a missing run line, or a figure on the page that no pillars key holds
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_invents_no_figure_pillars_does_not_compute
  - **Verified:** yes (2026-12-16)
- **AC3:** Given a directory with no sdlc-studio tree, when `status.py dashboard` runs, then it exits 0 and prints every section with zero or `no` values, and NEXT STEPS names the rung `status.py hint` returns for that tree. Fails on: a traceback, a non-zero exit, or a section left out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_on_an_empty_tree_prints_every_section
  - **Verified:** yes (2026-12-16)
- **AC4:** Given the skill's routing for `/sdlc-studio status`, when an agent reads help/status.md, then it is told to run `status.py dashboard` and relay the printed text as it stands, the old instruction to render the dashboard from `pillars --format json` is gone, and `status.py --help` and the module docstring list `dashboard` (the JSON forms kept for tools). Fails on: help/status.md still telling the agent to lay the dashboard out from JSON, or `dashboard` absent from `--help`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRoutingTests::test_status_help_routes_to_the_rendered_dashboard
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
