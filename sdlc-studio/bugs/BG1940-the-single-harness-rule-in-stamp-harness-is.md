# BG1940: The single-harness rule in `_stamp_harness` is pinned for one order only and the zero-token count is unpinned

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1902 review. `sprint_report._stamp_harness` returns a harness only when `len(named) == 1`. The BG1902 tests pin it with the non-Claude harness first, so `len(named) >= 1` survives; a stamp with `tokens == 0` (an int, so a reading) is not tested either.

## Steps to Reproduce

1. Change `== 1` to `>= 1`. 2. The BG1902 tests stay green.

## Proposed Fix

Add a mixed-harness case in each order and a zero-token reading.

## Acceptance Criteria

- [ ] **AC1** A run with Claude and a non-Claude stamp in either order names no harness
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessOrderTests::test_two_harnesses_name_none_in_either_order
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** A stamp with zero tokens counts as a reading
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessOrderTests::test_a_zero_token_stamp_is_a_reading
  - **Verified:** yes (2026-12-13)

## Impact

The wording of the unpriced remedy can name the wrong harness for a mixed run.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
