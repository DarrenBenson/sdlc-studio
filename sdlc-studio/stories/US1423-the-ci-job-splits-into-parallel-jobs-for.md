# US1423: The ci job splits into parallel jobs for the skill suite with coverage and bandit, tools/tests, and lint with the portable gate and the 3.10 floor, each failing on its own status

> **Status:** Done
> **Depends on:** US1263
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, tools/tests/test_ci_job_split.py, tools/tests/test_lean_push.py, tools/tests/test_lean_one_runner.py, tools/tests/test_ci_suites_unchained.py, tools/tests/test_lint_workflow_coverage.py, tools/tests/test_prereq_list_is_ci_list.py, tools/tests/test_lean_python_floor.py, sdlc-studio/tsd.md, tools/tests/test_ci_coverage_core.py, tools/tests/test_lean_gate_toolchain_docs.py, .claude/skills/sdlc-studio/scripts/tests/test_ci_node_version.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py
> **Epic:** EP0403
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The ci job splits into parallel jobs for the skill suite with coverage and bandit, tools/tests, and lint with the portable gate and the 3.10 floor, each failing on its own status
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Each check CI makes runs once, in one of three jobs that run side by side

- **Given** `.github/workflows/lint.yml`
- **When** the jobs a push to main triggers are read, and each check is found by its command: `npm run lint`, the skill suite under coverage with the green-run noise gate, `coverage report --fail-under=80`, bandit, tools/tests through `gate.py --boundary push --run-tests`, the portable gate (`gate.py --root .`) and the 3.10 floor module `test_lean_python_floor`
- **Then** the single `ci` job is replaced by three jobs, none guarded by `if:` and none naming another in `needs:`: one holds the skill suite, the coverage floor and bandit, one holds tools/tests, and one holds lint and the portable gate; each check is made exactly once across the jobs a push triggers; the job that runs the floor module sets up Python 3.10 before its 3.12 default; `windows-smoke` is unchanged. Fails on: HEAD's single `ci` job, where each check waits on the one before it; or a split that drops a check, runs one twice, or chains the jobs with `needs:`
- **Verify:** pytest tools/tests/test_ci_job_split.py::CiJobSplitTests::test_each_ci_check_runs_once_in_one_of_three_parallel_jobs
- **Verified:** yes (2026-12-08)

### AC2: A red suite fails its own job and stops no other

- **Given** each job that runs the skill suite or tools/tests, its suite step run under the shell GitHub gives an unconfigured step (`bash -e`) in a fixture where the suite is a stub that records it ran and exits as the case asks, as `test_ci_suites_unchained.py` does today
- **When** the stub exits 0, 1 and 3 in turn
- **Then** the two suites run in separate jobs, never in one step or one job; each suite step, and so its job, fails exactly when its own suite does; no suite step carries `continue-on-error`; and no job waits on another, so a red skill suite never stops tools/tests from running and reporting (BG0968's class, now held by the job boundary rather than an exit-status variable). Fails on: HEAD, where one step runs both suites; a suite step that swallows its suite's status; or a tools/tests job that `needs` the skill job and is skipped when it is red
- **Verify:** pytest tools/tests/test_ci_suites_unchained.py::SuitesUnchainedTests::test_each_suite_job_fails_on_its_own_suite_and_waits_on_no_other
- **Verified:** yes (2026-12-08)

### AC3: Each suite job installs what its tests need before it runs them

- **Given** the prerequisite steps the `ci` job takes at HEAD: a full-history checkout, Node 26 with `npm ci` (markdownlint), Python 3.12 as the default, ripgrep, `pip install -r requirements-dev.txt`, and PyYAML for the image's own python3
- **When** each job that runs the skill suite or tools/tests (two jobs, one per suite) is read
- **Then** each carries every one of those steps, unguarded, before its suite step, and the one-list rule `test_prereq_list_is_ci_list.py` holds is applied to each suite job, found by its command, rather than to a job named `ci`. Fails on: HEAD, where one job named `ci` is all that is checked; or a split job missing ripgrep or `npm ci`, whose tests then skip or fail on the runner while passing on every developer machine, as the two rg guards did for two releases
- **Verify:** pytest tools/tests/test_ci_job_split.py::CiJobSplitTests::test_every_suite_job_installs_the_suite_prerequisites_first
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 3 criteria with executable Verify lines; Affects adds test_ci_job_split.py (the new checks) and test_lean_python_floor.py, which reads `jobs["ci"]` and so breaks on the split |
