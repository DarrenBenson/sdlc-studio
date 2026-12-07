# US1263: CI runs the skill suite through the push gate's own pytest plan, under coverage, so a test green at push is green in CI

> **Status:** Done
> **Depends on:** US1264
> **Risk-class:** standard
> **Delivers:** CR0712
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, tools/skill-tests.sh, .coveragerc, tools/tests/test_lean_one_runner.py, tools/tests/test_lean_push.py, tools/tests/test_lint_workflow_coverage.py, tools/tests/test_ci_suites_unchained.py, tools/tests/test_lean_specs_v64.py, sdlc-studio/tsd.md
> **Epic:** EP0352
> **Points:** 5
> **Persona:** Rowan Achterberg

## User Story

**As a** Rowan Achterberg
**I want** CI runs the skill suite through the push gate's own pytest plan, under coverage, so a test green at push is green in CI
**So that** CR0712 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: CI runs the skill suite through the push's plan

- **Given** `.github/workflows/lint.yml` and `tools/skill-tests.sh` as shipped
- **When** the workflow's suite step and the script's full-suite path are read
- **Then** the command CI runs over the skill test directory on a push is the push boundary's own pytest plan (`gate.py --boundary push --run-tests`), and no job a push or pull request triggers runs the whole skill suite under `unittest discover`, directly or through `tools/skill-tests.sh`; the script's unittest path stays, for the commit hook's fallback and US1425's weekly lane. Fails on: HEAD, where CI runs `skill-tests.sh` and that runs `python3 -m unittest discover` while the push runs pytest
- **Verify:** pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_runs_the_skill_suite_through_the_push_plan
- **Verified:** yes (2026-12-07)

### AC2: CI and the push give the same verdict on a module the two runners split

- **Given** a fixture project whose skill test directory holds a pair of modules green under the push's pytest plan and red under `unittest discover` (the shape of the hits on US0977 and BG1489)
- **When** CI's command, read from lint.yml, and the push's full-suite lane are each run over it
- **Then** both return the same verdict, and a control shows the pair still splits `unittest discover` from the push, so the agreement is the runner and not a pair that never fails. Fails on: a test green at the push and red in CI for the runner alone
- **Verify:** pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_and_push_agree_on_a_skill_module_the_runners_split
- **Verified:** yes (2026-12-07)

### AC3: The one run is measured under coverage

- **Given** the CI suite command run over a fixture skill directory with coverage switched on as lint.yml switches it on
- **When** the run finishes and `coverage report` is read
- **Then** the report holds line data for the fixture's script, including lines reached only in a worker process, and the suite ran once. Fails on: a coverage gate reading an empty or main-process-only data file, or the suite run a second time to collect coverage
- **Verify:** pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_the_push_plan_run_writes_coverage_from_one_run
- **Verified:** yes (2026-12-07)

### AC4: CI holds the one run to the push's noise gate

- **Given** lint.yml's skill-suite step, a fixture skill suite whose passing test prints a diagnostic line over the budget, and a second inside it
- **When** that step's command is run over each
- **Then** the run is wrapped by the command the push hook names (`tools/run-suite.sh --noise-gate`, US1264's one implementation) and judged once against `tools/test-noise-baseline.json`, which this story leaves unchanged: the first fixture is refused naming the test that printed, and the second passes. Fails on: CI moved onto the pytest plan with no noise gate, where pytest captures a passing test's output and drops it, so a leak passes CI as it once passed the push; or the budget raised to let the move pass
- **Verify:** pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_holds_the_skill_suite_to_the_push_noise_gate
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Re-checked against the tree for D0695. AC1 narrowed to the jobs a push or pull request triggers, since US1425 adds a weekly `unittest discover` job to the same workflow, and it keeps `skill-tests.sh`'s unittest path. AC4 added: the skill suite left `skill-tests.sh`, which held CI's noise gate, so CI now needs the push's; it was US1264's AC1, which could not pass before this story. Affects adds `.coveragerc` (coverage's subprocess patch, needed for worker lines, is a config setting with no command-line flag), the four tools/tests modules that pin CI's `skill-tests.sh` and `SKILL_TESTS_COVERAGE=1` form (test_lean_push.py, test_lint_workflow_coverage.py, test_ci_suites_unchained.py, test_lean_specs_v64.py; the third arrived with BG0968 on 2026-11-23), and tsd.md, which describes CI's run through `skill-tests.sh` |
