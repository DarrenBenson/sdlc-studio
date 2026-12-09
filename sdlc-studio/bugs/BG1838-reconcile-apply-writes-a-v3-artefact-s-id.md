# BG1838: reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1838.md
> **Distinct-from:** BG1823, BG1824
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:21Z

## Summary

`reconcile._TITLE_RE` (reconcile.py:3838) is `^#\s+[A-Za-z]+-?\d+:\s*(.+?)\s*$`. A ULID heading such as `# BG-01M9B8RN: Probe title here` fails it: after `BG-01` the next character is `J`/`M`, not `:`. `_file_field_values` then returns `title: None`, so `_insert_missing_data_rows` falls back to the id (`title = fv["title"] or disp`, reconcile.py:3252) and `project_fields` skips the cell (`fv.get(field) is not None` is false), so `reconcile fields` reports 0 drift and the cell stays wrong for ever. Reproduced on current main: delete a v3 bug's index row, run `reconcile.py apply`; the row comes back as `| [BG-01M9B8RN](...) | BG-01M9B8RN | Medium | ...`, and `reconcile.py fields` then says `fields: 0 drift`. The same blind spot also stops every ULID artefact's title from ever being synced from its heading.

## Steps to Reproduce

1. In a schema v3 project run `artifact.py new --type bug --title "Probe title here" ...`.
2. Delete its row from sdlc-studio/bugs/_index.md.
3. Run `reconcile.py apply`: the restored row's Title cell is the id.
4. Run `reconcile.py fields`: `0 drift`. Retitle the file by hand and run it again: still `0 drift`, because no title is read from a ULID heading.

## Proposed Fix

Read the heading title with the id-aware reader the rest of the module already uses (`_h1_title`, which strips the artefact's own `<id>:` prefix in either scheme) or widen `_TITLE_RE` to accept `ID_SEARCH_RE`'s ULID spelling, so `_file_field_values` returns the title for both id schemes. Pin it with a v3 added-row test and a v3 `project_fields` drift test.

## Acceptance Criteria

- [ ] **AC1** Given a schema v3 artefact whose index row is missing, when reconcile.py apply adds the row, then its Title cell holds the artefact's heading title, not its id
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::UlidTitleCellTests::test_added_v3_row_carries_the_title_and_fields_repairs_a_stale_one
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** Given a schema v3 artefact whose heading title differs from its index row's Title cell, when reconcile.py fields runs, then it reports the drift and --apply writes the heading title
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::UlidTitleCellTests::test_added_v3_row_carries_the_title_and_fields_repairs_a_stale_one
  - **Verified:** yes (2026-12-09)

## Impact

Every v3 project that lets reconcile re-add an index row (a lost row, a merge conflict, an interrupted write) gets a row whose Title column holds an id, and the index title of a v3 artefact retitled by hand can no longer be synced from its file. The index looks populated, so the defect is easy to miss. Medium because v3 is the default schema and the derived-index lane reports it as clean.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
