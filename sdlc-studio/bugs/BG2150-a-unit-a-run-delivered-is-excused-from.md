# BG2150: A unit a run delivered is excused from its sprint close by an old Small-change field

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/BG2150.md, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-schema.md
> **Origin:** gap (US1050)
> **Evidence:** five-leg review before v6.8.0, CODE-3
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:28Z

## Summary

`close_owed._small_change_accounted` excuses any unit that carries a `Small-change` field and has its review. The field is never cleared when a run takes the unit over, so a run stopped with no close and no retro leaves nothing owed. The same stale field gives BG2140 its wrong revert-check base.

## Reach

- Every route out of a batch: `batch drop`, `batch swap --out`, a carry at the review cap, a called sprint
- `.claude/skills/sdlc-studio/scripts/close_owed.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`

## Steps to Reproduce

1. Run `small_change.py start` on a bug, then plan a run that holds it.
2. Approve it, move it to Fixed and run `sprint.py stop --force`.
3. `close_owed.py detect` says nothing is owed; remove the field line and it lists the bug as blocking.

## Proposed Fix

Clear the field when a run takes the unit into its batch, on every route a unit enters a batch by, so neither the close check nor the base reader can meet a stale one.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit a run delivered always owes that run's close, by every route into a batch (plan, re-plan, batch add, swap, add-epic, boundary)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_run_that_delivers_the_unit_clears_the_field
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** A run stopped with no close leaves such a unit owed, and a unit that only took the path still owes nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A small-change unit that a run held and did not deliver (`batch drop`, `batch swap --out`, a carry's drop, a called sprint, a stopped run, a later run that drops it) still carries its `Small-change` field and base, so it is refused a delivered status without a review and its brief carries its diff
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
| 2026-12-22 | Claude (v6.8 run 5) | AC3 answers the REJECT of brief c7f32c392733-41a18d0d: a planned and then dropped small change lost its review gate and its base |
| 2026-12-22 | Claude (v6.8 run 5) | AC1 and AC3 reworded for the round 2 REJECT: the field stays until a run delivers the unit, where it was cleared on entry and put back |
