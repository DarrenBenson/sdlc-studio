# RFC-0070: What a review should block, what a re-review should judge, and what a project's review spend buys, so a unit stops paying for rounds that catch no defect

> **Status:** Delivered
> **Decomposed-into:** EP0387
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/personas/amigos
> **Evidence:** Sprint reports RPT0027 to RPT0047 (estimates, `cost_roles`, delivered and `solution_review` sections); sdlc-studio/reviews/critic-verdicts.md rows 2026-11-01 to 2026-11-29 (454, 433 and 99 verdict rounds over 333, 203 and 49 units in the three periods); decisions D0561 and D0565 to D0569; module sizes at v6.4.0 and v6.5.0 (critic.py 5417 to 7877 lines, lib/lanes.py 1025 to 2319). Operator 2026-11-29: raise the RFC and break it down for a fast-follow 6.5.1, since the extra token use is bad for users.
> **Date:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T11:25:14Z

## Summary

From run 21 (2026-11-21) the dollars per point of this repository's sprints rose from about $2.00-$2.90 (runs 7 to 20) to $6.75 (run 28), and priced tokens per point rose by the same factor (0.7M-1.1M to 2.4M), so it is not a price change. Points per unit held at about 3, so by our own sizing the work did not get bigger: the review loop did. Review rounds per unit rose from 1.36 to 2.13, rejections per unit from 0.32 to 1.0, and first-round approval fell from 55-91% to 6-30%. After 21 November 88-97% of rejections carried only [new] findings, whose first blocking item was usually a surviving mutant or an unpinned sentence (55%) or a docstring, help or changelog wording point (34-41%); rejections naming a regression fell from 25% to 3%. The extra 0.7 rejections per unit bought about 4 more caught regressions per 100 units in the bug sweep and 2 per 100 in the feature runs; release escapes did not fall (six bugs between sign and tag for 6.5, mostly flaws in the tests themselves). Each round costs a builder repair (builder calls per agent rose from 60-100 to 150-350), a full re-review of the whole unit diff, and orchestrator turns that re-read about 250k tokens of context each; agents per unit rose from 1-2 to 4.8 in run 28. The shipped skill carries the same loop to every project that uses it: the review brief's verdict contract lets a reviewer mark any [new] finding BLOCKING, so a test-thoroughness or wording gap holds Done and buys another round; a re-review brief judges the whole unit diff at the REJECT's tier, not the repair; and a high-risk unit's second seat re-reviews every repair. Users pay for those rounds in tokens. This RFC asks what should block, what a re-review judges, and how a project sees what its review spend buys, for a fast-follow 6.5.1. The solution review (opt-in, off by default) is not the cause: in run 28 its 7 units were approved first time 57% against 38%, took 1.9 delivery rounds against 2.3, and averaged 2.2M priced tokens a unit against 3.8M. RFC0069 (cache expiry on long waits) is a related open question and is not decided here.

## Design Options

- **A. A new origin tag, [gap], for a finding on the unit's own diff that is a test-thoroughness gap (a surviving mutant, an unpinned sentence or branch) or a wording point in a docstring, help page or changelog fragment. A [gap] never blocks: critic.py record refuses a BLOCKING item that quotes one. The builder fixes it inside the unit, and the unit moves to Done or Fixed once a commit naming it lands after the verdict and its criteria pass, with no further review round. Only [regression] and a [new] behaviour defect block.**
- **B. Keep the tags, and change only the brief's and the seat cards' words to say a test or wording gap should not block. No command enforces it.**
- **C. A re-review judges the repair: the rejoinder brief scopes the diff to the commits since the REJECT plus the prior round's probes, at the light tier unless a prior blocking finding was a [regression], and only the seat whose REJECT stands re-reviews. A high-risk unit's second seat is owed at round one only; a seat that approved with nothing blocking is not re-briefed for a repair.**
- **D. The sprint report gains a review-yield section: rounds per unit, rejections by kind ([regression], blocking [new], [gap]), regressions caught per 100 units, and dollars per point beside the last five signed runs, so a project can see what its review spend buys.**
- **E. Fewer orchestrator turns: one shipped command chains land, brief and accept, and the paperwork commit becomes a command. Larger; for 6.6.**

## Recommendation

A, C and D for 6.5.1, with the 6.5.1 cut; E is 6.6. A rather than B because a rule stated only in a brief is weak (LL0027): the record command is where it holds. A keeps D0561's intent, that a reviewer's gap is fixed inside the unit, without paying a review round to check it. C keeps independence: a fresh reviewer still judges every repair, on the repair. D makes the trade visible to every project rather than only to this one. Expected effect: rounds per unit back near 1.3 and regressions caught per 100 units no worse, against runs 21 to 26; and, for v6.5.1 as a whole with RFC0069's one-hour builder cache, dollars per point 13 to 23% below run 28's $6.75 (about $5.20 to $5.90), measured on 6.6's first runs (revised from near $3 by D0665). It does not return to $3, because orchestrator turns (26% of run 28's spend), 4.8 agents per unit and the growth of critic.py and lib/lanes.py are left for 6.6.

## Open Decisions

| # | Decision | Status |
| --- | --- | --- |
| D1 | Choose between: A. A new origin tag, [gap], for a finding on the unit's own diff that is a test-thoroughness gap (a surviving mutant, an unpinned sentence or branch) or a wording point in a docstring, help page or changelog fragment. A [gap] never blocks: critic.py record refuses a BLOCKING item that quotes one. The builder fixes it inside the unit, and the unit moves to Done or Fixed once a commit naming it lands after the verdict and its criteria pass, with no further review round. Only [regression] and a [new] behaviour defect block., B. Keep the tags, and change only the brief's and the seat cards' words to say a test or wording gap should not block. No command enforces it., C. A re-review judges the repair: the rejoinder brief scopes the diff to the commits since the REJECT plus the prior round's probes, at the light tier unless a prior blocking finding was a [regression], and only the seat whose REJECT stands re-reviews. A high-risk unit's second seat is owed at round one only; a seat that approved with nothing blocking is not re-briefed for a repair., D. The sprint report gains a review-yield section: rounds per unit, rejections by kind ([regression], blocking [new], [gap]), regressions caught per 100 units, and dollars per point beside the last five signed runs, so a project can see what its review spend buys. or E. Fewer orchestrator turns: one shipped command chains land, brief and accept, and the paperwork commit becomes a command. Larger; for 6.6. | Resolved: A, C and D for 6.5.1 (operator, D0659); B not taken; E is 6.6, carried by CR0672 |

## Decision

**Outcome:** Accepted, options A, C and D, on 2026-11-29 by the operator (D0659).

A finding that is only a test-thoroughness gap or a wording point is tagged [gap] and never blocks: `critic.py record` refuses a BLOCKING item that quotes one, and the unit closes once a commit naming the gap lands. A re-review judges the repair at the light tier, briefed only to the seat whose REJECT stands. The sprint report gains a review-yield section. B is not taken, because a rule only a brief states is weak (LL0027). E, fewer orchestrator turns, is 6.6 work carried by CR0672 (EP0326): its `sprint drive` and `drive step` are built but were little used in runs 16 to 28, so 6.6 starts by finding out why. v6.5.1 also takes BG1795 and BG1796 (D0660), so the meter that shows the saving reads correctly. The cut, US1360, records it in the TRD as ADR-016.

**Decomposed into:** EP0387 (US1354 to US1360).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
| 2026-11-29 | sdlc-studio | Accepted: D1 resolved to A, C and D (D0659); ADR-016 owed by US1360 |
| 2026-11-30 | sdlc-studio | Expected effect revised to 13 to 23% below $6.75 a point for v6.5.1 (D0665) |
