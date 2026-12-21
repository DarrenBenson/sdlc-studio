# US1480: A dated fixture sprint in Copilot CLI on Grok 4.7 is recorded on docs/harnesses.md

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0796
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** docs/harnesses.md, docs/evidence.md, tools/tests/test_harness_evidence_runs.py, changelog.d/US1480.md
> **Epic:** EP0420
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A dated fixture sprint in Copilot CLI on Grok 4.7 is recorded on docs/harnesses.md
**So that** CR0796 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The Copilot CLI run is recorded with its evidence or as not run

- **Given** Copilot CLI on Grok 4.7 on the build host
- **When** the fixture sprint is run, or the host cannot run it
- **Then** the record on docs/harnesses.md has the date, Copilot CLI version, model `grok-4.7`, the commands that worked, what failed and the bugs filed; if Copilot CLI is not installed or signed in the record says `not run` with the reason, never faked. Fails on: a record without a date or one invented
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::CopilotRunTests::test_the_copilot_record_is_dated_or_not_run_with_a_reason
- **Verified:** yes (2026-12-21)

### AC2: A cell moves from Untested only on that dated run

- **Given** the Copilot row of the matrix
- **When** read after the record
- **Then** each cell changed from Untested names the record that shows it; with a `not run` record every cell stays Untested. Fails on: a cell moved on documentation alone
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::CopilotRunTests::test_a_cell_moves_only_on_a_dated_run
- **Verified:** yes (2026-12-21)

### AC3: Single-model harness (D0694): the run uses the model it names

- **Given** the run on Grok 4.7 with no tier map
- **When** the sprint's reviewer and builder lanes are read
- **Then** each ran on grok-4.7 with no refusal and no fallback to a vendor's model, said plainly in the record; a lane that could not is recorded as a failure. Fails on: a record that hides a substituted model
- **Verify:** grep "grok-4.7" docs/harnesses.md
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
