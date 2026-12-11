# BG1911: `test_stamp_harness_branches.py` binds another module's test class, so main is red on the double-run check

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py
> **Severity:** High
> **Points:** 1

## Summary

BG1902 added `test_stamp_harness_branches.py`, which does `from test_sprint_report import UnpricedUnitIsAGapTests` to reuse its `_run` helper. A test class bound into a second module's namespace is collected twice, and `test_test_hygiene.py`::DoubleRunByImportTests::`test_the_skill_s_tests_bind_no_test_class_from_another_module` forbids it, so main is red and BG1906's landing was refused on it.

## Steps to Reproduce

On main, run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py -k bind_no_test_class`: it fails naming test_stamp_harness_branches.py: UnpricedUnitIsAGapTests.

## Proposed Fix

Import the module instead (`import test_sprint_report as tsr`) and call `tsr.UnpricedUnitIsAGapTests._run`, so the class is not bound into the new module.

## Acceptance Criteria

- [ ] **AC1** no test module binds another module's test class and the double-run check passes, with StampHarnessBranchTests still green
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::DoubleRunByImportTests::test_the_skill_s_tests_bind_no_test_class_from_another_module
  - **Verified:** yes (2026-12-11)

## Impact

main is red on a hygiene test, so any landing whose selection includes `test_test_hygiene.py` is refused, and UnpricedUnitIsAGapTests runs twice.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
