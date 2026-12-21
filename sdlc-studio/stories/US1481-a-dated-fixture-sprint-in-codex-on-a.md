# US1481: A dated fixture sprint in Codex on a GPT model is recorded on docs/harnesses.md

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0796
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** docs/harnesses.md, docs/evidence.md, tools/tests/test_harness_evidence_runs.py, changelog.d/US1481.md
> **Epic:** EP0420
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A dated fixture sprint in Codex on a GPT model is recorded on docs/harnesses.md
**So that** CR0796 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The Codex run is recorded with its evidence or as not run

- **Given** Codex on a GPT model on the build host
- **When** the fixture sprint is run, or the host cannot run it
- **Then** the record on docs/harnesses.md has the date, Codex version, the GPT model id, the commands that worked, what failed and the bugs filed; if Codex is not installed or signed in the record says `not run` with the reason, never faked. Fails on: an undated or invented record
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::CodexRunTests::test_the_codex_record_is_dated_or_not_run_with_a_reason
- **Verified:** yes (2026-12-21)

### AC2: A cell moves from Untested only on that dated run

- **Given** the Codex row of the matrix
- **When** read after the record
- **Then** each cell changed from Untested names the record that shows it; with a `not run` record every cell stays Untested. Fails on: a cell moved on documentation alone
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::CodexRunTests::test_a_cell_moves_only_on_a_dated_run
- **Verified:** yes (2026-12-21)

### AC3: Single-model harness (D0694): the record names the model the lanes used

- **Given** the run's builder and reviewer lanes
- **When** the record is read
- **Then** it names the one GPT model each lane ran on, with no fallback to a vendor's model said or implied. Fails on: a lane with no model named
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::CodexRunTests::test_the_record_names_the_model_each_lane_ran_on
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
