# US1476: One check refuses a manifest that disagrees with the skill's version, name or install.sh

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0794
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** tools/plugin_manifest_check.py, tools/tests/test_plugin_manifest_check.py, install.sh, docs/INSTALL.md, docs/harnesses.md, changelog.d/US1476.md
> **Epic:** EP0418
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** One check refuses a manifest that disagrees with the skill's version, name or install.sh
**So that** CR0794 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A version that drifts in one manifest is refused, naming the file

- **Given** a throwaway copy of the repository whose `gemini-extension.json` version is changed
- **When** `tools/plugin_manifest_check.py` runs
- **Then** it exits non-zero naming the file, the version it found and the version it expected, and a clean copy exits 0 (the positive control). Fails on: a drifted manifest passing, or the clean copy refused
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::DriftTests::test_a_drifted_manifest_is_refused_and_a_clean_copy_passes
- **Verified:** yes (2026-12-21)

### AC2: The manifests are held to install.sh's skill name and contents

- **Given** install.sh's skill name and the folder it copies
- **When** the check compares them with each manifest
- **Then** a renamed skill or a manifest naming a different folder is refused, naming both. Fails on: a manifest and install.sh disagreeing without a refusal
- **Verify:** pytest tools/tests/test_plugin_manifest_check.py::DriftTests::test_a_name_or_folder_that_install_sh_does_not_use_is_refused
- **Verified:** yes (2026-12-21)

### AC3: The check runs where the other version guards run, and the docs name the new install paths

- **Given** docs/INSTALL.md and docs/harnesses.md
- **When** read for the three plugin routes
- **Then** each names its route and says install.sh still works for every harness. Fails on: a route listed on one page and not the other
- **Verify:** grep "gemini-extension.json" docs/INSTALL.md
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
