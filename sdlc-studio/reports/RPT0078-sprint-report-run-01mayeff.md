# Sprint Report: RUN-01MAYEFF

READY TO SIGN

## Goal

An agent reads project text as data in every brief and command, and tests are budgeted before they are written.

**Verdict: Judged partial** - Project text is marked as data in every brief and in the plain output of every command; JSON output is not marked. The planner sees each unit's tests by tier before they are written; the builder's brief does not state that budget, and the figure limits nothing.

**Cost:** $89.33, $2.29 per point (price-table dollars, partial, a lower bound: a model or total is left unpriced or under-priced); previous signed run RUN-01MAWE1G: $91.32, $1.23 per point (price-table dollars, partial, a lower bound: a model or total is left unpriced or under-priced)

> **Run:** 2026-12-28T13:44:10Z to 2026-12-29T16:58:49Z (27.2h)
> **Verified on:** 7e44eb80958ec2bba74342afdff1dea2ffa0785a   **Fingerprint:** 897a7f6f440d51af

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 39 | 39 | 1.0x | 14 of 14 delivered unit(s) |
| Minutes | 1320.3 | 4609.5 | 3.49x | measured active minutes (spans or agent minutes) against their forecast, over the 14 of 14 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 735.7 | 1634.7 | 2.22x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0073, RPT0074, RPT0075, RPT0076, RPT0077), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $87.96 | $89.33 | 1.02x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; a lower bound, a floor, not the whole: sha256:3604522ce6b4 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.26 | $2.29 | 1.02x | the Dollar cost row over the 39 point(s) of the 14 delivered unit(s); price table effective 2026-12-22; a lower bound, as the Dollar cost row says; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 21,990,696 | 40,539,620 | 1.84x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 11,947,264 (input 2,300 x1, output 1,244,329 x5, cache write 5m 9,349,550 x1.25, cache write 1h 1,351,085 x2, cache read 199,265,674 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; a floor, not the whole: sha256:3604522ce6b4 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0187, RETRO0188, RETRO0189, RETRO0190, RETRO0191) |
| Tokens | 10,510,968 | 11,947,264 | 1.14x | the whole run: forecast over 14 of 14 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 563,864 | 1,039,477 | 1.84x | the Priced (comparison unit) row over the 39 point(s) of the 14 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0187, RETRO0188, RETRO0189, RETRO0190, RETRO0191) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2264 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 75.4 | 808,536 | 3,404,082 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2264 --agent A` |
| BG2262 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 74.2 | 539,024 | 3,396,157 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2262 --agent A` |
| BG2263 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 80.0 | 269,512 | 3,441,432 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2263 --agent A` |
| US1488 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 209.4 | 1,347,560 | 5,940,718 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1488 --agent A` |
| US1489 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 1144.2 | 1,347,560 | 2,695,082 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1489 --agent A` |
| US1490 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 1144.3 | 1,347,560 | 2,695,082 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1490 --agent A` |
| US1486 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 174.4 | 1,347,560 | 5,461,852 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1486 --agent A` |
| US1487 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 174.4 | 808,536 | 5,461,852 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1487 --agent A` |
| BG2242 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 44.9 | 269,512 | 2,590,411 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2242 --agent A` |
| BG2254 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 44.9 | 539,024 | 2,590,411 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2254 --agent A` |
| BG2257 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 44.9 | 269,512 | 2,590,411 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2257 --agent A` |
| BG2258 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 44.9 | 269,512 | 2,590,411 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2258 --agent A` |
| US1491 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 209.4 | 808,536 | 5,940,096 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1491 --agent A` |
| BG2274 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 1144.3 | 539,024 | 2,693,132 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2274 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 19 | 42 |
| Delivered of the plan | 12 | 34 |
| Added mid-run and delivered | 2 of 2 added | 5 |
| Dropped | 7 | 8 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 39.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2264 | 3 | 3 | delivered | 2 |
| BG2262 | 2 | 2 | delivered | 1 |
| BG2263 | 1 | 1 | delivered | 2 |
| US1488 | 5 | 5 | delivered | 1 |
| US1489 | 5 | 5 | delivered | 4 |
| US1490 | 5 | 5 | delivered | 3 |
| US1486 | 5 | 5 | delivered | 2 |
| US1487 | 3 | 3 | delivered | 2 |
| BG2237 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2238 | 2 | 2 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2240 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2242 | 1 | 1 | delivered | 1 |
| BG2244 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2253 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2254 | 2 | 2 | delivered | 2 |
| BG2255 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2256 | 1 | 1 | dropped - moved to run 4: the printing function took this run's budget, ruled by the project's coordinator on 2026-12-29 | 0 |
| BG2257 | 1 | 1 | delivered | 1 |
| BG2258 | 1 | 1 | delivered | 1 |
| US1491 | 3 | 3 | added - US1488 split: over the size limit at 8 points; delivered | 1 |
| BG2274 | 2 | 2 | added - Found in this run's review of US1488; US1490 edits the same lines of drive and sprint; delivered | 2 |

## Known issues handed over

13 open finding(s) raised in the run, 14 close gap(s), 0 carried unit(s); 14 handed to the next run, 13 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 1, gap 5, pre-existing 9, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| unpriced | close gap | BG2264: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2264 --agent A` |
| unpriced | close gap | BG2262: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2262 --agent A` |
| unpriced | close gap | BG2263: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2263 --agent A` |
| unpriced | close gap | US1488: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1488 --agent A` |
| unpriced | close gap | US1489: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1489 --agent A` |
| unpriced | close gap | US1490: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1490 --agent A` |
| unpriced | close gap | US1486: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1486 --agent A` |
| unpriced | close gap | US1487: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1487 --agent A` |
| unpriced | close gap | BG2242: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2242 --agent A` |
| unpriced | close gap | BG2254: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2254 --agent A` |
| unpriced | close gap | BG2257: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2257 --agent A` |
| unpriced | close gap | BG2258: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2258 --agent A` |
| unpriced | close gap | US1491: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1491 --agent A` |
| unpriced | close gap | BG2274: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2274 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2265 | Low | A look in a named worktree misreads three edges: a root copy with no criteria, where it ran, and a project in a subdirectory - not-stop-ship, ruled by Claude (orchestrator) |
| BG2266 | Low | A repair brief quotes one seat's rejection where two seats rejected the same round - not-stop-ship, ruled by Claude (orchestrator) |
| BG2267 | Low | lane accept cannot resume a hand-copied approval whose finding holds a pipe or a bare URL - not-stop-ship, ruled by Claude (orchestrator) |
| BG2268 | Low | A hook that sets exit status 5 takes a green from a batched pytest run - not-stop-ship, ruled by Claude (orchestrator) |
| BG2269 | Low | Two tests of the pytest batch miss a case: pytest-cov installed, and records counted by kind - not-stop-ship, ruled by Claude (orchestrator) |
| BG2270 | Low | The cost view counts a copied call twice in dollars once the parent's transcript is gone - not-stop-ship, ruled by Claude (orchestrator) |
| BG2271 | Low | A lesson glob with nine or more double stars takes seconds to refuse a path - not-stop-ship, ruled by Claude (orchestrator) |
| BG2272 | Low | A unit carried twice stops at the rejoinder when two of its rejections are unanswered - not-stop-ship, ruled by Claude (orchestrator) |
| BG2273 | Low | Drive step names the wrong unit or none when it cannot place a reviewer's hand-back - not-stop-ship, ruled by Claude (orchestrator) |
| BG2275 | Low | Drive can end a wave with a waiting unit never started - not-stop-ship, ruled by Claude (orchestrator) |
| BG2276 | Low | Sprint plan ends in a traceback when the worklist file is missing - not-stop-ship, ruled by Claude (orchestrator) |
| BG2278 | Low | The weekly corpus job lacks markdown-it-py so two criteria of US1005 fail there - not-stop-ship, ruled by Claude (orchestrator) |
| BG2279 | Low | Sprint sign repeats its refusal line once for each checklist item it holds - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0765) | 2026-12-29T17:00:34Z | 897a7f6f440d51af |

Signing records the principal, the date and this report's fingerprint against RUN-01MAYEFF.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 1 seat(s), no seat matched the author; partial: An agent reads project text as data in every brief and command; partial: tests are budgeted before they are written |
| open defects | defects vs goal | 0 BLOCKING, 20 leavable |
| batch | caller-check | 14 unit(s) of 14 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 11,947,264 |

Total 11,947,264, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s); a floor, not the whole: sha256:3604522ce6b4 lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered;
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (19 units); reviewer inherit (19 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $56.36 |
| claude-sonnet-5-6 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $32.97 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from e541a42f-16d4-5fad-b274-a9e66add529f, 18 subagent transcript(s); total agents 19, calls not available, priced 40,539,620; $89.33 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 155 | 5,123,717 | 12.6% | 57.3% | 30.0% | 12.7% | 366,348 | 194,472 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 18 | 617 | 21,510,348 | 53.1% | 43.1% | 39.1% | 17.8% | 87,420 | 161,215 |
| carried forward | 0 | not available | 13,905,554 | 34.3% | 55.5% | 32.0% | 12.5% | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-6: 30,272,831 tokens, $14.62; other on claude-opus-5-6: 27,255,506 tokens, $29.34; other on claude-sonnet-5-6: 72,980,040 tokens, $19.08; carried forward on claude-opus-5-6: 29,080,689 tokens, $12.40; carried forward on claude-sonnet-5-6: 51,623,872 tokens, $13.90.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 57.3% | 56.8% | +0.5 points | 5 | RPT0073, RPT0074, RPT0075, RPT0076, RPT0077 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 43.1% | 32.9% | +10.2 points | 5 | RPT0073, RPT0074, RPT0075, RPT0076, RPT0077 |
| carried forward | 55.5% | 60.9% | -5.4 points | 1 | RPT0077 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 471,161 | 0 | 297,539 | 38.7% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 3,434,782 | 3,288,273 | 0 | 48.9% |
| carried forward | not available | not available | not available | not available |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 2 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 52548416128/52540037215 - 2 push-triggered run(s) on main in the run window |
| Lead time for changes | 24h 37m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 3 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 52548416128/52540037215 - 2 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 52548416128/52540037215 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-10-01 to 2026-12-29 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 14
- Verdict rows per judged unit: 1.79
- REJECTs: 10, of which 6 name a [regression], 6 a [new] marked BLOCKING and 10 a [gap]
- Units whose REJECTs named a [regression]: 5 of 14, 35.7 per hundred judged units
- Bugs the run filed: 15, 1.07 per judged unit; gaps left recorded rather than filed: 46

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| RUN-01MAGDKE | RPT0074 | 2026-12-23 | $1.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0074.json |
| RUN-01MAR010 | RPT0076 | 2026-12-27 | $2.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0076.json |
| RUN-01MAWE1G | RPT0077 | 2026-12-28 | $1.23 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | sdlc-studio/reports/RPT0077.json |
| this run | this page | not signed | $2.29 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 25; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: every one of 25 verdict row(s) names a model the family table lists.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 25 | 10 | 0 |
| unknown | 0 | 0 | 2 |

High-risk units reviewed by a different family: 0 of 1. Same family: none.
Family unknown: US1489. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 1 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

1 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| budgets | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| gate | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| markdown-payload | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| style | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| unit-tests | 1 | 1 | 0 | 3 candidate catch(es) over 3 runs |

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
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 1 | 1 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
| LC-066 | a bug's criteria assert the invariant its Impact states | active | 0 | 0 |
| LC-067 | each review seat gets its own helper folder and brief | active | 0 | 0 |
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0801) | 0 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0801) | 0 | 2 |
