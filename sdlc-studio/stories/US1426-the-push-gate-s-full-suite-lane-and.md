# US1426: The push gate's full-suite lane and CI record per-test durations, so a shard split or a speed cut reads measured cost

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .github/workflows/lint.yml, .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py, changelog.d/US1426.md, sdlc-studio/trd.md
> **Epic:** EP0403
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The push gate's full-suite lane and CI record per-test durations, so a shard split or a speed cut reads measured cost
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The push's full-suite lane records each test's measured seconds

- **Given** a fixture project whose skill tests hold a fast test, a class whose `setUpClass` sleeps half a second, a `serial_only` test and a `boundary_only` test
- **When** `gate.py --root <fixture> --boundary push --only full-suite` runs
- **Then** `sdlc-studio/.local/suite-durations.json` holds one entry per test that ran, keyed by pytest's node id, from the parallel and the serial phase alike, each the seconds of its setup, call and teardown together, so the slow class's first test carries at least half a second and the fast test less; the record names the commit it measured; and the lane runs no extra pytest pass to get the figures. Fails on: HEAD, where the lane keeps one summary line and no per-test figure; or call time alone, which charges a slow `setUpClass` to nothing and hides the setup cost US1430 and US1431 cut
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_the_full_suite_lane_records_each_test_s_measured_seconds
- **Verified:** yes (2026-12-07)

### AC2: CI's push-plan runs write the same record and keep it

- **Given** lint.yml and the same fixture
- **When** each command CI runs through `gate.py --boundary push --run-tests` (found by its command, not its job's name) is run over the fixture, and the steps after it are read
- **Then** the run writes the record in the same form and with the same node ids as the full-suite lane, and the job uploads it as a workflow artifact in a step with `if: always()` after its last suite step, so a red run's figures are kept and readable with `gh run download`. Fails on: recording only inside the full-suite lane, which CI never calls (it runs `--run-tests`); or an upload skipped when the suite is red, the run whose figures are most wanted
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_ci_s_push_plan_run_writes_and_keeps_the_same_record
- **Verified:** yes (2026-12-07)

### AC3: A run keeps the entries it did not measure

- **Given** a record holding entries for two test modules
- **When** a run measures one of them: a commit's selected run, or CI's second push-plan run in the same job
- **Then** that module's entries are refreshed, the other module's are kept, and the file is written atomically. Fails on: CI's tools/tests run overwriting the figures the skill suite wrote a step earlier in the same job; or a commit's two-module selection replacing a full record, which a shard split or a speed cut then reads as two modules
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_a_run_keeps_the_entries_it_did_not_measure
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 3 criteria with executable Verify lines; Affects adds changelog.d/US1426.md (gate.py ships) |
