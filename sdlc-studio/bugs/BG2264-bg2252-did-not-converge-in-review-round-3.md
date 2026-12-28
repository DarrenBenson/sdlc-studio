# BG2264: BG2252 did not converge in review: round 3 REJECT findings

> **Status:** Open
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

- [ ] **AC1 (invariant)** Every finding the round 3 REJECT of BG2252 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 3 REJECT finding no longer holds: BLOCKING: [new] AC1 is not met for pytest where a conftest sets `session.shouldfail`, pytest's own attribute for failing a run, and pytest-xdist is 3.5 or older: such a worker still ends with exit 0, and the new record reads only the `exitstatus` it is handed (`pytest_sessionfinish` in `_COVERAGE_PLUGIN`, verify\_ac.py:3355), so it writes `clean`. Reproduced with pytest 7.4.4 and 8.3.5 on pytest-xdist 3.5.0, and with 8.3.5 on 3.4.0, the version Ubuntu 24.04 packages: an autouse fixture sets it after `test_one`, `verify_ac.py run` fails AC1 and exits 1, and `run --batch` passes both lines and exits 0. `session.shouldstop` does the same. It counts no tests and depends on no order, so no exception in AC1 covers it. pytest-xdist 3.6.1 and later is answered rightly
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 3 REJECT finding no longer holds: [new] not blocking, since it is rarer: on any version a root conftest whose `pytest_cmdline_main` wrapper returns 1 for what a test did, a plugin with `pytest_sessionfinish` that a fixture registers during a test, and an `atexit` callback that exits 1 are each green in the batch and red alone, as before this change, so the page's `Each worker also records whether it alone would have exited 0` (reference-verify.md:151) says too much
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 3 REJECT finding no longer holds: [new] not blocking: a conftest that ends the process with `os._exit` in `pytest_unconfigure`, as some projects do to be rid of stuck threads, never writes `clean`, so its batch proves nothing and every line runs alone, right but slow, though the exit code of its serial run says enough (verify\_ac.py:3366); an unconfigure over about 5 seconds does the same under workers
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 3 REJECT finding no longer holds: [gap] the check of the workers after the repeat can be dropped with the unit's tests green (`again[2] and _run_said(tmp)[1]`, verify\_ac.py:3564). With a failing test beside a cleanup that raises, that mutant gives a false green, and the code as written does not
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2252 AC1 still passes: A line is green from a shared run only when its own run would be green, for anything in the project's configuration that can fail a run, except a hook or reporter that counts tests or depends on their order, which no shared run can reproduce, and a runner's own reporter that cannot write its file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_batched_green_is_never_a_line_red_by_itself
- [ ] **AC7** BG2252 AC2 still passes: A line is not green from a shared vitest, jest or pytest run that failed for a reason other than its tests, or that collected coverage
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_no_green_from_a_run_that_failed_for_another_reason
- [ ] **AC8** BG2252 AC3 still passes: A line a shared run cannot answer is answered by a repeat that exited 0, or by its own run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_a_line_is_answered_by_a_clean_run_or_its_own
- [ ] **AC9** BG2252 AC4 still passes: The pages state the test order limit in both directions, a test that passes or fails only after another, and help/gate.md points to it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py::SharedRunExitTests::test_the_pages_state_the_order_limit_both_ways

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: a false green in the release gate, now only where a pytest worker fails later than its session's end, or by shouldfail or shouldstop under pytest-xdist 3.5 or older. The reviewer's tried fix is in the round 3 verdict |
