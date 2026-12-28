# BG2264: BG2252 did not converge in review: round 3 REJECT findings

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/help/gate.md, tools/test-noise-baseline.json, changelog.d/BG2264.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py
> **Origin:** gap (BG2252)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T08:42:20Z

## Summary

BG2252 was rejected at round 3, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. Raised to Medium the same day, so that the tag waits for it. The findings still open: BLOCKING: [new] AC1 is not met for pytest where a conftest sets `session.shouldfail`, pytest's own attribute for failing a run, and pytest-xdist is 3.5 or older: such a worker still ends with exit 0, and the new record reads only the `exitstatus` it is handed (`pytest_sessionfinish` in `_COVERAGE_PLUGIN`, verify\_ac.py:3355), so it writes `clean`. Reproduced with pytest 7.4.4 and 8.3.5 on pytest-xdist 3.5.0, and with 8.3.5 on 3.4.0, the version Ubuntu 24.04 packages: an autouse fixture sets it after `test_one`, `verify_ac.py run` fails AC1 and exits 1, and `run --batch` passes both lines and exits 0. `session.shouldstop` does the same. It counts no tests and depends on no order, so no exception in AC1 covers it. pytest-xdist 3.6.1 and later is answered rightly; [new] not blocking, since it is rarer: on any version a root conftest whose `pytest_cmdline_main` wrapper returns 1 for what a test did, a plugin with `pytest_sessionfinish` that a fixture registers during a test, and an `atexit` callback that exits 1 are each green in the batch and red alone, as before this change, so the page's `Each worker also records whether it alone would have exited 0` (reference-verify.md:151) says too much; [new] not blocking: a conftest that ends the process with `os._exit` in `pytest_unconfigure`, as some projects do to be rid of stuck threads, never writes `clean`, so its batch proves nothing and every line runs alone, right but slow, though the exit code of its serial run says enough (verify\_ac.py:3366); an unconfigure over about 5 seconds does the same under workers; [gap] the check of the workers after the repeat can be dropped with the unit's tests green (`again[2] and _run_said(tmp)[1]`, verify\_ac.py:3564). With a failing test beside a cleanup that raises, that mutant gives a false green, and the code as written does not

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py`
- .claude/skills/sdlc-studio/reference-verify.md
- .claude/skills/sdlc-studio/help/gate.md
- tools/test-noise-baseline.json
- changelog.d/BG2252.md
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_ac_vitest_batch.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py`

## Steps to Reproduce

1. Read the round 3 REJECT of BG2252 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2252 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A pytest line is green from a shared run only where each process of that run would have exited 0 for its own session: its exit status, `session.shouldfail`, `session.shouldstop` and the result of `pytest_cmdline_main` are each read, on pytest-xdist 3.5 and older too. A hook that counts tests or depends on their order, a plugin a test registers while it runs and an `atexit` callback are stated limits
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_worker_that_would_fail_alone_proves_no_green
- [ ] **AC2** The page names those limits and no longer says that each worker records whether it alone would have exited 0
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_the_page_states_what_a_worker_records
- [ ] **AC3** A serial run that ends the process in `pytest_unconfigure` with exit 0 still answers its lines
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_serial_run_that_ends_its_process_still_answers
- [ ] **AC4** The workers of the repeat after a red run are checked as the first run's are
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_the_repeats_workers_are_checked
- [ ] **AC5** BG2252 AC1 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_batched_green_is_never_a_line_red_by_itself
- [ ] **AC6** BG2252 AC2 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_no_green_from_a_run_that_failed_for_another_reason
- [ ] **AC7** BG2252 AC3 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_line_is_answered_by_a_clean_run_or_its_own
- [ ] **AC8** BG2252 AC4 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_the_pages_state_the_order_limit_both_ways

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: a false green in the release gate, now only where a pytest worker fails later than its session's end, or by shouldfail or shouldstop under pytest-xdist 3.5 or older. The reviewer's tried fix is in the round 3 verdict |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
