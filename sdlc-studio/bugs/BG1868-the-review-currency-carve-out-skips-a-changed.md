# BG1868: the review-currency carve-out skips a changed line whose content starts with ++ or --

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** Independent engineering review of BG1867 (RUN-01M9CSD6), [pre-existing], from e6e7243c8
> **Distinct-from:** BG1866, BG1867
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T11:07:04Z

## Summary

gate.py `_close_owned_change_only` drops every diff line starting +++ or --- as a file header, so an added line whose content begins ++ (diff line '+++ ...') or a removed line beginning -- (for example a removed '---' rule, diff line '----') is never read, and a change carrying only such lines is excused as close bookkeeping. Narrow: markdown rarely opens a line that way.

## Steps to Reproduce

Add a line '++ AC9: added scope' to a story after the anchor and call gate._close_owned_change_only: it returns True.

## Proposed Fix

Treat +++/--- as headers only before the first @@ hunk line; read every +/- line inside a hunk.

## Acceptance Criteria

- [ ] **AC1** A changed line inside a hunk whose content starts with ++ or -- is read as review content
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::HunkLineFilterTests
  - **Verified:** yes (2026-12-09)

## Impact

A change made only of such lines reaches a close unreviewed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
