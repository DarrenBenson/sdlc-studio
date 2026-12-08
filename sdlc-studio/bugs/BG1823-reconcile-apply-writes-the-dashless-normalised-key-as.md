# BG1823: reconcile apply writes the dashless normalised key as a ULID row's displayed id, for every type but cr and rfc

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1823.md
> **Distinct-from:** BG1821
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:02:47Z

## Summary

`_insert_missing_data_rows` sets `shown = _display_id(type_, norm) if dashed else norm` (reconcile.py:3203); `_display_id` (:3090-3097) restores the dash only for cr and rfc, so a v3 project's added row reads `[TS01M98450](TS-01M98450-ts-one.md)`: the link resolves, the displayed id is not the artefact's id. The census display id is in scope and unused. Related to BG1821 (the epic Deps cell, the same dashless-key class) but a different writer. Reported by a consumer (GitHub Copilot, a fresh `init.py run` project, `/sdlc-studio test-spec`), reproduced 2026-12-07 at main b4b339a2d in a throwaway project through the shipped CLIs, with a schema-v2 control.

## Steps to Reproduce

In a v3 project holding TS-01M98450-ts-one.md and an index table with an ID column but no row for it, run `reconcile.py apply`; the row it adds shows `TS01M98450`. A v2 project's TS0001 row is correct.

## Proposed Fix

Write the census display id (the artefact's own spelling) for a v3 id; consider folding BG1821's Deps-cell spelling into the same helper.

## Acceptance Criteria

- [ ] **AC1** Given a schema v3 project holding a test-spec file and a bug file with ULID ids and no index rows for them, when reconcile.py apply adds the missing rows, then each id cell shows the id with its dash, as the file spells it, and a sequential-id project's added cells are unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MissingRowUlidDisplayIdTests::test_ulid_missing_row_keeps_the_dash_for_every_type
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
