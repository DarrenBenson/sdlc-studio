# BG2255: drive's wait on a landing leaves out the time the gate host may take

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_drive.py
> **Origin:** gap (US1381)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:31Z

## Summary

`drive` waits for a landing's commit limit but not for the gate host's own wait, which can be 1500 s more, so it can call a landing stuck while its commit is still waiting its turn.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py
- `.claude/skills/sdlc-studio/scripts/tests/test_drive.py`

## Steps to Reproduce

Set a gate host that makes the commit wait, then drive a landing: the wait ends before the commit can.

## Proposed Fix

Add the gate host's wait to the landing's when one is configured.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: Low: no work is lost and no check passes that should not.
- [ ] **AC2** The wait drive allows a landing is never shorter than the commit limit plus the gate host's wait where a gate host is set

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
