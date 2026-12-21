# BG2116: Two passing tests print a diagnostic line, putting the push gate's green-run noise one over its total

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py,.claude/skills/sdlc-studio/scripts/tests/test_lean_close_writers_lint.py,changelog.d/BG2116.md
> **Origin:** regression (v6.8 run 2 (tests added by US1403 and the close-writers lint))
> **Evidence:** devserver1 boundary gate, 21/12 10:22 UTC, commit b62898e4e: full-suite PASS, noise gate FAIL 105 > 104.
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-21T10:24:24Z

## Summary

The devserver1 push gate on b62898e4e passed the whole suite (12366 passed) and refused the push on the green-run noise gate: 105 diagnostic lines against the recorded total of 104. Four modules newly leak one line each; two are genuine uncaptured warnings: `test_sprint_drive_step` (WARNING: author 'builder' lacks the holder (role) form) and `test_lean_close_writers_lint` (warning: authored criteria carry no verifier).

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_lean_close_writers_lint.py`

## Steps to Reproduce

Run the push boundary gate on devserver1 (git push origin main): the green-run noise gate reports 105 lines above 104 and names test_sprint_drive_step and test_lean_close_writers_lint among the leakers.

## Proposed Fix

Capture the two warnings in the tests that provoke them (`contextlib.redirect_stderr/redirect_stdout`) and assert on them; lower nothing in the baseline beyond what the captures remove.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A passing test prints no uncaptured diagnostic line; the full run stays within the noise baseline's total.
  - **Verify:** manual the push boundary gate on devserver1 passes its green-run noise lane
- [ ] **AC2** The drive-step test that records an author without the holder (role) form captures and asserts its WARNING.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_reject_sharing_a_held_round_is_not_at_the_cap
  - **Verified:** yes (2026-12-21)
- [ ] **AC3** The close-writers lint test captures and asserts the no-verifier warning.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_close_writers_lint.py::CloseWritersLintTests::test_a_graduation_cr_has_a_blank_line_before_its_list
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
