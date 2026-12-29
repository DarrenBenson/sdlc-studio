# BG2276: Sprint plan ends in a traceback when the worklist file is missing

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** pre-existing (before 2026-12-26)
> **Created:** 2026-12-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-29T01:03:08Z

## Summary

`sprint.py plan --worklist PATH` reads the file with no guard, so a missing path ends in a Python traceback instead of a refusal that names the file.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Run `sprint.py plan --worklist nosuchfile` in any project: it prints a FileNotFoundError traceback and exits 1.

## Proposed Fix

Refuse with exit 2, naming the path given and that no such file was found.

## Acceptance Criteria

- [ ] **AC1 (invariant)** `sprint.py plan --worklist` with a path that is missing or cannot be read refuses with exit 2, names the path and prints no traceback
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::MissingWorklistTests::test_a_missing_worklist_is_refused_by_name

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
| 2026-12-29 | Claude (v6.9 run 4) | Groomed for the run |
