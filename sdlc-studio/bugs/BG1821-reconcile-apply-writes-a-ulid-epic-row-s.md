# BG1821: reconcile apply writes a ULID epic row's Deps cell in the normalised key spelling (EP01JQK3G1), not the id the project uses (EP-01JQK3G1)

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py, changelog.d/BG1821.md
> **Evidence:** BG1818 qa review round 1, sdlc-studio/reviews/verdicts/BG1818/69d90499d9ea-6bc9d87e.txt, [pre-existing] finding; reconcile.py Deps derivation via `norm_id`
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T03:28:23Z

## Summary

With BG1818's fix, reconcile matches epic-index rows that carry ULID ids, so `reconcile.py apply` now derives their Deps cell too. The derivation returns the `norm_id` key rather than the id as the project spells it: it fills a ULID row's `--` Deps placeholder with `EP01JQK3G1` instead of `EP-01JQK3G1`, and holds a correctly spelled `EP-01JQK3G1` cell with the 'census cannot corroborate it' warning on every apply. The cause predates BG1818, but no ULID row was matched before it, so v6.6.1 would be the first release to write the wrong spelling into a ULID project's epic index. Found by BG1818's qa review (verdict 69d90499d9ea-6bc9d87e), confirmed on a fixture at HEAD.

## Steps to Reproduce

In a fixture project on ULID ids whose epic EP-01JQK3F8 depends on EP-01JQK3G1 and whose epic-index row has `--` in its Deps cell, run `reconcile.py apply` at 7847d94ed: the cell becomes `EP01JQK3G1`. Write `EP-01JQK3G1` by hand and run apply again: it warns that the census cannot corroborate the cell.

## Proposed Fix

Map each derived dependency key back to the id as written in the epic's own file (the display spelling) before writing or comparing the Deps cell, so a ULID id keeps its dash and a sequential id is unchanged.

## Acceptance Criteria

- [ ] **AC1** Given a ULID epic index whose row for EP-01JQK3F8 has `--` in its Deps cell and whose epic depends on EP-01JQK3G1, when `reconcile.py apply` runs, then the cell reads `EP-01JQK3G1`, the id as the project spells it. Fails on: 7847d94ed, which writes `EP01JQK3G1`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicDepsSpellingTests::test_ac1_apply_writes_the_ulid_dependency_as_the_project_spells_it
  - **Verified:** yes (2026-12-08)
- [ ] **AC2** Given the same row with `EP-01JQK3G1` already in its Deps cell, when `reconcile.py detect` and `apply` run, then they report no drift and no 'cannot corroborate' warning for it, and the same check over a sequential-id index derives its Deps cells exactly as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicDepsSpellingTests::test_ac2_a_correct_ulid_deps_cell_is_held_and_sequential_ids_are_unchanged
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
| 2026-12-07 | orchestrator | Groomed at filing: two criteria with Verify lines; test_reconcile.py dropped from Affects (the tests sit beside BG1818's in test_epic_index_derivation.py); added to RUN-01M96Y8T's bug lane after BG1820, since BG1818 first exposes the defect to ULID projects in v6.6.1 |
