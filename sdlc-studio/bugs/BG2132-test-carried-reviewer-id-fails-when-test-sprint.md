# BG2132: `test_carried_reviewer_id` fails when `test_sprint` runs before it in the same worker

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py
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

- [ ] **AC1 (invariant)** No test's result depends on which test module ran before it in the same worker
- [ ] **AC2** The behaviour described is corrected: `_load_critic` in `test_sprint.py` registers a fresh `critic` module in `sys.modules` and leaves it there.
- [ ] **AC3** The proposed fix lands, pinned by a test: Restore `sys.modules` after each `_load_critic`, as the class-level loader in `test_sprint.py` already does with `patch.dict`, and patch the module `sprint`...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
