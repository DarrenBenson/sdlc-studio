# US1471: With CI reuse configured, a criterion covered by a green CI run on the same tree is recorded as verified by reference to that run, never as executed

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py, changelog.d/US1471.md
> **Epic:** EP0417
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** With CI reuse configured, a criterion covered by a green CI run on the same tree is recorded as verified by reference to that run, never as executed
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A covered criterion on a green same-tree CI run is verified by reference

- **Given** reuse configured, a stubbed green CI run on the release commit's tree, and a criterion whose selector a configured job covers
- **When** the release lane runs
- **Then** the criterion is recorded as verified by reference with the run id and commit, and its command is not executed. Fails on: it being run or recorded as executed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::CiReuseTests::test_covered_criterion_is_verified_by_reference_not_run
- **Verified:** yes (2026-12-21)

### AC2: A different tree turns reuse off

- **Given** the CI run is green but for a different tree
- **When** the lane runs
- **Then** every criterion is executed and none recorded by reference. Fails on: reuse across trees
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::CiReuseTests::test_a_different_tree_reuses_nothing
- **Verified:** yes (2026-12-21)

### AC3: Verified by reference stays distinct from ran in the report and in reconcile

- **Given** a lane with one reference-verified and one executed criterion
- **When** the report is printed and `reconcile --verify` reads it
- **Then** the two are counted separately, never summed into executed, and a missing or stale reference fails reconcile. Fails on: a reference counted as a run
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::CiReuseTests::test_reference_is_reported_apart_from_executed
- **Verified:** yes (2026-12-21)

### AC4: Reuse is opt-in and an uncovered or red CI job reuses nothing

- **Given** default config, and separately reuse on with a red or absent job
- **When** the lane runs
- **Then** default config reuses nothing, and a red or uncovered job leaves its criteria to run. The map from job to suites or tags is in config-defaults.yaml and reference-config.md. Fails on: reuse on by default
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::CiReuseTests::test_reuse_is_opt_in_and_needs_a_green_covering_job
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
