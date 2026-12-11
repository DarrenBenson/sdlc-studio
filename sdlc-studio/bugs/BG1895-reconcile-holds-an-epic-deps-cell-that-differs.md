# BG1895: reconcile holds an epic Deps cell that differs from the derived value only in spelling, so a cell an older apply wrote dashless warns every run with no repair

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, changelog.d/BG1840.md, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1840 review (RUN-01M9G9F2), pre-existing and gap
> **Distinct-from:** BG1821, BG1840

## Summary

`reconcile.py` `_epic_cell_is_derivable` (~1564) holds any non-numeric cell that differs from the derived value for a human. BG1840 made the derivation write a fileless v3 dependency with its dash (`EP-01ZZZZZZ`), but a cell an earlier apply already filled as `EP01ZZZZZZ` differs only in spelling, so it is held and warned about on every run and `apply` never repairs it (the BG1821 case too). The BG1840 changelog omits that warning, the `_spell_epic_deps` and `_spell_dep_key` docstrings say each key returns to its file's spelling, which is false for a dashless stem, and two mutants survive.

## Steps to Reproduce

1. Give an epic row a Deps cell `EP01ZZZZZZ` for a dependency with no file.
2. `reconcile.py apply`: the cell is held with a warning, and again on the next run.

## Proposed Fix

Treat a Deps cell whose ids normalise (`norm_id`) to the derived set as derivable and rewrite its spelling; correct the docstrings and the changelog; pin the spelling-only case and the two mutants.

## Acceptance Criteria

- [ ] **AC1** Given a Deps cell equal to the derived value up to id spelling, when reconcile apply runs, then the cell is rewritten in the derived spelling and no warning is printed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_a_spelling_only_difference_is_rewritten
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a Deps cell naming a different dependency set, then it is still held
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_a_different_dependency_set_is_held
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** The two surviving `_spell_dep_key` mutants are killed and its docstring and `_spell_epic_deps`'s no longer say every key returns to its file's spelling
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_spell_dep_key_mutants_are_killed
  - **Verified:** yes (2026-12-11)

## Impact

A correct dependency warns forever on projects an older release touched, training the operator to ignore the warning.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
