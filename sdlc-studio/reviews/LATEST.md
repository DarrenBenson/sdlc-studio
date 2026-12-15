# RV0030 - Unified Review - before the v6.6.1 tag

<!-- close-status:begin -->
> **RUN-01M9T50K closed goal-reached.** 10 unit(s) in the batch. **The run is SIGNED** - nothing is owed on this run.
> **RUN-01M9SYPR closed partial.** 4 unit(s) in the batch. **The run is SIGNED** - nothing is owed on this run.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.1 tag
> **Date:** 2026-12-09
> **Project version:** 6.6.1 as cut (US1437)
> **Predecessor unified:** RV0029

## Headline

**v6.6.1 is cut and ready to tag once its run is signed.** RUN-01M9CSD6 fixed 26 bugs on
independent APPROVE and cut v6.6.1 (US1437, Done on a round-two APPROVE). RV0030's one Medium,
a fail-open in the review-currency gate under non-default git diff settings, was fixed as
BG1866, with BG1867 and BG1868 for the routes its reviews found, each on two independent seats.
The release bar holds: 48 open bugs, all Low.

## What is owed

- **The tag:** sign RUN-01M9CSD6, push main through the push gate and CI, then run
  `gate.py --release`, `reconcile --verify` and the tag check before tagging v6.6.1.
- **RV0030's follow-ups (all Low):** the whole-tree test sweep has no sweep marker (TSD-2), the
  TSD names two module conventions where most follow a third (TSD-3), a stale comment in
  file_finding.py (CODE-3), BG1572's refusal names no field (PERSONA-4), and Abena is described
  as running sprints (PERSONA-5). BG1869 (a field name mentioned in a line excuses it) is carried
  at Low. RV0029's open follow-ups stand.

See `sdlc-studio/reviews/RV0030-five-leg-review-before-the-v6-6-1.md` for the full findings.
