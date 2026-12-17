# BG2061: BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** changelog.d/BG1927.md, changelog.d/BG1971.md, tools/tests/test_lean_release_notes.py, changelog.d/BG2061.md, sdlc-studio/bugs/BG1971-the-carve-out-s-code-reader-still-over.md, sdlc-studio/bugs/BG2048-bg1971-did-not-converge-in-review-round-2.md
> **Origin:** regression (BG1971)
> **Evidence:** RUN-01M9Y2N9, BG2039 QA verdict 33fa9a398ed9
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:35:30Z

## Summary

749819f93 (BG1971) re-created changelog.d/BG1927.md after the v6.6.2 cut (aa52af685) consumed it, and BG1927's entry already sits in CHANGELOG.md's 6.6.2 section, so the next cut would fold it a second time. `test_lean_release_notes.py` stays green because each cut test guards only the units in its own hand-written fold map, so BG2039's invariant (no commit re-creates a consumed fragment) holds only for listed units. BG1971 and BG2048 both name changelog.d/BG1927.md in Affects, repeating the grooming error BG2039 describes (LC-033). Raised by BG2039's QA review.

## Reach

- changelog.d
- `tools/tests/test_lean_release_notes.py`

## Steps to Reproduce

`git log --format=%h -- changelog.d/BG1927.md` shows aa52af685 deleting it and 749819f93 re-creating it; `pytest tools/tests/test_lean_release_notes.py` passes.

## Proposed Fix

Move BG1927.md's text to a BG1971 fragment, take BG1927.md out of BG1971's and BG2048's Affects, and add a general test: no pending fragment's stem was deleted by a release cut commit or appears in a released section of CHANGELOG.md.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No pending changelog fragment names a unit a released CHANGELOG section already carries.
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: 749819f93 (BG1971) re-created changelog.d/BG1927.md after the v6.6.2 cut (aa52af685) consumed it, and BG1927's entry already sits in CHANGELOG.md's 6.6.2...
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: `git log --format=%h -- changelog.d/BG1927.md` shows aa52af685 deleting it and 749819f93 re-creating it; `pytest tools/tests/test_lean_release_notes.py` passes.
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Move BG1927.md's text to a BG1971 fragment, take BG1927.md out of BG1971's and BG2048's Affects, and add a general test: no pending fragment's stem was deleted...
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
