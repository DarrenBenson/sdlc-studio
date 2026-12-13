# BG1937: The close review anchor's "earliest of three stamps" is unpinned once a prose commit exists

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1850 review. `sprint.close_review_currency` dates the review anchor from the earliest of its last commit time, the time of its last prose commit and its working-tree mtime. The test added with BG1850 covers the case where the prose commit is earliest, so a mutant that dates from the prose commit alone survives.

## Steps to Reproduce

1. Change the dating to use the prose commit only. 2. The BG1850 tests stay green.

## Proposed Fix

Add cases where the last commit and the mtime are each the earliest.

## Acceptance Criteria

- [ ] **AC1** A test where the working-tree mtime is the earliest stamp and one where the last commit is the earliest each fail under a prose-only dating mutant
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReviewAnchorDatingTests::test_each_of_the_three_stamps_can_be_the_earliest
  - **Verified:** yes (2026-12-13)

## Impact

A staleness check can quietly hide an artefact changed after the review.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
