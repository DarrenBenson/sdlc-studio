# Sprint Report: RUN-01MAAV49

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Cheaper tests and load-aware drives land on a green push gate, with every open bug fixed

**Verdict: Judged partial** - Every planned unit but US1473 landed Done or Fixed on independent review and the bugs open at the start are all fixed, but the push gate has not judged main: devserver1 was unreachable all run and the local boundary suite ran agentbox01 out of memory, and five new Low bugs (BG2105, BG2108 to BG2111) were filed and carried.

**Cost:** $43.32, $0.8331 per point (price-table dollars, complete); previous signed run RUN-01MA5K5R: $107.21, $2.49 per point (price-table dollars, complete)

> **Run:** 2026-12-20T23:15:11Z to 2026-12-21T04:13:36Z (5.0h)
> **Verified on:** 5708396c54ce331234362d1b18ae48b6036dd23c   **Fingerprint:** 069f069c199cc68f

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 52 | 52 | 1.0x | 19 of 19 delivered unit(s) |
| Minutes | 1760.6 | 662.5 | 0.38x | measured active minutes (spans or agent minutes) against their forecast, over the 19 of 19 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 520.0 | 298.4 | 0.57x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0065, RPT0066, RPT0067, RPT0068, RPT0069), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $105.76 | $43.32 | 0.41x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $2.03 | $0.8331 | 0.41x | the Dollar cost row over the 52 point(s) of the 19 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 26,439,920 | 23,084,515 | 0.87x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 6,634,838 (input 2,372 x1, output 683,457 x5, cache write 5m 5,570,120 x1.25, cache write 1h 378,889 x2, cache read 119,444,297 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0179, RETRO0180, RETRO0181, RETRO0182, RETRO0183) |
| Tokens | 10,679,552 | 6,634,838 | 0.62x | the whole run: forecast over 19 of 19 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 508,460 | 443,933 | 0.87x | the Priced (comparison unit) row over the 52 point(s) of the 19 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0179, RETRO0180, RETRO0181, RETRO0182, RETRO0183) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2103 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 16.5 | 205,376 | 434,874 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2103 --agent A` |
| BG2104 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 16.8 | 205,376 | 434,874 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2104 --agent A` |
| BG2100 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 17.5 | 205,376 | 440,894 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2100 --agent A` |
| BG2087 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 13.8 | 616,128 | 327,178 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2087 --agent A` |
| BG2101 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 18.3 | 410,752 | 431,469 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2101 --agent A` |
| BG2102 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 20.4 | 410,752 | 575,884 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2102 --agent A` |
| US1466 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 69.3 | 616,128 | 1,855,116 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1466 --agent A` |
| US1467 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 4.2 | 410,752 | 309,110 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1467 --agent A` |
| US1468 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 127.1 | 1,026,880 | 3,639,950 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1468 --agent A` |
| US1469 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 27.9 | 616,128 | 1,074,269 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1469 --agent A` |
| US1470 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 44.9 | 1,026,880 | 727,233 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1470 --agent A` |
| US1471 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 26.7 | 1,026,880 | 402,987 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1471 --agent A` |
| US1472 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 44.2 | 616,128 | 1,333,073 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1472 --agent A` |
| US1179 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 57.5 | 616,128 | 1,759,416 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1179 --agent A` |
| US1180 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 49.2 | 616,128 | 1,219,374 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1180 --agent A` |
| US1403 | NOT MEASURED - no agent returned for it was priced from its own transcript | 169.2 | 29.0 | 1,026,880 | 1,054,074 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1403 --agent A` |
| US1405 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 34.8 | 616,128 | 1,120,581 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1405 --agent A` |
| BG2106 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 18.7 | 205,376 | 433,276 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2106 --agent A` |
| BG2107 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 25.4 | 205,376 | 418,416 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2107 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 6 | 10 |
| Delivered of the plan | 6 | 10 |
| Added mid-run and delivered | 13 of 14 added | 42 |
| Dropped | 1 | 2 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 52.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2103 | 1 | 1 | delivered | 1 |
| BG2104 | 1 | 1 | delivered | 1 |
| BG2100 | 1 | 1 | delivered | 1 |
| BG2087 | 3 | 3 | delivered | 2 |
| BG2101 | 2 | 2 | delivered | 1 |
| BG2102 | 2 | 2 | delivered | 2 |
| US1466 | 3 | 3 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 1 |
| US1467 | 2 | 2 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 1 |
| US1468 | 5 | 5 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 4 |
| US1469 | 3 | 3 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 2 |
| US1470 | 5 | 5 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 2 |
| US1471 | 5 | 5 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 2 |
| US1472 | 3 | 3 | added - D0736 run 2: CR0793 items 1,3,4,5,6 and the measurement; delivered | 1 |
| US1473 | 2 | 2 | dropped - its before and after release-lane figures need the gate host devserver1, unreachable all run (ping fails 2026-12-21); a full local gate ran agentbox01 out of memory at 23:44Z on 2026-12-20, so no honest substitute figure can be taken here; carried to the next run once devserver1 answers | 0 |
| US1179 | 3 | 3 | added - D0736 run 2 scope; delivered | 3 |
| US1180 | 3 | 3 | added - D0736 run 2 scope; delivered | 2 |
| US1403 | 5 | 5 | added - D0736 run 2 scope; delivered | 2 |
| US1405 | 3 | 3 | added - D0736 run 2 scope; delivered | 1 |
| BG2106 | 1 | 1 | added - qa review of BG2103 found it; same file, 1 point; delivered | 1 |
| BG2107 | 1 | 1 | added - regression from BG2106 found by US1180's selection; red on main; delivered | 1 |

## Known issues handed over

5 open finding(s) raised in the run, 19 close gap(s), 0 carried unit(s); 19 handed to the next run, 5 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 2, gap 4, pre-existing 1, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| unpriced | close gap | BG2103: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2103 --agent A` |
| unpriced | close gap | BG2104: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2104 --agent A` |
| unpriced | close gap | BG2100: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2100 --agent A` |
| unpriced | close gap | BG2087: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2087 --agent A` |
| unpriced | close gap | BG2101: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2101 --agent A` |
| unpriced | close gap | BG2102: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2102 --agent A` |
| unpriced | close gap | US1466: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1466 --agent A` |
| unpriced | close gap | US1467: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1467 --agent A` |
| unpriced | close gap | US1468: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1468 --agent A` |
| unpriced | close gap | US1469: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1469 --agent A` |
| unpriced | close gap | US1470: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1470 --agent A` |
| unpriced | close gap | US1471: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1471 --agent A` |
| unpriced | close gap | US1472: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1472 --agent A` |
| unpriced | close gap | US1179: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1179 --agent A` |
| unpriced | close gap | US1180: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1180 --agent A` |
| unpriced | close gap | US1403: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1403 --agent A` |
| unpriced | close gap | US1405: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1405 --agent A` |
| unpriced | close gap | BG2106: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2106 --agent A` |
| unpriced | close gap | BG2107: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2107 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2105 | Low | A lane brief carries every active build lesson for every unit, so two thirds of a 28k-character brief is lessons and a three-unit lane repeats them three times - not-stop-ship, ruled by Claude (orchestrator) |
| BG2108 | Low | A commit that changes sdlc-studio/prd.md does not select `test_lean_prd_refresh`, so a PRD edit with no Changelog row passes the commit hook and reddens main - not-stop-ship, ruled by Claude (orchestrator) |
| BG2109 | Low | `test_lean_release_verify_ceiling` fails intermittently inside the commit hook's parallel selection and passes alone - not-stop-ship, ruled by Claude (orchestrator) |
| BG2110 | Low | An unrecognised `gate.full_verify_every` value silently disables the scheduled full release verify - not-stop-ship, ruled by Claude (orchestrator) |
| BG2111 | Low | A criterion whose second Verify line is red alone is still listed as flaky and counted in the flake history - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01MAAV49.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): Cheaper tests and load-aware drives land on a green push gate, with every open bug fixed |
| open defects | defects vs goal | 0 BLOCKING, 5 leavable |
| batch | caller-check | 17 unit(s) of 19 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 6,634,838 |

Total 6,634,838, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (6 units); reviewer inherit (6 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $18.19 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $25.13 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 96d06da0-57ac-5f83-bdef-80f3a5b1fce3, 39 subagent transcript(s); total agents 40, calls 1,138, priced 23,084,515; $43.32 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 303 | 7,567,973 | 32.8% | 79.8% | 10.0% | 10.2% | 101,924 | 200,544 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 39 | 835 | 15,516,542 | 67.2% | 38.1% | 44.9% | 17.1% | 29,406 | 77,402 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 60,919,065 tokens, $18.19; other on claude-sonnet-5-5: 65,160,070 tokens, $25.13.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 79.8% | 74.7% | +5.1 points | 5 | RPT0065, RPT0067, RPT0066, RPT0068, RPT0069 |
| builder | not available | 52.6% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0052, RPT0057, RPT0058, RPT0061, RPT0069 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 38.1% | 39.0% | -0.9 points | 5 | RPT0065, RPT0067, RPT0066, RPT0068, RPT0069 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 378,889 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 2,875,223 | 2,694,897 | 0 | 48.4% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 44 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 44 commit(s) on main inside the run window |
| Lead time for changes | 4h 30m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 44 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-23 to 2026-12-21 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 19
- Verdict rows per judged unit: 1.63
- REJECTs: 4, of which 1 name a [regression], 3 a [new] marked BLOCKING and 4 a [gap]
- Units whose REJECTs named a [regression]: 1 of 19, 5.3 per hundred judged units
- Bugs the run filed: 7, 0.37 per judged unit; gaps left recorded rather than filed: 74

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01M9ZQN0 | RPT0065 | 2026-12-16 | $1.10 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0065.json |
| RUN-01MA245S | RPT0067 | 2026-12-17 | $0.6884 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0067.json |
| RUN-01MA0PHX | RPT0066 | 2026-12-17 | $0.2907 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0066.json |
| RUN-01MA2AYC | RPT0068 | 2026-12-17 | $2.29 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0068.json |
| RUN-01MA5K5R | RPT0069 | 2026-12-20 | $2.49 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0069.json |
| this run | this page | not signed | $0.8331 | price table effective 2026-11-30 | - | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

7 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 5 | 0 | 5 | 1 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| style | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |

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
