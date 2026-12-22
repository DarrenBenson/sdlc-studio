# BG2175: An edit committed on the small-change path before a run takes the unit is not in that run's review brief

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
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

- [ ] **AC1 (invariant)** No edit made on the small-change path reaches a delivered status without being in a review brief
- [ ] **AC2** The behaviour described is corrected: A run that holds a unit reviews it from the run's base, as `reference-sprint.md` says.
- [ ] **AC3** The proposed fix lands, pinned by a test: Measure such a unit from its `Small-change` base while that is an ancestor of the run's, or have the brief name the commits it leaves out.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
