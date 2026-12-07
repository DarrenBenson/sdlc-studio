# BG1818: reconcile never checks an epic-index row written with a ULID id, so the Stories cell stays 0 and detect reports no drift

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py, changelog.d/BG1818.md
> **Evidence:** reconcile.py `_EPIC_ROW_RE`; read-only run of HEAD's reconcile detect and `sdlc_md.epic_story_count` against a consuming project on ULID ids, 2026-12-06
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T11:21:54Z

## Summary

reconcile.py `_EPIC_ROW_RE` is `^\|\s*\[?(EP\d{3,4})`, which matches only sequential ids. In a project on ULID ids (`EP-01M3HRTQ`) no epic row matches, so `_epic_index_cells` derives nothing, detect reports 0 drift and apply never writes the cells. `sdlc_md.epic_story_census` counts those epics correctly, keyed on the normalised id.

## Steps to Reproduce

In a consuming project with ULID epic ids, run `reconcile.py detect`: drift 0, while the epic index's Stories cells read 0. `sdlc_md.epic_story_count(root, 'EP-01M3HRTQ')` returns 8 for the first such row.

## Proposed Fix

Match the row's id with the shared id pattern in `lib/sdlc_md.py`, which accepts both forms, and normalise it before deriving the cells. `sdlc_md.cited_id_re(('EP',))` reads both eras and the dashless v3 form, narrowed to the one prefix. `_EPIC_ROW_RE` has two readers, `_epic_index_cells` (detect) and `apply_epic_index_derivable` (the write), and both must take the new pattern.

## Acceptance Criteria

- [ ] **AC1** Given an epic index whose rows carry ULID ids and a Stories cell below the census count (a stale 0), when `reconcile.py detect` runs, then it reports the cell as `epic-index-derivable` drift and `apply` writes the census count
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests::test_ac1_detect_reports_and_apply_fills_a_ulid_row_stories_cell
  - **Verified:** yes (2026-12-07)
- [ ] **AC2** Given the same index with sequential ids, when detect runs, then its result is unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests::test_ac2_control_a_sequential_row_derives_as_before
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
| 2026-12-06 | design pass | Groomed: Verify lines for AC1-AC2; AC2 is the control and passes at HEAD. AC1 tightened from 'disagrees with the census' to a cell below it, since a cell above the census is held for a human by design (`_epic_cell_is_derivable`), not drift. Affects: test_reconcile.py dropped, so BG1818, BG1819 and BG1820 no longer share a test module (they still share reconcile.py); changelog.d/BG1818.md added. Points kept at 2. Confirmed at HEAD: `_EPIC_ROW_RE` does not match `[EP-01M3HRTQ]`, `_epic_index_cells` returns nothing while the census counts 1; the sequential twin returns the Stories cell 0 -> 1 as derivable. |
