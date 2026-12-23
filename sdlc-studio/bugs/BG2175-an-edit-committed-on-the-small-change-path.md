# BG2175: An edit committed on the small-change path before a run takes the unit is not in that run's review brief

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, sdlc-studio/stories/US1049-the-review-brief-and-revert-check-diff-against.md
> **Origin:** gap (BG2171)
> **Evidence:** qa review of BG2171, sdlc-studio/reviews/verdicts/BG2171/d404d60c2c61-49538687.txt
> **Distinct-from:** BG2150
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T20:59:10Z

## Summary

A run that holds a unit reviews it from the run's base, as `reference-sprint.md` says. A unit that was already on the small-change path may have edits committed after its recorded base and before the run opened. The run's brief leaves them out and does not say so, and the field is cleared when the run delivers the unit, so no review reads them. An ordinary unit's commits from before its run are outside its brief too, but the path had promised these a review.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. `small_change.py start --unit BG0001`, commit an edit to its declared file, and do not have it reviewed.
2. Plan a run that holds BG0001 and run `critic.py brief --unit BG0001 --seat qa`: the diff starts at the run's base and the edit is not in it.

## Proposed Fix

Measure such a unit from its `Small-change` base while that is an ancestor of the run's, or have the brief name the commits it leaves out.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No edit made on the small-change path before a run took the unit is left out of that run's review brief: while the unit is undelivered and the base it had on the path is an ancestor of the run's, the brief diffs from the earlier base and says so
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_an_edit_made_on_the_path_before_the_run_is_in_its_brief
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The run's base still answers for a unit that never took the path, one started at that base, one whose field is not an ancestor of it, and one delivered before the run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::SmallChangeBaseRefTests::test_a_run_that_holds_the_unit_keeps_its_base .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_the_newest_archived_run_that_held_the_unit_answers
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** A unit a run took and dropped is measured from the same base before, during and after
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_a_unit_taken_and_dropped_is_measured_from_the_base_it_had
  - **Verified:** yes (2026-12-23)
- [ ] **AC4** A unit an ended run delivered, reopened and held by a new run is measured from the ended run's base, and the brief says so
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_a_reopened_unit_a_new_run_holds_is_measured_from_the_run_that_delivered_it
  - **Verified:** yes (2026-12-23)
- [ ] **AC5** `reference-sprint.md` says which base a run reviews such a unit from
  - **Verify:** grep "or from the base the unit had on this path when that is earlier" .claude/skills/sdlc-studio/reference-sprint.md
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Criteria written against the fix: the first of the two proposed. It narrows US1049 AC3, whose page is in Affects |
| 2026-12-23 | Claude (v6.8 run 5) | The review's label fault and two gaps repaired: AC4 added, and AC2 names the test of a delivered unit |
