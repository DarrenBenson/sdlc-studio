# BG2268: A hook that sets exit status 5 takes a green from a batched pytest run

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the build of BG2264, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:50:41Z

## Summary

`verify_ac.py` accepts pytest's exit status 5 (no tests collected) from every phase and every process of a batch. A project whose hook sets the session's exit status to 5 after its tests passed is green in a batch, while the same line run alone exits 5 and is red. It was so before BG2264, which left it alone.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

In a project whose conftest sets `session.exitstatus = 5` in `pytest_sessionfinish`, run a story's pytest line with `verify_ac.py run` and with `verify_ac.py run --batch`. The first is red, the second green.

## Proposed Fix

Accept 5 only from a process that collected no tests, or where the phase ran none of the lines being answered.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `verify_ac.py` accepts pytest's exit status 5 (no tests collected) from every phase and every process of a batch.
- [ ] **AC2** A batch takes no green from a run whose exit status 5 came with tests run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_an_exit_status_of_5_with_tests_run_proves_no_green

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
