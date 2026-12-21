# US1468: gate.py --release verifies only the criteria reached by files changed since the last green full verify, always running a criterion whose test file changed

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, changelog.d/US1468.md, tools/test-noise-baseline.json, sdlc-studio/trd.md
> **Epic:** EP0417
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** gate.py --release verifies only the criteria reached by files changed since the last green full verify, always running a criterion whose test file changed
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: Only criteria reached by files changed since the last green full verify are run

- **Given** a fixture repository with a recorded last green full verify, three stories, and one source file changed since
- **When** `gate.py --release` runs in its default mode
- **Then** only the criteria whose selected tests are reached by that file run, and the others are not run. Fails on: every criterion run
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ChangedOnlyReleaseTests::test_only_reached_criteria_run
- **Verified:** yes (2026-12-21)

### AC2: A criterion whose selected test file changed always runs

- **Given** a criterion whose test file changed but whose source did not
- **When** the changed-only selection is made
- **Then** that criterion runs. Fails on: a changed test file skipped as unreached
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ChangedOnlyReleaseTests::test_a_changed_test_file_always_runs
- **Verified:** yes (2026-12-21)

### AC3: The scoping reuses CR0395 and CR0340 and keeps not in scope apart from ran green

- **Given** a criterion left out by the selection
- **When** the lane totals are built
- **Then** it is counted as not in scope, never as executed or green, using the existing batch-scope and relevance rules rather than a second selector. Fails on: a skipped criterion counted as a pass
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ChangedOnlyReleaseTests::test_not_in_scope_is_never_counted_as_ran_green
- **Verified:** yes (2026-12-21)

### AC4: With no recorded green full verify, the lane runs everything

- **Given** a fixture with no last-green-full base
- **When** the release lane runs
- **Then** the whole corpus is run. Fails on: an empty selection read as nothing to verify
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ChangedOnlyReleaseTests::test_no_base_means_a_full_run
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
