# BG2258: A lesson class glob with \*\* does not match a file directly in its folder

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_scoped_build_classes.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Origin:** gap (US1255)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:42Z

## Summary

`src/**/*.py` on a lesson class does not match `src/widget.py`, though the page says a glob matches the files under it.

## Reach

- .claude/skills/sdlc-studio/scripts/lessons.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lessons_scoped_build_classes.py`

## Steps to Reproduce

Give a class the path src/**/*.py and brief a unit whose Affects is src/widget.py: the class is not matched.

## Proposed Fix

Let \*\* match no folders as well as some.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: Low: no work is lost and no check passes that should not.
- [ ] **AC2** A lesson class with the path src/**/*.py matches a unit that names src/widget.py

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
