# BG1988: Four 6.6.2 commits changed TSD prose with no revision row

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/tsd.md
> **Evidence:** RV0031 TSD-5
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:52Z

## Summary

BG1874 and BG1878 (module conventions and census order, tsd.md:612-645), BG1955 (the `test-selection: reaches` header, :859-872) and BG1961 (wording) changed sdlc-studio/tsd.md in the 6.6.2 delta. The revision table (:914-918) gains only the US1439 cut row.

## Steps to Reproduce

1. `git log --oneline 9af93535b..aa52af685 -- sdlc-studio/tsd.md` lists the four commits.
2. Read the revision table at tsd.md:914-918: none of BG1874, BG1878, BG1955 or BG1961 appears.

## Proposed Fix

Add one revision row naming the four changes at the next TSD touch, as BG1848's row did for earlier unrecorded changes.

## Acceptance Criteria

- [ ] **AC1** Given the TSD revision table, when read, then a row records the BG1874, BG1878, BG1955 and BG1961 changes
  - **Verify:** manual read the revision table of sdlc-studio/tsd.md: BG1874, BG1878, BG1955 and BG1961 are named

## Impact

The TSD's history does not say when its conventions passage and selection header changed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
