# US1414: The sprint report's JSON and page record the harnesses the meter read at the close

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0743
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, sdlc-studio/prd.md, sdlc-studio/trd.md, changelog.d/US1414.md
> **Epic:** EP0400
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The sprint report's JSON and page record the harnesses the meter read at the close
**So that** CR0743 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The report JSON records the harnesses the meter read

- **Given** a close whose meter read the Claude Code and Codex stores
- **When** `sprint_report.py` writes the report
- **Then** the JSON carries `harnesses` listing each harness read, and the page shows them beside the models priced. Fails on: only the first harness recorded when the run spans several
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::HarnessRecordTests::test_the_report_records_every_harness_the_meter_read
- **Verified:** yes (2026-12-22)

### AC2: A run whose meter read nothing records not recorded

- **Given** a close with no meter reading
- **When** the report is written
- **Then** `harnesses` reads `not recorded`, never a guess from the environment. Fails on: a harness named without a store read
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::HarnessRecordTests::test_no_meter_reading_records_not_recorded
- **Verified:** yes (2026-12-22)

### AC3: Single-model harness (D0694): a model the table does not list

- **Given** a run on one model with no tier map (Copilot on grok-4.7)
- **When** the report is written
- **Then** the harness is recorded and the model priced as read, with no refusal and no fallback to a vendor's model, said plainly. Fails on: a refusal or a substituted model
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::HarnessRecordTests::test_a_single_model_harness_is_recorded_without_fallback
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
