# BG2198: A review brief gives the wrong source, or an unclear one, for a small change's base commit

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_undeclared_changes.py, .claude/skills/sdlc-studio/scripts/tests/test_carried_review_base.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (BG2175)
> **Evidence:** QA's second review of BG2175, sdlc-studio/reviews/verdicts/BG2175/dd04bdf616de-fae3b554.txt; `lib/run_state.py`:2774
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T18:37:04Z

## Summary

The base commit and the diff are right, and the words beside them are not. A unit that one run delivered on the small-change path, and that a later ended run named without delivering it, holds only the `Small-change-delivered` mark, yet the brief says its `Small-change` field recorded the base. When a new run holds a reopened unit, the brief calls the ended run's base "the run's base commit", which reads as the open run's.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Deliver a unit on the small-change path in one run, then name it in a second run that ends without delivering it.
2. Cut a brief for it: the diff line names a `Small-change` field the unit does not have.

## Proposed Fix

Take the delivering run from the mark whether or not the field is there, name that run in the diff line, and add the test that review found missing for a field newer than the ended run's base.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The diff line names the run whose base it is by its id, or the field of the unit that recorded the commit, and never a field the unit does not have
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_the_diff_line_names_where_the_base_came_from
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** A reopened unit that a new run holds is said to be measured from the ended run that delivered it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_a_reopened_unit_a_new_run_holds_is_measured_from_the_run_that_delivered_it
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The base commit itself is the one given before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Criteria written against the fix; Affects extended to what it touches |
