# BG1955: Lane land suite selection missed `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` for a transition.py change

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py,.claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_gate.py,.claude/skills/sdlc-studio/help/gate.md,sdlc-studio/tsd.md
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:49Z

## Summary

The BG1912 review found that `lane land` selected a suite for a `transition.py` change that left out `tests/test_close_cost_regression.py` and `tests/test_lean_no_depth_gate.py`, both of which exercise the transition path, so main went red after the land. The selection reaches loaders by import (see `test_gate_selection_reaches_loaders.py`) but these two tests drive transition through a subprocess or fixture repo and are not reached.

## Steps to Reproduce

1. Change `scripts/transition.py` in a lane.
2. Run `lane land` and read the suite it selects.
3. `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` are absent, though a transition change breaks them.

## Proposed Fix

Extend the selection so a change to `transition.py` selects every test that drives it, directly or through a subprocess, or add an explicit map entry for the two files. Pin it with a selection test.

## Acceptance Criteria

- [ ] **AC1** A transition.py change selects `test_close_cost_regression.py`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_transition_change_selects_close_cost_regression
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** A transition.py change selects `test_lean_no_depth_gate.py`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_transition_change_selects_lean_no_depth_gate
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | Affects widened to help/gate.md and tsd.md, which list the selection routes the fix adds to |
