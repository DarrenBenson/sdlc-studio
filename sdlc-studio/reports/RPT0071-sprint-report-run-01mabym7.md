# Sprint Report: RUN-01MABYM7

READY TO SIGN

## Goal

Users install SDLC Studio as a plugin on each harness, with native agents from one source and dated evidence.

**Verdict: Judged partial** - Native agents render from one source (US1477-US1479) and the evidence lane records dated runs, with Copilot CLI and Codex recorded as not run because they are not installed here. The plugin goal is not met: the Claude Code plugin loads no skill from a checkout without symlinks (BG2120) and US1474/US1475 return to the backlog; the reviewer-family follow-ons (US1240-US1242) and US1421 were not built because builder worktrees were refused on this host. US1473's AC3 was reworded under a provisional pick made for Darren Benson while he was away, not his ruling.

**Cost:** $69.09, $1.69 per point (price-table dollars, complete); previous signed run RUN-01MAAV49: $43.32, $0.8331 per point (price-table dollars, complete)

> **Run:** 2026-12-21T09:17:08Z to 2026-12-22T02:15:59Z (17.0h)
> **Verified on:** b800b003fc577c794ea73d006047348a4e4997ff   **Fingerprint:** 8b1147420e3a223f

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 41 | 41 | 1.0x | 21 of 21 delivered unit(s) |
| Minutes | 1388.6 | 1103.0 | 0.79x | measured active minutes (spans or agent minutes) against their forecast, over the 21 of 21 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 410.0 | 1018.9 | 2.49x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0066, RPT0067, RPT0068, RPT0069, RPT0070), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $72.80 | $69.09 | 0.95x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $1.78 | $1.69 | 0.95x | the Dollar cost row over the 41 point(s) of the 21 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 18,201,253 | 29,832,820 | 1.64x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 8,104,322 (input 2,954 x1, output 877,008 x5, cache write 5m 5,731,669 x1.25, cache write 1h 1,492,691 x2, cache read 152,948,582 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0180, RETRO0181, RETRO0182, RETRO0183, RETRO0184) |
| Tokens | 8,420,416 | 8,104,322 | 0.96x | the whole run: forecast over 21 of 21 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 32 delegated total(s) supplied are not added |
| Priced per point | 443,933 | 727,630 | 1.64x | the Priced (comparison unit) row over the 41 point(s) of the 21 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0180, RETRO0181, RETRO0182, RETRO0183, RETRO0184) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2105 | $2.58 estimated | 101.6 | 243.8 agent minutes | 616,128 | 456,447 agent tokens | 1,749,255 priced |
| BG2109 | $0.8787 estimated | 67.7 | 95.0 agent minutes, split by points | 410,752 | 246,083 agent tokens, split by points | 525,289 priced, split by points |
| BG2110 | $0.2659 estimated | 33.9 | 5.4 agent minutes, split by points | 205,376 | 73,028 agent tokens, split by points | 158,494 priced, split by points |
| BG2111 | $0.4393 estimated | 33.9 | 47.5 agent minutes, split by points | 205,376 | 123,042 agent tokens, split by points | 262,645 priced, split by points |
| BG2112 | $0.1527 estimated | 33.9 | 6.3 agent minutes, split by points | 205,376 | 31,817 agent tokens, split by points | 99,546 priced, split by points |
| BG2113 | $0.1527 estimated | 33.9 | 6.3 agent minutes, split by points | 205,376 | 31,816 agent tokens, split by points | 99,546 priced, split by points |
| BG2114 | $0.1527 estimated | 33.9 | 6.3 agent minutes, split by points | 205,376 | 31,816 agent tokens, split by points | 99,546 priced, split by points |
| BG2115 | $0.7976 estimated | 101.6 | 16.1 agent minutes, split by points | 616,128 | 219,084 agent tokens, split by points | 475,481 priced, split by points |
| US1476 | $0.2959 estimated | 101.6 | 9.3 agent minutes, split by points | 616,128 | 52,506 agent tokens, split by points | 192,142 priced, split by points |
| US1477 | $0.4983 estimated | 101.6 | 3.2 agent minutes, split by points | 616,128 | 71,499 agent tokens, split by points | 342,798 priced, split by points |
| US1478 | $1.01 estimated | 101.6 | 163.0 agent minutes, 1 of 2 agent totals split by points | 616,128 | 167,778 agent tokens, 1 of 2 agent totals split by points | 671,297 priced, 1 of 2 agent totals split by points |
| US1479 | $0.3749 estimated | 101.6 | 2.3 agent minutes, split by points | 616,128 | 53,089 agent tokens, split by points | 257,908 priced, split by points |
| US1480 | $0.2500 estimated | 67.7 | 1.5 agent minutes, split by points | 410,752 | 35,392 agent tokens, split by points | 171,938 priced, split by points |
| US1481 | $0.2499 estimated | 67.7 | 1.5 agent minutes, split by points | 410,752 | 35,392 agent tokens, split by points | 171,938 priced, split by points |
| US1482 | $0.3525 estimated | 33.9 | 34.4 agent minutes, split by points | 205,376 | 59,949 agent tokens, split by points | 234,850 priced, split by points |
| US1414 | $1.48 estimated | 67.7 | 132.1 agent minutes, split by points | 410,752 | 290,936 agent tokens, split by points | 1,013,262 priced, split by points |
| US1415 | $0.7380 estimated | 33.9 | 66.0 agent minutes, split by points | 205,376 | 145,468 agent tokens, split by points | 506,631 priced, split by points |
| US1239 | $2.38 estimated | 169.2 | 150.4 agent minutes, split by points | 1,026,880 | 570,814 agent tokens, split by points | 1,501,961 priced, split by points |
| BG2116 | $0.3218 estimated | 33.9 | 17.7 agent minutes | 205,376 | 66,775 agent tokens | 206,159 priced |
| BG2117 | $0.4393 estimated | 33.9 | 47.5 agent minutes, split by points | 205,376 | 123,042 agent tokens, split by points | 262,645 priced, split by points |
| BG2119 | $0.4393 estimated | 33.9 | 47.5 agent minutes, split by points | 205,376 | 123,042 agent tokens, split by points | 262,644 priced, split by points |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 9 | 15 |
| Delivered of the plan | 8 | 13 |
| Added mid-run and delivered | 13 of 21 added | 28 |
| Dropped | 9 | 25 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 41.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2105 | 3 | 3 | delivered | 2 |
| BG2108 | 2 | 2 | dropped - carried at the review cap: BG2118 | 2 |
| BG2109 | 2 | 2 | delivered | 1 |
| BG2110 | 1 | 1 | delivered | 2 |
| BG2111 | 1 | 1 | delivered | 2 |
| BG2112 | 1 | 1 | delivered | 1 |
| BG2113 | 1 | 1 | delivered | 1 |
| BG2114 | 1 | 1 | delivered | 1 |
| BG2115 | 3 | 3 | delivered | 2 |
| US1474 | 2 | 2 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 2 |
| US1475 | 3 | 3 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 2 |
| US1476 | 3 | 3 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1477 | 3 | 3 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1478 | 3 | 3 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 2 |
| US1479 | 3 | 3 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1480 | 2 | 2 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1481 | 2 | 2 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1482 | 1 | 1 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 2 |
| US1483 | 2 | 2 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 2 |
| US1414 | 2 | 2 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1415 | 1 | 1 | added - run 3 scope per D0736, refined in 7cae64856; delivered | 1 |
| US1421 | 1 | 1 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 0 |
| US1473 | 2 | 2 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 2 |
| US1239 | 5 | 5 | added - run 3 scope per D0736, CR0732 merged into CR0698; delivered | 2 |
| US1240 | 5 | 5 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 0 |
| US1241 | 3 | 3 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 0 |
| US1242 | 5 | 5 | dropped - called at this point: Builder subagents in a worktree of this repo are now refused (the repository is not trusted for worktree isolation on this host), so US1240, US1241, US1242 and US1421 cannot be built, nor can the US1473, US1474 and US1483 repairs; they return to the backlog for run 4. | 0 |
| BG2116 | 1 | 1 | added - push gate noise one over; blocks the push; delivered | 1 |
| BG2117 | 1 | 1 | added - scheduled corpus-verify red, read before the push; delivered | 1 |
| BG2119 | 1 | 1 | added - main red on the retired-surface stamp check after 200d22acf; delivered | 2 |

## Known issues handed over

4 open finding(s) raised in the run, 3 close gap(s), 0 carried unit(s); 4 handed to the next run, 3 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 5, gap 1, pre-existing 1, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2120 | Medium | The Claude Code plugin installs with no skill from a checkout that does not keep symlinks - deferred, ruled by Claude (orchestrator) |
| cost | close gap | RETRO0185: $1.69 per gate-cleared point ($69.09 over 41 point(s), price-table dollars, complete) is 2.02 x the baseline $0.8331 per point, the median of the price-table dollars per point of the 5 most recent earlier signed run(s) whose pages state one on the current cost basis (RUN-01MA245S, RUN-01MA0PHX, RUN-01MA2AYC, RUN-01MA5K5R, RUN-01MAAV49); partial: 1 of those pages state partial dollars, a lower bound (RUN-01MA0PHX), so the median may fall short, over 1.5 x. Per unit (priced input-equivalent tokens, priced span): BG2105 25,368,231; BG2109 5,661,173; BG2110 6,208,515; BG2111 5,661,173; BG2112 1,597,281; BG2113 1,597,281; BG2114 1,607,135; BG2115 6,138,588; US1476 8,526,447; US1477 12,831,662; US1478 19,323,468; US1479 7,351,894; US1480 7,351,894; US1481 7,351,894; US1482 18,505,044; US1414 13,935,958; US1415 13,935,958; US1239 17,777,499; BG2116 2,462,755; BG2117 6,021,922; BG2119 NOT MEASURED; unattributed remainder 0, clamped from -159,382,952: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost` |
| checklist | close gap | known-issues: 1 batch unit(s) the run cannot end over: US1473 (Ready) - unanswered delivery REJECT - findings NONE filed |
| report-hold:unanswered-review | close gap | 1 batch unit(s) whose review is unanswered - US1473: Ready - unanswered delivery REJECT |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2118 | Low | BG2108 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator) |
| BG2121 | Low | A repair round briefed at the light tier moves a unit Done that conformance then refuses for want of a full-tier review - deferred, ruled by Claude (orchestrator) |
| BG2122 | Low | US1473 reached the review cap on a CR0793 criteria count its source did not reproduce - deferred, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0743) | 2026-12-22T03:05:17Z | 8b1147420e3a223f |

Signing records the principal, the date and this report's fingerprint against RUN-01MABYM7.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 3 seat(s), no seat matched the author; partial: Users install SDLC Studio as a plugin on each harness, with native agents from one source and dated evidence. |
| BG2120 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 1 BLOCKING, 4 leavable |
| batch | caller-check | 18 unit(s) of 21 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 8,104,322 |

Total 8,104,322, of which delegated 3,859,348. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (9 units); reviewer inherit (9 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $49.45 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $19.65 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 7b1a080f-8dee-56a2-8d3a-bb94fc36b1c4, 32 subagent transcript(s); total agents 33, calls 1,399, priced 29,832,820; $69.09 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 360 | 10,759,334 | 36.1% | 65.0% | 27.7% | 7.2% | 100,446 | 198,547 |
| builder | 11 | 481 | 9,722,939 | 32.6% | 45.2% | 37.5% | 17.3% | 29,790 | 97,470 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 4 | 139 | 2,075,254 | 7.0% | 46.3% | 30.7% | 23.0% | 29,983 | 72,746 |
| other | 17 | 419 | 7,275,293 | 24.4% | 40.4% | 39.6% | 20.0% | 29,334 | 75,665 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 71,632,028 tokens, $29.04; builder on claude-sonnet-5-5: 47,219,252 tokens, $15.05; repair on claude-sonnet-5-5: 10,207,130 tokens, $3.19; other on claude-opus-5-5: 27,908,973 tokens, $20.41; other on claude-sonnet-5-5: 4,085,521 tokens, $1.41.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 65.0% | 74.6% | -9.6 points | 5 | RPT0067, RPT0066, RPT0068, RPT0069, RPT0070 |
| builder | 45.2% | 52.6% | -7.4 points | 5 | RPT0052, RPT0057, RPT0058, RPT0061, RPT0069 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | 46.3% | 48.3% | -2.0 points | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 40.4% | 38.3% | +2.1 points | 5 | RPT0067, RPT0066, RPT0068, RPT0069, RPT0070 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 429,189 | 0 | 1,063,502 | 71.2% |
| builder | 1,212,164 | 1,704,343 | 0 | 58.4% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 347,490 | 162,683 | 0 | 31.9% |
| other | 1,483,803 | 821,186 | 0 | 35.6% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 1 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 50821871816 - 1 push-triggered run(s) on main in the run window |
| Lead time for changes | 17h 23m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 32 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 50821871816 - 1 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 50821871816 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-24 to 2026-12-22 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 33.85 | measured on the newest rows, which name no single model: 5 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167, RETRO0169, RETRO0170 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 26
- Verdict rows per judged unit: 1.50
- REJECTs: 10, of which 2 name a [regression], 9 a [new] marked BLOCKING and 9 a [gap]
- Units whose REJECTs named a [regression]: 2 of 26, 7.7 per hundred judged units
- Bugs the run filed: 7, 0.27 per judged unit; gaps left recorded rather than filed: 70

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MA245S | RPT0067 | 2026-12-17 | $0.6884 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0067.json |
| RUN-01MA0PHX | RPT0066 | 2026-12-17 | $0.2907 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0066.json |
| RUN-01MA2AYC | RPT0068 | 2026-12-17 | $2.29 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0068.json |
| RUN-01MA5K5R | RPT0069 | 2026-12-20 | $2.49 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0069.json |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| this run | this page | not signed | $1.69 | price table effective 2026-11-30 | - | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

13 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 7 | 0 | 7 | 1 candidate catch(es) over 3 runs |
| links | 1 | 1 | 0 | 2 candidate catch(es) over 3 runs |
| markdown | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| message-refs | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| style | 1 | 0 | 1 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| unit-tests | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 6 |
| LC-019 | a push-gate guard the per-commit run skips | graduating (CR0713) | 0 | 3 |
| LC-020 | git and harness state a test leaks | active | 0 | 0 |
| LC-021 | lane paperwork the landing refuses | graduating (CR0740) | 0 | 3 |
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
| LC-033 | a bug groomed for a lane names its fragment | graduating (CR0791) | 0 | 3 |
| LC-034 | the page moves with the corpus | active | 0 | 0 |
| LC-035 | two seats' parallel REJECTs | active | 0 | 0 |
| LC-036 | rehearse through the gate host | active | 0 | 0 |
| LC-037 | the cut carries its exemption | active | 0 | 0 |
| LC-038 | Verify lines before the brief | active | 0 | 0 |
| LC-039 | rehearse the commit's own selection | active | 0 | 0 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 4 |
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
| LC-068 | pin the sentence an upgrade note exists to say | active | 0 | 1 |
| LC-069 | a supported state change is tested through every consumer | active | 0 | 1 |
