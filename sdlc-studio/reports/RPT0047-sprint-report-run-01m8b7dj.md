# Sprint Report: RUN-01M8B7DJ

## Goal

v6.5.0 is ready to tag with spend limits, delegated-signature evidence and a person-owned PRD, its pages matching the code

**Verdict: Judged achieved** - v6.5.0 is cut (US1330) with every batch unit Done or Fixed and the release bar met (48 open, all Low); the tag waits only on the release gate and CI

> **Run:** 2026-11-26T06:08:57Z to 2026-11-28T08:04:26Z (49.9h)
> **Verified on:** fcc2cb1f6fa120ca2c5623c076be812ae98ae069   **Fingerprint:** ebab171432692e88

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 101 | 101 | 1.0x | 33 of 33 delivered unit(s) |
| Minutes | 589.5 | 10819.7 | 18.35x | measured active minutes (spans or agent minutes) against their forecast, over the 33 of 33 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1128.9 | 2995.5 | 2.65x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0042, RPT0043, RPT0044, RPT0045, RPT0046), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 154,003,992 | 246,155,542 | 1.6x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 56,667,083 (input 20,450 x1, output 8,467,166 x5, cache write 5m 44,811,985 x1.25, cache write 1h 3,367,482 x2, cache read 1,410,493,172 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160) |
| Tokens | 18,811,452 | 56,667,083 | 3.01x | the whole run: forecast over 33 of 33 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 53 delegated total(s) supplied are not added |
| Priced per point | 1,524,792 | 2,437,184 | 1.6x | the Priced cost row over the 101 point(s) of the 33 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160) |
| Dollar cost | $616.02 | $681.72 | 1.11x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-12; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-12 |
| Dollars per point | $6.10 | $6.75 | 1.11x | the Dollar cost row over the 101 point(s) of the 33 delivered unit(s); price table effective 2026-11-12; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-12 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1764 | $6.40 estimated | 5.8 | 146.8 agent minutes | 186,252 | 773,495 agent tokens | 1,948,853 priced |
| BG1765 | $10.80 estimated | 11.7 | 271.8 agent minutes | 372,504 | 1,303,922 agent tokens | 3,429,821 priced |
| US1332 | $8.84 estimated | 17.5 | 145.3 agent minutes, split by points | 558,756 | 501,218 agent tokens, split by points | 3,364,061 priced, split by points |
| US1334 | $15.69 estimated | 17.5 | 268.1 agent minutes | 558,756 | 2,000,410 agent tokens | 4,922,642 priced |
| US1339 | $8.60 estimated | 17.5 | 165.1 agent minutes | 558,756 | 702,245 agent tokens | 2,933,617 priced |
| US1233 | $11.60 estimated | 17.5 | 345.4 agent minutes | 558,756 | 886,726 agent tokens | 4,049,697 priced |
| US1333 | $24.45 estimated | 17.5 | 302.0 agent minutes, 1 of 2 agent totals split by points | 558,756 | 1,752,761 agent tokens, 1 of 2 agent totals split by points | 9,061,962 priced, 1 of 2 agent totals split by points |
| US1337 | $8.95 estimated | 17.5 | 106.3 agent minutes | 558,756 | 431,935 agent tokens | 3,330,322 priced |
| US1340 | $1.64 estimated | 5.8 | 18.6 agent minutes, split by points | 186,252 | 117,385 agent tokens, split by points | 563,265 priced, split by points |
| US1336 | $13.08 estimated | 29.2 | 418.4 agent minutes | 931,260 | 736,900 agent tokens | 4,911,146 priced |
| US1338 | $13.03 estimated | 17.5 | 267.7 agent minutes | 558,756 | 1,124,701 agent tokens | 4,508,848 priced |
| US1335 | $13.54 estimated | 29.2 | 239.3 agent minutes | 931,260 | 1,538,652 agent tokens | 4,330,297 priced |
| US1294 | $12.95 estimated | 29.2 | 283.6 agent minutes | 931,260 | 1,550,063 agent tokens | 4,136,336 priced |
| US1295 | $10.07 estimated | 11.7 | 289.1 agent minutes | 372,504 | 871,429 agent tokens | 3,537,892 priced |
| US1234 | $7.76 estimated | 29.2 | 133.1 agent minutes | 931,260 | 508,090 agent tokens | 2,807,351 priced |
| US1235 | $14.05 estimated | 29.2 | 213.0 agent minutes | 931,260 | 1,544,070 agent tokens | 4,479,984 priced |
| US1341 | $4.15 estimated | 17.5 | 39.2 agent minutes | 558,756 | 284,191 agent tokens | 1,349,534 priced |
| US1342 | $8.55 estimated | 29.2 | 169.1 agent minutes | 931,260 | 688,139 agent tokens | 3,185,319 priced |
| US1343 | $5.42 estimated | 29.2 | 28.2 agent minutes | 931,260 | 349,619 agent tokens | 1,870,933 priced |
| US1330 | $12.94 estimated | 29.2 | 156.9 agent minutes | 931,260 | 1,059,212 agent tokens | 4,550,468 priced |
| US1344 | $21.76 estimated | 17.5 | 1775.0 agent minutes | 558,756 | 3,012,626 agent tokens | 6,552,219 priced |
| US1345 | $10.57 estimated | 17.5 | 989.8 agent minutes, split by points | 558,756 | 1,162,463 agent tokens, split by points | 3,463,691 priced, split by points |
| US1346 | $7.05 estimated | 11.7 | 659.9 agent minutes, split by points | 372,504 | 774,975 agent tokens, split by points | 2,309,127 priced, split by points |
| US1347 | $6.99 estimated | 17.5 | 240.6 agent minutes | 558,756 | 765,475 agent tokens | 2,207,098 priced |
| US1348 | $21.82 estimated | 17.5 | 1326.2 agent minutes | 558,756 | 2,412,811 agent tokens | 7,087,816 priced |
| BG1768 | $20.78 estimated | 17.5 | 580.4 agent minutes | 558,756 | 2,214,338 agent tokens | 6,727,415 priced |
| BG1773 | $5.52 estimated | 11.7 | 384.8 agent minutes | 372,504 | 378,643 agent tokens | 1,961,862 priced |
| US1349 | $5.47 estimated | 11.7 | 100.1 agent minutes | 372,504 | 427,380 agent tokens | 1,857,872 priced |
| US1350 | $4.94 estimated | 17.5 | 98.2 agent minutes | 558,756 | 403,992 agent tokens | 1,577,811 priced |
| US1351 | $4.47 estimated | 17.5 | 86.4 agent minutes | 558,756 | 401,995 agent tokens | 1,414,153 priced |
| US1352 | $5.19 estimated | 11.7 | 232.1 agent minutes | 372,504 | 476,304 agent tokens | 1,629,893 priced |
| US1353 | $4.17 estimated | 5.8 | 233.7 agent minutes | 186,252 | 378,748 agent tokens | 1,325,730 priced |
| BG1772 | $4.26 estimated | 5.8 | 105.8 agent minutes | 186,252 | 372,382 agent tokens | 1,675,069 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 20 | 70 |
| Delivered of the plan | 20 | 70 |
| Added mid-run and delivered | 13 of 13 added | 31 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 101.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1764 | 1 | 1 | delivered | 3 |
| BG1765 | 2 | 2 | delivered | 4 |
| US1332 | 3 | 3 | delivered | 2 |
| US1334 | 3 | 3 | delivered | 2 |
| US1339 | 3 | 3 | delivered | 3 |
| US1233 | 3 | 3 | delivered | 3 |
| US1333 | 3 | 3 | delivered | 4 |
| US1337 | 3 | 3 | delivered | 1 |
| US1340 | 1 | 1 | delivered | 2 |
| US1336 | 5 | 5 | delivered | 4 |
| US1338 | 3 | 3 | delivered | 2 |
| US1335 | 5 | 5 | delivered | 2 |
| US1294 | 5 | 5 | delivered | 1 |
| US1295 | 2 | 2 | delivered | 1 |
| US1234 | 5 | 5 | delivered | 1 |
| US1235 | 5 | 5 | delivered | 1 |
| US1341 | 3 | 3 | delivered | 1 |
| US1342 | 5 | 5 | delivered | 2 |
| US1343 | 5 | 5 | delivered | 1 |
| US1330 | 5 | 5 | delivered | 1 |
| US1344 | 3 | 3 | added - discharged carried at the review cap: BG1777; delivered | 4 |
| US1345 | 3 | 3 | added - no reason recorded; delivered | 2 |
| US1346 | 2 | 2 | added - no reason recorded; delivered | 2 |
| US1347 | 3 | 3 | added - no reason recorded; delivered | 1 |
| US1348 | 3 | 3 | added - no reason recorded; delivered | 2 |
| BG1768 | 3 | 3 | added - discharged carried at the review cap: BG1776; delivered | 3 |
| BG1773 | 2 | 2 | added - no reason recorded; delivered | 2 |
| US1349 | 2 | 2 | added - no reason recorded; delivered | 1 |
| US1350 | 3 | 3 | added - no reason recorded; delivered | 3 |
| US1351 | 3 | 3 | added - no reason recorded; delivered | 2 |
| US1352 | 2 | 2 | added - no reason recorded; delivered | 3 |
| US1353 | 1 | 1 | added - no reason recorded; delivered | 3 |
| BG1772 | 1 | 1 | added - the bar: BG1772 is a real open Low (critic.py raises on a declared seat card); fixed in the run rather than held out of git; delivered | 3 |

## Known issues handed over

3 open finding(s) raised in the run, 5 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0758 | medium | An irreversible action waits for the operator on its own, and the rest of an autonomous run keeps going - not-stop-ship, ruled by orchestrator |
| BG1786 | Low | Two `sprint lane return --agent` calls for one agent transcript count its priced spend twice in the run - not-stop-ship, ruled by orchestrator |
| BG1787 | Low | After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written - not-stop-ship, ruled by orchestrator |
| cost | close gap | RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost` |
| cache-read | close gap | RETRO0161: builder's cache-read share 50.8% is 10.4 points below its mean 61.2% over 5 signed page(s) (RPT0042, RPT0043, RPT0044, RPT0045, RPT0046), more than 10. The retro names builder under `## Cost` |
| retro-validate | close gap | - missing cache-read cause - the close recorded builder's cache-read share 50.8%, -10.4 points against its mean 61.2% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming builder that says why |
| gate | close gap | retro: batch retro RETRO0161 incomplete - missing cache-read cause - the close recorded builder's cache-read share 50.8%, -10.4 points against its mean 61.2% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming builder that says why |
| report-hold:index-drift | close gap | 1 index/indexes disagree with the tree - sdlc-studio/rfcs/_index.md: RFC0069 request-derivable |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M8B7DJ.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): v6.5.0 is ready to tag with spend limits, delegated-signature evidence and a person-owned PRD, its pages matching the code |
| open defects | defects vs goal | 0 BLOCKING, 48 leavable |
| batch | caller-check | 24 unit(s) of 33 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 56,667,083 |

Total 56,667,083, of which delegated 33,349,895. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (20 units); reviewer inherit (20 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $660.93 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $20.80 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from acd73b30-154a-4170-83eb-043073708d4b, 1289 subagent transcript(s); total agents 159, calls 9,534, priced 246,155,542. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 2,057 | 63,633,155 | 25.9% | 81.1% | 10.6% | 8.3% | 202,465 | 252,530 |
| builder | 37 | 3,645 | 99,175,775 | 40.3% | 50.8% | 30.5% | 18.7% | 15,958 | 144,829 |
| reviewer | 53 | 1,837 | 39,080,556 | 15.9% | 41.4% | 32.1% | 26.5% | 19,660 | 93,630 |
| repair | 11 | 871 | 19,039,777 | 7.7% | 52.2% | 30.7% | 17.1% | 15,810 | 119,531 |
| other | 57 | 1,124 | 25,226,279 | 10.2% | 51.3% | 29.3% | 19.4% | 38,219 | 120,311 |

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 81.1% | 81.2% | -0.1 points | 5 | RPT0042, RPT0043, RPT0044, RPT0045, RPT0046 |
| builder | 50.8% | 61.2% | -10.4 points | 5 | RPT0042, RPT0043, RPT0044, RPT0045, RPT0046 |
| reviewer | 41.4% | not available - no earlier signed page states this role's cache-read share | not available - no earlier signed page states this role's cache-read share | 0 | none |
| repair | 52.2% | 61.2% | -9.0 points | 5 | RPT0041, RPT0042, RPT0043, RPT0044, RPT0045 |
| other | 51.3% | 50.6% | +0.7 points | 5 | RPT0042, RPT0043, RPT0044, RPT0045, RPT0046 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 3,038,896 | 0 | 328,586 | 9.8% |
| builder | 7,349,482 | 16,838,523 | 0 | 69.6% |
| reviewer | 5,494,067 | 4,538,602 | 0 | 45.2% |
| repair | 1,491,227 | 3,180,364 | 0 | 68.1% |
| other | 4,993,234 | 926,486 | 0 | 15.7% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 3 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 46122746674/46104193230/46006619606 - 3 push-triggered run(s) on main in the run window |
| Lead time for changes | 48h 49m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 77 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 46122746674/46104193230/46006619606 - 3 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 46122746674/46104193230/46006619606 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0; window 2026-08-31 to 2026-11-28 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 186,252 | velocity-record |
| Minutes per point | 5.84 | measured on claude-opus-5-5: median of RETRO0131, RETRO0132, RETRO0133 |

**Solution review.** First-round approval and rounds per unit for the units that took a seat's
review of their approach before any code, beside the units that did not. A unit counts once the
delivery review has judged it in the run, a dropped or carried unit too, and is approved at its
first round when none of its delivery verdicts in the run is a REJECT. Delivery rounds count
verdict rows, as the Delivered table does, so a unit two seats approve counts two; solution review
rounds count the most verdicts any one seat recorded on a unit's approach in the run, so a panel
whose seats each give one verdict counts one. Priced tokens per unit is the mean, over the group's
units, of the priced tokens of the agents recorded against each unit.

| Group | Units | First-round approvals | Rate | Delivery rounds per unit | Solution review rounds per unit | Priced tokens per unit |
| --- | --- | --- | --- | --- | --- | --- |
| took a solution review | 7 | 4 | 57% | 1.9 | 1.0 | 2,189,433 |
| took none | 26 | 10 | 38% | 2.3 | not taken | 3,759,080 |

### Rulings

Persona seats ruled 11 time(s), 0 of them by citing a
precedent; the operator ruled 3 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

15 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 8 | 7 | 1 | 8 candidate catch(es) over 3 runs |
| links | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| markdown | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| neutrality | 1 | 1 | 0 | 2 candidate catch(es) over 3 runs |
| repo-writes | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| style | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| unit-tests | 2 | 2 | 0 | 2 candidate catch(es) over 3 runs |

### Lessons

23 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
| LC-010 | the push gate and CI disagree on the runner | graduating (CR0712) | 0 | 4 |
| LC-018 | a doc claim checked by reading | graduating (CR0643) | 3 | 104 |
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
| LC-033 | a bug groomed for a lane names its fragment | active | 0 | 0 |
| LC-034 | the page moves with the corpus | active | 0 | 0 |
| LC-035 | two seats' parallel REJECTs | active | 0 | 0 |
| LC-036 | rehearse through the gate host | active | 0 | 0 |
| LC-037 | the cut carries its exemption | active | 0 | 0 |
| LC-038 | Verify lines before the brief | active | 0 | 0 |
