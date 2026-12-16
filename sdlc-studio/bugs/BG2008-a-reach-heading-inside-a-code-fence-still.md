# BG2008: A Reach heading inside a code fence still counts as the bug's Reach

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_validate.py
> **Origin:** gap (US1440)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:06:07Z

## Summary

validate's `bug_reach_gaps` reads a '## Reach' line inside a fenced code block as the section heading.

## Reach

- `validate.bug_reach_gaps` section parsing

## Steps to Reproduce

Put a fenced block holding '## Reach' and a bullet in a bug with no real Reach, then run validate

## Proposed Fix

Skip fenced lines when finding section headings

## Acceptance Criteria

- [ ] **AC1 (invariant)** A heading inside a code fence never opens or closes a bug section
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: validate's `bug_reach_gaps` reads a '## Reach' line inside a fenced code block as the section heading.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Put a fenced block holding '## Reach' and a bullet in a bug with no real Reach, then run validate
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Skip fenced lines when finding section headings
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
