# BG2042: Filing a finding turns the tools suite red after BG2026's PRD refresh test, so `test_lean_release_notes` fails

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** tools/tests/test_lean_prd_refresh.py, tools/tests/test_lean_release_notes.py
> **Origin:** regression (BG2026)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T07:28:31Z

## Summary

Since BG2026 (58c3a8931) `tools/tests/test_lean_release_notes.py`::FrozenNotesTests::`test_filing_a_finding_reddens_no_test` fails: filing a bug in a copy of the repository turns the tools suite red, with 'no commit added `## [6.6.2]` to CHANGELOG.md in this history' among the failures. BG2039 removed the re-created BG2002 fragment but the test is still red, so a second cause in BG2026's change remains.

## Reach

- `tools/tests/test_lean_prd_refresh.py` (BG2026's new test)
- `tools/tests/test_lean_release_notes.py` FrozenNotesTests

## Steps to Reproduce

pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test on main

## Proposed Fix

Find which test in the copied tools suite BG2026 made depend on git history or on the corpus, and make it hold in the test's copy

## Acceptance Criteria

- [ ] **AC1 (invariant)** Filing a finding never turns a frozen-notes or PRD test red
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The named test passes on main
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
