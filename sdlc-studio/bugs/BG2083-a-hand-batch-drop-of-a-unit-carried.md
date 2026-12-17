# BG2083: A hand batch drop of a unit carried at the review cap lets transition set Fixed move it without the carry reason

> **Status:** Open
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/transition.py,.claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (BG2031)
> **Evidence:** BG2031 rejoinder verdict (run 3)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:15Z

## Summary

Dropping a CarryFailed cap-REJECT unit from the batch with any reason other than `carried at the review cap: <bug>` still lets `transition.py set --status Fixed` move it, so a unit whose REJECT stands can be closed by hand.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/transition.py
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

Carry a unit at the cap, drop it with `sprint.py batch drop --reason other`, then `transition.py set --id <unit> --status Fixed`: it moves.

## Proposed Fix

Make `batch drop` refuse a cap-carried unit without the carry reason, or make the Fixed gate read the standing REJECT whatever the drop reason.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit whose delivery REJECT stands never reaches Fixed, however it left the batch.
- [ ] **AC2** The behaviour described is corrected: Dropping a CarryFailed cap-REJECT unit from the batch with any reason other than `carried at the review cap: <bug>` still lets `transition.py set --status...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Carry a unit at the cap, drop it with `sprint.py batch drop --reason other`, then `transition.py set --id <unit> --status Fixed`: it moves.
- [ ] **AC4** The proposed fix lands, pinned by a test: Make `batch drop` refuse a cap-carried unit without the carry reason, or make the Fixed gate read the standing REJECT whatever the drop reason.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
