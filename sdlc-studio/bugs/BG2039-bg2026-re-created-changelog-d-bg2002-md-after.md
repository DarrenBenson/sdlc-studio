# BG2039: BG2026 re-created changelog.d/BG2002.md after v6.6.3 consumed it, so the release-notes test reports a pending fragment

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** changelog.d/BG2002.md, changelog.d/BG2026.md
> **Origin:** regression (BG2026)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T04:07:23Z

## Summary

BG2026 (RUN-01M9Y2N9) rewrote changelog.d/BG2002.md, but that fragment was consumed by the v6.6.3 cut (77a10a3b6), so the commit re-created it as a pending fragment of a shipped bug. `tools/tests/test_lean_release_notes.py`::FrozenNotesTests::`test_filing_a_finding_reddens_no_test` now fails on main with 'changelog.d/BG2002.md is still pending'. BG2026's own AC2 asked for the fragment edit, so the grooming was wrong too.

## Reach

- changelog.d fragments of bugs already shipped
- BG2026's paperwork

## Steps to Reproduce

Run pytest tools/tests/test_lean_release_notes.py on main after 58c3a8931

## Proposed Fix

Delete changelog.d/BG2002.md and carry its corrected PATH wording in changelog.d/BG2026.md, the fragment of the bug that changed it

## Acceptance Criteria

- [ ] **AC1 (invariant)** No commit re-creates a changelog fragment for a unit an earlier release already consumed
  - **Verify:** pytest tools/tests/test_lean_release_notes.py
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The release-notes test passes on main: no fragment of a shipped unit is pending
  - **Verify:** pytest tools/tests/test_lean_release_notes.py
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
