# BG2007: The shipped-examples test costs about 53 seconds on every commit that selects it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py
> **Origin:** gap (US1444)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:06:01Z

## Summary

`test_command_examples.py` runs all 107 examples on each commit that selects it, adding about 53s to the commit gate.

## Reach

- `test_command_examples.py` selection and cost

## Steps to Reproduce

Commit a change that selects test_command_examples.py and time the hook

## Proposed Fix

Mark the whole-tree example run for the push boundary and keep a cheap per-commit check

## Acceptance Criteria

- [ ] **AC1 (invariant)** The examples check runs at the push boundary or within the per-commit budget
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: `test_command_examples.py` runs all 107 examples on each commit that selects it, adding about 53s to the commit gate.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Commit a change that selects `test_command_examples.py` and time the hook
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Mark the whole-tree example run for the push boundary and keep a cheap per-commit check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
