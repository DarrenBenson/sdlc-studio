# CR-0759: The default review returns to v6.4's level: anything heavier is opt-in and earns its place

> **Status:** Complete
> **Decomposed-into:** US1363, EP0387
> **Created:** 2026-11-30
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Priority:** P1
> **Type:** Improvement
> **Size:** M

## Summary

Cost per story point rose from $2.00-2.90 (runs 7 to 20, v6.4) to $6.75 (run 28), and v6.5.1's own run tracks $6.40-7.50, for 2 to 4 more regressions caught per 100 units and no fall in release escapes. Review rounds per unit rose from 1.36 to 2.13 and REJECTs from 0.32 to 1.0, mostly over test-gap and wording findings. v6.5.1 as built would add to that for every user: US1355's gap hold is on with no setting, so every APPROVE carrying a [gap] costs a builder round trip. The default review returns to v6.4's: one seat, a second round only for a blocking regression or new defect, [gap] findings recorded as owed rather than fixed inside the unit, and no mutant work asked of the reviewer. Approach panels, second seats and the gap hold stay available as opt-in settings, each kept only where the review-yield report shows what it catches (D0670, D0671).

## Impact

Every consuming project pays the review loop's tokens; the gap hold as built raises that cost for all of them on upgrade. This repository pays it too, which makes the skill itself costlier to develop.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-30 | sdlc-studio | Created via `new` (deterministic) |
