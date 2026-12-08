# US1424: The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard

> **Status:** Done
> **Depends on:** US1423, US1426
> **Risk-class:** high
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, .claude/skills/sdlc-studio/scripts/gate.py, tools/test_noise.py, tools/test-durations.json, tools/tests/test_test_noise.py, tools/tests/test_ci_shards.py, tools/tests/test_ci_job_split.py, tools/tests/test_lean_push.py, sdlc-studio/tsd.md, changelog.d/US1424.md, tools/tests/test_ci_suites_unchained.py, tools/tests/test_lean_one_runner.py, tools/tests/test_lean_specs_v64.py, tools/tests/test_prereq_list_is_ci_list.py, tools/tests/test_lint_workflow_coverage.py
> **Epic:** EP0403
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Every test runs in exactly one shard

- **Given** a fixture project whose skill test directory holds modules with recorded durations, one module the durations record does not list, a module with a `serial_only` test and one with a `boundary_only` test, and a durations record in the form US1426 writes
- **When** the shard command lint.yml's matrix runs is run once for each shard number from 1 to N over the fixture
- **Then** the node ids the N runs execute are, taken together, exactly those the unsharded push plan (`gate.py --boundary push --run-tests`) executes over the same tree, each in one shard only: the unlisted module is placed, the `boundary_only` test runs, and the `serial_only` test runs in its shard's serial phase; the same inputs always give the same split. Fails on: HEAD, which has no shard option; a module dropped because the record does not list it; or a test run in two shards
- **Verify:** pytest tools/tests/test_ci_shards.py::ShardSplitTests::test_every_test_runs_in_exactly_one_shard
- **Verified:** yes (2026-12-08)

### AC2: The split places whole modules by their measured seconds

- **Given** a durations record in which two modules are far heavier than the rest (100 s and 90 s against ten of 5 s), and a second record in which a different pair is heavy
- **When** each is split into two shards
- **Then** each module goes whole to one shard, weighted by the sum of its tests' recorded seconds; the two heavy modules land in different shards; the heaviest shard's recorded total is no more than the lightest's plus the heaviest single module's; and the second record moves its own heavy pair apart, so the placing follows the measurement, not names or file counts. lint.yml's shard command reads the committed record `tools/test-durations.json`, which names the CI run or push it was measured on. Fails on: a split by name order or module count, which can put both heavy modules in one shard and make that shard the run's wall time
- **Verify:** pytest tools/tests/test_ci_shards.py::ShardSplitTests::test_the_split_balances_shards_by_measured_duration
- **Verified:** yes (2026-12-08)

### AC3: One combine job judges the coverage floor over every shard

- **Given** lint.yml's shard matrix and its combine job, and two fixture shards each run under the shard step's coverage command, one reaching a line of a fixture script only in a pytest-xdist worker
- **When** the shards' data is combined as the combine job combines it, and the matrix and combine job definitions are read
- **Then** the matrix size is the one N every shard command and the combine job are given; each shard uploads its coverage data under its own name in a form `actions/upload-artifact` keeps (it drops dotfiles such as `.coverage.*` unless `include-hidden-files: true`); the combine job `needs` the matrix, runs with `if: always()`, fails unless every shard succeeded, and runs `coverage combine` then `coverage report --omit='*/tests/*' --fail-under=80` once; no shard runs `coverage report`; and the combined report holds lines from both shards and from the worker. Fails on: a floor judged per shard (a shard under 80% red though the whole is 90%, or the reverse); a shard's data silently left out of its upload; or a skipped or cancelled shard leaving the run green with its tests unrun
- **Verify:** pytest tools/tests/test_ci_shards.py::ShardCombineTests::test_one_combine_job_judges_coverage_over_every_shard
- **Verified:** yes (2026-12-08)

### AC4: The noise gate judges every shard once against the unchanged budget

- **Given** per-shard records of what each passing test printed, written in each shard by the noise gate's recorder in `tools/test_noise.py` (US1264) with nothing judged there, and a budget file
- **When** the combine job's noise command judges them, told how many shards it must have
- **Then** records whose shards between them ran every skill test module are judged as one full run against `_total` in `tools/test-noise-baseline.json`, the verdict the push's noise gate gives over one unsharded run of the same tests; a union over `_total` is refused naming the modules that printed, even when each shard alone is under it; fewer records than shards is refused as unjudgeable, never judged as a selection; and the budget file is not changed by this story (`--budget-check` still refuses a raised entry). Fails on: a missing shard's record read as silence; or each shard judged alone against `_total`, which passes a run whose shards together leak over it
- **Verify:** pytest tools/tests/test_test_noise.py::ShardedNoiseGateTests::test_the_combine_judges_every_shard_once_and_refuses_a_missing_one
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 4 criteria with executable Verify lines; Affects adds tools/test-durations.json (CI cannot read the push gate's .local record, so the split reads a committed snapshot of a measured run), test_ci_job_split.py and test_lean_push.py (both read the skill job the shards replace), tsd.md (its CI jobs table must name each new job) and changelog.d/US1424.md (gate.py ships) |
