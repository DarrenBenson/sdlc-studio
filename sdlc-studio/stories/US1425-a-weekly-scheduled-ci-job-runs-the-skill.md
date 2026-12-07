# US1425: A weekly scheduled CI job runs the skill suite under unittest discover, so the runner-split class stays checked off the per-push path

> **Status:** Done
> **Depends on:** US1263
> **Risk-class:** standard
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, tools/tests/test_lean_one_runner.py, sdlc-studio/tsd.md, .claude/skills/sdlc-studio/scripts/tests/test_ci_node_version.py
> **Epic:** EP0403
> **Points:** 1
> **Persona:** Rowan Achterberg

## User Story

**As a** Rowan Achterberg
**I want** A weekly scheduled CI job runs the skill suite under unittest discover, so the runner-split class stays checked off the per-push path
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The skill suite runs under unittest discover weekly, and on no push

- **Given** `.github/workflows/lint.yml`
- **When** its jobs, their triggers and their commands are read
- **Then** one job runs only on the weekly schedule and a manual dispatch (an `if:` on `schedule` or `workflow_dispatch`, as `corpus` and `corpus-verify` have), after the prerequisite steps the per-push skill-suite job takes, and runs the whole skill suite under `unittest discover` through `tools/skill-tests.sh`'s full-suite path (repository-locating git variables and harness variables cleared, a private TMPDIR, git maintenance off) with `SDLC_STUDIO_BOUNDARY_SUITE=1`, failing on a red; and no job a push or pull request triggers runs the skill suite under `unittest discover`, directly or through `tools/skill-tests.sh`. Fails on: HEAD, where that run is part of the push's `ci` job and nothing runs it on a schedule; or a weekly job without the boundary marker, which skips every `boundary_only` test
- **Verify:** pytest tools/tests/test_lean_one_runner.py::WeeklyUnittestLaneTests::test_the_skill_suite_runs_under_unittest_weekly_and_never_on_push
- **Verified:** yes (2026-12-07)

### AC2: The weekly lane is red where the two runners split, and the push lane is green

- **Given** a fixture project whose skill test directory holds a pair of modules green under the push's pytest plan and red under `unittest discover` (BG0770's shape: a module global that one importer's teardown deletes)
- **When** the weekly job's command and the per-push skill-suite command, each read from lint.yml, are run over it
- **Then** the weekly command exits red naming the failing test and the per-push command exits green, and each run records that both modules ran, so the runner class the push path cannot see is caught on the weekly path. Fails on: HEAD, which has no weekly lane; or a weekly job that runs pytest or the push plan, which passes the pair and leaves BG0770's class checked nowhere
- **Verify:** pytest tools/tests/test_lean_one_runner.py::WeeklyUnittestLaneTests::test_the_weekly_lane_is_red_on_a_pair_only_unittest_splits
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 2 criteria with executable Verify lines; Affects adds sdlc-studio/tsd.md, whose CI jobs table must give the new job a row of its own (test_lean_gate_toolchain_docs.py) |
