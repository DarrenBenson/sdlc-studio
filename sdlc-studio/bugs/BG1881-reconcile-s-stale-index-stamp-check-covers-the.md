# BG1881: reconcile's stale-index-stamp check covers the report index only, though the retro and review indexes carry dated rows too

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG0946 review (RUN-01M9G9F2), pre-existing and gap
> **Distinct-from:** BG0946

## Summary

`reconcile.py` `_META_STAMPED = ("report",)` (reconcile.py ~838) limits the `stale-index-stamp` drift and its `apply` restamp (~941) to `reports/_index.md`. Its comment says the report index is the one meta index with a date column and that the retro and review indexes keep the row-presence check alone, but both carry a `Date` column: on main `retros/_index.md` claims Last Updated 2026-06-27 with 33 rows dated 2026-11 or later, and `reviews/_index.md` claims 2026-07-10. A mutant adding `retro` and `review` to the tuple survives the suite.

## Steps to Reproduce

1. `grep -n 'Last Updated' sdlc-studio/retros/_index.md sdlc-studio/reviews/_index.md`.
2. Compare with the newest Date cell in each: both stamps are months behind.
3. `reconcile.py detect` reports no `stale-index-stamp` for either.

## Proposed Fix

Add `retro` and `review` to `_META_STAMPED` (or derive the set from which meta indexes carry a date column), correct the comment, and pin each with a test.

## Acceptance Criteria

- [ ] **AC1** Given a retro index whose Last Updated predates its newest row date, when reconcile detect runs, then it reports a stale-index-stamp item for the retro index, and apply restamps it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MetaIndexStampTests::test_a_stale_retro_index_stamp_is_reported_and_restamped
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** The same holds for the review index
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MetaIndexStampTests::test_a_stale_review_index_stamp_is_reported_and_restamped
  - **Verified:** yes (2026-12-11)

## Impact

Two indexes misstate when they were last touched and nothing reports it, so a reader trusting the stamp misjudges how current the retro and review records are.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
