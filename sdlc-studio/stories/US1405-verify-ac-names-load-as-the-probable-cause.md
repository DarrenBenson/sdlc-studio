# US1405: `verify_ac` names load as the probable cause of a timeout under load and records it apart from a failure

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0769
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/US1405.md
> **Epic:** EP0396
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** verify_ac names load as the probable cause of a timeout under load and records it apart from a failure
**So that** CR0769 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A timeout over the load threshold names load as the probable cause

- **Given** a verifier that times out and a faked load over the threshold
- **When** `verify_ac.py run` reports it
- **Then** the message names load as probable and quotes the load read. Fails on: a bare timeout
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::VerifyAcLoadTimeoutTests::test_timeout_under_load_names_load_and_quotes_it
- **Verified:** yes (2026-12-21)

### AC2: A timeout under the threshold is reported as today

- **Given** a timeout with a faked load under the threshold
- **When** `verify_ac.py run` reports it
- **Then** no load cause is claimed. Fails on: blaming load on a quiet machine
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::VerifyAcLoadTimeoutTests::test_timeout_with_low_load_is_not_blamed_on_load
- **Verified:** yes (2026-12-21)

### AC3: The recorded run keeps a timeout under load apart from a failure

- **Given** a timeout under load and an ordinary failing criterion
- **When** the run is recorded
- **Then** the two carry distinct statuses in the record. Fails on: both recorded as fail
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::VerifyAcLoadTimeoutTests::test_recorded_run_keeps_timeout_under_load_apart_from_failure
- **Verified:** yes (2026-12-21)

### AC4: The reading comes from US1403's probe and threshold

- **Given** `verify_ac.py`
- **When** it needs the load average
- **Then** it calls the drive module's single probe and config threshold, defining none of its own. Fails on: a second probe
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::VerifyAcLoadTimeoutTests::test_verify_ac_uses_the_drive_load_probe
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
