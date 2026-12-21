# US1479: A fixture sprint project and a run-record check that refuses an undated or faked evidence run

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0796
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** evals/fixture-sprint/README.md, docs/harnesses.md, tools/tests/test_harness_evidence_runs.py, changelog.d/US1479.md
> **Epic:** EP0420
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A fixture sprint project and a run-record check that refuses an undated or faked evidence run
**So that** CR0796 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A fixture project exists that one sprint can run end to end

- **Given** `evals/fixture-sprint/`
- **When** read for what it holds
- **Then** a README names the small project, the plan, build, review, close and report steps, and the one command per step. Fails on: a fixture the two harness runs would not share
- **Verify:** file evals/fixture-sprint/README.md
- **Verified:** yes (2026-12-21)

### AC2: A run record has date, harness version, model, commands, failures and bugs

- **Given** a run record on docs/harnesses.md
- **When** `test_harness_evidence_runs.py` reads it
- **Then** each record states all six fields, and one missing a field is refused on a broken copy while the whole page passes. Fails on: a record with no date, or a model not named
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::RunRecordTests::test_each_record_has_its_six_fields_and_a_broken_copy_fails
- **Verified:** yes (2026-12-21)

### AC3: A run on a harness not installed or signed in on the build host reads not run, with the reason

- **Given** a harness that is missing or not signed in on the build host
- **When** its run is recorded
- **Then** the record says `not run` with the reason, the cell stays Untested, and no date, version or command is invented. Fails on: a faked run, or a cell moved from Untested without a dated record
- **Verify:** pytest tools/tests/test_harness_evidence_runs.py::RunRecordTests::test_an_unavailable_harness_is_not_run_with_a_reason_never_faked
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
