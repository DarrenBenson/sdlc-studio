# BG2196: The persona check passes a seat card that calls a cast member by the wrong role without the word persona

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py, .claude/skills/sdlc-studio/reference-persona.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py
> **Origin:** gap (US1046)
> **Evidence:** engineering seat's review of sdlc-studio/personas/seats/product.md for BG2155, 2026-12-23
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T18:03:42Z

## Summary

`seat-persona-role` reads a claim on a seat card only where the role is followed by the word 'persona', or stands in brackets after the name. The product seat's worked example said 'the shipped skill's Primary, Maya Okafor' after Abena Osei became the Primary, and the check passed it for six weeks. A seat learns from that example, so it judged shipped work against the wrong person.

## Reach

- .claude/skills/sdlc-studio/scripts/validate.py
- `.claude/skills/sdlc-studio/scripts/persona_review.py`

## Steps to Reproduce

1. On a seat card write `the shipped skill's Primary, Maya Okafor`, with Maya declared Secondary in `personas/index.md`.
2. Run `persona_review.py check`: the card passes.

## Proposed Fix

Read a role followed by a cast member's full name as a claim, with or without the word 'persona'.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A seat card that names a cast member's full name straight after a role they do not hold is reported
- [ ] **AC2** The behaviour described is corrected: `seat-persona-role` reads a claim on a seat card only where the role is followed by the word 'persona', or stands in brackets after the name.
- [ ] **AC3** The proposed fix lands, pinned by a test: Read a role followed by a cast member's full name as a claim, with or without the word 'persona'.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
