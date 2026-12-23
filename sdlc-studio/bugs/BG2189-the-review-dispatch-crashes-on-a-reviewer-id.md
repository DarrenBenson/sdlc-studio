# BG2189: The review dispatch crashes on a reviewer id too long to be a file name

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py
> **Origin:** regression (BG2187)
> **Evidence:** BG2187's round 2 APPROVE (b96d04d5202c), found by its qa reviewer
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T06:19:11Z

## Summary

`sprint.py lane review` asks whether a seat card has the name of each reviewer whose REJECT stands, as a file name. A reviewer id of more than about 250 characters that names no seat stops it with an uncaught `OSError: File name too long`. Before BG2187 it printed that id in a brief command that is refused.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/persona_resolve.py`

## Steps to Reproduce

1. Record a REJECT on a high-risk unit with a reviewer id of 300 characters that names no seat.
2. Run `sprint.py lane review --units <id>`: it ends in a traceback.

## Proposed Fix

Read an id that cannot be a file name as one with no seat card.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The dispatch answers for every reviewer id the ledger holds
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane review` asks whether a seat card has the name of each reviewer whose REJECT stands, as a file name.
- [ ] **AC3** The proposed fix lands, pinned by a test: Read an id that cannot be a file name as one with no seat card.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
