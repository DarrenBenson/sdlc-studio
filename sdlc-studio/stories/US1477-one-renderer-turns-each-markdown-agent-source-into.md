# US1477: One renderer turns each markdown agent source into the Codex, Gemini, Copilot and opencode formats

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0795
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/agent_render.py, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_render.py, tools/test-noise-baseline.json, changelog.d/US1477.md
> **Epic:** EP0419
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** One renderer turns each markdown agent source into the Codex, Gemini, Copilot and opencode formats
**So that** CR0795 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: One markdown source renders to each harness's file and round-trips

- **Given** `templates/agents/sdlc-builder.md` and `sdlc-reviewer.md`
- **When** `agent_render` renders the Codex TOML, Gemini, Copilot and opencode formats and each is parsed back
- **Then** the instruction body is byte-identical to the source's and in the same order, and the name and description survive. Fails on: a dropped, reordered or re-wrapped instruction
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_render.py::RoundTripTests::test_every_format_carries_the_source_body_unchanged
- **Verified:** yes (2026-12-21)

### AC2: The Codex file is valid TOML with the three fields it reads

- **Given** the rendered `.codex/agents` file
- **When** parsed with `tomllib`
- **Then** it holds `name`, `description` and `developer_instructions`, including a body with quotes and backslashes. Fails on: invalid TOML or an escaped body that reads back different
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_render.py::CodexTests::test_toml_parses_and_escapes_the_body
- **Verified:** yes (2026-12-21)

### AC3: Single-model harness (D0694): a rendered agent names no vendor model

- **Given** each rendered file
- **When** its model field is read
- **Then** there is none, so the agent inherits the session model or takes the project's tier map, and a harness on one model with no tier map (Copilot on grok-4.7) gets the agent with no refusal and no fallback to a vendor's model. Fails on: a vendor model id in any rendered file
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_render.py::ModelTests::test_no_rendered_agent_carries_a_model_id
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
