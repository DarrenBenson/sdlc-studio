# Sprint Report: RUN-01M93MJX

## Goal

The 6.6.0 evidence pack lists every unit its signed reports delivered, so v6.6.0 can be tagged

**Verdict: Judged achieved** - 1 unit, 1 point, Fixed at round one; the 6.6.0 evidence pack lists all 22 delivered units; bar met at 49 open, all Low

> **Run:** 2026-12-05T17:39:17Z to 2026-12-05T18:14:21Z (0.6h)
> **Verified on:** 0dae1c8082bde75fa4ea52a38f3b002d2601dc31   **Fingerprint:** 88171eaf445344e8

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 1 | 1 | 1.0x | 1 of 1 delivered unit(s) |
| Minutes | 6.2 | 11.9 | 1.92x | measured active minutes (spans or agent minutes) against their forecast, over the 1 of 1 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 33.8 | 35.1 | 1.04x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0046, RPT0047, RPT0048, RPT0049, RPT0050), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 1,939,027 | 1,458,885 | 0.75x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 228,492 (input 174 x1, output 59,911 x5, cache write 5m 82,037 x1.25, cache write 1h 86,370 x2, cache read 8,838,695 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Tokens | 205,376 | 228,492 | 1.11x | the whole run: forecast over 1 of 1 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 1 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 1,458,885 | 0.75x | the Priced cost row over the 1 point(s) of the 1 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Dollar cost | $7.76 | $3.58 | 0.46x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $3.58 | 0.46x | the Dollar cost row over the 1 point(s) of the 1 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1814 | $0.4902 estimated | 6.2 | 11.9 agent minutes | 205,376 | 71,317 agent tokens | 308,020 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 1 | 1 |
| Delivered of the plan | 1 | 1 |
| Added mid-run and delivered | 0 of 0 added | 0 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 1.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1814 | 1 | 1 | delivered | 1 |

## Known issues handed over

0 open finding(s) raised in the run, 2 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| cache-read | close gap | RETRO0165: builder's cache-read share 40.9% is 10.7 points below its mean 51.6% over 5 signed page(s) (RPT0046, RPT0047, RPT0048, RPT0049, RPT0050), more than 10. The retro names builder under `## Cost` |
| report-hold:index-drift | close gap | 1 index/indexes disagree with the tree - sdlc-studio/change-requests/_index.md: CR0761 request-derivable |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0691) | 2026-12-05T18:14:40Z | 88171eaf445344e8 |

Signing records the principal, the date and this report's fingerprint against RUN-01M93MJX.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): The 6.6.0 evidence pack lists every unit its signed reports delivered, so v6.6.0 can be tagged |
| open defects | defects vs goal | 0 BLOCKING, 49 leavable |
| batch | caller-check | 1 unit(s) of 1 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 228,492 |

Total 228,492, of which delegated 71,317. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (1 unit); reviewer inherit (1 unit).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $3.09 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $0.4902 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 2bfcb4c9-a867-483f-b6d0-4772e2f01c70, 16 subagent transcript(s); total agents 3, calls 80, priced 1,458,885; $3.58 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 24 | 747,517 | 51.2% | 81.2% | 7.6% | 11.2% | 239,265 | 254,065 |
| builder | 1 | 29 | 308,020 | 21.1% | 40.9% | 37.7% | 21.4% | 17,561 | 45,411 |
| reviewer | 1 | 27 | 403,348 | 27.6% | 37.5% | 25.4% | 37.1% | 17,190 | 58,993 |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-5: 6,114,338 tokens, $1.78; builder on claude-sonnet-5-5: 1,330,098 tokens, $0.49; reviewer on claude-opus-5-5: 1,622,751 tokens, $1.31.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 81.2% | 75.0% | +6.2 points | 5 | RPT0046, RPT0047, RPT0048, RPT0049, RPT0050 |
| builder | 40.9% | 51.6% | -10.7 points | 5 | RPT0046, RPT0047, RPT0048, RPT0049, RPT0050 |
| reviewer | 37.5% | 41.7% | -4.2 points | 3 | RPT0047, RPT0049, RPT0050 |
| repair | not available | 52.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0044, RPT0045, RPT0047, RPT0048, RPT0050 |
| other | not available | 50.9% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 28,305 | 0 | 0 | 0.0% |
| builder | 58,065 | 0 | 0 | 0.0% |
| reviewer | 82,037 | 0 | 0 | 0.0% |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 0 | 0 | 0 | not available - this role wrote no cache |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 3 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 3 commit(s) on main inside the run window |
| Lead time for changes | 0h 13m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 3 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0; window 2026-09-07 to 2026-12-05 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

### Calibration

| Rate | Value | Source |
| --- | --- | --- |
| Tokens per point | 205,376 | velocity-record |
| Minutes per point | 6.21 | measured on claude-opus-5-5: median of RETRO0131, RETRO0132, RETRO0133, RETRO0162 |

**Solution review: NOT MEASURED** - no unit in the run took a solution review (consulted sdlc-studio/reviews/solution-reviews.md)

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 1
- Verdict rows per judged unit: 1.00
- REJECTs: 0, of which 0 name a [regression], 0 a [new] marked BLOCKING and 0 a [gap]
- Units whose REJECTs named a [regression]: 0 of 1, 0.0 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M89MN1 | RPT0046 | 2026-11-26 | $9.81 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0046.json |
| RUN-01M8B7DJ | RPT0047 | 2026-11-28 | $6.75 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0047.json |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| this run | this page | not signed | $3.58 | price table effective 2026-11-30 | this page's Estimates |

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
| gate | 0 | 0 | 0 | delete candidate: 6 refusal(s) over 3 runs and no candidate catch |
| links | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| neutrality | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

### Lessons

32 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
| LC-010 | the push gate and CI disagree on the runner | graduating (CR0712) | 0 | 4 |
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
