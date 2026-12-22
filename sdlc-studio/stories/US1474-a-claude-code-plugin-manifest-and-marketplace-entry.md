# US1474: A Claude Code plugin manifest and marketplace entry install the skill

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0794
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** docs/INSTALL.md, .claude-plugin/plugin.json, .claude-plugin/marketplace.json, tools/plugin_manifest_check.py, tools/tests/test_plugin_manifest_check.py, plugin/skills/sdlc-studio, tools/check_neutrality.py, tools/tests/test_check_neutrality.py, changelog.d/US1474.md
> **Epic:** EP0418
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A Claude Code plugin manifest and marketplace entry install the skill
**So that** CR0794 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The Claude Code manifests name the skill and its version

- **Given** the repository root with `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`
- **When** the manifest check reads both
- **Then** `name`, `version` and the skill path in both match the skill's single version home (`package.json`) and the marketplace entry lists exactly one plugin whose source is this repository. Fails on: a marketplace entry with no plugin, or a version that is not the skill's
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::ClaudeManifestTests::test_manifests_match_the_skill_version_and_name
- **Verified:** yes (2026-12-22)

### AC2: The plugin ships the skill folder and nothing else of the repository

- **Given** the plugin manifest's declared skills path
- **When** the check resolves it
- **Then** it points at `.claude/skills/sdlc-studio` and that folder holds `SKILL.md`. Fails on: a path that does not exist, or one that ships `sdlc-studio/` project records to a consumer
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::ClaudeManifestTests::test_the_declared_skills_path_holds_skill_md
- **Verified:** yes (2026-12-22)

### AC3: Nothing here submits to a marketplace

- **Given** the change's tooling and docs
- **When** searched for a publish or submit step
- **Then** none exists, and docs/INSTALL.md says submission waits for Darren Benson's go-ahead and install.sh stays the supported path. Fails on: a submit command, or a claim that the marketplace is the only route
- **Verify:** grep "go-ahead" docs/INSTALL.md
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
