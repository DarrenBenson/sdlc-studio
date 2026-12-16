# US1450: The dashboard's suggested step names the skill command first and the script form second

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0781
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/hint.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py, changelog.d/US1450.md
> **Epic:** EP0412
> **Points:** 2
> **Depends on:** US1449
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The dashboard's suggested step names the skill command first and the script form second
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0781 delivers it)

## Acceptance Criteria

- **AC1:** Given a tree with a closed run awaiting its signature (a tracked run record `run_state.awaiting_signature` returns), when `status.py dashboard` runs, then NEXT STEPS carries the signing step as `/sdlc-studio sprint sign "<the operator who signs>"` with the script form `sprint.py sign "<the operator who signs>"` after it on the same line, the skill form first. Fails on: the script form first, the script form alone, or no signing step
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_signing_step_names_the_skill_command_before_the_script
  - **Verified:** yes (2026-12-16)
- **AC2:** Given any tree, when the dashboard prints its SUGGESTED line, then it names `/sdlc-studio <next_command>` for the same rung `status.py hint --format json` returns, and for a rung with no script form (`tsd` on a tree with no TSD) no script form is printed beside it. Fails on: a suggestion that disagrees with `hint`, a line led by a `.py` form, or a script form invented for a skill-only step
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_suggested_step_agrees_with_hint_and_leads_with_the_skill_command
  - **Verified:** yes (2026-12-16)
- **AC3:** Given help/hint.md, when it is read, then it states that a suggested step names the skill command first and the script form second, and every example in it that shows both forms shows the skill form first. Fails on: no such statement, or an example with the script form first
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_hint_help_states_skill_form_first
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
