# BG1909: The TRD storage table does not list the spend-corrections ledger, so main is red on the committed-records check

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** sdlc-studio/trd.md, tools/tests/test_lean_trd_refresh.py, changelog.d/
> **Severity:** High
> **Points:** 1

## Summary

US1438 added sprint.py spend-correction, which writes a tracked ledger at sdlc-studio/reports/spend-corrections.jsonl, but did not add it to the TRD's Storage Strategy table. Once the first correction rows were committed, `tools/tests/test_lean_trd_refresh.py`::TrdStorageTests::`test_every_committed_record_is_listed` fails: the ledger is committed and no listed path matches it. BG1901's landing was refused on it.

## Steps to Reproduce

On main, run `python3 -m pytest tools/tests/test_lean_trd_refresh.py -k every_committed_record`: the subtest for sdlc-studio/reports/spend-corrections.jsonl fails.

## Proposed Fix

Add a Storage Strategy row for the spend-corrections ledger naming its writer, and have the check's expected records include the ledger path the code defines, so a later rename cannot drift from the table.

## Acceptance Criteria

- [ ] **AC1** the TRD Storage Strategy table lists the spend-corrections ledger with its writer and the committed-records check passes
  - **Verify:** pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_every_committed_record_is_listed
  - **Verified:** yes (2026-12-11)

## Impact

main is red on a TRD check, so every landing whose selection includes `test_lean_trd_refresh.py` is refused and the push-boundary suite fails.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
