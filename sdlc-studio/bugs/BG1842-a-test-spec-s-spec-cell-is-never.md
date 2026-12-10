# BG1842: A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/BG1842.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:35Z

## Summary

The test-spec index names its title column `Spec`. `reconcile.project_fields` matches a column to a file field by the lower-cased column name, and the file field is `title`, so the Spec column never matches and `fields` reports `0 drift` however the heading changes. `reconcile.retitle_index_row` finds the cell with `cols = {n: lowered.index(n) for n in ("id", "title") ...}` (reconcile.py ~4052), so `artifact.py retitle` rewrites the file, the slug and the link but leaves the Spec cell at the old title. The row-building code already knows `spec` is a title alias (`sdlc_md.row_from_header`, `lib/sdlc_md.py`:1170: title, description, feature, name, sprint, spec), so a freshly added row is right and every later change is lost. Reproduced on current main in a throwaway v2 project: after editing the H1 to `Brand new title`, `reconcile.py fields --type test-spec --apply` printed `fields: 0 drift (applied)`; after `artifact.py retitle --id TS0001 --title "Retitled via tool"` the row still read `Old spec title`.

## Steps to Reproduce

1. `artifact.py --root . new --type test-spec --title "Old spec title"`.
2. Edit the file's H1 title, then run `reconcile.py --root . fields --type test-spec --apply`: `0 drift`.
3. Run `artifact.py --root . retitle --id TS0001 --title "Retitled via tool"`: the file, slug and link change, the Spec cell does not.

## Proposed Fix

Give the title-bearing column aliases one definition (the tuple `row_from_header` already uses) and have `project_fields` and `retitle_index_row` map any of those columns to the file's title. Test both with a test-spec row, and a story row as the control.

## Acceptance Criteria

- [ ] **AC1** Given a test-spec whose heading title differs from its index row's Spec cell, when reconcile.py fields --apply runs, then the Spec cell holds the heading title
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SpecColumnResyncTests::test_fields_updates_the_spec_cell
  - **Verified:** yes (2026-12-10)
- [ ] **AC2** Given a test-spec index row, when artifact.py retitle renames the test-spec, then the row's Spec cell holds the new title
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SpecColumnResyncTests::test_retitle_updates_the_spec_cell
  - **Verified:** yes (2026-12-10)

## Impact

The test-spec index drifts from its files for every rename and detect cannot see it; a reader scanning the index sees stale spec names. Low: the link and id are right and the file is authoritative.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
