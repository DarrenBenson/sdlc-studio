# BG1902: `sprint_report` `_stamp_harness`: the legacy baseline, the countless-stamp filter and the page's windowed stamps are unpinned (three surviving mutants)

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py,.claude/skills/sdlc-studio/scripts/sprint_report.py,changelog.d/BG1902.md
> **Severity:** Low
> **Points:** 1

## Summary

The BG1829/BG1835 review (RUN-01M9G9F2) left three mutants alive in CopilotRunWordingTests and UnpricedUnitIsAGapTests: S6 leaves the legacy baseline out of `_stamp_harness` (`sprint_report.py` ~4109), S7 drops the isinstance(tokens, int) filter (~4111), and S9 annotates the page's total from the unwindowed state rather than the metered window (~5939). Each branch behaves as its docstring says but no test fails if it changes.

## Steps to Reproduce

1. Apply each mutant to sprint_report.py. 2. Run test_sprint_report.py::CopilotRunWordingTests. 3. Each survives.

## Proposed Fix

Add one test per branch in a new module: a non-Claude run whose only reading is a legacy baseline, a countless copilot stamp beside a Claude one giving no harness, and a stamp of another harness taken after the window not changing the page's remedy.

## Acceptance Criteria

- [ ] **AC1** Each of the three branches has a test that fails when the branch is mutated
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessBranchTests
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
