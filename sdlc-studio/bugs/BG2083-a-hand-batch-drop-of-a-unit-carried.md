# BG2083: A hand batch drop of a unit carried at the review cap lets transition set Fixed move it without the carry reason

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/transition.py,.claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2083.md, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py
> **Origin:** gap (BG2031)
> **Evidence:** BG2031 rejoinder verdict (run 3)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:15Z

## Summary

Dropping a CarryFailed cap-REJECT unit from the batch with any reason other than `carried at the review cap: <bug>` still lets `transition.py set --status Fixed` move it, so a unit whose REJECT stands can be closed by hand.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/transition.py
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

Carry a unit at the cap, drop it with `sprint.py batch drop --reason other`, then `transition.py set --id <unit> --status Fixed`: it moves.

## Proposed Fix

Make `batch drop` refuse a cap-carried unit without the carry reason, or make the Fixed gate read the standing REJECT whatever the drop reason.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit whose delivery REJECT stands never reaches Fixed, however it left the batch.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::RejectNeedsAnAnswerTests::test_fixed_is_refused_while_the_reject_stands_whatever_the_drop_reason
  - **Verified:** yes (2026-12-19)
- [ ] **AC2** The behaviour described is corrected: a CarryFailed cap-REJECT unit dropped from the batch with a reason other than `carried at the review cap: <bug>` can no longer be moved by `transition.py set --status Fixed`; either `batch drop` refuses that reason or the Fixed gate reads the standing REJECT, and the refusal names it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::DropVersusDeferredDoneGateTests::test_a_cap_carried_unit_dropped_for_another_reason_cannot_be_set_fixed
  - **Verified:** yes (2026-12-19)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: carry a unit at the cap, `sprint.py batch drop --reason other`, then `transition.py set --id <unit> --status Fixed`: the unit does not reach Fixed.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::RejectNeedsAnAnswerTests::test_carry_drop_other_then_set_fixed_is_refused
  - **Verified:** yes (2026-12-19)
- [ ] **AC4** The proposed fix lands, pinned by a test: a cap-carried unit dropped with the carry reason `carried at the review cap: <bug>` still drops (positive control), and the carry bug, not the unit, is what can later close.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::DropVersusDeferredDoneGateTests::test_a_cap_carried_unit_drops_with_the_carry_reason
  - **Verified:** yes (2026-12-19)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
