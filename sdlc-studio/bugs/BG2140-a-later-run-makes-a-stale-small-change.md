# BG2140: A later run makes a stale small-change base the unit's base again, so revert-check falsely passes

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, changelog.d/BG2140.md
> **Origin:** pre-existing (2026-12-22, US1049)
> **Severity:** Low
> **Points:** 2

## Summary

`run_state.unit_base_ref` takes the later of a unit's `Small-change` field and the base of the run that redelivered it, but it reads only the current run record. Once a run about other work replaces that record, the redelivering run's base is lost and the older field wins, so `verify_ac.py revert-check` measures from the wrong commit.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`

## Steps to Reproduce

1. Record a small-change base at commit A for BG0001 and close it.
2. Deliver BG0001 again in a run opened at the later commit B, with an uncovered edit.
3. Open a run about BG0002.
4. `verify_ac.py revert-check --unit BG0001` picks A and exits 0, while `--base B` exits 1.

## Proposed Fix

Clear or replace the `Small-change` field when a run delivers the unit, so the base stays with the unit.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit's base is the one its latest delivery started from, whatever run is open now: after a small change, a redelivery in a run and a later run about other work, `revert-check` measures from the redelivering run's base
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py::LatestDeliveryBaseTests::test_a_later_run_does_not_bring_back_a_stale_base
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
