# US1478: init writes the rendered agents for the harnesses a project selects and leaves a user-edited file alone

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0795
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/reference-config.md, docs/harnesses.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, changelog.d/US1478.md
> **Epic:** EP0419
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** init writes the rendered agents for the harnesses a project selects and leaves a user-edited file alone
**So that** CR0795 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: init writes the rendered files for the harnesses a project selects only

- **Given** a project selecting Codex and Copilot
- **When** `init` runs
- **Then** `.codex/agents/` and `.github/agents/` hold both agents, no other harness's folder is written, and `.claude/agents` is as today. Fails on: a folder written for an unselected harness
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::RenderedAgentTests::test_only_selected_harnesses_are_written
- **Verified:** yes (2026-12-22)

### AC2: A re-run refreshes a file init wrote and leaves a user-edited one alone

- **Given** a rendered file untouched since init and another edited by the user
- **When** `init` runs again
- **Then** the first is refreshed from the source and the second is unchanged and named as kept. Fails on: a user edit overwritten
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::RenderedAgentTests::test_rerun_refreshes_its_own_file_and_keeps_an_edited_one
- **Verified:** yes (2026-12-22)

### AC3: Single-model harness (D0694): init refuses nothing and falls back to nothing

- **Given** a project on Copilot with grok-4.7 and no tier map
- **When** `init` writes its agents
- **Then** it exits 0 and writes agents with no model field, with no vendor-model fallback, and `reference-config.md` and docs/harnesses.md say so plainly. Fails on: a refusal for want of a tier map
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::RenderedAgentTests::test_single_model_harness_writes_agents_without_a_model
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
