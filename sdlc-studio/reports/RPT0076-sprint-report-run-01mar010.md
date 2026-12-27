# Sprint Report: RUN-01MAR010

READY TO SIGN

## Goal

The release gate saves time for TypeScript and ordinary Python projects, missing nothing a change reaches, and v6.8's bugs close

**Verdict: Judged partial** - Nothing reached is missed and Python projects save time, but three real TypeScript projects save nothing (BG2246), and BG2209, BG2224 and BG2227 stay open

**Cost:** $78.94, $2.63 per point (price-table dollars, complete); previous signed run RUN-01MAGDKE: $22.76, $1.63 per point (price-table dollars, complete)

> **Run:** 2026-12-26T01:48:02Z to 2026-12-27T11:42:10Z (33.9h)
> **Verified on:** 9bf6481669a7da4432d629c8c73b5ac3ee73c25a   **Fingerprint:** dea15e2450ae73c6

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 30 | 30 | 1.0x | 15 of 15 delivered unit(s) |
| Minutes | 948.1 | 8900.8 | 9.39x | measured active minutes (spans or agent minutes) against their forecast, over the 13 of 15 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 566.0 | 2034.1 | 3.59x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0071, RPT0072, RPT0073, RPT0074, RPT0075), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $63.39 | $78.94 | 1.25x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-12-22; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Dollars per point | $2.11 | $2.63 | 1.25x | the Dollar cost row over the 30 point(s) of the 15 delivered unit(s); price table effective 2026-12-22; forecast: the plan's priced forecast at claude-opus-5-6's input price per million, price table effective 2026-12-22 |
| Priced (comparison unit) | 15,848,460 | 31,555,276 | 1.99x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 10,144,076 (input 1,556 x1, output 1,154,304 x5, cache write 5m 8,215,784 x1.25, cache write 1h 772,432 x2, cache read 139,676,058 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0184, RETRO0185, RETRO0187, RETRO0188, RETRO0189) |
| Tokens | 8,085,360 | 9,952,123 | 1.23x | the whole run: forecast over 15 of 15 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 528,282 | 1,051,843 | 1.99x | the Priced (comparison unit) row over the 30 point(s) of the 15 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0184, RETRO0185, RETRO0187, RETRO0188, RETRO0189) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2228 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 1999.4 | 1,347,560 | 9,307,851 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2228 --agent A` |
| BG2229 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 245.7 | 808,536 | 8,841,776 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2229 --agent A` |
| US1484 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1484 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit US1484 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1484 --agent A` |
| BG2152 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 1999.3 | 808,536 | 9,307,851 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2152 --agent A` |
| BG2199 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 130.4 | 539,024 | 5,206,942 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2199 --agent A` |
| BG2211 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2211 --delegated-minutes M` | 269,512 | NOT MEASURED - no In Progress span and no agent total tagged to it - record one with `retro.py accuracy --delegated-tokens N --delegated-unit BG2211 --delegated-minutes M` | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2211 --agent A` |
| BG2223 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 2004.1 | 269,512 | 9,660,440 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2223 --agent A` |
| BG2225 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 72.8 | 269,512 | 3,045,310 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2225 --agent A` |
| BG2226 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 69.6 | 808,536 | 2,684,440 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2226 --agent A` |
| BG2230 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 123.2 | 539,024 | 5,126,686 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2230 --agent A` |
| BG2231 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 66.4 | 539,024 | 2,896,613 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2231 --agent A` |
| BG2232 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 66.5 | 269,512 | 2,912,753 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2232 --agent A` |
| BG2233 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 1992.3 | 539,024 | 9,152,147 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2233 --agent A` |
| BG2234 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 66.6 | 269,512 | 2,912,753 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2234 --agent A` |
| BG2235 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 64.4 | 539,024 | 2,697,540 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2235 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 18 | 34 |
| Delivered of the plan | 15 | 30 |
| Added mid-run and delivered | 0 of 0 added | 0 |
| Dropped | 3 | 4 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 30.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2228 | 5 | 5 | delivered | 6 |
| BG2229 | 3 | 3 | delivered | 4 |
| US1484 | 1 | 1 | delivered | 1 |
| BG2152 | 3 | 3 | delivered | 5 |
| BG2199 | 2 | 2 | delivered | 2 |
| BG2209 | 2 | 2 | dropped - carried at the review cap: BG2247 | 1 |
| BG2211 | 1 | 1 | delivered | 1 |
| BG2223 | 1 | 1 | delivered | 3 |
| BG2224 | 1 | 1 | dropped - v6.9 run 3 marks all project text in every project (D0763), which should remove the code this mends; left open until that is confirmed | 0 |
| BG2225 | 1 | 1 | delivered | 1 |
| BG2226 | 3 | 3 | delivered | 1 |
| BG2227 | 1 | 1 | dropped - v6.9 run 3 marks all project text in every project (D0763), which should remove the code this mends; left open until that is confirmed | 0 |
| BG2230 | 2 | 2 | delivered | 2 |
| BG2231 | 2 | 2 | delivered | 1 |
| BG2232 | 1 | 1 | delivered | 1 |
| BG2233 | 2 | 2 | delivered | 3 |
| BG2234 | 1 | 1 | delivered | 1 |
| BG2235 | 2 | 2 | delivered | 1 |

## Known issues handed over

7 open finding(s) raised in the run, 17 close gap(s), 0 carried unit(s); 18 handed to the next run, 6 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 2, gap 6, pre-existing 3, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2246 | Medium | The changed-only gate leaves out nothing in three real TypeScript projects, because of how their Verify lines are written - deferred, ruled by Claude (orchestrator) |
| cost | close gap | RETRO0190: $2.63 per gate-cleared point ($78.94 over 30 point(s), price-table dollars, complete) is 1.61 x the baseline $1.63 per point, the median of the price-table dollars per point of the 5 most recent earlier signed run(s) whose pages state one on the current cost basis (RUN-01MAAV49, RUN-01MABYM7, RUN-01MAE0K0, RUN-01MAESWE, RUN-01MAGDKE); complete: no counted page states partial dollars, over 1.5 x. Per unit (priced input-equivalent tokens, priced span): BG2229 29,810,410; US1484 NOT MEASURED; BG2199 18,744,100; BG2211 NOT MEASURED; BG2225 11,719,980; BG2226 10,785,812; BG2230 18,226,052; BG2231 11,144,733; BG2232 11,199,992; BG2234 11,199,992; BG2235 10,517,220; BG2233 30,065,927; BG2228 30,680,911; BG2152 30,680,911; BG2223 31,113,400; unattributed remainder 0, clamped from -224,334,164: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost` |
| cache-read | close gap | RETRO0190: orchestrator's cache-read share 51.2% is 12.5 points below its mean 63.7% over 5 signed page(s) (RPT0071, RPT0072, RPT0073, RPT0074, RPT0075), more than 10. The retro names orchestrator under `## Cost` |
| unpriced | close gap | BG2228: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2228 --agent A` |
| unpriced | close gap | BG2229: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2229 --agent A` |
| unpriced | close gap | US1484: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1484 --agent A` |
| unpriced | close gap | BG2152: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2152 --agent A` |
| unpriced | close gap | BG2199: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2199 --agent A` |
| unpriced | close gap | BG2211: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2211 --agent A` |
| unpriced | close gap | BG2223: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2223 --agent A` |
| unpriced | close gap | BG2225: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2225 --agent A` |
| unpriced | close gap | BG2226: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2226 --agent A` |
| unpriced | close gap | BG2230: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2230 --agent A` |
| unpriced | close gap | BG2231: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2231 --agent A` |
| unpriced | close gap | BG2232: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2232 --agent A` |
| unpriced | close gap | BG2233: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2233 --agent A` |
| unpriced | close gap | BG2234: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2234 --agent A` |
| unpriced | close gap | BG2235: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2235 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2237 | Low | `persona_memory.py` add ends in a traceback when the memory folder cannot be written - not-stop-ship, ruled by Claude (orchestrator) |
| BG2238 | Low | A refused conventions setting ends three commands in a traceback, and so does config.py show on an unusable settings file - not-stop-ship, ruled by Claude (orchestrator) |
| BG2240 | Low | A repair briefed by hand is landed by drive step as round 1, and no reviewer is named to resume - not-stop-ship, ruled by Claude (orchestrator) |
| BG2242 | Low | An epic with a settled story and a child epic in an unclosed loop is not listed as owed - not-stop-ship, ruled by Claude (orchestrator) |
| BG2244 | Low | One seat's approval puts a unit carried at the cap back in the run while another seat's rejection stands - not-stop-ship, ruled by Claude (orchestrator) |
| BG2247 | Low | BG2209 did not converge in review: round 3 REJECT findings - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0765) | 2026-12-27T11:58:05Z | dea15e2450ae73c6 |

Signing records the principal, the date and this report's fingerprint against RUN-01MAR010.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 3 clause(s), 1 seat(s), no seat matched the author; partial: The release gate saves time for TypeScript and ordinary Python projects; achieved: missing nothing a change reaches; partial: v6.8's bugs close |
| BG2236 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG2246 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 2 BLOCKING, 9 leavable |
| batch | caller-check | 15 unit(s) of 15 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 9,952,123 |

Total 9,952,123, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

Harnesses the meter read: claude.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (17 units), low (1 unit); reviewer inherit (17 units), medium (1 unit).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-6 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $59.59 |
| claude-sonnet-5-6 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-12-22 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-12-22) | $19.35 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from b812aee2-f3a1-5b23-8784-7baaa7e43bdf, 16 subagent transcript(s); total agents 17, calls 688, priced 29,232,489; $73.80 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 115 | 5,141,604 | 17.6% | 51.2% | 40.1% | 8.6% | 360,090 | 238,017 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 16 | 573 | 24,090,884 | 82.4% | 38.4% | 42.6% | 18.9% | 51,931 | 175,918 |

**Spend by role and model.** orchestrator on claude-opus-5-6: 27,460,656 tokens, $15.30; other on claude-opus-5-6: 36,943,450 tokens, $39.15; other on claude-sonnet-5-6: 64,770,116 tokens, $19.35.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 51.2% | 63.7% | -12.5 points | 5 | RPT0071, RPT0072, RPT0073, RPT0074, RPT0075 |
| builder | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0058, RPT0061, RPT0069, RPT0071, RPT0072 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 47.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0050, RPT0052, RPT0061, RPT0071 |
| other | 38.4% | 29.9% | +8.5 points | 5 | RPT0071, RPT0072, RPT0073, RPT0074, RPT0075 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 436,842 | 0 | 595,208 | 57.7% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 3,588,020 | 4,627,764 | 0 | 56.3% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 13 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 13 commit(s) on main inside the run window |
| Lead time for changes | 33h 31m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 13 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-29 to 2026-12-27 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 16
- Verdict rows per judged unit: 2.12
- REJECTs: 15, of which 7 name a [regression], 11 a [new] marked BLOCKING and 12 a [gap]
- Units whose REJECTs named a [regression]: 5 of 16, 31.2 per hundred judged units
- Bugs the run filed: 11, 0.69 per judged unit; gaps left recorded rather than filed: 49

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01MAAV49 | RPT0070 | 2026-12-21 | $0.8331 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0070.json |
| RUN-01MABYM7 | RPT0071 | 2026-12-22 | $1.69 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0071.json |
| RUN-01MAE0K0 | RPT0072 | 2026-12-22 | $1.38 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0072.json |
| RUN-01MAESWE | RPT0073 | 2026-12-23 | $2.30 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0073.json |
| RUN-01MAGDKE | RPT0074 | 2026-12-23 | $1.63 | price table effective 2026-12-22 | - | sdlc-studio/reports/RPT0074.json |
| this run | this page | not signed | $2.63 | price table effective 2026-12-22 | - | this page's Estimates |

**Reviews by model family.** The run's delivery verdict rows by the family of the model that
reviewed, read from each row's `reviewer-model` through the one family table. Reviews are verdict
rows, so the families' reviews sum to 34; rejections upheld are the REJECT rows no
supersession retires as recorded in error; escapes are the later bugs `retro.py seats` charges to
a family's approvals as missed. A row naming no model, or one the table does not list, is counted
as unknown and never as a guessed family, so a harness with one model and no tier map reads unknown
throughout: 33 of 34 verdict row(s) name no model the family table lists and are counted as unknown; no family is guessed.

| Family | Reviews | Rejections upheld | Escapes |
| --- | --- | --- | --- |
| anthropic | 1 | 0 | 0 |
| unknown | 33 | 15 | 4 |

High-risk units reviewed by a different family: 0 of 3. Same family: none.
Family unknown: BG2228, BG2229, BG2152. Each unit counts once, by its latest delivery verdict.

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 9 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

3 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| message-refs | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| style | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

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
| LC-068 | pin the sentence an upgrade note exists to say | graduating (CR0799) | 0 | 2 |
| LC-069 | a supported state change is tested through every consumer | graduating (CR0798) | 0 | 2 |
