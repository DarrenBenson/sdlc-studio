# US1422: The CI coverage run uses coverage's sysmon core on Python 3.12 and later, and the 3.10 floor job prints no coverage warning

> **Status:** Done
> **Depends on:** US1263
> **Risk-class:** standard
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, tools/tests/test_ci_coverage_core.py
> **Epic:** EP0403
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The CI coverage run uses coverage's sysmon core on Python 3.12 and later, and the 3.10 floor job prints no coverage warning
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The CI coverage run measures with the sysmon core on Python 3.12 or later

- **Given** `.github/workflows/lint.yml`, and a fixture skill directory holding a script, one test that calls it in the test process and one that reaches a line of it only in a pytest-xdist worker
- **When** each step that runs the skill suite under coverage is found by its command (not by its job's name), its environment is composed from the workflow's, the job's and the step's `env:`, and that command is run over the fixture in that environment with `COVERAGE_DEBUG=sys`
- **Then** the environment sets `COVERAGE_CORE=sysmon`, the job's default interpreter (its last `setup-python` version) is 3.12 or later, the run's debug output reads `core: SysMonitor`, and `coverage report` holds the line reached only in the worker. Fails on: HEAD, where no step sets `COVERAGE_CORE` and CI's 3.12 run traces with the default `CTracer` core; or a sysmon run whose workers write no data
- **Verify:** pytest tools/tests/test_ci_coverage_core.py::CoverageCoreTests::test_the_ci_coverage_run_uses_the_sysmon_core
- **Verified:** yes (2026-12-07)

### AC2: The sysmon setting reaches the coverage steps and nothing else

- **Given** lint.yml, and a fixture workflow that sets `COVERAGE_CORE: sysmon` in its top-level `env:` and another that sets it on the job that sets up Python 3.10
- **When** the environment each job gives each of its steps is composed, for this workflow and for each fixture
- **Then** for this workflow `COVERAGE_CORE` is set in the `env:` of every step that runs the suite under coverage and in no workflow-level or job-level `env:`, so no step of a job that sets up Python 3.10 inherits it unless it is a coverage step on the 3.12-or-later default, and the 3.10 floor check's log carries no `sys.monitoring isn't available` CoverageWarning; the same reader refuses both fixtures, naming the `env:` that leaks. Fails on: HEAD, where it is set nowhere; or `COVERAGE_CORE` set workflow-wide, where any coverage run on the 3.10 floor interpreter warns `no-sysmon` and falls back on every push
- **Verify:** pytest tools/tests/test_ci_coverage_core.py::CoverageCoreTests::test_the_sysmon_core_is_scoped_to_the_coverage_steps
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 2 criteria with executable Verify lines; Affects drops conftest.py (the core is set by the workflow's step env, which xdist workers inherit, so no conftest change is needed) and moves the tests from test_lean_one_runner.py to a new test_ci_coverage_core.py |
