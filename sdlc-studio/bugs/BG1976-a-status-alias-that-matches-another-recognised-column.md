# BG1976: A status alias that matches another recognised column name fills that column with the wrong value and drops the status

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/lib/conventions.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, changelog.d/BG1976.md, .claude/skills/sdlc-studio/scripts/tests/test_conventions.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:30Z

## Summary

`sdlc_md.row_from_header` (`.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py` ~1176) tests a header cell against `TITLE_COLUMN_ALIASES` before the status alias, so a project whose `conventions.status_column` alias is `name` (a title alias) gets the title written into its status column and no status at all: `row_from_header(['ID','Title','Name'], ..., 'Open', {}, status_aliases=('name',))` returns `| [X](x) | T | T |` on current main. The reverse order bites the other recognised columns: an alias of `date`, `priority`, `type`, `severity` and so on takes the status branch first, so that field's own value is lost. `find_data_header` and `title_column` read the same names with no tie-break either (BG1957 review). The same review noted three `status_aliases=` arguments pinned only by an AST presence scan: probing current main, `reconcile.py` ~3621 is equivalent (the epic view's header is fixed and has `Status`), and `reconcile.py` ~935 and `artifact.py` ~1160 pass `--` as the status, so their value changes a row only for an alias that collides with a recognised column, which is this defect.

## Steps to Reproduce

1. `cd .claude/skills/sdlc-studio/scripts/lib && python3 -c "import sdlc_md; print(sdlc_md.row_from_header(['ID','Title','Name'],'[X](x)','T','Open',{},status_aliases=('name',)))"`.
2. Output is `| [X](x) | T | T |`: the status column holds the title.

## Proposed Fix

Decide the precedence once: refuse (in conventions, with a clear message) a status alias that equals a recognised column name, or give the alias column the status and exclude it from the title and field lookups. Apply the same rule in `title_column` and `find_data_header`. Pin the reconcile ~935 and artifact ~1160 argument values with a colliding-alias case if the refusal route is not taken.

## Acceptance Criteria

- [ ] **AC1** Given an index header `ID | Title | Name` and the status alias `name`, when a row is built or the project's conventions are loaded, then either the Name cell holds the status and the Title cell the title, or the alias is refused with a message naming the clash; the status is never silently dropped
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_an_alias_naming_a_title_column_keeps_the_status
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given a status alias equal to `date`, `priority`, `type` or `severity`, when a row is built by each create and reconcile path, then the rule from AC1 applies identically, and a mutant passing `status_aliases=()` at reconcile.py ~935 or artifact.py ~1160 fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_an_alias_naming_another_recognised_column_is_handled_by_one_rule
  - **Verified:** yes (2026-12-16)

## Impact

A project with a plausible alias (`Name`, `State` is fine) gets index rows with no status, which reconcile then reads as drift or as the wrong status. Low: needs an unusual alias, but the failure is silent.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
