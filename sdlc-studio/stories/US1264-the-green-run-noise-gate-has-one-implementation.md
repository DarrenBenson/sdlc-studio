# US1264: The green-run noise gate has one implementation that CI and the push both read, and the second copy is retired

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0712
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** tools/run-suite.sh, tools/test_noise.py, tools/tests/test_test_noise.py, tools/tests/test_run_suite.py, tools/tests/test_lean_specs_v64.py
> **Epic:** EP0352
> **Points:** 3
> **Persona:** Rowan Achterberg

## User Story

**As a** Rowan Achterberg
**I want** The green-run noise gate has one implementation that CI and the push both read, and the second copy is retired
**So that** CR0712 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The push's noise gate and the unittest check refuse the same noisy green run, by one rule

- **Given** a fixture suite whose passing test prints a diagnostic line over the budget, and a second fixture inside the budget
- **When** the noise gate is run over each through the command the push hook names (`tools/run-suite.sh --noise-gate`, over a pytest run) and through `tools/skill-tests.sh` (over a unittest run, as CI runs it until US1263 and the weekly lane after it)
- **Then** both refuse the first fixture and pass the second, both verdicts come from one function in `tools/test_noise.py`, and the push's refusal names the test that printed. Fails on: a green run with leaked diagnostics refused at one boundary and passed at the other
- **Verify:** pytest tools/tests/test_test_noise.py::OneNoiseGateTests::test_ci_and_push_run_the_same_noise_gate_and_agree
- **Verified:** yes (2026-12-07)

### AC2: The detector and the ceiling live in one place

- **Given** `tools/test_noise.py`, `tools/run-suite.sh` and the CI workflow
- **When** the leak detector or a module's ceiling is changed in `tools/test_noise.py` alone
- **Then** both boundaries follow the change, and `tools/run-suite.sh` holds no embedded copy of the capture plugin, the detector or the ceiling arithmetic. Fails on: a second copy that keeps the old rule, as the plugin written inline in `run-suite.sh` does at HEAD
- **Verify:** pytest tools/tests/test_test_noise.py::OneNoiseGateTests::test_run_suite_holds_no_second_copy_of_the_noise_gate
- **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Re-checked against the tree for D0695. AC1 asked lint.yml's command and the push's to be one entry point, which cannot hold before US1263 moves CI onto the pytest plan, and this story comes first: AC1 now holds the two checks to one rule, and the entry-point clause moved to US1263 AC4. Affects adds test_run_suite.py (its noise-gate fixtures copy run-suite.sh and test_noise.py and pin the plugin's disarming) and test_lean_specs_v64.py (it pins `budget_rel` inside run-suite.sh) |
