# US1403: drive step reads the load average and outside test runs before it starts an agent, with a threshold and mode in config and a faked-load fixture for each branch

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0769
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py, changelog.d/US1403.md, tools/test-noise-baseline.json
> **Epic:** EP0396
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** drive step reads the load average and outside test runs before it starts an agent, with a threshold and mode in config and a faked-load fixture for each branch
**So that** CR0769 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Under the threshold, drive step prints the start instruction untouched

- **Given** a faked load average below the configured threshold
- **When** `drive step` is about to print a builder start
- **Then** the instruction prints with no load warning. Fails on: a warning under the threshold
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::DriveLoadProbeTests::test_under_threshold_prints_normally
- **Verified:** yes (2026-12-21)

### AC2: Over the threshold with mode wait, drive step names the load and waits

- **Given** a faked load over the threshold and mode wait
- **When** `drive step` runs
- **Then** it names the load and the outside test runs and does not print the start instruction. Fails on: starting an agent over threshold
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::DriveLoadProbeTests::test_over_threshold_wait_withholds_the_start
- **Verified:** yes (2026-12-21)

### AC3: Over the threshold with mode warn, it warns and carries on

- **Given** a faked load over the threshold and mode warn
- **When** `drive step` runs
- **Then** the instruction prints with the load and outside runs named. Fails on: a silent start
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::DriveLoadProbeTests::test_over_threshold_warn_prints_with_a_warning
- **Verified:** yes (2026-12-21)

### AC4: Mode off reads nothing, and the threshold and mode are documented

- **Given** mode off, and `config-defaults.yaml` and `reference-config.md`
- **When** `drive step` runs and the files are read
- **Then** no probe is read, and both files name the threshold, the mode and its three values. Fails on: a probe read under off, or an undocumented key
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::DriveLoadProbeTests::test_off_skips_the_probe_and_the_keys_are_documented
- **Verified:** yes (2026-12-21)

### AC5: The probe is one reusable function

- **Given** the drive module
- **When** US1405 and the solo retry (US1470) need a load reading
- **Then** they call this single probe with its threshold, and there is no second reader. Fails on: a second load probe
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::DriveLoadProbeTests::test_the_probe_is_a_single_importable_function
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
