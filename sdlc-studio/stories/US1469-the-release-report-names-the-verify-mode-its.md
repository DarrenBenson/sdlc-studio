# US1469: The release report names the verify mode, its base commit and the count not run, and --full or the configured schedule runs the whole corpus

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, changelog.d/US1469.md
> **Epic:** EP0417
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The release report names the verify mode, its base commit and the count not run, and --full or the configured schedule runs the whole corpus
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The release report names the mode, base commit and count not run

- **Given** a changed-only release over a fixture with 10 criteria, 3 reached
- **When** the report is printed
- **Then** it states mode changed-only, the base commit and 7 not run. Fails on: a report that reads like a full green
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ReleaseModeReportTests::test_report_names_mode_base_and_count_not_run
- **Verified:** yes (2026-12-21)

### AC2: --full runs the whole corpus

- **Given** the same fixture
- **When** `gate.py --release --full` runs
- **Then** all 10 criteria run and the report names mode full. Fails on: --full honouring the changed-only selection
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ReleaseModeReportTests::test_full_flag_runs_every_criterion
- **Verified:** yes (2026-12-21)

### AC3: The configured schedule forces a full run

- **Given** config with a weekly full run (and a second case of every N releases) and a last full verify older than the interval
- **When** the release lane runs without --full
- **Then** it runs full, and within the interval it stays changed-only. The key and default are in config-defaults.yaml and reference-config.md. Fails on: a schedule that never fires
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ReleaseModeReportTests::test_schedule_forces_a_full_run_when_due
- **Verified:** yes (2026-12-21)

### AC4: A changed-only green is never recorded as a full green

- **Given** a green changed-only run
- **When** the last-green-full base is read afterwards
- **Then** it is unchanged, and `reconcile --verify` still fails on no or stale verification. Fails on: a changed-only run advancing the full-verify base
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ReleaseModeReportTests::test_changed_only_green_does_not_advance_the_full_base
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
