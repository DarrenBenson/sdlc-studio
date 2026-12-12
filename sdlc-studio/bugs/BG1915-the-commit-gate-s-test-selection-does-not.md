# BG1915: The commit gate's test selection does not choose `tools/tests/test_test_census.py` when a test module changes, so a wall-clock violation lands and main goes red

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, tools/tests/test_test_census.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py, .claude/skills/sdlc-studio/scripts/tests/test_sweep_selection.py, sdlc-studio/stories/US1167-a-test-module-or-class-marked-test-selection.md, changelog.d/
> **Severity:** Medium
> **Points:** 2

## Summary

Found by the review of a run that landed BG1882 as a pre-existing gap. `test_test_census.py` carries the wall-clock census that reads every module under the suite directories, but it declares neither a `test-census-subject` that a changed test module reaches nor a `test-selection: sweep` header. `gate.suite_decision` therefore selects nothing for it when a test module changes. BG1882 added tests that fail the wall-clock census and landed, leaving main red until the push boundary. `test_test_census.py` can also take over 120 seconds under load, which times out its `Verify` in `verify_ac`.

## Steps to Reproduce

1. Add a test module with a wall-clock bound the census forbids. 2. Commit it. 3. `gate.py suite-decision` selects the changed module only and the census test does not run.

## Proposed Fix

Make the census a sweep (or otherwise reached by a change to any suite module) so every commit that touches a test module runs the wall-clock census, and measure and record its cost in the sweep header so the commit stays inside its budget.

## Acceptance Criteria

- [ ] **AC1** A commit that changes any module under the suite directories selects `tools/tests/test_test_census.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::CensusSweepSelectionTests::test_a_changed_test_module_selects_the_wall_clock_census
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** The census module's selection header records its measured seconds, and the commit lane still stays inside its time budget
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::CensusSweepSelectionTests::test_the_census_sweep_header_records_its_seconds
  - **Verified:** yes (2026-12-12)

- [ ] **AC3** US1167 AC3 and its test are narrowed to D0712: test_test_census.py's RealRepoTests and the whole module are never marked as a sweep, while the cheap census class may be, and US1167 carries a revision row citing D0712 and BG1915. Fails on: the sweep test still refusing any marker under test_test_census.py, or passing with RealRepoTests marked
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sweep_selection.py::SweepSelectionTests::test_the_repositorys_sweeps_are_marked_and_fit_the_budget
  - **Verified:** yes (2026-12-12)

## Impact

A test that breaks the census lands green and is found only at the push boundary, so main is red between the commit and the push.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
