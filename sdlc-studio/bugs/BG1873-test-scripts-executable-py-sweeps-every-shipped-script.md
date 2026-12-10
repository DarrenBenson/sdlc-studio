# BG1873: `test_scripts_executable.py` sweeps every shipped script but names one arbitrary census subject and carries no sweep marker

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py
> **Evidence:** RV0030 (v6.6.1 release review) TSD-2
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T12:05:03Z

## Summary

`tests/test_scripts_executable.py` checks that every shipped script is tracked executable, a whole-tree sweep, yet its head names a single census subject (flow.py) and carries no '# test-selection: sweep' marker. The gate's selection reads the subject line, so a commit that adds or changes any other script does not select this test, and a new script committed without its executable bit passes the commit gate and is caught only at the push or in CI. RV0030 TSD-2.

## Steps to Reproduce

Read the head of .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py: line 6 names flow.py as its subject and no sweep marker is present; gate.py's _sweep_markers_in finds none in it.

## Proposed Fix

Replace the arbitrary subject line with a '# test-selection: sweep' marker, as the other whole-tree sweeps carry, so the selection runs it for any script change.

## Acceptance Criteria

- [ ] **AC1** The executable-bit sweep carries a sweep marker the gate's selection reads, and no arbitrary census subject
  - **Verify:** grep '^# test-selection: sweep' .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py
  - **Verified:** yes (2026-12-10)

## Impact

A script committed without its executable bit is caught late, at the push gate or in CI, not at the commit.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
