# BG1862: `test_lean_lesson_lifecycle.py` defines a test class after its `__main__` guard, failing the repo hygiene test

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_lesson_lifecycle.py, .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py
> **Evidence:** push gate on devserver1 refused 207b3fb65: full-suite 1 red, GuardAtEofTests::`test_every_main_guard_is_the_last_statement`
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T09:24:11Z

## Summary

BG1146 (7f2ae7958) appended RevalidateCloseLintsCleanTests below the if `__name__` == '`__main__`' guard, so `test_repo_hygiene` GuardAtEofTests fails and the push gate refuses main. The commit hook did not select the hygiene test, so it surfaced only at the push boundary.

## Steps to Reproduce

python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests: test_lean_lesson_lifecycle.py guard at statement 21, followed by ClassDef.

## Proposed Fix

Move the `__main__` guard to the end of `test_lean_lesson_lifecycle.py`.

## Acceptance Criteria

- [ ] **AC1** Every test module's `__main__` guard is its last statement
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement
  - **Verified:** yes (2026-12-09)

## Impact

The push gate refuses main, so nothing in the run can be pushed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
