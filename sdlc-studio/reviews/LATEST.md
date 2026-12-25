# RV0034 - Unified Review - before the v6.8.0 tag

<!-- close-status:begin -->
> **RUN-01MAHA74 closed partial.** 36 unit(s) in the batch. **The run is SIGNED** - nothing is owed on this run.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.8.0 tag
> **Date:** 2026-12-22, headline brought up to date 2026-12-25
> **Project version:** 6.8.0 as cut (US1485)
> **Predecessor unified:** RV0033

## Headline

**v6.8.0's last fixes have landed and it goes to its release gate.** RV0034 read v6.7.0 to
59174b9b0. It predates the later fixes of run 5, the eleven small fixes and the cut of
RUN-01MAGDKE, and the 36 units of RUN-01MAHA74. Each of those had its own independent review in
place of a second five-leg read, and the release gate runs on the exact commit to be tagged. The
release bar is D0735, fewer than 10 open bugs and none at Medium or above: 9 are open, all Low.

## What is owed

- **Before the tag:** the cut is brought up to date with this run's fixes and approved in its second
  review. What is left is to write the evidence pack over RPT0069 to this run's report, run `gate.py --release --full` on the commit to be
  tagged, push main through the push gate and CI, and run the tag check. Darren Benson approved the
  tag and the publish on 2026-12-25, if every check passes (D0759).
- **Known issues:** the nine Low bugs in `docs/known-issues.md`, triaged to v6.9.

See `sdlc-studio/reviews/RV0034-five-leg-review-before-the-v6-8-0.md` for the full findings.
