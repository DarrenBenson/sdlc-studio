# BG2051: BG0792 AC1 still states the 300 s release ceiling that BG1998 moved to 900

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py, changelog.d/BG2051.md, sdlc-studio/bugs/BG0792-us0940-ac1-s-own-verify-takes-about-three.md
> **Origin:** regression (BG1998)
> **Evidence:** RUN-01M9Y2N9, BG1998 QA verdicts 6f2bae1a158e and efc3d284390b
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:43:57Z

## Summary

BG0792 AC1, a Fixed bug, reads "its per-verifier ceiling is 300 s, CI's measured figure", while its Verify target `test_the_verify_ceiling_defaults_to_ci_s_figure` (`test_lean_release_verify_ceiling.py`) now asserts 900 after BG1998. The criterion and its passing test disagree, the test name says CI's figure where the gate.py comment says it is not, and BG0792 carries no revision row naming BG1998 as the supersession (LC-051). Raised by BG1998's QA review, rounds 1 and 2.

## Reach

- sdlc-studio/bugs
- `tests/test_lean_release_verify_ceiling.py`

## Steps to Reproduce

Read sdlc-studio/bugs/BG0792 AC1 and test_lean_release_verify_ceiling.py::test_the_verify_ceiling_defaults_to_ci_s_figure.

## Proposed Fix

Re-rule BG0792 AC1 to the 900 s gate-host ceiling with a revision row naming BG1998, and rename the test to what it asserts, moving BG0792's Verify line with it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A Fixed criterion states what its Verify target asserts.
  - **Verify:** manual read BG0792 AC1 and confirm it states the 900 s gate-host ceiling and its revision history names BG1998
- [ ] **AC2** The behaviour described is corrected: BG0792 AC1, a Fixed bug, reads "its per-verifier ceiling is 300 s, CI's measured figure", while its Verify target...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read sdlc-studio/bugs/BG0792 AC1 and `test_lean_release_verify_ceiling.py`::`test_the_verify_ceiling_defaults_to_ci_s_figure`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Re-rule BG0792 AC1 to the 900 s gate-host ceiling with a revision row naming BG1998, and rename the test to what it asserts, moving BG0792's Verify line with...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
