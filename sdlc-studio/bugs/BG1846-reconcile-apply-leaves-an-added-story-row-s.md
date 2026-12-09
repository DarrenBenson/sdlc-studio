# BG1846: reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1846.md
> **Distinct-from:** BG1843, BG1824
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T00:41:35Z

## Summary

When reconcile apply adds a story row to the index (the BG1824 path, reconcile.py around line 3257), it fills the row's Epic cell from the story's Epic field with `sdlc_md.EPIC_ID_SEARCH_RE`, which has no normalised v3 branch and is case-sensitive for the v3 suffix. A field holding the dashless form `artifact.py new --epic` accepts (EP01KXRCYN8A), or a lowercase spelling (ep-01kxrcyn8a), therefore gives no Epic cell, while the epic's own story census counts the story. BG1843's QA review found it (pre-existing) and BG1843 fixed the same reading in the Stories by Epic view with an EP-only `LINK_ID_SEARCH_RE` read in upper case.

## Steps to Reproduce

1. In a schema v3 project create an epic and a story whose Epic field is the dashless id, e.g. EP01KXRCYN8A.
2. Run `reconcile.py apply`.
3. The story's added index row has an empty Epic cell.

## Proposed Fix

Read the field as BG1843's `_EPIC_FIELD_ID_RE` does (`LINK_ID_SEARCH_RE` narrowed to EP, over the upper-cased field) and write the epic's display id in the cell.

## Acceptance Criteria

- [ ] **AC1** An added story row's Epic cell names the epic for a dashless or lowercase v3 Epic field, as the Stories by Epic view groups it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::AddedStoryRowEpicCellTests::test_a_dashless_or_lowercase_v3_epic_field_fills_the_epic_cell
  - **Verified:** yes (2026-12-09)

## Impact

The story index's Epic column is blank for stories linked by a valid non-canonical spelling, so filters and counts by epic disagree with the epic file.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
