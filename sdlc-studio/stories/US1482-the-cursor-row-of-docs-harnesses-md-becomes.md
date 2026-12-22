# US1482: The Cursor row of docs/harnesses.md becomes Grok Build

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0796
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** docs/harnesses.md, tools/tests/test_harness_matrix_doc.py, README.md, tools/tests/test_readme_front_door.py, changelog.d/US1482.md
> **Epic:** EP0420
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The Cursor row of docs/harnesses.md becomes Grok Build
**So that** CR0796 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The Cursor row is named Grok Build

- **Given** docs/harnesses.md
- **When** its matrix and fallbacks tables are read
- **Then** the row reads Grok Build, a note says it was Cursor, and the row stays in alphabetical order. Fails on: a Cursor row left beside it
- **Verify:** pytest tools/tests/test_harness_matrix_doc.py::MatrixTests::test_the_grok_build_row_replaces_cursor
- **Verified:** yes (2026-12-22)

### AC2: The row's install paths still match the installers

- **Given** the renamed row
- **When** the page is read against install.sh and install.ps1
- **Then** its paths are unchanged and the page test passes. Fails on: a rename that breaks the path check
- **Verify:** pytest tools/tests/test_harness_matrix_doc.py
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
