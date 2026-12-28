# BG2261: BG2252 did not converge in review: round 2 REJECT findings

> **Status:** Superseded
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_shared_run_exit.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/help/gate.md, tools/test-noise-baseline.json, changelog.d/BG2261.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_vitest_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py
> **Origin:** gap (BG2252)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T03:06:48Z

## Summary

BG2252 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 is not met for pytest where a project's conftest fails the run inside an xdist worker by a way other than the three hooks looked for: `ends_the_run` (verify\_ac.py:3293) reads only `pytest_sessionfinish` and `pytest_terminal_summary`, and the plugin at verify\_ac.py:3325 records only a raising `pytest_unconfigure`, so the parallel phase exits 0 and verify\_ac.py:3530 proves every pass. Reproduced with pytest and pytest-xdist and two lines, `test_one` and `test_two`, three ways: a `pytest_runtestloop` wrapper that raises `session.Failed` when a fixture noted a leak in `test_one`, an autouse fixture that adds 1 to `request.session.testsfailed` after `test_one`, and a `config.add_cleanup` callback from `test_one` that raises. Each time `verify_ac.py run` fails AC1 and exits 1, and `run --batch` passes both and exits 0. None counts tests or depends on order, so no exception in AC1 covers it, and the page's limits do not name it. With `-p no:xdist` in `addopts` the first case is answered rightly, so a shared run can see it; [pre-existing] a jest suite that writes to `process.stdout` directly makes the `--json` output unreadable, so its lines all run alone, slow but right, before and after this change (verify\_ac.py:3005); [new] not blocking, since it is contrived: a vitest configuration that prints a line such as `reporters=[default]` stops the command with an uncaught JSON error, since `json.loads(found[1])` is outside any guard where the jest side has one (verify\_ac.py:2960); [gap] a jest project that loses its batch is told so only in debug output, where a vitest one gets a line on stderr (verify\_ac.py:2981)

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

1. Read the round 2 REJECT of BG2252 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2252 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2252 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 is not met for pytest where a project's conftest fails the run inside an xdist worker by a way other than the three hooks looked for: `ends_the_run` (verify\_ac.py:3293) reads only `pytest_sessionfinish` and `pytest_terminal_summary`, and the plugin at verify\_ac.py:3325 records only a raising `pytest_unconfigure`, so the parallel phase exits 0 and verify\_ac.py:3530 proves every pass. Reproduced with pytest and pytest-xdist and two lines, `test_one` and `test_two`, three ways: a `pytest_runtestloop` wrapper that raises `session.Failed` when a fixture noted a leak in `test_one`, an autouse fixture that adds 1 to `request.session.testsfailed` after `test_one`, and a `config.add_cleanup` callback from `test_one` that raises. Each time `verify_ac.py run` fails AC1 and exits 1, and `run --batch` passes both and exits 0. None counts tests or depends on order, so no exception in AC1 covers it, and the page's limits do not name it. With `-p no:xdist` in `addopts` the first case is answered rightly, so a shared run can see it
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [pre-existing] a jest suite that writes to `process.stdout` directly makes the `--json` output unreadable, so its lines all run alone, slow but right, before and after this change (verify\_ac.py:3005)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [new] not blocking, since it is contrived: a vitest configuration that prints a line such as `reporters=[default]` stops the command with an uncaught JSON error, since `json.loads(found[1])` is outside any guard where the jest side has one (verify\_ac.py:2960)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] a jest project that loses its batch is told so only in debug output, where a vitest one gets a line on stderr (verify\_ac.py:2981)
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
| 2026-12-28 | operations | Severity Low to Medium: a false green in the release gate |
| 2026-12-28 | operations | Superseded by BG2264, which carries the unit's round 3 findings |
