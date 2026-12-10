# Sprint Report: RUN-01M9G9F2

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Twenty-six groomed bugs are fixed, so reports, reviews, records and gates say what the toolchain actually did

**Verdict: Judged achieved** - All 26 planned bugs reached Fixed on an independent review. Twenty-one passed their first review; five (BG1277, BG1319, BG1024, BG1467, BG1842) were rejected, repaired once and approved in round two by the same reviewer; BG1869, a high-risk unit, also took a second (engineering) seat. BG1829 and BG1835 were built as one change answering the earlier QA REJECT. The reviews raised 20 follow-up defects, filed as BG1880 to BG1899 for the next run.

> **Run:** 2026-12-10T15:27:53Z to 2026-12-10T23:03:50Z (7.6h)
> **Verified on:** 4fca1ab9535fbc7a8b6df63a066c3f7a2fe88a1a   **Fingerprint:** ee1ba52d9bf303cc

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 46 | 46 | 1.0x | 26 of 26 delivered unit(s) |
| Minutes | 1311.0 | 2864.5 | 2.18x | measured active minutes (spans or agent minutes) against their forecast, over the 26 of 26 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 874.0 | 455.9 | 0.52x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0051, RPT0052, RPT0053, RPT0054, RPT0055), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 89,195,242 | 0 | 0.0x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 0 (input 0 x1, output 0 x5, cache write 5m 0 x1.25, cache write 1h 0 x2, cache read 0 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Tokens | 9,447,296 | NOT MEASURED - the run meter read no spend between its readings | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 26 of 26 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 1,939,027 | 0 | 0.0x | the Priced cost row over the 46 point(s) of the 26 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Dollar cost | $356.78 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | the Dollar cost row over the 46 point(s) of the 26 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG0946 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 52.6 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0946 --agent A` |
| BG0953 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 9.8 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0953 --agent A` |
| BG0966 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 23.9 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0966 --agent A` |
| BG0977 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 22.1 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0977 --agent A` |
| BG0984 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 72.6 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG0984 --agent A` |
| BG1008 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 32.1 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1008 --agent A` |
| BG1011 | NOT MEASURED - no agent returned for it was priced from its own transcript | 85.5 | 32.7 | 616,128 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1011 --agent A` |
| BG1024 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 314.7 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1024 --agent A` |
| BG1079 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 87.1 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1079 --agent A` |
| BG1276 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 23.6 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1276 --agent A` |
| BG1277 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 296.6 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1277 --agent A` |
| BG1283 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 52.9 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1283 --agent A` |
| BG1319 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 312.3 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1319 --agent A` |
| BG1435 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 27.2 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1435 --agent A` |
| BG1466 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 28.5 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1466 --agent A` |
| BG1467 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 258.8 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1467 --agent A` |
| BG1566 | NOT MEASURED - no agent returned for it was priced from its own transcript | 85.5 | 23.6 | 616,128 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1566 --agent A` |
| BG1793 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 51.2 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1793 --agent A` |
| BG1829 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 27.8 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1829 --agent A` |
| BG1833 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 8.1 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1833 --agent A` |
| BG1835 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 29.0 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1835 --agent A` |
| BG1839 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 223.3 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1839 --agent A` |
| BG1840 | NOT MEASURED - no agent returned for it was priced from its own transcript | 28.5 | 178.9 | 205,376 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1840 --agent A` |
| BG1842 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 217.4 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1842 --agent A` |
| BG1860 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 222.0 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1860 --agent A` |
| BG1869 | NOT MEASURED - no agent returned for it was priced from its own transcript | 57.0 | 235.6 | 410,752 | 0 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1869 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 26 | 46 |
| Delivered of the plan | 26 | 46 |
| Added mid-run and delivered | 0 of 0 added | 0 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 46.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG0946 | 2 | 2 | delivered | 1 |
| BG0953 | 1 | 1 | delivered | 1 |
| BG0966 | 2 | 2 | delivered | 1 |
| BG0977 | 1 | 1 | delivered | 1 |
| BG0984 | 2 | 2 | delivered | 2 |
| BG1008 | 2 | 2 | delivered | 1 |
| BG1011 | 3 | 3 | delivered | 1 |
| BG1024 | 2 | 2 | delivered | 2 |
| BG1079 | 1 | 1 | delivered | 2 |
| BG1276 | 2 | 2 | delivered | 1 |
| BG1277 | 2 | 2 | delivered | 2 |
| BG1283 | 2 | 2 | delivered | 2 |
| BG1319 | 2 | 2 | delivered | 2 |
| BG1435 | 2 | 2 | delivered | 1 |
| BG1466 | 2 | 2 | delivered | 1 |
| BG1467 | 1 | 1 | delivered | 2 |
| BG1566 | 3 | 3 | delivered | 1 |
| BG1793 | 2 | 2 | delivered | 1 |
| BG1829 | 1 | 1 | delivered | 1 |
| BG1833 | 1 | 1 | delivered | 1 |
| BG1835 | 1 | 1 | delivered | 1 |
| BG1839 | 2 | 2 | delivered | 1 |
| BG1840 | 1 | 1 | delivered | 1 |
| BG1842 | 2 | 2 | delivered | 2 |
| BG1860 | 2 | 2 | delivered | 1 |
| BG1869 | 2 | 2 | delivered | 2 |

## Known issues handed over

0 open finding(s) raised in the run, 26 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| unpriced | close gap | BG0946: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0946 --agent A` |
| unpriced | close gap | BG0953: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0953 --agent A` |
| unpriced | close gap | BG0966: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0966 --agent A` |
| unpriced | close gap | BG0977: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0977 --agent A` |
| unpriced | close gap | BG0984: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0984 --agent A` |
| unpriced | close gap | BG1008: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1008 --agent A` |
| unpriced | close gap | BG1011: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1011 --agent A` |
| unpriced | close gap | BG1024: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1024 --agent A` |
| unpriced | close gap | BG1079: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1079 --agent A` |
| unpriced | close gap | BG1276: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1276 --agent A` |
| unpriced | close gap | BG1277: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1277 --agent A` |
| unpriced | close gap | BG1283: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1283 --agent A` |
| unpriced | close gap | BG1319: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1319 --agent A` |
| unpriced | close gap | BG1435: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1435 --agent A` |
| unpriced | close gap | BG1466: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1466 --agent A` |
| unpriced | close gap | BG1467: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1467 --agent A` |
| unpriced | close gap | BG1566: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1566 --agent A` |
| unpriced | close gap | BG1793: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1793 --agent A` |
| unpriced | close gap | BG1829: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1829 --agent A` |
| unpriced | close gap | BG1833: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1833 --agent A` |
| unpriced | close gap | BG1835: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1835 --agent A` |
| unpriced | close gap | BG1839: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1839 --agent A` |
| unpriced | close gap | BG1840: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1840 --agent A` |
| unpriced | close gap | BG1842: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1842 --agent A` |
| unpriced | close gap | BG1860: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1860 --agent A` |
| unpriced | close gap | BG1869: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1869 --agent A` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M9G9F2.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): Twenty-six groomed bugs are fixed, so reports, reviews, records and gates say what the toolchain actually did |
| open defects | defects vs goal | 0 BLOCKING, 42 leavable |
| batch | caller-check | 26 unit(s) of 26 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 0 |

Total 0, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (26 units); reviewer inherit (26 units).

**Prices: NOT MEASURED** - the reading holds no priced tokens (consulted sdlc-studio/.config.yaml, .claude/skills/sdlc-studio/templates/model-prices.json)

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 1fa96419-a991-4f94-a27d-e03a2c6510c9, 78 subagent transcript(s); total agents 1, calls 0, priced 0; not available in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| builder | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |
| other | 0 | 0 | 0 | not available | not available | not available | not available | not available | not available |

**Spend by role and model.** none.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | not available | 75.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| builder | not available | 50.7% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0048, RPT0049, RPT0050, RPT0051, RPT0052 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 49.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | not available | 48.8% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0046, RPT0047, RPT0048, RPT0052 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 0 | 0 | 0 | not available - this role wrote no cache |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 0 | 0 | 0 | not available - this role wrote no cache |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 81 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 81 commit(s) on main inside the run window |
| Lead time for changes | 7h 16m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 81 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0, 6.6.1; window 2026-09-12 to 2026-12-10 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 28.5 | measured on the newest rows, which name no single model: 4 row(s) newer than RETRO0162 outrank the rows up to it: median of RETRO0163, RETRO0164, RETRO0167, RETRO0169 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 26
- Verdict rows per judged unit: 1.35
- REJECTs: 8, of which 2 name a [regression], 8 a [new] marked BLOCKING and 8 a [gap]
- Units whose REJECTs named a [regression]: 2 of 26, 7.7 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| this run | this page | not signed | NOT MEASURED - the reading holds no priced tokens | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

6 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 2 | 2 | 0 | 3 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| neutrality | 4 | 4 | 0 | 4 candidate catch(es) over 3 runs |
| repo-writes | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |

### Lessons

39 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 1 | 4 |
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
| LC-033 | a bug groomed for a lane names its fragment | active | 0 | 1 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 2 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |

### Not measured

Close checklist rows this run gave nothing to measure. Nothing is known to be wrong, so none is
a known issue; nothing is known to be right, so none reads as done.

| Row | State | Why |
| --- | --- | --- |
| cost: Cost, velocity and estimate accuracy | not measured | no per-unit telemetry, no measured run total and no supplied sprint total, so what this sprint cost is not attributable - which is not zero |
