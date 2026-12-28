# BG2271: A lesson glob with nine or more double stars takes seconds to refuse a path

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_scoped_build_classes.py, tools/tests/test_install_headers.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Origin:** regression (BG2258)
> **Evidence:** Found in the reviews of BG2258 and BG2257, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T15:00:40Z

## Summary

`_glob_matches` in `lessons.py` tries each order of leaving out a double star again, so a pattern that does not match takes factorial time in their number: about 0.16 s at 8, 1.4 s at 9 and 11 to 14 s at 10. No lesson uses that many. Its tests also pass where only the leftmost double star is ever left out. And the test of the installers' headers reads only the first `$AllTargets = @(...)`, so a target added later with `+=` could be missing from the header unseen.

## Reach

- .claude/skills/sdlc-studio/scripts/lessons.py

## Steps to Reproduce

Match a pattern of ten `**/` against a path it does not match with `lessons._glob_matches` and time it.

## Proposed Fix

Remember the patterns already tried. Add a case that needs a later double star left out while an earlier one is kept, such as `src/**/a/**/x.py` against `src/q/a/x.py`, and read every `$AllTargets` assignment.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `_glob_matches` in `lessons.py` tries each order of leaving out a double star again, so a pattern that does not match takes factorial time in their number...
- [ ] **AC2** A pattern of any number of double stars is refused or matched in time that grows no faster than the square of its length
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_scoped_build_classes.py::GlobTests::test_many_double_stars_are_refused_quickly

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
