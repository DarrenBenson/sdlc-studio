# BG2073: US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00'

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/loop_guard.py, .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_loop_guard.py, changelog.d/BG2073.md
> **Origin:** gap (US1398)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:35Z

## Summary

`run_state.resize_appetite` carries `spend_usd` across a resize (`run_state.py`:3125) and `loop_guard._usd_declared` returns on declared.get('spend') (`loop_guard.py`:223), neither pinned (`test_loop_guard_spend_usd.py` holds four tests, none on either). `replan_spend_usd_raise` (`run_state.py`:3155) has no test, including the config-ceiling fallback used when the run stamped none. The refusal at sprint.py:14411-14418 prints a raise to unbounded as 'from $5.00 to $0.00', which reads like a cut.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py plan --write
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`::`replan_spend_usd_raise`
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`::`resize_appetite`
- `.claude/skills/sdlc-studio/scripts/loop_guard.py`::`_usd_declared`

## Steps to Reproduce

1. Plan a run with --appetite-spend-usd 5, then `sprint plan --write` with the ceiling 0.
2. Output: 'the re-plan raises the open run's dollar spend ($5.00 to $0.00)'.

## Proposed Fix

Print 0 as 'unbounded', and pin the resize carry-over, the spend early return and both before-values of `replan_spend_usd_raise`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A dollar ceiling is kept, judged and refused on the same way across resize and re-plan, and a refusal names an unbounded ceiling as unbounded.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a re-plan that lifts a dollar ceiling to 0, when it is refused, then the message says 'unbounded', not '$0.00'
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_refusal_names_unbounded
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a resize, when it completes, then `spend_usd` is carried; given a run declaring tokens, then `_usd_declared` is False
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_resize_carries_and_tokens_decide
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given a run with no stamped dollar ceiling, when a re-plan is checked, then the config ceiling is the before-value
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_config_ceiling_is_the_before_value
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
