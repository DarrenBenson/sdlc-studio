# US1415: The evidence page gains a Harness column that reads not recorded for older reports

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0743
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, docs/evidence.md, .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py, .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py, changelog.d/US1415.md
> **Epic:** EP0400
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The evidence page gains a Harness column that reads not recorded for older reports
**So that** CR0743 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The evidence page has a Harness column

- **Given** `sprint_report.py evidence`
- **When** it renders docs/evidence.md
- **Then** each report row carries a Harness cell from the report's `harnesses`. Fails on: a row with no cell
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py::HarnessColumnTests::test_each_row_shows_its_harness
- **Verified:** yes (2026-12-22)

### AC2: A report filed before the field existed reads not recorded

- **Given** a report JSON with no `harnesses` key
- **When** the page is rendered
- **Then** its Harness cell reads `not recorded`, with no error and no guess. Fails on: a blank cell or a crash
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py::HarnessColumnTests::test_an_older_report_reads_not_recorded
- **Verified:** yes (2026-12-22)

### AC3: Single-model harness (D0694): the column names the harness, not a vendor

- **Given** a report from Copilot on grok-4.7
- **When** the page is rendered
- **Then** the cell names Copilot, the model column shows grok-4.7, and nothing is substituted. Fails on: a vendor's model shown in its place
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py::HarnessColumnTests::test_a_single_model_harness_row_is_shown_as_run
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
