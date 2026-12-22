# BG2141: A request named only in a parenthesised Delivers note is admitted in silence when no file carries it

> **Status:** Open
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py
> **Origin:** gap (BG2129)
> **Severity:** Low
> **Points:** 1

## Summary

Since BG2129 an id inside a parenthesised note on `Delivers` is no missing request, so `Delivers: the login change (CR0099)` with no CR0099 on disk enters a run unnamed. `sprint.py` (near line 14701) still says such a request is never passed in silence, and a reference page says the same.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Give a story `Delivers: the login change (CR0099)`, with no such file.
2. `sprint.py plan --write` exits 0 and opens the run without naming it.

## Proposed Fix

Ignore an unresolved id in a note only when the field also names a request outside one, and make both texts match.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit whose only named request cannot be read is never admitted without saying so

No acceptance criterion could be derived from this finding's evidence: `summary`, `steps`, `fix` carries fewer than 5 words of substance, so nothing here states what fixed would look like. Whoever picks this up agrees the contract with the author before starting - this is a stated gap, not a criterion to tick.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
