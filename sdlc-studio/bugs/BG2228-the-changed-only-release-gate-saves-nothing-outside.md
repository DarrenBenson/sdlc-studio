# BG2228: The changed-only release gate saves nothing outside this repository's own test layout

> **Status:** Fixed
> **Parent:** CR0793
> **Severity:** Medium
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_reach.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, tools/test-noise-baseline.json, changelog.d/BG2228.md
> **Origin:** gap (US1468)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Escaped-via:** US1468
> **Evidence:** run against tag v6.8.0 in throwaway projects, 2026-12-25, after the release
> **Distinct-from:** BG2152
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:07:44Z

## Summary

`gate.py --release` picks the stories to run from two fixed folders, `.claude/skills/sdlc-studio/scripts/tests` and `tools/tests` (`TEST_SUITE_DIRS`). A project that keeps its tests anywhere else gains nothing.

- **Python project, tests in `tests/`:** after a green full verify and one changed source file it prints "VERIFY MODE: full (no test suites here to select from - running everything)" and runs every story. The same project with its tests in `tools/tests` leaves the untouched story out.
- **The same project with the skill installed inside it:** the skill's own tests count as the suites, so every story runs and 0 are left out, and the mode is still recorded as changed-only. `tag-check` then refuses that green until `--full` is run.
- **vitest project:** every file runs again. A story with any line that is not one bare pytest node (vitest, jest, go, a pytest with an option) always runs.

Nothing is missed: the gate errs towards running. But the project CR0793 takes its evidence from is TypeScript with vitest and Playwright, so it gains nothing.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Make a Python project with two Done stories, each with a bare `pytest tests/test_x.py::test_y` criterion over its own source file.
2. Run `gate.py --release --full` to a green, change one source file, commit, and run `gate.py --release`.
3. It runs both stories in full mode. Move the tests to `tools/tests` and repeat: one story is left out.
4. Install the skill inside the first project and repeat: both run, 0 are left out, and the mode reads changed-only.

## Proposed Fix

Take the test files from the project's own stories, not from two fixed folders. Follow imports in Python, vitest and jest tests, as one job with BG2152. Record the mode as full when nothing was left out. Say in the pages which layouts and runners are scoped.

## Root Cause

US1468 took its test selection from the commit hook, which knows only this repository's two suite folders. Its criteria never said "in a consuming project", and every fixture in its test file kept its tests in `tools/tests`, so the one layout that works was the only one tried. Its four review verdicts probed in throwaway projects built the same way, and looked for criteria wrongly left out, not for a saving that never came.

A fixture in the shape of the project CR0793 describes, TypeScript with vitest and its tests outside those folders, run through `gate.py --release` with the number of stories left out asserted, would have caught it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A story is left out of a changed-only verify only where the change cannot reach it, and it is left out whatever folder its tests sit in: a project with its tests in `tests/` gets the same scope as one with them in `tools/tests/`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_projects_own_test_folder_scopes_like_tools_tests
- [ ] **AC2** With the skill installed inside a project, the skill's own tests are not taken for the project's: the untouched story is left out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_an_installed_skills_tests_are_not_the_projects_suites
- [ ] **AC3** A story whose criteria are vitest or jest lines naming a file, or a pytest line with an option, is left out when the change does not reach that file through its imports, and run when it does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_vitest_jest_or_flagged_pytest_story_is_scoped_by_its_imports
- [ ] **AC4** A run that left nothing out is recorded and reported as full, so `tag-check` does not refuse it for its mode
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_run_that_left_nothing_out_is_recorded_as_full

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: the files it touches named |
