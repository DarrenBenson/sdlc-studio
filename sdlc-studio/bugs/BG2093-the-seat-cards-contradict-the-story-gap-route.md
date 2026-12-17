# BG2093: The seat cards contradict the story gap route, and no persona card has ever been reviewed

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** sdlc-studio/personas/seats/qa.md,sdlc-studio/personas/seats/engineering.md,sdlc-studio/personas/seats/product.md,.claude/skills/sdlc-studio/templates/personas/amigos/qa.md,.claude/skills/sdlc-studio/templates/personas/amigos/engineering.md,.claude/skills/sdlc-studio/templates/personas/amigos/product.md
> **Origin:** gap (US1463)
> **Evidence:** sdlc-studio/reviews/RV0033 Persona leg
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:40Z

## Summary

RV0033 PERSONA-1 to PERSONA-4: US1463 taught story reviews that only a [gap] inside the unit's criteria is repaired in-round, yet the six seat cards still say every [gap] is fixed inside the unit; the persona-reviews ledger does not exist, so all nine cards report a review owed; this repository's three seat overrides lack the shipped seats' Hand-back section, so the overrides `persona_resolve` reads drop it; BG2027's word overlap derives an unrelated End goal for US1463 and US1449-US1455.

## Reach

- sdlc-studio/personas/seats/
- .claude/skills/sdlc-studio/templates/personas/amigos/
- `.claude/skills/sdlc-studio/scripts/persona_review.py`

## Steps to Reproduce

Read the seat cards beside help/sprint.md's gap route; run `persona_review.py check`.

## Proposed Fix

Align the seat cards' gap wording with the route, add the Hand-back section to the overrides, and record persona reviews (or the deferral) for the nine cards.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A seat card states the same gap route the brief and help page state, and carries every section the shipped seat carries.
  - **Verify:** manual - read the seat cards beside help/sprint.md's gap route and run `persona_review.py check`
- [ ] **AC2** The behaviour described is corrected: RV0033 PERSONA-1 to PERSONA-4: US1463 taught story reviews that only a [gap] inside the unit's criteria is repaired in-round, yet the six seat cards still say...
  - **Verify:** manual - the independent review reads the seat cards beside help/sprint.md's gap route and runs `persona_review.py check`
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read the seat cards beside help/sprint.md's gap route; run `persona_review.py check`.
  - **Verify:** manual - the independent review reads the seat cards beside help/sprint.md's gap route and runs `persona_review.py check`
- [ ] **AC4** The proposed fix lands, pinned by a test: Align the seat cards' gap wording with the route, add the Hand-back section to the overrides, and record persona reviews (or the deferral) for the nine cards.
  - **Verify:** manual - the independent review reads the seat cards beside help/sprint.md's gap route and runs `persona_review.py check`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
