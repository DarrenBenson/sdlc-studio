# BG2043: US0162 AC1 is a measured red criterion again since BG1999's review was recorded, so `test_lean_release_verify` fails

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** sdlc-studio/stories/US0162-drop-the-interactive-equals-unmeasured-language-for-not.md, sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py, tools/tests/test_lean_release_verify.py
> **Origin:** regression (BG1999)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T07:28:35Z

## Summary

Since e54ee8b91 (BG1999's review record, after BG1999's TRD and test change landed) `tools/tests/test_lean_release_verify.py`::ReleaseVerifyTests::`test_the_measured_red_criteria_pass_or_are_retired` fails on the subtest US0162::AC1 (executed): the criterion neither passes nor carries a retirement.

## Reach

- US0162 AC1's verifier
- BG1999's TRD local-state table and `test_lean_v61_review_residue.py`

## Steps to Reproduce

pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired on main

## Proposed Fix

Find why US0162 AC1's verifier now fails (BG1999 moved the local-state tests and rewrote the TRD table) and make the criterion pass or retire it with the stamp the test asks for

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every measured red criterion passes or is retired
  - **Verify:** pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The named test passes on main
  - **Verify:** pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
