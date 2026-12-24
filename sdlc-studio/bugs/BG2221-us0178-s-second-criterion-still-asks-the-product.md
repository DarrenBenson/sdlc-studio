# BG2221: US0178's second criterion still asks the product seat card to name Maya Okafor

> **Status:** Fixed
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** sdlc-studio/stories/US0178-migrate-the-amigo-cast-to-personas-seats-and.md
> **Origin:** regression (BG2155)
> **Severity:** Low
> **Points:** 1

## Summary

US0178's AC2 checks that the product seat card names the Primary persona, Maya Okafor. Abena Osei has been the shipped skill's Primary since US1146, and BG2155 changed the card's worked example to name Abena, so the check is red in the full release gate. The commit and push gates do not run it. The card is right and the criterion is out of date.

## Reach

- sdlc-studio/stories/US0178-migrate-the-amigo-cast-to-personas-seats-and.md

## Steps to Reproduce

Run US0178 AC2's check: `python3 .claude/skills/sdlc-studio/scripts/verify_ac.py run --id US0178`.

## Proposed Fix

Have the criterion name Abena Osei, the actual Primary, and keep its check that no shopping-app persona is named.

## Acceptance Criteria

- [ ] **AC1 (invariant)** US0178's AC2 asks for the Primary persona the product seat card names, Abena Osei, and still refuses the shopping-app persona
  - **Verify:** shell python3 .claude/skills/sdlc-studio/scripts/verify_ac.py run --id US0178
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-24 | Claude (v6.8 run 5) | Criterion written out |
