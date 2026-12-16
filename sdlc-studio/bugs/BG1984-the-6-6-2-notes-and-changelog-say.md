# BG1984: The 6.6.2 notes and CHANGELOG say the meter finds the live transcript wherever the harness filed it, which is broader than the search

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** docs/release-notes-v6.6.2.md, CHANGELOG.md
> **Evidence:** RV0031 PRD-3
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:39Z

## Summary

docs/release-notes-v6.6.2.md:37 and CHANGELOG.md:81 say the token meter reads the live session's transcript "wherever the harness filed it". The BG1904 fix (9451a29ad) searches the repository's own folder, plus another folder of the store only when its records work under the repository's root, and `SDLC_STUDIO_TRANSCRIPTS` still wins. A session filed elsewhere is not found. The notes' upgrade section gives the right remedy, so no user is left stuck.

## Steps to Reproduce

1. Read docs/release-notes-v6.6.2.md:36-39 and CHANGELOG.md:81.
2. Read the transcript search BG1904 added to the meter: it scans the repository's folder and only those other folders whose records work under the repository root.

## Proposed Fix

Reword both lines to "in the repository's folder or any folder of the store whose session works under the repository".

## Acceptance Criteria

- [ ] **AC1** Given the 6.6.2 notes and the CHANGELOG's BG1904 line, when read, then each bounds the search to the repository's folder and folders whose session works under the repository
  - **Verify:** manual read docs/release-notes-v6.6.2.md and the BG1904 line in CHANGELOG.md: neither says wherever the harness filed it

## Impact

The shipped wording promises a wider search than the code does.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
