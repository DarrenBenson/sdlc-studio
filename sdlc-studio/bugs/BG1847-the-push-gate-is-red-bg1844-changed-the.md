# BG1847: The push gate is red: BG1844 changed the PRD and its Changelog table names no row for BG1844

> **Status:** Fixed
> **Severity:** High
> **Points:** 1
> **Affects:** sdlc-studio/prd.md, tools/tests/test_lean_prd_refresh.py
> **Distinct-from:** BG1844
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T01:27:38Z

## Summary

The push-boundary full suite on devserver1 refused 9885e4a95 with one red: `tools/tests/test_lean_prd_refresh.py`::PrdRulesTests::`test_every_prd_change_since_6_1_0_has_a_changelog_row` reports that 3679a3eae (BG1844) changed sdlc-studio/prd.md, moving the evidence annex mention from 1.2 to 1.3, and the PRD's Changelog table names none of ['BG1844']. BG1844's land selected only the modules its Affects reach, and the PRD changelog rule lives in tools/tests, so neither the commit's selected run nor its review ran it.

## Steps to Reproduce

1. On main at 9885e4a95 run `python3 -m pytest tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_every_prd_change_since_6_1_0_has_a_changelog_row`.
2. It fails naming 3679a3ea and BG1844.

## Proposed Fix

Add a row to the PRD's Changelog table naming BG1844 and the evidence annex's move to version 1.3.

## Acceptance Criteria

- [ ] **AC1** Every commit since 6.1.0 that changed the PRD, BG1844's included, is named by a row of the PRD's Changelog table
  - **Verify:** pytest tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_every_prd_change_since_6_1_0_has_a_changelog_row
  - **Verified:** yes (2026-12-09)

## Impact

Every push of main is refused at the boundary, so no fix from RUN-01M9BZ3M reaches origin and CI, and v6.6.1 cannot be cut.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
