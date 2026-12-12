# BG1931: `_epic_cell_is_derivable` and `_spell_epic_deps` docstrings over-claim, and the lossy cases have no tests

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1895 review. The `_epic_cell_is_derivable` docstring says a same-dependency-set rewrite loses nothing, yet `_same_dep_set` also accepts punctuation-only marks such as `~~EP0001~~` or `(?)` and collapses duplicates, which are lost on rewrite and have no test. The `_spell_epic_deps` sentence "A sequential id is never dashed" is ambiguous about a non-ULID key with a letter prefix.

## Steps to Reproduce

1. Hold an epic's Deps cell as `~~EP0001~~, EP0002` and run `reconcile apply`. 2. The struck-through mark is rewritten away, contrary to the docstring.

## Proposed Fix

State exactly what is lost (or stop treating those forms as the same set), reword the sequential-id sentence, and pin the punctuation-only and duplicate cases.

## Acceptance Criteria

- [ ] **AC1** Punctuation-only marks and duplicates in a Deps cell are either preserved or named as lost in the docstring, with a test for each
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsCellTests::test_marks_and_duplicates_are_handled_as_documented
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** The `_spell_epic_deps` docstring says unambiguously which ids are dashed
  - **Verify:** manual read the `_spell_epic_deps` docstring and confirm which ids are dashed is unambiguous

## Impact

A human note in a Deps cell can be rewritten away while the code comment says nothing is lost.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
