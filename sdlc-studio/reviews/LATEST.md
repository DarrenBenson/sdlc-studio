# RV0029 - Unified Review - 6.6.0 + the 6.6.1 fix run

> **Review type:** Unified five-leg review (PRD, TRD, TSD, Persona, CODE) before the v6.6.1 tag
> **Date:** 2026-12-09
> **Project version:** 6.6.0, plus the 6.6.1 work on main through 42ba22a7e
> **Predecessor unified:** RV0028

## Headline

**v6.6.0 is released; v6.6.1 is built but not tagged.** RUN-01M96Y8T (RPT0052, signed
2026-12-08 by Darren Benson) built the 6.6.1 work: CI sharded to about 9 minutes on main and
the consumer fixes. RUN-01M9BZ3M (RPT0053) fixed what that run and RV0029 found: BG1837,
BG1838, BG1843, BG1844, BG1845 (US1429 reverted), BG1847, BG1848 and BG1853, each Fixed on an
independent APPROVE. Main is green on the push gate (11,236 tests) and on CI (run 48217931091).

## What is owed

- **The tag waits on the open-bug bar.** `tools/known_issues.py bar` fails: 59 Low bugs are
  open against D0560's bar of fewer than 50. Fix or rule enough of them, or change the bar in a
  recorded decision, then cut v6.6.1 (version homes, CHANGELOG, release notes, known issues).
- **RV0029's non-blocking findings:** no persona review has ever been recorded (PER-1); the
  product seat's worked example names the wrong Primary (PER-3, BG1308 Won't Fix); the weekly
  corpus-verify gate has been red four weeks (TSD-1, BG1799); the TSD's indirect-test map is
  stale (TSD-2); and a handful of Low TRD and TSD wording gaps. See RV0029 for each.

See `sdlc-studio/reviews/RV0029-five-leg-review-before-v6-6-1-prd.md` for the full findings.
