# RV0034 - Unified Review - before the v6.8.0 tag

<!-- close-status:begin -->
> **RUN-01MAGDKE closed goal-reached.** 12 unit(s) in the batch. **The run is SIGNED** - nothing is owed on this run.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.8.0 tag
> **Date:** 2026-12-22
> **Project version:** 6.8.0 as cut (US1485)
> **Predecessor unified:** RV0033

## Headline

**v6.8.0 is cut and waits for its release gate.** RV0034 read v6.7.0 to 59174b9b0. It predates the
later fixes of run 5 and the eleven small fixes and the cut of RUN-01MAGDKE. Each of those had its
own independent review in place of a second five-leg read, and the release gate runs on the exact
commit to be tagged. The release bar is D0735, fewer than 10 open bugs and none at Medium or above:
9 are open, all Low.

## What is owed

- **Before the tag:** push main through the push gate and CI, write the evidence page and the
  evidence pack over RPT0069 to the cut run's report, then run `gate.py --release --full` and the tag
  check on the commit to be tagged. The tag and the publish are the owner's.
- **Known issues:** the nine Low bugs in `docs/known-issues.md`, triaged to v6.9.

See `sdlc-studio/reviews/RV0034-five-leg-review-before-the-v6-8-0.md` for the full findings.
