# RV0032 - Unified Review - before the v6.6.3 tag

<!-- close-status:begin -->
> **RUN-01MA0PHX closed, awaiting signature (goal verdict: achieved).** 40 unit(s) in the batch. **The run signature is OWED and is the operator's** - `sprint sign` seals the batch in one signature.
> Stamped by `sprint close` - edit the prose below, not this block.
<!-- close-status:end -->

> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.3 tag
> **Date:** 2026-12-15
> **Project version:** 6.6.3 as cut (US1447)
> **Predecessor unified:** RV0031

## Headline

**v6.6.3 is cut and ready to tag once its run is signed.** It ships CR0787's run RUN-01M9T50K
(a bug fix covers the whole defect it names: reach, invariant and origin on every new bug, a
`[pre-existing]` finding no longer blocks, and the stop rule), reopened for BG2012 to BG2014,
the cut run RUN-01M9WQJZ, and the fix run RUN-01M9WXY2 (BG2035: the evidence pack now accepts a report whose run was reopened and signed again, so CR0787's RPT0061 ships). RV0032's five legs found two Mediums in CR0787's delta, both
fixed before the land: PERSONA-1 (BG2013, the bug reach rule judged pre-upgrade bugs) and TSD-1
(BG2014, test noise over the budget). A delta leg confirmed both. The cut run fixed five Low
wording findings (BG2015, BG2017, BG2018, BG2019, BG2021) and the cut review's notes gaps
(BG2034). The release bar holds: 49 open bugs, all Low.

## What is owed

- **The tag:** sign RUN-01M9WXY2, write the evidence pack over RPT0060, RPT0061, RPT0062
  and the fix run's report, push main through the push gate and CI, then run
  `gate.py --release` and the tag check before tagging v6.6.3.
- **RV0032's follow-ups (all Low):** BG2022 to BG2033 wait for the next planned sweep, with
  BG1983 and BG1987 widened to carry BG2016 and BG2020. RV0031's follow-ups (BG1982 to BG2001)
  stand. CR0788, CR0789 and CR0790 are the next changes awaiting a run.

See `sdlc-studio/reviews/RV0032-five-leg-review-before-the-v6-6-3.md` for the full findings.
