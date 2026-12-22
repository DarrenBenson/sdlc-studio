# US1475: An Agent Plugins 1.0 plugin.json and a Gemini CLI extension manifest install the skill

> **Status:** In Progress
> **Risk-class:** standard
> **Delivers:** CR0794
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** plugin.json, gemini-extension.json, tools/plugin_manifest_check.py, tools/tests/test_plugin_manifest_check.py, skills/sdlc-studio, docs/harnesses.md, docs/INSTALL.md, changelog.d/US1475.md
> **Epic:** EP0418
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** An Agent Plugins 1.0 plugin.json and a Gemini CLI extension manifest install the skill
**So that** CR0794 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The Agent Plugins 1.0 plugin.json names the skill and its version

- **Given** the root `plugin.json`
- **When** the manifest check reads it
- **Then** `name`, `version` and the skills path match the skill's version home and the folder holds `SKILL.md`. Fails on: a version that differs from `.claude-plugin/plugin.json`
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::AgentPluginsTests::test_root_plugin_json_matches_the_skill

### AC2: The Gemini CLI extension manifest names the skill and its version

- **Given** the root `gemini-extension.json`
- **When** the manifest check reads it
- **Then** `name` and `version` match the skill's, and it points at the same skill folder with no model id anywhere in it. Fails on: a vendor model id written into the manifest
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::GeminiExtensionTests::test_extension_manifest_matches_the_skill_and_names_no_model

### AC3: Single-model harness (D0694): the manifests read no model

- **Given** `plugin.json` and `gemini-extension.json` as shipped
- **When** scanned for a model id, a tier or an effort setting
- **Then** none is found, so a harness on one model with no tier map (Copilot on grok-4.7) installs and loads the skill with no refusal and no fallback to a vendor's model, and docs/harnesses.md says so plainly. Fails on: a manifest that names a vendor model
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::AgentPluginsTests::test_no_manifest_names_a_model

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
