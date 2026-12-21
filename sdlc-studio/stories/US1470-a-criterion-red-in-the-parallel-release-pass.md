# US1470: A criterion red in the parallel release pass is retried alone with a scaled timeout and reported as flaky under load, with the load read, instead of failing the lane

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py, changelog.d/US1470.md
> **Epic:** EP0417
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A criterion red in the parallel release pass is retried alone with a scaled timeout and reported as flaky under load, with the load read, instead of failing the lane
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A criterion red in the parallel pass and green alone is flaky under load, not a lane failure

- **Given** a fixture lane with one criterion that fails in the parallel pass and passes alone
- **When** the lane runs
- **Then** it is retried alone after the parallel pass, reported as flaky under load, and the lane stays green. Fails on: the lane failing for a retry-green criterion
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_a_retry_green_criterion_is_flaky_and_does_not_fail_the_lane
- **Verified:** yes (2026-12-21)

### AC2: A criterion red when run alone still fails the lane

- **Given** a criterion that fails in both passes
- **When** the lane runs
- **Then** it fails the lane as today. Fails on: a genuine red absorbed by the retry
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_a_criterion_red_alone_still_fails_the_lane
- **Verified:** yes (2026-12-21)

### AC3: The retry scales the timeout by a config factor

- **Given** a configured factor of 3 and a base timeout of 100 s
- **When** the solo retry is launched
- **Then** it runs with a 300 s timeout, and the key and default are in config-defaults.yaml. Fails on: an unscaled retry
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_retry_timeout_is_scaled_by_the_config_factor
- **Verified:** yes (2026-12-21)

### AC4: The flaky report carries the load read by the existing probe

- **Given** US1403's load probe and the threshold from CR0769 with a faked reading of 18
- **When** a flaky criterion is reported
- **Then** the report quotes load 18 from that probe, and the module defines no second probe or threshold. Fails on: a duplicate load reader
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_flaky_report_uses_the_existing_load_probe
- **Verified:** yes (2026-12-21)

### AC5: A criterion that flakes on N releases is listed for a bug

- **Given** a recorded flake history with N consecutive releases
- **When** the lane reports
- **Then** the criterion is listed as a bug candidate, and one below N is not. Fails on: a flake never surfaced
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_repeat_flakes_are_listed_for_a_bug
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
