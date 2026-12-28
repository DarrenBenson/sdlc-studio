# BG2252: A batched test run passes a line whose own run fails on something other than a test

> **Status:** Superseded
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/help/gate.md, tools/test-noise-baseline.json, changelog.d/BG2252.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py
> **Origin:** regression (BG2246)
> **Evidence:** Found in BG2246's second review, reproduced there with vitest 5.1.2
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:42:57Z

## Summary

The verify lane answers many Verify lines from one shared vitest or jest run and reads each test's result, not why the run itself failed. Where the project's runner fails a run for another reason, such as coverage under its threshold, a line is green from the shared run and red alone.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

In a project whose vitest configuration enables coverage with thresholds, write two Verify lines that name only a test, then run the verify lane with its batch on. Both are green. Run either line alone: vitest exits 1, because one test cannot meet the threshold. Lines that name a file and a test did the same before BG2246.

## Proposed Fix

Take a green from a shared run only when that run exited 0, and never when the runner collects coverage or it cannot be told. After a red run, run the names that did not fail once more by themselves. Check retries, global set-up and teardown, unhandled errors and bail by the same rule, for vitest and for jest, and pytest's own coverage limit.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A line is green from a shared run only when its own run would be green, for anything in the project's configuration that can fail a run, except a hook or reporter that counts tests or depends on their order, which no shared run can reproduce, and a runner's own reporter that cannot write its file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_batched_green_is_never_a_line_red_by_itself
- [ ] **AC2** A line is not green from a shared vitest, jest or pytest run that failed for a reason other than its tests, or that collected coverage
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_no_green_from_a_run_that_failed_for_another_reason
- [ ] **AC3** A line a shared run cannot answer is answered by a repeat that exited 0, or by its own run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_line_is_answered_by_a_clean_run_or_its_own
- [ ] **AC4** The pages state the test order limit in both directions, a test that passes or fails only after another, and help/gate.md points to it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_the_pages_state_the_order_limit_both_ways

## Impact

A story passes the verify lane and the release gate on a line that fails when it is run by itself.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | Claude (v6.9 run 2) | AC1 reworded: it named anything that can fail a run, and no shared run can reproduce a hook or reporter that counts tests or depends on their order, or a runner's own reporter that cannot write its file. Both limits are in reference-verify.md#shared-runs |
| 2026-12-28 | operations | Superseded by BG2264, which carries the round 3 findings. The coverage, reporter and worker fixes stay in the tree: none is a regression |
