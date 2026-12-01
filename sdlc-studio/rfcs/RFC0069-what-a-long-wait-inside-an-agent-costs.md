# RFC-0069: What a long wait inside an agent costs once its prompt cache expires, and whether builders and round-two reviewers should avoid one

> **Status:** Delivered
> **Decomposed-into:** EP0383, EP0387
> **Date:** 2026-11-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M89MN1 - raised during the run, 2026-11-25T21:34:17Z

## Summary

A builder waits 20 to 40 minutes on the full suite inside its own context, and a reviewer is resumed for round two after its unit's repair is built and landed, often an hour or more later. If the cache has expired by then, the next turn writes the whole context again: 158k to 226k tokens on average in run twenty-six (RPT0045), at $5 or $8 per million on Opus against $0.20 to read, 25 to 40 times the price. In run twenty-seven two builders' 40-minute suite runs timed out and the push gate judged the suite instead, so that wait bought nothing. The Claude-in-Foundry cost session recorded on 2026-11-24 (Controlling Claude Costs in Foundry) made the same point about switching models mid-session: each model keeps its own cache, so a switch writes the context again at 12.5 to 50 times the read price.

## Design Options

- **A. Measure first: the cost anatomy splits each agent's cache writes into growth (new turns) and re-writes after a gap longer than the cache lifetime, from the timestamps it already reads.**
- **B. A builder hands the full suite to the push gate and runs only the test modules its change selects.**
- **C. Round two goes to a fresh agent of the same seat, briefed with its own round-one verdict, instead of a resume. This needs a ruling, since `lane accept` takes a round-two verdict only from the reviewer whose REJECT stands.**
- **D. Keep resumes, but resume inside the cache lifetime, or use the one-hour cache where the wait is known to be long.**

## Recommendation

A first. B, C and D each trade cost against something (B against the builder's own evidence, C against the same-reviewer rule), and the size of the saving decides whether that trade is worth making.

## Open Decisions

| # | Decision | Status |
| --- | --- | --- |
| D1 | Choose between: A. Measure first: the cost anatomy splits each agent's cache writes into growth (new turns) and re-writes after a gap longer than the cache lifetime, from the timestamps it already reads., B. A builder hands the full suite to the push gate and runs only the test modules its change selects., C. Round two goes to a fresh agent of the same seat, briefed with its own round-one verdict, instead of a resume. This needs a ruling, since `lane accept` takes a round-two verdict only from the reviewer whose REJECT stands. or D. Keep resumes, but resume inside the cache lifetime, or use the one-hour cache where the wait is known to be long. | Resolved: A (D0635, EP0383) and D for builders in 6.5.1 (operator, D0663); B and C not taken |

## Decision

**Outcome:** Accepted on 2026-11-29 by the operator (D0663): option A, taken for 6.5 by D0635 and delivered by EP0383, and option D for builders, delivered in 6.5.1 by US1361.

A's measurement changed the picture this RFC began from. Of the ~$126 run 28 spent re-caching after the five-minute expiry, about $3 followed a builder's long command, the wait B targets; about $122 followed a resume after an agent's turn had ended, builders sent back for a repair (mean gap 34 minutes to 2.6 hours) and reviewers resumed for round two (mean 3.9 hours). Re-priced at a one-hour cache, builders save about $22-33 a run like 28 and repairs $7-8, while reviewers cost $17-23 more, since their gaps run past the hour and a one-hour write costs 1.6 times a five-minute one. So the shipped builder definition, which builders and repairs run under, sets Claude Code's one-hour cache and the reviewer keeps the default. B is not taken, as it targets about $3 a run. C is not taken: RFC0070's light re-review (D0659) already narrows the reviewer resumes. The cut, US1360, records it in the TRD as ADR-017.

**Decomposed into:** EP0383 (A) and US1361 in EP0387 (D).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-25 | sdlc-studio | Filed |
| 2026-11-29 | sdlc-studio | Accepted: D1 resolved to A and D for builders (D0663); ADR-017 owed by US1360 |
