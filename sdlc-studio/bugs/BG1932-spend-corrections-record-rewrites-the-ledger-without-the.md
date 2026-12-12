# BG1932: `spend_corrections.record` rewrites the ledger without the allocation lock, and the ledger's edge cases are unpinned

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/spend_corrections.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py, changelog.d/
> **Severity:** Medium
> **Points:** 2

## Summary

Found by the US1438 review. `lib/spend_corrections.record` reads the whole ledger, appends a line and writes it back through `atomic_write` with no `allocation_lock`, so two concurrent recorders can each read the old ledger and one row is lost, which contradicts the module's "no row is ever removed". An open run is refused as "no tracked record" rather than "open". Untested: the damaged-ledger refusal in `read_rows`, the default author (git identity), the trailing-newline repair, and the newest-first order of superseded rows.

## Steps to Reproduce

1. Start two `spend-correction record` calls for different runs together. 2. One row can be missing from the ledger.

## Proposed Fix

Hold `sdlc_md.allocation_lock` across the read and the write, say "open" for an unsealed open run, and add a test for each unpinned behaviour.

## Acceptance Criteria

- [ ] **AC1** Two concurrent `record` calls both land their rows
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerConcurrencyTests::test_concurrent_records_both_land
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** An open run is refused naming that it is open
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerRefusalTests::test_an_open_run_is_refused_as_open
  - **Verified:** yes (2026-12-12)
- [ ] **AC3** The damaged-ledger refusal, the default author, the trailing-newline repair and the superseded order each have a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerEdgeTests::test_damaged_ledger_default_author_newline_and_order_are_pinned
  - **Verified:** yes (2026-12-12)

## Impact

A recorded correction to a signed run's spend can vanish silently.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
