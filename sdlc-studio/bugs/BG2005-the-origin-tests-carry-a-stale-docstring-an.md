# BG2005: The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Origin:** gap (US1441)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:05:47Z

## Summary

`test_finding_origin.py`'s module docstring says the filing command refuses a bug with no origin, which D0726 reversed\; deriving the origin from a critic tag in the title is unpinned (mutant survives)\; `resolve_origin`'s strict branch has no caller.

## Reach

- `file_finding.resolve_origin` and its tests

## Steps to Reproduce

Mutate derived = None at file_finding.py:1178 and run test_finding_origin.py: it stays green

## Proposed Fix

Pin the tag derivation, drop or use the strict branch, correct the docstring

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every origin-derivation path is pinned by a test and every docstring states the derive-and-warn rule
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: `test_finding_origin.py`'s module docstring says the filing command refuses a bug with no origin, which D0726 reversed\; deriving the origin from a critic tag...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Mutate derived = None at `file_finding.py`:1178 and run `test_finding_origin.py`: it stays green
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Pin the tag derivation, drop or use the strict branch, correct the docstring
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
