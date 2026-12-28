# BG2269: Two tests of the pytest batch miss a case: pytest-cov installed, and records counted by kind

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py
> **Origin:** gap (BG2264)
> **Evidence:** Found in the second review of BG2264, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:58:51Z

## Summary

`test_coverage_with_no_hook_of_its_own_gives_no_green` adds a `--cov` option of its own, so it fails on a machine that has pytest-cov installed, which already has one. And no test counts a phase's records by process: a rule reading `len(set(said)) == 1` would accept workers that each recorded only `ran`, and passes every test. The code as written is right; only the tests are short.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py`

## Steps to Reproduce

Install pytest-cov and run `test_verify_shared_run_exit.py`: the coverage test fails. Then change `len(said) == 1` in `pytest_batch_cache` to `len(set(said)) == 1` and run it without pytest-cov: it passes.

## Proposed Fix

Skip adding the option where pytest-cov is installed, and add a layout in which the controller and every worker record only `ran`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `test_coverage_with_no_hook_of_its_own_gives_no_green` adds a `--cov` option of its own, so it fails on a machine that has pytest-cov installed, which already...
- [ ] **AC2** The batch's tests pass with and without pytest-cov, and one fails where a phase's records are counted by kind
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_records_are_counted_by_process

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
