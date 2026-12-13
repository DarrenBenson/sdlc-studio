# BG1942: The owes, abandoned and unreached print sites in `_seal_units` are unpinned and the BG1852 fragment names only three lines

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1852 review. `sprint._seal_units` prints the unit in its file's spelling (`named(unit)`) in the progress, carried and stopped lines, but the `owes`, `ruled out`, and unreached lines are not asserted for a v3 id, so reverting `named` there survives. `changelog.d/BG1852.md` names only progress, carried and stopped.

## Steps to Reproduce

1. Replace `named(unit)` with the bare key in the `sign STOPPED` line: no test fails.

## Proposed Fix

Pin each print site with a v3 unit and widen the fragment.

## Acceptance Criteria

- [ ] **AC1** The owes, ruled-out and unreached lines of the seal print a v3 unit by its file id, each with a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SealUnitsV3SpellingTests::test_every_seal_line_names_the_file_id
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** The BG1852 changelog fragment names every line fixed
  - **Verify:** manual read changelog.d/BG1852.md and confirm it names every line it fixes

## Impact

A v3 project could see dashless keys again in the lines an operator reads when a sign stops.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
