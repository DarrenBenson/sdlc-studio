# BG1972: The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:14Z

## Summary

`gate._CENSUS_HEAD_LINES = 40` (.claude/skills/sdlc-studio/scripts/gate.py ~2972) bounds where `# test-census-subject` and `# test-selection: reaches` headers are read. The fixtures place markers on lines 33, 46 and 54 only, so setting the bound to 41 survives `test_gate_selection_reaches_loaders.py`, `test_gate.py` and `tools/tests/test_test_census.py` (428 passed on current main; BG1955 review). Three related wording defects from BG1961's QA review also hold: `test_lean_no_depth_gate.py` line 7 says each call names its script in `_run("x.py", ...)` though line ~108 passes a variable `script`; the AC2 docstring of `TransitionSelectionTests.test_transition_change_selects_lean_no_depth_gate` (~line 203) gives the superseded reason "a subprocess named in a variable" where the module's header now gives the `_run(` loader reason; and `gate.py` line 2987 is a 134-character comment line.

## Steps to Reproduce

1. In .claude/skills/sdlc-studio/scripts/gate.py set `_CENSUS_HEAD_LINES = 41`.
2. Run .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py and tools/tests/test_test_census.py: all pass.
3. Read .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py lines 7 and ~108, the AC2 docstring at .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py ~203, and .claude/skills/sdlc-studio/scripts/gate.py line 2987.

## Proposed Fix

Add fixture markers on line 40 (read) and line 41 (not read) for both the census subject and the `reaches` header, so 39 and 41 both fail. Reword the two comments to the reason the code now relies on, and wrap gate.py line 2987 within the line budget.

## Acceptance Criteria

- [ ] **AC1** Given test modules with a `reaches` header and a census subject on line 40 and others on line 41, when the suite selector reads them, then the line-40 headers select their modules and the line-41 ones do not, so `_CENSUS_HEAD_LINES` set to 39 or 41 fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_a_header_on_line_forty_is_read_and_one_on_line_forty_one_is_not
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given the `test_lean_no_depth_gate.py` header, the AC2 docstring and gate.py line 2987, when read against the code, then each states why the module is selected as the selector actually reads it, and the comment line fits the line budget
  - **Verify:** manual read .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py line 7, the AC2 docstring in .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py and .claude/skills/sdlc-studio/scripts/gate.py line 2987: each states the reason the code relies on and no line exceeds the budget

## Impact

An off-by-one in the head bound would silently stop a header on line 40 selecting its module (or start a marker on line 41 selecting one), and the comments mislead the next reader about why a module is selected. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
