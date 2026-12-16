# BG2026: The PRD PATH row's usage clause is unpinned and understates where the stub directory applies

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/prd.md, changelog.d/BG2002.md, tools/tests/test_lean_prd_refresh.py
> **Origin:** gap (BG2002)
> **Evidence:** RV0032 PERSONA-5 (BG2002 [gap]s)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:18Z

## Summary

BG2002's final APPROVE left two [gap]s unfiled. `test_every_variable_the_scripts_read_has_a_row` checks only that a PATH row exists, so a reworded or emptied description stays green. The row and changelog.d/BG2002.md say the stub directory goes first for each example's child, but `_scratch_env` builds one environment per run and the seeding steps (init.py run, artifact.py new) run under the same PATH too (`command_audit.py` around 1287 and 1365).

## Reach

- sdlc-studio/prd.md Environment Variables PATH row
- changelog.d/BG2002.md
- `tools/tests/test_lean_prd_refresh.py`

## Steps to Reproduce

1. Empty the description of the PATH row in sdlc-studio/prd.md and run tools/tests/test_lean_prd_refresh.py: green.
2. Read `command_audit.py` `_scratch_env` and the seeding calls.

## Proposed Fix

Reword the row and fragment to say the stub directory heads PATH for the whole scratch run, seeding included, and pin the usage clause in `test_lean_prd_refresh.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The PATH row states exactly where `command_audit.py` examples puts its stub directory, and a test holds that statement
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py::test_path_row_states_where_the_stubs_apply
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The PATH row and BG2002's fragment say the stubs head PATH for the whole scratch run, seeding included
  - **Verify:** manual read the PATH row in sdlc-studio/prd.md and changelog.d/BG2002.md
- [ ] **AC3** Emptying the PATH row's usage clause fails a test
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py::test_path_row_states_where_the_stubs_apply
  - **Verified:** yes (2026-12-16)

## Impact

The PRD slightly understates the stub PATH's reach, and nothing holds the row's wording.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
