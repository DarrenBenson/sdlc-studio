# US0346: update tests, reference-scripts.md and CHANGELOG

> **Status:** Done
> **Delivers:** CR0254
> **Created:** 2026-07-23
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Epic:** EP0116
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_audit.py, .claude/skills/sdlc-studio/reference-scripts.md, CHANGELOG.md

## User Story

**As an** agent working in the scripts directory
**I want** the tests, reference-scripts.md and CHANGELOG updated with the rename
**So that** the catalogue and the suite name the modules that actually ship

## Acceptance Criteria

### AC1: the test modules are renamed with their subjects

- **Given** test files named for the old modules
- **When** the suite is discovered
- **Then** the tests live in `test_readiness.py` and `test_schema_check.py`, every one of them passes, and no test file references the old module names
- **Verify:** manual - retired by US1427: the whole-tree re-read of every test module proved only that deleted modules stay gone; the catalogue half stays checked by AC2
- **Verified:** manual (2026-12-07) - retired, superseded by US1427

### AC2: reference-scripts.md and CHANGELOG record the rename

- **Given** the scripts catalogue and the changelog
- **When** a reader looks up either script
- **Then** reference-scripts.md lists `readiness.py` and `schema_check.py` with no stale entry for the old names, and CHANGELOG's [Unreleased] carries the rename - an internal rename still changes what an agent reaches for
- **Verify:** grep readiness.py .claude/skills/sdlc-studio/reference-scripts.md
- **Verified:** yes (2026-07-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-07-23 | sdlc-studio | Created via `new` (deterministic) |
