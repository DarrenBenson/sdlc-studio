# BG1926: The handoff index carries a stale `Last Updated` stamp and `reconcile` does not judge it

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, sdlc-studio/handoffs/_index.md, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1881 review as a pre-existing gap. `sdlc-studio/handoffs/_index.md` reads `Last Updated: 2026-07-13` although its rows are dated up to 2026-10-01, because `reconcile._META_STAMPED` lists report, retro and review but not handoff. The `meta_index_drift` docstring also names only retros and reviews.

## Steps to Reproduce

1. Run `reconcile detect`: no drift is reported for the handoff index. 2. Read its header against its rows.

## Proposed Fix

Add `handoff` to `_META_STAMPED`, restamp the index from its rows, update the docstring and pin both.

## Acceptance Criteria

- [ ] **AC1** `reconcile` reports a stale-index-stamp for the handoff index when its stamp is older than its newest row, and `apply` restamps it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::HandoffIndexStampTests::test_a_stale_handoff_stamp_is_drift_and_apply_restamps_it
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** `sdlc-studio/handoffs/_index.md` carries the stamp its rows derive, and the `meta_index_drift` docstring names every index it judges
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::HandoffIndexStampTests::test_the_committed_handoff_index_is_current
  - **Verified:** yes (2026-12-12)

## Impact

A stale stamp on a derived index goes unnoticed, against the rule that indexes are derived.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
