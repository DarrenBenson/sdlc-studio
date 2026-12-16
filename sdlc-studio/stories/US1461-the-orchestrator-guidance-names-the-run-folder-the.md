# US1461: The orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-doctrine.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py, changelog.d/US1461.md
> **Epic:** EP0414
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** The guidance's Run folder row names where to start the orchestrator. Given the `Orchestrator setup` table of reference-sprint.md, when its `Run folder` row is read, then it says to start the orchestrator from the project's own folder rather than a neighbouring one, and why: the project's CLAUDE.md, agent definitions and hooks load from there. Fails on: no table or no such row, or the rule stated only elsewhere in the page
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_run_folder_row
  - **Verified:** yes (2026-12-16)
- **AC2:** The Tools to turn off row names the three kinds and why. Given the `Orchestrator setup` table of reference-sprint.md, when its `Tools to turn off` row is read, then it names MCP servers, plugins and skills the run never calls, and says their definitions are paid on every call. Fails on: a kind missing from the row, or no reason given
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_tools_to_turn_off_row
  - **Verified:** yes (2026-12-16)
- **AC3:** The Session row gives the per-run rule and the compaction point. Given the `Orchestrator setup` table of reference-sprint.md, when its `Session` row is read, then it says to start a fresh session per run, or else to compact at about 250k tokens of context. Fails on: the row missing either the fresh-session rule or the 250k compaction point
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_session_row
  - **Verified:** yes (2026-12-16)
- **AC4:** The doctrine points at the guidance. Given reference-doctrine.md, when its `## Working habits` section is read, then one bullet in it links `reference-sprint.md#orchestrator-setup`. Fails on: no link in that section, or a link only elsewhere in the page
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_doctrine_links_the_guidance
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 5: guidance, not code. Each test reads its own table row (or the doctrine section), not a phrase anywhere in the file, so moving the words out of the row reddens it. The section takes an `{#orchestrator-setup}` anchor; run `docgen.py reading-guides` after adding it. reference-sprint.md is 858 lines against a `check_budgets` ceiling of 859 with a +5% band (901): keep the section to about ten lines so the page stays inside the band, or add `tools/check_budgets.py` to Affects and raise the ceiling on the record. help/sprint.md may carry a one-line pointer. Kept at 1 point; a test file is added to Affects.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: four criteria, each reading its own row or section (LC-051); test_orchestrator_guidance.py added to Affects |
