# BG1923: `evidence_pack._unreadable_place` has unpinned branches and a docstring that omits the forms it names

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1879 review. `evidence_pack._unreadable_place` narrows a fingerprint failure to a section, a row or a field by re-running the figure walk. Its non-list `rows` branch, a keyless mapping section, and a keyless section with rows (blamed on the row, not the section) have no test, and the docstring lists `section KEY` and `rows[N]` but not `section #N` or the `rows`/`unit_rows` field forms.

## Steps to Reproduce

1. Build a report whose section is keyless, has a non-list `rows`, or has a bad row. 2. Call `_unreadable_place`: no test pins what it returns.

## Proposed Fix

Add a test per branch asserting the returned place and complete the docstring.

## Acceptance Criteria

- [ ] **AC1** Each branch of `_unreadable_place` (non-list rows, keyless mapping, keyless section with rows) has a test asserting the place returned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::UnreadablePlaceTests::test_each_branch_names_its_place
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** The docstring names every form the function returns
  - **Verify:** manual read the `_unreadable_place` docstring and confirm it lists every form it returns

## Impact

A mutant in the place-finder survives, so the message that tells an operator where a signed report is unreadable can be wrong unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
