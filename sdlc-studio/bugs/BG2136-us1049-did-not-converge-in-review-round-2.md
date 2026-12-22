# BG2136: US1049 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py, changelog.d/BG2136.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/US1049.md
> **Origin:** regression (US1049)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T09:12:18Z

## Summary

US1049 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] a stale `Small-change` base now overrides the newer base of an ended run that redelivered the unit, so revert-check gives a false pass (lib/run\_state.py:2783-2789, `return field or unit_run_base_ref(...)`). Executed: field at commit A (a small change taken earlier, never cleared), a run opened at the later commit B commits an uncovered edit to src/app.py and ends; `verify_ac.py revert-check --unit BG0001` picks A and exits 0 with AC1 red, while `--base B` exits 1 with every criterion green. The 165c764dc code picked B

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py`
- changelog.d/US1049.md
- tools/test-noise-baseline.json

## Steps to Reproduce

1. Read the round 2 REJECT of US1049 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1049 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1049 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a stale `Small-change` base now overrides the newer base of an ended run that redelivered the unit, so revert-check gives a false pass (lib/run\_state.py:2783-2789, `return field or unit_run_base_ref(...)`). Executed: field at commit A (a small change taken earlier, never cleared), a run opened at the later commit B commits an uncovered edit to src/app.py and ends; `verify_ac.py revert-check --unit BG0001` picks A and exits 0 with AC1 red, while `--base B` exits 1 with every criterion green. The 165c764dc code picked B
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_a_run_that_redelivered_the_unit_overrides_a_stale_recorded_base
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** US1049 AC1 still passes: Given a small-change unit with a recorded base that no run names, when `critic.py brief --unit` runs, then the brief prints `git diff <base> -- <Affects>` with that base and the `verify_ac.py revert-check --unit <id>` command.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_the_brief_names_the_recorded_base
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** US1049 AC2 still passes: Given the same unit, when `verify_ac.py revert-check --unit` runs with no `--base`, then it reverts the production change to the recorded base and reports which criteria go red.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_revert_check_uses_the_recorded_base
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1049 AC3 still passes: Given a unit that an open run's batch names and that also carries a recorded small-change base, when `critic.py brief` runs, then the brief prints the run's base.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_a_run_that_holds_the_unit_keeps_its_base
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1049 AC4 still passes: Given an open run whose batch does not name the unit, and no recorded base, when `verify_ac.py revert-check --unit` runs with no `--base`, then it refuses naming `small_change.py start`, rather than reverting to that run's base.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_another_runs_base_is_not_this_units
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1049 AC5 still passes: Given `review.line_coverage: block` and a small-change unit with a recorded base, when `verify_ac.py run --id <unit> --coverage` runs, then it does not refuse because no run's approved batch names the unit, and the output names the recorded base.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_line_coverage_measures_against_the_recorded_base
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
