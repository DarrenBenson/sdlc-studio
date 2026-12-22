# BG2171: BG2164 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/BG2171.md, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, changelog.d/BG2150.md, sdlc-studio/trd.md, changelog.d/BG2164.md
> **Origin:** regression (BG2164)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T18:02:54Z

## Summary

BG2164 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] two status moves clear the close a run is owed, so AC4 ("a unit a run delivered always owes that run's close") fails: a reopen after the run has ended puts the `Small-change` field back (transition.py:1952), the review recorded in the run then satisfies the path's gate, and `close_owed._small_change_accounted` excuses the unit. Steps run on both trees: `small_change.py start --unit BG0001`, fix, `sprint.py plan --write` with BG0001 and BG0002, review APPROVE, `transition.py set BG0001 Fixed`, `sprint.py stop --reason x --force`, `close_owed.py detect` (exit 1, BG0001 owed), `transition.py set BG0001 "In Progress"`, `verify_ac.py run --id BG0001`, `transition.py set BG0001 Fixed`, `close_owed.py detect`. No code changed and no new review was recorded. At eb4aa4fbd the last detect exits 0 with "close owed: none", at 43bde1091 it exits 1 and still names the unit; [regression] reopening a unit after a later-based run delivered it moves its base back to the old small change, so `revert-check` passes over an edit no criterion covers: small change at A, a run opened at B delivers it with an uncovered edit and stops, a run about BG0002 opens. `revert-check --unit BG0001` exits 1 from B, then `transition.py set BG0001 "In Progress"` alone makes it exit 0 from A. At 43bde1091 it exits 1 both times; [regression] a unit whose `Small-change` field is empty is not put back: the reopen branch tests `extract_field(...) is not None` (transition.py:1952), which reads an empty field as absent, so after a delivery, a reopen and a drop the file keeps `Small-change-delivered:` and Fixed is accepted unreviewed. c7d48b1b2 put an empty base back empty, "which the gate refuses", and the comment on `_SMALL_CHANGE_LINE` promises the same. The gap was already there at 43bde1091; [gap] two mutants survive `RunTakesTheUnitTests`: always renaming on a reopen even when the unit already carries `Small-change`, and not taking out an older `Small-change-delivered` before the rename (`_renamed_field`); [gap] no test runs `close_owed.py detect` on a unit that was delivered by a run, reopened and closed again

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_close_owed.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_run_state.py`
- changelog.d/BG2164.md
- .claude/skills/sdlc-studio/scripts/transition.py
- .claude/skills/sdlc-studio/reference-sprint.md
- .claude/skills/sdlc-studio/reference-schema.md
- `.claude/skills/sdlc-studio/scripts/tests/test_transition.py`
- changelog.d/BG2150.md
- sdlc-studio/trd.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2164 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2164 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2164 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_second_run_undoes_only_its_own_delivery
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] two status moves clear the close a run is owed, so AC4 ("a unit a run delivered always owes that run's close") fails: a reopen after the run has ended puts the `Small-change` field back (transition.py:1952), the review recorded in the run then satisfies the path's gate, and `close_owed._small_change_accounted` excuses the unit. Steps run on both trees: `small_change.py start --unit BG0001`, fix, `sprint.py plan --write` with BG0001 and BG0002, review APPROVE, `transition.py set BG0001 Fixed`, `sprint.py stop --reason x --force`, `close_owed.py detect` (exit 1, BG0001 owed), `transition.py set BG0001 "In Progress"`, `verify_ac.py run --id BG0001`, `transition.py set BG0001 Fixed`, `close_owed.py detect`. No code changed and no new review was recorded. At eb4aa4fbd the last detect exits 0 with "close owed: none", at 43bde1091 it exits 1 and still names the unit
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [regression] reopening a unit after a later-based run delivered it moves its base back to the old small change, so `revert-check` passes over an edit no criterion covers: small change at A, a run opened at B delivers it with an uncovered edit and stops, a run about BG0002 opens. `revert-check --unit BG0001` exits 1 from B, then `transition.py set BG0001 "In Progress"` alone makes it exit 0 from A. At 43bde1091 it exits 1 both times
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [regression] a unit whose `Small-change` field is empty is not put back: the reopen branch tests `extract_field(...) is not None` (transition.py:1952), which reads an empty field as absent, so after a delivery, a reopen and a drop the file keeps `Small-change-delivered:` and Fixed is accepted unreviewed. c7d48b1b2 put an empty base back empty, "which the gate refuses", and the comment on `_SMALL_CHANGE_LINE` promises the same. The gap was already there at 43bde1091
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_an_empty_field_comes_back_empty_and_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] two mutants survive `RunTakesTheUnitTests`: always renaming on a reopen even when the unit already carries `Small-change`, and not taking out an older `Small-change-delivered` before the rename (`_renamed_field`)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_unit_delivered_and_then_reopened_is_back_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** The round 2 REJECT finding no longer holds: [gap] no test runs `close_owed.py detect` on a unit that was delivered by a run, reopened and closed again
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** BG2164 AC1 still passes: Every finding the round 2 REJECT of BG2150 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** BG2164 AC2 still passes: The round 2 REJECT finding no longer holds: BLOCKING: [regression] a run that stops with a small-change unit still undelivered loses the unit's review gate for good, and a later drop does not bring it back, so AC3 fails: the bases are kept only on the run that took the unit (`SMALL_CHANGE_BASES`, lib/run\_state.py), a stop gives nothing back, and `open_run` starts the next run from a blank record. Steps run on both trees: `small_change.py start --unit BG0001`, commit the fix, `sprint.py plan --write` with BG0001 and BG0002, `sprint.py stop --reason x --force`, `transition.py set BG0001 Fixed` with no review. At b5b1890f1 it is refused with "still owes independent APPROVE verdict", at c7d48b1b2 it exits 0. With a second plan of both units and `sprint.py batch drop BG0001 --reason r` before the transition, the drop prints nothing about the path, the field stays empty, the brief diffs from the first run's base and not the recorded one, and Fixed is again accepted unreviewed, where b5b1890f1 refuses it. `close_owed.py detect` lists the unit as owed after the stop
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC9** BG2164 AC3 still passes: The round 2 REJECT finding no longer holds: [gap] no test stops a run with a small-change unit undelivered in it, or drops the unit from a second run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)
- [ ] **AC10** BG2164 AC4 still passes: BG2150 AC1 still passes: A unit a run delivered always owes that run's close, by every route into a batch (plan, re-plan, batch add, swap, add-epic, boundary)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_run_that_delivers_the_unit_clears_the_field
  - **Verified:** yes (2026-12-22)
- [ ] **AC11** BG2164 AC5 still passes: BG2150 AC2 still passes: A run stopped with no close leaves such a unit owed, and a unit that only took the path still owes nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_a_stopped_run_leaves_the_unit_owed
  - **Verified:** yes (2026-12-22)
- [ ] **AC12** BG2164 AC6 still passes: BG2150 AC3 still passes: A small-change unit that a run held and did not deliver (`batch drop`, `batch swap --out`, a carry's drop, a called sprint, a stopped run, a later run that drops it) still carries its `Small-change` field and base, so it is refused a delivered status without a review and its brief carries its diff
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::RunTakesTheUnitTests::test_every_route_out_of_a_run_leaves_the_unit_on_the_path
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: the mark names the runs that delivered the unit, so a reopen undoes only the open run's and the base is the delivering run's |
