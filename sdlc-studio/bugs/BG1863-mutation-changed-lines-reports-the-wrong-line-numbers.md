# BG1863: mutation `changed_lines` reports the wrong line numbers when a textconv diff driver is set

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/mutation.py, .claude/skills/sdlc-studio/scripts/tests/test_mutation_textconv.py, .claude/skills/sdlc-studio/scripts/tests/test_mutation.py
> **Evidence:** QA review of BG1857 (RUN-01M9CSD6), [pre-existing]
> **Distinct-from:** BG1200, BG1087, BG1857
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T09:35:48Z

## Summary

`changed_lines` passes --no-ext-diff but not --no-textconv, so a repository with a textconv driver for the file's type hands the parser converted text and the changed-line map names the wrong lines (line 2 for a change on line 5).

## Steps to Reproduce

In a fixture repo set a textconv driver for *.py through .gitattributes, change line 5, and call mutation.changed_lines: it reports line 2.

## Proposed Fix

Add --no-textconv to the git diff call in `changed_lines`.

## Acceptance Criteria

- [ ] **AC1** With a textconv driver set for the file's type, `changed_lines` reports the line the change touched
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_textconv.py
  - **Verified:** yes (2026-12-09)

## Impact

A mutation run under such a repository mutates lines the change did not touch.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
