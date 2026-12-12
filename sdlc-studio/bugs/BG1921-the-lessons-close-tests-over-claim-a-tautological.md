# BG1921: The lessons close tests over-claim: a tautological assertion, a changelog that overstates the nested-item fix, and a markdownlint test that ignores `MARKDOWNLINT_BIN`

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, changelog.d/BG1890.md, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1890 review. `test_lessons_close_ordered_item.py::test_after_a_nested_item_the_bullet_is_top_level` asserts `STATUS.startswith("- ")`, a constant, so it proves nothing. `changelog.d/BG1890.md` says a trailing nested item no longer carries the bullet into its list, but AC2 pins behaviour the base already had. `test_a_star_log_passes_the_real_markdownlint` looks for `node_modules/.bin/markdownlint` or PATH and ignores `MARKDOWNLINT_BIN`, so it skips in a worktree that has neither, where other tests honour the variable.

## Steps to Reproduce

1. Read the three places. 2. Run the markdownlint test in a worktree with `MARKDOWNLINT_BIN` set: it skips.

## Proposed Fix

Assert the real bullet in the nested-item test, reword the changelog to what the tests pin, and resolve the linter as the sibling tests do (`MARKDOWNLINT_BIN`, then PATH, then `node_modules`).

## Acceptance Criteria

- [ ] **AC1** The nested-item test asserts the bullet it produces, not a constant
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::NestedItemCloseTests::test_the_bullet_asserted_is_the_one_written
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** The real-markdownlint test finds the linter through `MARKDOWNLINT_BIN` first, as the sibling tests do
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::RealMarkdownlintTests::test_the_linter_is_found_through_markdownlint_bin
  - **Verified:** yes (2026-12-12)
- [ ] **AC3** The changelog fragment states only what a test pins
  - **Verify:** manual read changelog.d/BG1890.md and confirm each claim has a test that fails without the fix

## Impact

The tests give false assurance and the real-linter check silently skips in worktrees.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
