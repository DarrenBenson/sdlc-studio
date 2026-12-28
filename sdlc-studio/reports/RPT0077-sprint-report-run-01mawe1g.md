# Sprint Report: RUN-01MAWE1G

READY TO SIGN

## Goal

Shipped commands finish every sprint step, a run's cost counts the right sessions once, and TypeScript release gates run faster

**Verdict: Judged partial** - Partial. A run's cost now counts every session its stamps name, and says when it is only a floor. A session forked from another is still counted twice (BG2254). TypeScript release gates run faster by sharing test runs: in one real project, ten lines take 7 seconds where they took 61. They still skip no story in the three real projects tried. Most sprint steps now finish by a shipped command, but two do not: a REJECT recorded by hand, and returning a lane that has not landed. Both were rejected three times, their code was taken out, and BG2262 and BG2263 carry them.

**Cost:** $91.32, $1.23 per point (price-table dollars, partial, a lower bound: a model or total is left unpriced or under-priced); previous signed run RUN-01MAR010: $78.94, $2.63 per point (price-table dollars, complete)

> **Run:** 2026-12-27T19:17:00Z to 2026-12-28T13:03:46Z (17.8h)
> **Verified on:** f2c7aa02e33833d7b3daecfdaf840e7be76552d6   **Fingerprint:** 0a9fcb7cb974d14e

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 74 | 74 | 1.0x | 25 of 25 delivered unit(s) |
| Minutes | 2505.0 | NOT MEASURED - no unit carries a measured time (an In Progress span or agent minutes) | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 25 of 25 unit(s) planned or added and not dropped; no unit carries both a forecast and a measured time |
| Wall-clock span | 1395.7 | 1066.8 | 0.76x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0072, RPT0073, RPT0074, RPT0075, RPT0076), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $211.07 | $91.32 | 0.43x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; a lower bound, a floor, not the whole: sha256:efab05357415 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.85 | $1.23 | 0.43x | the Dollar cost row over the 74 point(s) of the 25 delivered unit(s); price table effective 2026-12-22; a lower bound, as the Dollar cost row says; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 52,768,438 | 41,725,960 | 0.79x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 12,576,163 (input 2,222 x1, output 1,483,646 x5, cache write 5m 9,805,704 x1.25, cache write 1h 1,284,591 x2, cache read 194,791,955 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; a floor, not the whole: sha256:efab05357415 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0185, RETRO0187, RETRO0188, RETRO0189, RETRO0190) |
| Tokens | 19,943,888 | 12,576,163 | 0.63x | the whole run: forecast over 25 of 25 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 713,087 | 563,864 | 0.79x | the Priced (comparison unit) row over the 74 point(s) of the 25 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0185, RETRO0187, RETRO0188, RETRO0189, RETRO0190) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2236 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2236 --agent A` |
| BG2246 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T19:17:27Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T19:17:27Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2246 --agent A` |
| US1255 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1255 --agent A` |
| US1376 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1376 --agent A` |
| US1377 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T22:14:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T22:14:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1377 --agent A` |
| US1378 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1378 --agent A` |
| US1380 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T22:14:54Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1380 --agent A` |
| US1381 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1381 --agent A` |
| US1382 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1382 --agent A` |
| US1383 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1383 --agent A` |
| US1384 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1384 --agent A` |
| US1385 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1385 --agent A` |
| US1387 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1387 --agent A` |
| US1388 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 269,512 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1388 --agent A` |
| US1389 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 269,512 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1389 --agent A` |
| US1390 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T19:17:39Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1390 --agent A` |
| US1400 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1400 --agent A` |
| US1401 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T22:14:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T22:14:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1401 --agent A` |
| US1402 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 1,347,560 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1402 --agent A` |
| US1416 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T20:24:48Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1416 --agent A` |
| US1417 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1417 --agent A` |
| US1418 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1418 --agent A` |
| US1419 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 808,536 | NOT MEASURED - its span opened at 2026-12-27T22:14:36Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1419 --agent A` |
| BG2247 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 539,024 | NOT MEASURED - its span opened at 2026-12-27T19:17:55Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2247 --agent A` |
| BG2248 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | 269,512 | NOT MEASURED - its span opened at 2026-12-27T22:15:08Z is still open (a lane briefed and never returned, or a unit not yet finished), so its time is unknown, not 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2248 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 27 | 77 |
| Delivered of the plan | 25 | 74 |
| Added mid-run and delivered | 0 of 1 added | 0 |
| Dropped | 3 | 6 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 74.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2236 | 5 | 5 | delivered | 2 |
| BG2246 | 5 | 5 | delivered | 2 |
| US1255 | 5 | 5 | delivered | 2 |
| US1376 | 3 | 3 | delivered | 1 |
| US1377 | 2 | 2 | delivered | 2 |
| US1378 | 5 | 5 | delivered | 1 |
| US1379 | 1 | 1 | dropped - carried at the review cap: BG2263 | 3 |
| US1380 | 2 | 2 | delivered | 1 |
| US1381 | 2 | 2 | delivered | 1 |
| US1382 | 2 | 2 | delivered | 2 |
| US1383 | 5 | 5 | delivered | 1 |
| US1384 | 3 | 3 | delivered | 3 |
| US1385 | 3 | 3 | delivered | 1 |
| US1386 | 2 | 2 | dropped - carried at the review cap: BG2262 | 3 |
| US1387 | 2 | 2 | delivered | 1 |
| US1388 | 1 | 1 | delivered | 1 |
| US1389 | 1 | 1 | delivered | 1 |
| US1390 | 3 | 3 | delivered | 3 |
| US1400 | 3 | 3 | delivered | 2 |
| US1401 | 5 | 5 | delivered | 1 |
| US1402 | 5 | 5 | delivered | 1 |
| US1416 | 2 | 2 | delivered | 2 |
| US1417 | 2 | 2 | delivered | 1 |
| US1418 | 2 | 2 | delivered | 3 |
| US1419 | 3 | 3 | delivered | 2 |
| BG2247 | 2 | 2 | delivered | 2 |
| BG2248 | 1 | 1 | delivered | 1 |
| BG2252 | 3 | 3 | dropped - carried at the review cap: BG2264 | 3 |

## Known issues handed over

10 open finding(s) raised in the run, 27 close gap(s), 0 carried unit(s); 30 handed to the next run, 7 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 4, gap 12, pre-existing 0, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2262 | Medium | US1386 did not converge in review: round 3 REJECT findings - deferred, ruled by Claude (orchestrator) |
| BG2263 | Medium | US1379 did not converge in review: round 3 REJECT findings - deferred, ruled by Claude (orchestrator) |
| BG2264 | Medium | BG2252 did not converge in review: round 3 REJECT findings - deferred, ruled by Claude (orchestrator) |
| cache-read | close gap | RETRO0191: orchestrator's cache-read share 50.2% is 10.7 points below its mean 60.9% over 5 signed page(s) (RPT0072, RPT0073, RPT0074, RPT0075, RPT0076), more than 10. The retro names orchestrator under `## Cost` |
| unpriced | close gap | BG2236: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2236 --agent A` |
| unpriced | close gap | BG2246: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2246 --agent A` |
| unpriced | close gap | US1255: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1255 --agent A` |
| unpriced | close gap | US1376: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1376 --agent A` |
| unpriced | close gap | US1377: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1377 --agent A` |
| unpriced | close gap | US1378: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1378 --agent A` |
| unpriced | close gap | US1380: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1380 --agent A` |
| unpriced | close gap | US1381: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1381 --agent A` |
| unpriced | close gap | US1382: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1382 --agent A` |
| unpriced | close gap | US1383: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1383 --agent A` |
| unpriced | close gap | US1384: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1384 --agent A` |
| unpriced | close gap | US1385: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1385 --agent A` |
| unpriced | close gap | US1387: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1387 --agent A` |
| unpriced | close gap | US1388: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1388 --agent A` |
| unpriced | close gap | US1389: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1389 --agent A` |
| unpriced | close gap | US1390: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1390 --agent A` |
| unpriced | close gap | US1400: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1400 --agent A` |
| unpriced | close gap | US1401: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1401 --agent A` |
| unpriced | close gap | US1402: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1402 --agent A` |
| unpriced | close gap | US1416: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1416 --agent A` |
| unpriced | close gap | US1417: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1417 --agent A` |
| unpriced | close gap | US1418: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1418 --agent A` |
| unpriced | close gap | US1419: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1419 --agent A` |
| unpriced | close gap | BG2247: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2247 --agent A` |
| unpriced | close gap | BG2248: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2248 --agent A` |
| report-hold:index-drift | close gap | 1 index/indexes disagree with the tree - sdlc-studio/change-requests/_index.md: CR0793 request-derivable |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2253 | Low | lane land without an agent id leaves a remade worktree's fresh agent out of the cost - not-stop-ship, ruled by Claude (orchestrator) |
| BG2254 | Low | The cost view counts a copied session twice and calls another tool's spend a difference - not-stop-ship, ruled by Claude (orchestrator) |
| BG2255 | Low | drive's wait on a landing leaves out the time the gate host may take - not-stop-ship, ruled by Claude (orchestrator) |
| BG2256 | Low | A repair moved up a tier can be built above the tier that reviews it - not-stop-ship, ruled by Claude (orchestrator) |
| BG2257 | Low | install.ps1's header leaves out Grok Build - not-stop-ship, ruled by Claude (orchestrator) |
| BG2258 | Low | A lesson class glob with \*\* does not match a file directly in its folder - not-stop-ship, ruled by Claude (orchestrator) |
| CR0802 | Low | The slow steps of a run: review briefs, the plan and the paperwork close - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0765) | 2026-12-28T13:19:46Z | 0a9fcb7cb974d14e |

Signing records the principal, the date and this report's fingerprint against RUN-01MAWE1G.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 3 clause(s), 1 seat(s), no seat matched the author; partial: Shipped commands finish every sprint step; partial: a run's cost counts the right sessions once; achieved: TypeScript release gates run faster |
| BG2262 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG2263 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG2264 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 3 BLOCKING, 13 leavable |
| batch | caller-check | 25 unit(s) of 25 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 12,576,163 |

Total 12,576,163, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s); a floor, not the whole: sha256:efab05357415 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered;
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (27 units); reviewer inherit (27 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $54.70 |
| claude-sonnet-5-6 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $36.62 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 1898f51a-06ca-5769-813a-67345cbc0264, 25 subagent transcript(s); total agents 25, calls not available, priced 41,725,960; $91.32 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 136 | 5,259,222 | 12.6% | 50.2% | 39.2% | 10.6% | 363,238 | 201,518 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 24 | 877 | 34,361,855 | 82.4% | 45.3% | 35.7% | 19.0% | 59,659 | 188,605 |
| carried forward | 0 | not available | 2,104,882 | 5.0% | 60.9% | 24.1% | 15.0% | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-6: 27,518,339 tokens, $15.76; other on claude-opus-5-6: 37,255,791 tokens, $33.08; other on claude-sonnet-5-6: 129,459,607 tokens, $36.62; carried forward on claude-opus-5-6: 13,134,381 tokens, $5.86.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 50.2% | 60.9% | -10.7 points | 5 | RPT0072, RPT0073, RPT0074, RPT0075, RPT0076 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 45.3% | 29.5% | +15.8 points | 5 | RPT0072, RPT0073, RPT0074, RPT0075, RPT0076 |
| carried forward | 60.9% | not available - no earlier signed page states this role's cache-read share | not available - no earlier signed page states this role's cache-read share | 0 | none |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 430,059 | 0 | 601,034 | 58.3% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 5,380,618 | 4,425,086 | 0 | 45.1% |
| carried forward | not available | not available | not available | not available |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 8 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 8 commit(s) on main inside the run window |
| Lead time for changes | 16h 56m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 8 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-30 to 2026-12-28 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 269,512 | velocity-record |
| Minutes per point | 33.85 | measured on the newest rows, which name no single model: 5 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167, RETRO0169, RETRO0170 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 28
- Verdict rows per judged unit: 1.75
- REJECTs: 22, of which 6 name a [regression], 16 a [new] marked BLOCKING and 14 a [gap]
- Units whose REJECTs named a [regression]: 3 of 28, 10.7 per hundred judged units
- Bugs the run filed: 16, 0.57 per judged unit; gaps left recorded rather than filed: 46

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| RUN-01MAGDKE | RPT0074 | 2026-12-23 | $1.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0074.json |
| RUN-01MAR010 | RPT0076 | 2026-12-27 | $2.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0076.json |
| this run | this page | not signed | $1.23 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 49; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: every one of 49 verdict row(s) names a model the family table lists.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 49 | 22 | 5 |

High-risk units reviewed by a different family: 0 of 1. Same family: none.
Family unknown: US1382. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 6 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

9 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| budgets | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| gate | 2 | 0 | 2 | delete candidate: 5 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| markdown-payload | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| style | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| unit-tests | 3 | 2 | 1 | 2 candidate catch(es) over 3 runs |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0801) | 0 | 6 |
| LC-019 | a push-gate guard the per-commit run skips | graduating (CR0801) | 0 | 3 |
| LC-020 | git and harness state a test leaks | active | 0 | 0 |
| LC-021 | lane paperwork the landing refuses | graduating (CR0676) | 0 | 3 |
| LC-022 | hand-in outside the lane folder | active | 0 | 0 |
| LC-023 | census missed by a narrow commit | active | 0 | 0 |
| LC-024 | second seat past the joint cap | active | 0 | 0 |
| LC-025 | mutant test outside Affects | active | 0 | 0 |
| LC-026 | a builder samples the modules it edits | active | 0 | 0 |
| LC-027 | a self-check recorded out of band | active | 0 | 0 |
| LC-028 | a criterion's premise is probed before it is written | active | 0 | 0 |
| LC-029 | a docs-only repair still mutates its unit's declared tests | active | 0 | 0 |
| LC-030 | a high-risk carry round briefs both seats at once | active | 0 | 0 |
| LC-031 | the paperwork commit stages every file a recorded row cites | active | 0 | 0 |
| LC-032 | a builder adding a timing test runs the census before hand-in | active | 0 | 0 |
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0801) | 0 | 3 |
| LC-034 | the page moves with the corpus | active | 0 | 0 |
| LC-035 | two seats' parallel REJECTs | active | 0 | 0 |
| LC-036 | rehearse through the gate host | active | 0 | 0 |
| LC-037 | the cut carries its exemption | active | 0 | 0 |
| LC-038 | Verify lines before the brief | active | 0 | 0 |
| LC-039 | rehearse the commit's own selection | graduating (CR0801) | 0 | 2 |
| LC-040 | commit a REJECT row before its light re-review | active | 0 | 0 |
| LC-041 | accept every Medium before the cut writes its notes | active | 0 | 0 |
| LC-042 | re-read the red run before the push | active | 0 | 0 |
| LC-043 | carry frictions as one change request | active | 0 | 0 |
| LC-044 | price a handed-over run per session | active | 0 | 0 |
| LC-045 | search by claim before scoping a notes fix | active | 0 | 0 |
| LC-046 | judge the bar after the move | active | 0 | 0 |
| LC-047 | price a long run by its sessions | active | 0 | 0 |
| LC-048 | count a derived record against its source | active | 0 | 0 |
| LC-049 | check the hand-in shape before the prewarm | active | 0 | 0 |
| LC-050 | a whole-goal seat answer needs a ruling | active | 0 | 0 |
| LC-051 | a spec claim pins its own row | graduating (CR0801) | 0 | 5 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |
| LC-057 | select the hygiene and census tests whenever a test module changes | active | 0 | 0 |
| LC-058 | re-rule the story a bug fix contradicts in the same unit | active | 0 | 0 |
| LC-059 | run out-of-Affects mutants by hand and record them apart | active | 0 | 0 |
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 0 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
| LC-066 | a bug's criteria assert the invariant its Impact states | active | 0 | 0 |
| LC-067 | each review seat gets its own helper folder and brief | active | 0 | 0 |
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0801) | 0 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0801) | 0 | 2 |
