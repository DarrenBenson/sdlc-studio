# BG2107: BG2106 changed the PRD's evidence annex version with no PRD Changelog row, so `test_lean_prd_refresh` is red on main

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/prd.md, changelog.d/BG2107.md
> **Origin:** regression (BG2106)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-21T00:42:55Z

## Summary

f0e366b64 (BG2106) moved the PRD's Evidence annex row from 1.11 to 1.12 but added no row to the PRD's Changelog table, so PrdRulesTests::`test_every_prd_change_since_6_1_0_has_a_changelog_row` fails on main and, through it, `test_lean_release_notes`::`test_filing_a_finding_reddens_no_test`. BG2106's selected modules did not include the PRD refresh test, so neither the builder nor the review ran it. Found by the US1180 builder's selection.

## Reach

- sdlc-studio/prd.md

## Steps to Reproduce

1. `python3 -m pytest -q tools/tests/test_lean_prd_refresh.py` on main at 79e776177.
2. It fails: f0e366b6 changed the PRD and the Changelog table names none of ['BG2106'].

## Proposed Fix

Add a PRD Changelog row naming BG2106 for the annex version 1.12 change.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every commit since 6.1.0 that changes the PRD is named by a row of the PRD's Changelog table.
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** AC2: `test_lean_prd_refresh` and `test_lean_release_notes` pass on main.
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_every_prd_change_since_6_1_0_has_a_changelog_row
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
