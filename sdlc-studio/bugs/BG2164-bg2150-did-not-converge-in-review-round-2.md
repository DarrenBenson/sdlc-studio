# BG2164: BG2150 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/BG2164.md, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, changelog.d/BG2150.md, sdlc-studio/trd.md
> **Origin:** regression (BG2150)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:48:15Z

## Summary

BG2150 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] a run that stops with a small-change unit still undelivered loses the unit's review gate for good, and a later drop does not bring it back, so AC3 fails: the bases are kept only on the run that took the unit (`SMALL_CHANGE_BASES`, lib/run\_state.py), a stop gives nothing back, and `open_run` starts the next run from a blank record. Steps run on both trees: `small_change.py start --unit BG0001`, commit the fix, `sprint.py plan --write` with BG0001 and BG0002, `sprint.py stop --reason x --force`, `transition.py set BG0001 Fixed` with no review. At b5b1890f1 it is refused with "still owes independent APPROVE verdict", at c7d48b1b2 it exits 0. With a second plan of both units and `sprint.py batch drop BG0001 --reason r` before the transition, the drop prints nothing about the path, the field stays empty, the brief diffs from the first run's base and not the recorded one, and Fixed is again accepted unreviewed, where b5b1890f1 refuses it. `close_owed.py detect` lists the unit as owed after the stop; [gap] no test stops a run with a small-change unit undelivered in it, or drops the unit from a second run

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_close_owed.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_run_state.py`
- changelog.d/BG2150.md
- .claude/skills/sdlc-studio/scripts/transition.py
- .claude/skills/sdlc-studio/reference-sprint.md
- .claude/skills/sdlc-studio/reference-schema.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2150 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2150 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2150 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a run that stops with a small-change unit still undelivered loses the unit's review gate for good, and a later drop does not bring it back, so AC3 fails: the bases are kept only on the run that took the unit (`SMALL_CHANGE_BASES`, lib/run\_state.py), a stop gives nothing back, and `open_run` starts the next run from a blank record. Steps run on both trees: `small_change.py start --unit BG0001`, commit the fix, `sprint.py plan --write` with BG0001 and BG0002, `sprint.py stop --reason x --force`, `transition.py set BG0001 Fixed` with no review. At b5b1890f1 it is refused with "still owes independent APPROVE verdict", at c7d48b1b2 it exits 0. With a second plan of both units and `sprint.py batch drop BG0001 --reason r` before the transition, the drop prints nothing about the path, the field stays empty, the brief diffs from the first run's base and not the recorded one, and Fixed is again accepted unreviewed, where b5b1890f1 refuses it. `close_owed.py detect` lists the unit as owed after the stop
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] no test stops a run with a small-change unit undelivered in it, or drops the unit from a second run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** BG2150 AC1 still passes: A unit a run delivered always owes that run's close, by every route into a batch (plan, re-plan, batch add, swap, add-epic, boundary)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_run_that_delivers_the_unit_clears_the_field
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** BG2150 AC2 still passes: A run stopped with no close leaves such a unit owed, and a unit that only took the path still owes nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** BG2150 AC3 still passes: A small-change unit that a run held and did not deliver (`batch drop`, `batch swap --out`, a carry's drop, a called sprint, a stopped run, a later run that drops it) still carries its `Small-change` field and base, so it is refused a delivered status without a review and its brief carries its diff
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: the base is kept through the delivery and a reopen puts the field back |
