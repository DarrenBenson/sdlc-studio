# Sprint Report: RUN-01MA5K5R

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Every open bug is fixed, so v6.8 starts well under its bar of fewer than ten

**Verdict: Judged partial** - 19 of 20 units Fixed and three Low bugs open, well under the bar of ten; BG2087 stays open, carried, its findings fixed by BG2099

**Cost:** $107.21, $2.38 per point (price-table dollars, complete); previous signed run RUN-01MA2AYC: $6.86, $2.29 per point (price-table dollars, complete)

> **Run:** 2026-12-18T22:21:53Z to 2026-12-20T19:02:32Z (44.7h)
> **Verified on:** 089fa40806d9fbe5002dc28d3eb888715e3d34d0   **Fingerprint:** 48f5992de9a92c9e

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 45 | 45 | 1.0x | 19 of 19 delivered unit(s) |
| Minutes | 1354.1 | 8202.9 | 6.06x | measured active minutes (spans or agent minutes) against their forecast, over the 14 of 19 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 450.0 | 2680.7 | 5.96x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0064, RPT0065, RPT0066, RPT0067, RPT0068), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $91.52 | $107.21 | 1.17x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $2.03 | $2.38 | 1.17x | the Dollar cost row over the 45 point(s) of the 19 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 22,880,700 | 35,840,578 | 1.57x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 10,088,844 (input 3,478 x1, output 1,117,327 x5, cache write 5m 7,598,942 x1.25, cache write 1h 1,369,097 x2, cache read 180,135,939 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0177, RETRO0179, RETRO0180, RETRO0181, RETRO0182) |
| Tokens | 9,241,920 | 10,088,844 | 1.09x | the whole run: forecast over 19 of 19 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 14 delegated total(s) supplied are not added |
| Priced per point | 508,460 | 796,457 | 1.57x | the Priced (comparison unit) row over the 45 point(s) of the 19 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0177, RETRO0179, RETRO0180, RETRO0181, RETRO0182) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2082 | $9.89 estimated | 169.2 | 751.0 agent minutes | 1,026,880 | 738,910 agent tokens | 3,570,908 priced |
| BG1989 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 1829.8 | 205,376 | 5,623,983 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1989 --agent A` |
| BG2000 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2000 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2000 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2000 --agent A` |
| BG2049 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2049 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2049 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2049 --agent A` |
| BG2057 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2057 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2057 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2057 --agent A` |
| BG2080 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2080 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2080 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2080 --agent A` |
| BG2081 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2081 --delegated-minutes M` | 205,376 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2081 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2081 --agent A` |
| BG2083 | $6.62 estimated | 101.6 | 752.6 agent minutes | 616,128 | 670,130 agent tokens | 2,229,710 priced |
| BG2084 | $10.91 estimated | 169.2 | 2235.2 agent minutes | 1,026,880 | 1,386,022 agent tokens | 3,440,513 priced |
| BG2085 | $5.79 estimated | 169.2 | 1784.8 agent minutes | 1,026,880 | 627,953 agent tokens | 1,898,123 priced |
| BG2095 | $3.22 estimated | 67.7 | 163.3 agent minutes | 410,752 | 339,825 agent tokens | 1,037,861 priced |
| BG2096 | $2.02 estimated | 67.7 | 101.0 agent minutes | 410,752 | 186,194 agent tokens | 675,557 priced |
| BG2086 | $2.49 estimated | 101.6 | 45.5 agent minutes | 616,128 | 152,240 agent tokens | 919,409 priced |
| BG2094 | $8.57 estimated | 169.2 | 174.8 agent minutes | 1,026,880 | 792,546 agent tokens | 3,013,199 priced |
| BG2098 | $0.9700 estimated | 33.9 | 33.2 agent minutes | 205,376 | 89,121 agent tokens | 321,341 priced |
| BG2089 | $1.21 estimated | 67.7 | 37.7 agent minutes | 410,752 | 95,584 agent tokens | 411,796 priced |
| BG2088 | $1.17 estimated | 67.7 | 34.9 agent minutes | 410,752 | 89,035 agent tokens | 407,951 priced |
| BG2097 | $0.7069 estimated | 33.9 | 31.9 agent minutes | 205,376 | 60,628 agent tokens | 243,026 priced |
| BG2099 | $3.46 estimated | 101.6 | 227.1 agent minutes | 616,128 | 372,840 agent tokens | 1,124,894 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 19 | 45 |
| Delivered of the plan | 18 | 42 |
| Added mid-run and delivered | 1 of 1 added | 3 |
| Dropped | 1 | 3 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 45.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2082 | 5 | 5 | delivered | 3 |
| BG2087 | 3 | 3 | dropped - carried at the review cap: BG2099 | 3 |
| BG1989 | 1 | 1 | delivered | 2 |
| BG2000 | 1 | 1 | delivered | 2 |
| BG2049 | 1 | 1 | delivered | 2 |
| BG2057 | 1 | 1 | delivered | 2 |
| BG2080 | 1 | 1 | delivered | 3 |
| BG2081 | 1 | 1 | delivered | 3 |
| BG2083 | 3 | 3 | delivered | 2 |
| BG2084 | 5 | 5 | delivered | 2 |
| BG2085 | 5 | 5 | delivered | 2 |
| BG2095 | 2 | 2 | delivered | 2 |
| BG2096 | 2 | 2 | delivered | 1 |
| BG2086 | 3 | 3 | delivered | 1 |
| BG2094 | 5 | 5 | delivered | 2 |
| BG2098 | 1 | 1 | delivered | 1 |
| BG2089 | 2 | 2 | delivered | 1 |
| BG2088 | 2 | 2 | delivered | 1 |
| BG2097 | 1 | 1 | delivered | 1 |
| BG2099 | 3 | 3 | added - BG2087's review-cap carry: the run's goal is every open bug fixed, so its carry is fixed in the same run; delivered | 2 |

## Known issues handed over

1 open finding(s) raised in the run, 11 close gap(s), 0 carried unit(s); 11 handed to the next run, 1 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 0, gap 2, pre-existing 0, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| cost | close gap | RETRO0183: $2.38 per gate-cleared point ($107.21 over 45 point(s), price-table dollars, complete) is 2.66 x the baseline $0.8942 per point, the median of the price-table dollars per point of the 4 most recent earlier signed run(s) whose pages state one on the current cost basis (RUN-01M9ZQN0, RUN-01MA245S, RUN-01MA0PHX, RUN-01MA2AYC); partial: 1 of those pages state partial dollars, a lower bound (RUN-01MA0PHX), so the median may fall short; 1 earlier run(s) filed on another cost basis left out (RUN-01M9Y2N9), over 1.5 x. Per unit (priced input-equivalent tokens, priced span): BG2082 18,743,710; BG1989 18,021,245; BG2000 NOT MEASURED; BG2049 NOT MEASURED; BG2057 NOT MEASURED; BG2080 NOT MEASURED; BG2081 NOT MEASURED; BG2083 14,740,764; BG2084 16,783,476; BG2085 23,033,478; BG2095 10,243,834; BG2096 8,306,448; BG2086 10,470,653; BG2094 10,758,355; BG2098 7,960,190; BG2089 11,516,699; BG2088 9,764,039; BG2097 8,926,768; BG2099 11,243,551; unattributed remainder 0, clamped from -144,672,632: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost` |
| cache-read | close gap | RETRO0183: orchestrator's cache-read share 54.2% is 24.9 points below its mean 79.1% over 5 signed page(s) (RPT0064, RPT0065, RPT0067, RPT0066, RPT0068), more than 10. The retro names orchestrator under `## Cost` |
| retro-validate | close gap | - missing cause - the close recorded this run's cost as a known issue (2.66 x its baseline per point), so '## Cost' must name the cause in at least one bullet that is not a {{placeholder}} |
| retro-validate | close gap | - missing cache-read cause - the close recorded orchestrator's cache-read share 54.2%, -24.9 points against its mean 79.1% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming orchestrator that says why |
| gate | close gap | retro: batch retro RETRO0183 incomplete - missing cause - the close recorded this run's cost as a known issue (2.66 x its baseline per point), so '## Cost' must name the cause in at least one bullet that is not a {{placeholder}}; missing cache-read cause - the close recorded orchestrator's cache-read share 54.2%, -24.9 points against its mean 79.1% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming orchestrator that says why |
| unpriced | close gap | BG1989: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1989 --agent A` |
| unpriced | close gap | BG2000: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2000 --agent A` |
| unpriced | close gap | BG2049: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2049 --agent A` |
| unpriced | close gap | BG2057: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2057 --agent A` |
| unpriced | close gap | BG2080: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2080 --agent A` |
| unpriced | close gap | BG2081: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2081 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2100 | Low | markdown-it-py is a soft dependency nobody lists, so the commonmark reader never runs in CI or on the gate host - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01MA5K5R.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): Every open bug is fixed, so v6.8 starts well under its bar of fewer than ten |
| open defects | defects vs goal | 0 BLOCKING, 2 leavable |
| batch | caller-check | 18 unit(s) of 19 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 10,088,844 |

Total 10,088,844, of which delegated 6,009,787. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (19 units); reviewer inherit (19 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $107.08 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $0.1298 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from fa24308c-d0f9-51fc-a34f-50f40dad873f, 47 subagent transcript(s); total agents 44, calls 1,718, priced 35,840,578; $107.21 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 196 | 7,128,526 | 19.9% | 54.2% | 38.4% | 7.4% | 149,888 | 204,060 |
| builder | 14 | 957 | 20,551,687 | 57.3% | 51.7% | 32.6% | 15.6% | 29,464 | 116,705 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 29 | 565 | 8,160,365 | 22.8% | 43.1% | 34.2% | 22.7% | 29,066 | 66,239 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 40,101,233 tokens, $20.79; builder on claude-opus-5-5: 112,328,769 tokens, $60.94; other on claude-opus-5-5: 37,637,634 tokens, $25.34; other on claude-sonnet-5-5: 157,147 tokens, $0.13.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 54.2% | 79.1% | -24.9 points | 5 | RPT0064, RPT0065, RPT0067, RPT0066, RPT0068 |
| builder | 51.7% | 50.4% | +1.3 points | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 43.1% | 37.5% | +5.6 points | 5 | RPT0064, RPT0065, RPT0067, RPT0066, RPT0068 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 307,082 | 0 | 1,062,015 | 77.6% |
| builder | 1,829,917 | 3,535,788 | 0 | 65.9% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 1,964,432 | 268,805 | 0 | 12.0% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 37 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 37 commit(s) on main inside the run window |
| Lead time for changes | 44h 28m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 37 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-22 to 2026-12-20 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 20
- Verdict rows per judged unit: 1.90
- REJECTs: 8, of which 1 name a [regression], 7 a [new] marked BLOCKING and 7 a [gap]
- Units whose REJECTs named a [regression]: 1 of 20, 5.0 per hundred judged units
- Bugs the run filed: 2, 0.10 per judged unit; gaps left recorded rather than filed: 72

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01M9Y2N9 | RPT0064 | 2026-12-16 | $1.81 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0064.json |
| RUN-01M9ZQN0 | RPT0065 | 2026-12-16 | $1.10 | price table effective 2026-11-30 | basis changed: added dollar_cost_lead | sdlc-studio/reports/RPT0065.json |
| RUN-01MA245S | RPT0067 | 2026-12-17 | $0.6884 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0067.json |
| RUN-01MA0PHX | RPT0066 | 2026-12-17 | $0.2907 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0066.json |
| RUN-01MA2AYC | RPT0068 | 2026-12-17 | $2.29 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0068.json |
| this run | this page | not signed | $2.38 | price table effective 2026-11-30 | - | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 2 | 1 | 1 | 1 candidate catch(es) over 3 runs |
| links | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 1 | 1 | 0 | 1 candidate catch(es) over 3 runs |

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
