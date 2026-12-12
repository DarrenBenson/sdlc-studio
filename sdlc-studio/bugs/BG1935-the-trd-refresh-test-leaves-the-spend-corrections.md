# BG1935: The TRD refresh test leaves the spend-corrections Writer cell unpinned and carries a 124-character docstring line

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** tools/tests/test_lean_trd_refresh.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1909 review. `tools/tests/test_lean_trd_refresh.py` checks that the spend-corrections path is listed in the TRD's committed records table but not that the row's Writer cell names `spend_corrections.py`; the docstring of `test_every_committed_record_is_listed` has a line of 124 characters (line 574).

## Steps to Reproduce

1. Change the Writer cell of the spend-corrections row in `sdlc-studio/trd.md`: the test still passes. 2. `awk 'length>120' tools/tests/test_lean_trd_refresh.py`.

## Proposed Fix

Assert the Writer cell and rewrap the docstring.

## Acceptance Criteria

- [ ] **AC1** The test asserts the spend-corrections row's Writer cell names `spend_corrections.py`
  - **Verify:** pytest tools/tests/test_lean_trd_refresh.py::CommittedRecordsTests::test_the_spend_corrections_writer_cell_is_pinned
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** No line of the test module exceeds 120 characters
  - **Verify:** manual run awk 'length>120' on tools/tests/test_lean_trd_refresh.py and confirm no output

## Impact

The TRD's record of who writes the ledger can drift unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
