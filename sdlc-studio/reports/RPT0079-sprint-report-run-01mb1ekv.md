# Sprint Report: RUN-01MB1EKV

READY TO SIGN

## Goal

An operator driving a run gets correct refusals, briefs, hand-backs and checks where the tool misleads today

**Verdict: Judged partial** - Every one of the 12 bugs an independent judge ran was wrong before the run and is right after it; seven more were only read. Two outputs still mislead where two reviewers judge one high-risk unit: lane run --repair says no REJECT answers a landing when one does (BG2280), and critic record says a repair is not converging when two seats reject the first delivery (BG2283).

**Cost:** $41.45, $1.48 per point (price-table dollars, partial, a lower bound: a model or total is left unpriced or under-priced); previous signed run RUN-01MAYEFF: $89.33, $2.29 per point (price-table dollars, partial, a lower bound: a model or total is left unpriced or under-priced)

> **Run:** 2026-12-29T17:53:13Z to 2026-12-30T16:35:15Z (22.7h)
> **Verified on:** f00aae0ef319ddabf9c970bf75a6ed3298c4a11c   **Fingerprint:** f0781062fed24fc6

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 28 | 28 | 1.0x | 22 of 22 delivered unit(s) |
| Minutes | 914.8 | 191.9 | 0.21x | measured active minutes (spans or agent minutes) against their forecast, over the 21 of 22 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1170.9 | 1362.0 | 1.16x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0074, RPT0075, RPT0076, RPT0077, RPT0078), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $63.15 | $41.45 | 0.66x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; a lower bound, a floor, not the whole: sha256:12f64ff7ec6e lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.26 | $1.48 | 0.66x | the Dollar cost row over the 28 point(s) of the 22 delivered unit(s); price table effective 2026-12-22; a lower bound, as the Dollar cost row says; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 15,788,192 | 17,269,954 | 1.09x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 6,006,342 (input 1,060 x1, output 550,411 x5, cache write 5m 4,703,408 x1.25, cache write 1h 751,463 x2, cache read 71,346,525 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; a floor, not the whole: sha256:12f64ff7ec6e lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0188, RETRO0189, RETRO0190, RETRO0191, RETRO0192) |
| Tokens | 7,546,336 | 6,006,342 | 0.8x | the whole run: forecast over 22 of 22 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 21 delegated total(s) supplied are not added |
| Priced per point | 563,864 | 616,784 | 1.09x | the Priced (comparison unit) row over the 28 point(s) of the 22 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0188, RETRO0189, RETRO0190, RETRO0191, RETRO0192) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2240 | $0.1995 estimated | 33.9 | 2.8 agent minutes, split by points | 269,512 | 41,438 agent tokens, split by points | 123,485 priced, split by points |
| BG2255 | $0.1995 estimated | 33.9 | 2.8 agent minutes, split by points | 269,512 | 41,438 agent tokens, split by points | 123,484 priced, split by points |
| BG2273 | $0.3989 estimated | 67.7 | 5.6 agent minutes, split by points | 539,024 | 82,876 agent tokens, split by points | 246,969 priced, split by points |
| BG2275 | $0.1995 estimated | 33.9 | 2.8 agent minutes, split by points | 269,512 | 41,438 agent tokens, split by points | 123,484 priced, split by points |
| BG2276 | $0.3770 estimated | 33.9 | 5.5 agent minutes, split by points | 269,512 | 95,603 agent tokens, split by points | 230,981 priced, split by points |
| BG2266 | $0.3770 estimated | 33.9 | 5.5 agent minutes, split by points | 269,512 | 95,603 agent tokens, split by points | 230,980 priced, split by points |
| BG2279 | $0.3770 estimated | 33.9 | 5.5 agent minutes, split by points | 269,512 | 95,603 agent tokens, split by points | 230,980 priced, split by points |
| BG2238 | $0.7540 estimated | 67.7 | 11.0 agent minutes, split by points | 539,024 | 191,205 agent tokens, split by points | 461,961 priced, split by points |
| BG2237 | $0.3770 estimated | 33.9 | 5.5 agent minutes, split by points | 269,512 | 95,602 agent tokens, split by points | 230,980 priced, split by points |
| BG2253 | $0.3400 estimated | 33.9 | 11.0 agent minutes, split by points | 269,512 | 62,236 agent tokens, split by points | 224,177 priced, split by points |
| BG2256 | $0.3400 estimated | 33.9 | 11.0 agent minutes, split by points | 269,512 | 62,236 agent tokens, split by points | 224,177 priced, split by points |
| BG2265 | $0.3400 estimated | 33.9 | 11.0 agent minutes, split by points | 269,512 | 62,235 agent tokens, split by points | 224,177 priced, split by points |
| BG2267 | $0.3400 estimated | 33.9 | 11.0 agent minutes, split by points | 269,512 | 62,235 agent tokens, split by points | 224,176 priced, split by points |
| BG2244 | $0.2709 estimated | 33.9 | 7.3 agent minutes, split by points | 269,512 | 50,449 agent tokens, split by points | 177,972 priced, split by points |
| BG2272 | $0.5417 estimated | 67.7 | 14.5 agent minutes, split by points | 539,024 | 100,898 agent tokens, split by points | 355,944 priced, split by points |
| BG2268 | $0.1675 estimated | 33.9 | 7.9 agent minutes, split by points | 269,512 | 34,790 agent tokens, split by points | 101,040 priced, split by points |
| BG2269 | $0.1675 estimated | 33.9 | 7.9 agent minutes, split by points | 269,512 | 34,790 agent tokens, split by points | 101,040 priced, split by points |
| BG2271 | $0.1675 estimated | 33.9 | 7.9 agent minutes, split by points | 269,512 | 34,789 agent tokens, split by points | 101,040 priced, split by points |
| BG2278 | $0.1675 estimated | 33.9 | 7.9 agent minutes, split by points | 269,512 | 34,789 agent tokens, split by points | 101,040 priced, split by points |
| US1409 | $1.94 estimated | 101.6 | 28.6 agent minutes, split by points | 808,536 | 513,857 agent tokens, split by points | 1,145,525 priced, split by points |
| US1410 | $1.29 estimated | 67.7 | 19.1 agent minutes, split by points | 539,024 | 342,571 agent tokens, split by points | 763,684 priced, split by points |
| BG2284 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2284 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2284 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2284 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 19 | 22 |
| Delivered of the plan | 19 | 22 |
| Added mid-run and delivered | 3 of 3 added | 6 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 28.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2240 | 1 | 1 | delivered | 2 |
| BG2255 | 1 | 1 | delivered | 1 |
| BG2273 | 2 | 2 | delivered | 1 |
| BG2275 | 1 | 1 | delivered | 1 |
| BG2276 | 1 | 1 | delivered | 1 |
| BG2266 | 1 | 1 | delivered | 1 |
| BG2279 | 1 | 1 | delivered | 1 |
| BG2238 | 2 | 2 | delivered | 1 |
| BG2237 | 1 | 1 | delivered | 1 |
| BG2253 | 1 | 1 | delivered | 2 |
| BG2256 | 1 | 1 | delivered | 1 |
| BG2265 | 1 | 1 | delivered | 1 |
| BG2267 | 1 | 1 | delivered | 1 |
| BG2244 | 1 | 1 | delivered | 1 |
| BG2272 | 2 | 2 | delivered | 2 |
| BG2268 | 1 | 1 | delivered | 2 |
| BG2269 | 1 | 1 | delivered | 1 |
| BG2271 | 1 | 1 | delivered | 1 |
| BG2278 | 1 | 1 | delivered | 1 |
| US1409 | 3 | 3 | added - discharged carried at the review cap: BG2281, ruling D0784; delivered | 5 |
| US1410 | 2 | 2 | added - D0783: Darren Benson added the security scanner check to v6.9; delivered | 2 |
| BG2284 | 1 | 1 | added - the push gate on 32afaefc2 is red on it: the scanner lane's folder is on neither list; delivered | 1 |

## Known issues handed over

3 open finding(s) raised in the run, 4 close gap(s), 0 carried unit(s); 4 handed to the next run, 3 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 1, gap 2, pre-existing 2, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| cache-read | close gap | RETRO0193: builder's cache-read share 35.0% is 13.3 points below its mean 48.3% over 5 signed page(s) (RPT0058, RPT0061, RPT0069, RPT0071, RPT0072), more than 10. The retro names builder under `## Cost` |
| retro-validate | close gap | - missing cache-read cause - the close recorded builder's cache-read share 35.0%, -13.3 points against its mean 48.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming builder that says why |
| gate | close gap | retro: batch retro RETRO0193 incomplete - missing cache-read cause - the close recorded builder's cache-read share 35.0%, -13.3 points against its mean 48.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming builder that says why |
| unpriced | close gap | BG2284: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2284 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2280 | Low | lane run refuses a repair when another seat approves after the REJECT - not-stop-ship, ruled by Claude (orchestrator) |
| BG2282 | Low | The scanner lane passes over a missing staged file when git cannot say what is staged - not-stop-ship, ruled by Claude (orchestrator) |
| BG2283 | Low | critic record says a unit was rejected twice when two seats reject the same delivery - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0765) | 2026-12-30T16:37:17Z | f0781062fed24fc6 |

Signing records the principal, the date and this report's fingerprint against RUN-01MB1EKV.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 1 seat(s), no seat matched the author; partial: An operator driving a run gets correct refusals, briefs, hand-backs and checks where the tool misleads today |
| open defects | defects vs goal | 0 BLOCKING, 4 leavable |
| batch | caller-check | 22 unit(s) of 22 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 6,006,342 |

Total 6,006,342, of which delegated 2,176,681. Coverage: 1 session(s); a floor, not the whole: sha256:12f64ff7ec6e lost records a reading had counted, which are carried forward, and records written after it and lost before the next reading cannot be recovered;
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (19 units); reviewer inherit (19 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $28.09 |
| claude-sonnet-5-6 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $13.36 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from c09f05ce-47de-5b0c-9ca3-e536c5646416, 15 subagent transcript(s); total agents 16, calls not available, priced 17,269,954; $41.45 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 76 | 2,031,634 | 11.8% | 60.1% | 28.9% | 11.0% | 366,664 | 164,501 |
| builder | 6 | 207 | 8,097,880 | 46.9% | 35.0% | 47.6% | 17.4% | 31,718 | 151,760 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 9 | 125 | 3,958,024 | 22.9% | 28.8% | 51.2% | 20.0% | 31,115 | 104,041 |
| carried forward | 0 | not available | 3,182,416 | 18.4% | 61.0% | 28.8% | 10.2% | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-6: 12,546,903 tokens, $5.68; builder on claude-sonnet-5-6: 31,696,751 tokens, $13.36; other on claude-opus-5-6: 13,163,495 tokens, $13.56; carried forward on claude-opus-5-6: 19,945,718 tokens, $8.85.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 60.1% | 56.1% | +4.0 points | 5 | RPT0074, RPT0075, RPT0076, RPT0077, RPT0078 |
| builder | 35.0% | 48.3% | -13.3 points | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 28.8% | 35.9% | -7.1 points | 5 | RPT0074, RPT0075, RPT0076, RPT0077, RPT0078 |
| carried forward | 61.0% | 58.2% | +2.8 points | 2 | RPT0077, RPT0078 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 228,804 | 0 | 64,389 | 22.0% |
| builder | 1,126,233 | 1,955,118 | 0 | 63.5% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 1,107,390 | 514,667 | 0 | 31.7% |
| carried forward | not available | not available | not available | not available |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 4 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 4 commit(s) on main inside the run window |
| Lead time for changes | 20h 29m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 4 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-10-02 to 2026-12-30 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 22
- Verdict rows per judged unit: 1.41
- REJECTs: 7, of which 1 name a [regression], 6 a [new] marked BLOCKING and 4 a [gap]
- Units whose REJECTs named a [regression]: 1 of 22, 4.5 per hundred judged units
- Bugs the run filed: 5, 0.23 per judged unit; gaps left recorded rather than filed: 15

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| RUN-01MAGDKE | RPT0074 | 2026-12-23 | $1.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0074.json |
| RUN-01MAR010 | RPT0076 | 2026-12-27 | $2.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0076.json |
| RUN-01MAWE1G | RPT0077 | 2026-12-28 | $1.23 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | sdlc-studio/reports/RPT0077.json |
| RUN-01MAYEFF | RPT0078 | 2026-12-29 | $2.29 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | sdlc-studio/reports/RPT0078.json |
| this run | this page | not signed | $1.48 | price table effective 2026-12-22; a lower bound, as the Dollar cost row says | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 31; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: every one of 31 verdict row(s) names a model the family table lists.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 31 | 7 | 1 |

High-risk units reviewed by a different family: 0 of 2. Same family: none.
Family unknown: US1409, US1410. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 2 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| budgets | 1 | 0 | 1 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| gate | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| markdown-payload | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| style | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| unit-tests | 1 | 0 | 1 | 3 candidate catch(es) over 3 runs |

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
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 1 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
| LC-066 | a bug's criteria assert the invariant its Impact states | active | 0 | 0 |
| LC-067 | each review seat gets its own helper folder and brief | active | 0 | 0 |
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0801) | 0 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0801) | 0 | 2 |
