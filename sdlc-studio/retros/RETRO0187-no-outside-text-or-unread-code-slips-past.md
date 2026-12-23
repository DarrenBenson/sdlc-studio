# RETRO-0187: No outside text or unread code slips past a review, and the held approvals are complete

> **Date:** 2026-12-22
> **Run:** RUN-01MAESWE
> **Batch:** BG2143, US1219, US1240, US1241, BG2108, BG2132, BG2134, BG2141, BG2144, BG2145, US1473, BG2149, BG2151, BG2140, BG2156, BG2159, BG2163, BG2165, BG2148, BG2147, BG2168, BG2171, BG2172, BG2158, BG2173, BG2174, BG2162, BG2169, BG2170, BG2160, BG2161, BG2142, BG2139, BG2164, BG2150, BG2154, BG2176, BG2177, BG2178

## Keep

- One lane for all repairs of a review batch, with each unit's planted faults rerun after the last edit: a repair that broke an earlier one was seen in the lane and not after the gate.
- Reviewers who drove the shipped commands on the path beside the repair. Every blocker after round 1 came from such a run, and none from reading the diff.
- A model that runs every short order of the steps against what should be true. For the run mark (BG2171) it took 9,837 orders in under a minute and found a damaged file that 47 tests had passed.
- Changing the approach at the second rejection: CI reuse stopped trying to see skips and takes nothing by reference under `--full`, and the fence stopped judging quotes.

## Stop

- Taking a reviewer's suggested fix as proven. The string prefix rule for BG2160 was the reviewer's own suggestion, and it leaked both ways; its owner said so a round later.
- Clearing a record on one route and restoring it on the others (BG2150). Each review found one more route. It held once the mark named the run that delivered the unit.
- Writing a random check that skips the inputs it cannot judge. The fence check passed over every title that held no words to compare, and those were the leak.
- Filing the fix of a capped unit as a new unit with its own cap: ten units were carried at the cap, and the fence bugs took four identities each (BG2142, BG2160, BG2169, BG2173 and BG2139, BG2161, BG2170, BG2174).

## Try

- [LC-005] When a repair is rejected a second time for a case beside the first, do not add the case: replace the rule with one that reads the state and not the route, and test the routes as a list.
- [LC-039] List every changelog fragment a carried unit declares in its claims before landing. The land refused one hand-in for a missing claim after the wait had begun.
- Plan the review of high-risk repairs with both seats' first verdicts recorded together, so an APPROVE given beside a REJECT is not given twice.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2133 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2146 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2152 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2153 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2155 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2157 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2166 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2167 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| BG2175 | not-stop-ship | Claude (orchestrator) | 2026-12-22 |
| LC-039 | deferred | Claude (orchestrator) | 2026-12-22 |
| LC-069 | deferred | Claude (orchestrator) | 2026-12-22 |
