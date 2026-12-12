# BG1934: The `found is not None` guard in `_resolve_config_tokens` is unpinned, and `reference-config.md` never names `coverage.e2e` as a dotted key

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_init.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1908 review. `init._resolve_config_tokens` skips a coverage figure that is `None`, so `coverage: {unit: null}` leaves the token visible; if the guard were dropped the text would read `None%`. No test sets a null figure. `reference-config.md` lists the coverage table by short name (`unit`, `integration`, `e2e`) and never writes `coverage.e2e`, while `init` reads the section whole.

## Steps to Reproduce

1. Remove the `found is not None` condition: no test fails. 2. Search `reference-config.md` for `coverage.e2e`: no match.

## Proposed Fix

Add a null-figure test and name the dotted keys in the coverage table.

## Acceptance Criteria

- [ ] **AC1** A coverage figure set to null leaves its token unresolved, pinned by a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::ConfigTokenNullTests::test_a_null_figure_is_left_unfilled
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** `reference-config.md` names each coverage key in dotted form
  - **Verify:** manual read the Coverage Targets table in reference-config.md and confirm each key is written as `coverage.<name>`

## Impact

A null target could seed `None%` into a TSD unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
