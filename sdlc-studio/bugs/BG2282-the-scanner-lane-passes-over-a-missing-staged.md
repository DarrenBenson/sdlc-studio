# BG2282: The scanner lane passes over a missing staged file when git cannot say what is staged

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/scanners.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py
> **Origin:** gap (US1409)
> **Evidence:** the third review of US1409, 2026-12-30
> **Created:** 2026-12-30
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MB1EKV - raised during the run, 2026-12-30T14:36:58Z

## Summary

When `git diff --cached` itself fails, a plain run of the `security-scan` lane falls back to every tracked file without the strict reading, so a staged file that is missing from disk is not named and the lane passes. It takes two faults at once, and the lane's label does say that git could not answer.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/scanners.py

## Steps to Reproduce

Configure a scanner that reads `{files}`, stage a file and remove it from disk, set git's `diff.orderFile` to a file that does not exist, and run `gate.py --only security-scan`. It passes and does not name the file.

## Proposed Fix

Pass `strict=True` to the `_tracked` calls in `_staged_scope`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: When `git diff --cached` itself fails, a plain run of the `security-scan` lane falls back to every tracked file without the strict reading, so a staged file...
- [ ] **AC2** Where git cannot say what is staged, a tracked file missing from disk fails the lane and is named
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_scanners.py::ScannerScopeTests::test_a_missing_file_fails_where_git_cannot_say_what_is_staged

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-30 | sdlc-studio | Filed |
