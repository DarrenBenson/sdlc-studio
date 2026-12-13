# BG1944: The close dry-run's validate detail says "outside the diff and the scope" on a clean tree

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1851 round-2 review. `gate.py` (the `validate_scope` wrapper) labels the scope "the diff and the scope the caller named", and the detail line prints "N outside the diff and the scope the caller named" even on a clean tree with an empty diff, where the sentence reads as though a diff exists.

## Steps to Reproduce

1. On a clean tree run `sprint.py close --dry-run`. 2. Read the validate line.

## Proposed Fix

Word the detail for an empty diff as the scope the caller named only.

## Acceptance Criteria

- [ ] **AC1** On a clean tree the validate detail names the caller's scope without mentioning a diff
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ValidateScopeLabelTests::test_a_clean_tree_names_only_the_callers_scope
  - **Verified:** yes (2026-12-13)

## Impact

Misleading text in a preview an operator relies on.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
