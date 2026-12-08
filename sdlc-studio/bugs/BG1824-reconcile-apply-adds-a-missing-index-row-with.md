# BG1824: reconcile apply adds a missing index row with its title and epic cells left as --

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1824.md, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:04:21Z

## Summary

`_insert_missing_data_rows` calls `sdlc_md.row_from_header(hdr[1], link, title, fstatus, {})` (reconcile.py:3204-3205) with an empty field dict, and `row_from_header` (`lib/sdlc_md.py`:1141-1170) maps only the title aliases title/description/feature/name/sprint. So a test-spec row reads `-- | -- | -- | -- | Draft`: the Spec column misses the title, Epic misses the file's own Epic field, and Cases/Automated have no derivation. Its 'recomputed summary counts' line refers to the summary tables, not these cells. Reported by a consumer (GitHub Copilot, a fresh `init.py run` project, `/sdlc-studio test-spec`), reproduced 2026-12-07 at main b4b339a2d in a throwaway project through the shipped CLIs, with a schema-v2 control.

## Steps to Reproduce

In a project whose test-specs index has an ID column, create a test spec with a title and `Epic:` field, then run `reconcile.py apply`; the added row's Spec and Epic cells are `--`.

## Proposed Fix

Pass the file's own fields (title, epic) into `row_from_header` and add `spec` as a title alias; leave cells with no derivation as -- and say so in apply's output.

## Acceptance Criteria

- [ ] **AC1** Given a test-spec file with an Epic field and a title, when reconcile.py apply adds its missing index row, then the Spec cell holds the title and the Epic cell holds the file's epic id, not --
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MissingRowCellsTests::test_missing_test_spec_row_carries_title_and_epic
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
