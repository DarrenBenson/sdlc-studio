# BG2276: Sprint plan ends in a traceback when the worklist file is missing

> **Status:** Open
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

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `sprint.py plan --worklist PATH` reads the file with no guard, so a missing path ends in a Python traceback instead of a refusal that names the file.
- [ ] **AC2** The behaviour described is corrected: `sprint.py plan --worklist PATH` reads the file with no guard, so a missing path ends in a Python traceback instead of a refusal that names the file.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run `sprint.py plan --worklist nosuchfile` in any project: it prints a FileNotFoundError traceback and exits 1.
- [ ] **AC4** The proposed fix lands, pinned by a test: Refuse with exit 2, naming the path given and that no such file was found.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
