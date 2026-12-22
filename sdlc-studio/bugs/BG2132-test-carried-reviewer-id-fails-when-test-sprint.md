# BG2132: `test_carried_reviewer_id` fails when `test_sprint` runs before it in the same worker

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py, changelog.d/BG2132.md
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** run 4 (RUN-01MAE0K0) wide local runs, 2026-12-22
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:59:32Z

## Summary

`_load_critic` in `test_sprint.py` registers a fresh `critic` module in `sys.modules` and leaves it there. `test_carried_reviewer_id.py` patches `_live_verdict_rows` on the copy it imported at collection, so `sprint` then reads the unpatched copy and the test fails. Alone it passes; in a wide run on two or three workers it failed three times out of three on 2026-12-22. It can turn a landing or a push gate red at random.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py`

## Steps to Reproduce

1. Run test_sprint.py and test_carried_reviewer_id.py with other modules under `pytest -n 2`.
2. `test_the_default_is_the_reviewer_of_the_latest_unanswered_reject` fails with qa-seat-US0101-r1 in place of qa-seat-a.
3. Run the file alone: it passes.

## Proposed Fix

Restore `sys.modules` after each `_load_critic`, as the class-level loader in `test_sprint.py` already does with `patch.dict`, and patch the module `sprint` imports at call time.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No loader in `test_sprint.py` leaves a second `critic` module behind in `sys.modules`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py::ModuleIdentityTests::test_the_sprint_tests_critic_loader_leaves_sys_modules_as_it_found_it
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The carried-reviewer test passes after `test_sprint` has run in the same worker
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py::ModuleIdentityTests::test_the_default_holds_after_the_sprint_tests_loader_ran
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
