# Sprint Report: RUN-01MAGDKE

READY TO SIGN

## Goal

v6.8.0 is cut: every upgrading project gets the v6.8 fixes, notes and known issues

**Verdict: Judged achieved** - v6.8.0 is cut in the repository on an independent APPROVE at round 2; nothing is tagged or published, which waits for the owner. RV0034, the five-leg review, stands and predates this run's eleven small fixes: each was reviewed on its own, and the release gate runs on the exact commit to be tagged. BG2179 to BG2183 came from the approvals of the run before (BG2176's last review and others) and were filed after RPT0073 was signed; BG2184 to BG2189 came from this run's own reviews. This run cost about $23 for 14 points; v6.8.0's six runs cost about $485 for 282 points

**Cost:** $22.76, $1.63 per point (price-table dollars, complete); previous signed run RUN-01MAESWE: $152.02, $2.30 per point (price-table dollars, complete)

> **Run:** 2026-12-23T03:05:08Z to 2026-12-23T07:26:48Z (4.4h)
> **Verified on:** f1708d8f684b169ba74b32d254d0bc916e88294b   **Fingerprint:** 919472e3b6894048

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 14 | 14 | 1.0x | 12 of 12 delivered unit(s) |
| Minutes | 474.5 | NOT MEASURED - no unit carries a measured time (an In Progress span or agent minutes) | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 12 of 12 unit(s) planned or added and not dropped; no unit carries both a forecast and a measured time |
| Wall-clock span | 180.6 | 261.7 | 1.45x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0069, RPT0070, RPT0071, RPT0072, RPT0073), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $39.93 | $22.76 | 0.57x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.85 | $1.63 | 0.57x | the Dollar cost row over the 14 point(s) of the 12 delivered unit(s); price table effective 2026-12-22; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 9,983,218 | 7,395,950 | 0.74x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 2,290,429 (input 440 x1, output 222,215 x5, cache write 5m 1,684,833 x1.25, cache write 1h 382,941 x2, cache read 34,125,116 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0182, RETRO0183, RETRO0184, RETRO0185, RETRO0187) |
| Tokens | 3,773,168 | 2,290,429 | 0.61x | the whole run: forecast over 12 of 12 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 713,087 | 528,282 | 0.74x | the Priced (comparison unit) row over the 14 point(s) of the 12 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0182, RETRO0183, RETRO0184, RETRO0185, RETRO0187) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1485 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1485 --delegated-minutes M` | 808,536 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1485 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1485 --agent A` |
| BG2146 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2146 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2146 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2146 --agent A` |
| BG2157 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2157 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2157 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2157 --agent A` |
| BG2179 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2179 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2179 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2179 --agent A` |
| BG2180 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2180 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2180 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2180 --agent A` |
| BG2181 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2181 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2181 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2181 --agent A` |
| BG2182 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2182 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2182 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2182 --agent A` |
| BG2184 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2184 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2184 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2184 --agent A` |
| BG2185 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2185 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2185 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2185 --agent A` |
| BG2186 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2186 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2186 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2186 --agent A` |
| BG2187 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2187 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2187 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2187 --agent A` |
| BG2188 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2188 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2188 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2188 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 7 | 9 |
| Delivered of the plan | 7 | 9 |
| Added mid-run and delivered | 5 of 5 added | 5 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 14.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1485 | 3 | 3 | delivered | 2 |
| BG2146 | 1 | 1 | delivered | 1 |
| BG2157 | 1 | 1 | delivered | 1 |
| BG2179 | 1 | 1 | delivered | 1 |
| BG2180 | 1 | 1 | delivered | 2 |
| BG2181 | 1 | 1 | delivered | 1 |
| BG2182 | 1 | 1 | delivered | 2 |
| BG2184 | 1 | 1 | added - found by BG2146's review; fixed to bring the open count under the D0735 bar; delivered | 1 |
| BG2185 | 1 | 1 | added - found by BG2179's review; fixed to bring the open count under the D0735 bar; delivered | 2 |
| BG2186 | 1 | 1 | added - found by this run's reviews; fixed to keep the open count under the D0735 bar; delivered | 1 |
| BG2187 | 1 | 1 | added - found by this run's reviews; fixed to keep the open count under the D0735 bar; delivered | 2 |
| BG2188 | 1 | 1 | added - found by BG2186's review; fixed to keep the open count under the D0735 bar; delivered | 1 |

## Known issues handed over

2 open finding(s) raised in the run, 13 close gap(s), 0 carried unit(s); 14 handed to the next run, 1 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 2, gap 0, pre-existing 4, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0799 | Medium | Prevent or retire lesson LC-068 (pin the sentence an upgrade note exists to say) - deferred, ruled by Claude (orchestrator) |
| cache-read | close gap | RETRO0188: other's cache-read share 23.2% is 12.4 points below its mean 35.6% over 5 signed page(s) (RPT0069, RPT0070, RPT0071, RPT0072, RPT0073), more than 10. The retro names other under `## Cost` |
| unpriced | close gap | US1485: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1485 --agent A` |
| unpriced | close gap | BG2146: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2146 --agent A` |
| unpriced | close gap | BG2157: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2157 --agent A` |
| unpriced | close gap | BG2179: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2179 --agent A` |
| unpriced | close gap | BG2180: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2180 --agent A` |
| unpriced | close gap | BG2181: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2181 --agent A` |
| unpriced | close gap | BG2182: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2182 --agent A` |
| unpriced | close gap | BG2184: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2184 --agent A` |
| unpriced | close gap | BG2185: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2185 --agent A` |
| unpriced | close gap | BG2186: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2186 --agent A` |
| unpriced | close gap | BG2187: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2187 --agent A` |
| unpriced | close gap | BG2188: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2188 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2189 | Low | The review dispatch crashes on a reviewer id too long to be a file name - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0743) | 2026-12-23T07:36:27Z | 919472e3b6894048 |

Signing records the principal, the date and this report's fingerprint against RUN-01MAGDKE.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | achieved over 1 clause(s), 1 seat(s), no seat matched the author; achieved: v6.8.0 is cut: every upgrading project gets the v6.8 fixes, notes and known issues |
| open defects | defects vs goal | 0 BLOCKING, 9 leavable |
| batch | caller-check | 12 unit(s) of 12 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| claude-opus-5-6 | 2,290,429 |

Total 2,290,429, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (7 units); reviewer inherit (7 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $22.76 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from b8ab6e5b-fc6b-5b52-9c41-490b4ef0402b, 23 subagent transcript(s); total agents 6, calls 205, priced 7,395,950; $22.76 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 128 | 3,943,708 | 53.3% | 66.2% | 19.4% | 14.3% | 82,204 | 207,054 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 5 | 77 | 3,452,242 | 46.7% | 23.2% | 61.0% | 15.8% | 45,928 | 125,849 |

**Spend by role and model.** orchestrator on claude-opus-5-6: 26,616,035 tokens, $10.55; other on claude-opus-5-6: 9,799,510 tokens, $12.21.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 66.2% | 66.1% | +0.1 points | 5 | RPT0069, RPT0070, RPT0071, RPT0072, RPT0073 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 23.2% | 35.6% | -12.4 points | 5 | RPT0069, RPT0070, RPT0071, RPT0072, RPT0073 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 382,941 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 730,226 | 954,607 | 0 | 56.7% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 16 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 16 commit(s) on main inside the run window |
| Lead time for changes | 4h 3m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 16 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-25 to 2026-12-23 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 12
- Verdict rows per judged unit: 1.42
- REJECTs: 5, of which 2 name a [regression], 3 a [new] marked BLOCKING and 5 a [gap]
- Units whose REJECTs named a [regression]: 2 of 12, 16.7 per hundred judged units
- Bugs the run filed: 6, 0.50 per judged unit; gaps left recorded rather than filed: 26

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MA5K5R | RPT0069 | 2026-12-20 | $2.49 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0069.json |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| this run | this page | not signed | $1.63 | price table effective 2026-12-22 | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 17; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: 6 of 17 verdict row(s) name no model the family table lists and are counted as unknown; no family is guessed.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 11 | 3 | 6 |
| unknown | 6 | 2 | 4 |

High-risk units reviewed by a different family: NOT MEASURED - the run's judged units hold no high-risk unit. Same family: NOT MEASURED - the run's judged units hold no high-risk unit.
Family unknown: NOT MEASURED - the run's judged units hold no high-risk unit. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

0 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| style | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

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
| LC-039 | rehearse the commit's own selection | graduating (CR0797) | 0 | 2 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 5 |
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
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0799) | 1 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0798) | 0 | 2 |
