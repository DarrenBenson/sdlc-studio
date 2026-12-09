# BG1857: mutation `changed_lines` reports no lines when the repository sets diff.external

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/mutation.py, .claude/skills/sdlc-studio/scripts/tests/test_mutation.py
> **Evidence:** QA review of BG1200 (RUN-01M9CSD6), [pre-existing]
> **Distinct-from:** BG1200, BG1087
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:17Z

## Summary

`changed_lines` runs git diff -U0 --no-color but not --no-ext-diff, so a repository whose config sets diff.external hands the parser the external tool's output and `changed_lines` returns {}.

## Steps to Reproduce

In a fixture repo set diff.external=/bin/true, change a line, and call mutation.changed_lines: it returns {}.

## Proposed Fix

Add --no-ext-diff to the git diff call in `changed_lines` and pin it with a test.

## Acceptance Criteria

- [ ] **AC1** With diff.external set in the repository config, `changed_lines` still reports the changed lines
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation.py::ChangedLinesExternalDiffTests::test_diff_external_still_reports_changed_lines
  - **Verified:** yes (2026-12-09)

## Impact

A mutation run in such a repository selects no lines and reports nothing to mutate.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
