# Sprint Report: RUN-01M8P5VR

## Goal

v6.5.1 is ready to tag and cuts what users pay per point, measured by a meter that counts every agent

**Verdict: Judged achieved** - v6.5.1 is cut (US1360) with the release bar met (49 open, all Low); the meter counts every agent (BG1795, BG1796); review returns to v6.4's level by default (US1363, US1364, US1365, D0670) and the builder cache is on (US1361); this run cost 1.94M priced tokens a point ($5.70) against run 28's 2.44M ($6.75), and the full cut is measured on the next run under 6.5.1's defaults

> **Run:** 2026-11-30T12:11:15Z to 2026-12-01T07:06:24Z (18.9h)
> **Verified on:** 93fcafe3bbab1c940f4df2fe65a420928f76d03e   **Fingerprint:** 044157fbcdc9f13e

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 48 | 54 | 1.12x | 18 of 18 delivered unit(s) |
| Minutes | 280.4 | 3784.3 | 13.5x | measured active minutes (spans or agent minutes) against their forecast, over the 18 of 18 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 732.7 | 1135.2 | 1.55x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0043, RPT0044, RPT0045, RPT0046, RPT0047), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 91,271,472 | 104,765,528 | 1.15x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 24,651,604 (input 8,880 x1, output 3,958,779 x5, cache write 5m 16,163,274 x1.25, cache write 1h 4,520,671 x2, cache read 557,173,187 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0157, RETRO0158, RETRO0159, RETRO0160, RETRO0161) |
| Tokens | 8,940,096 | 24,651,604 | 2.76x | the whole run: forecast over 18 of 18 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 38 delegated total(s) supplied are not added |
| Priced per point | 1,901,489 | 1,940,102 | 1.02x | the Priced cost row over the 54 point(s) of the 18 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0157, RETRO0158, RETRO0159, RETRO0160, RETRO0161) |
| Dollar cost | $365.09 | $307.63 | 0.84x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-12 |
| Dollars per point | $7.61 | $5.70 | 0.75x | the Dollar cost row over the 54 point(s) of the 18 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-12 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1354 | $17.04 estimated | 17.5 | 113.6 agent minutes (2 of 5 agents) | 558,756 | 1,801,018 agent tokens | 5,277,970 priced |
| US1355 | $40.51 estimated | 29.2 | 404.9 agent minutes (2 of 5 agents), 1 of 5 agent totals split by points | 931,260 | 4,696,333 agent tokens, 1 of 5 agent totals split by points | 12,451,757 priced, 1 of 5 agent totals split by points |
| US1356 | $2.30 estimated | 11.7 | 29.3 agent minutes | 372,504 | 148,219 agent tokens | 789,918 priced |
| US1357 | $38.34 estimated | 29.2 | 397.0 agent minutes (2 of 5 agents), 1 of 5 agent totals split by points | 931,260 | 4,543,771 agent tokens, 1 of 5 agent totals split by points | 11,660,138 priced, 1 of 5 agent totals split by points |
| US1358 | $4.18 estimated | 17.5 | 90.2 agent minutes | 558,756 | 236,615 agent tokens | 1,381,793 priced |
| US1359 | $22.93 estimated | 17.5 | 475.0 agent minutes (1 of 4 agents) | 558,756 | 1,966,986 agent tokens | 7,677,613 priced |
| US1361 | $2.55 estimated | 11.7 | 61.1 agent minutes | 372,504 | 233,361 agent tokens | 821,901 priced |
| US1362 | $3.97 estimated | 11.7 | 102.9 agent minutes | 372,504 | 275,834 agent tokens | 1,228,509 priced |
| BG1795 | $4.11 estimated | 11.7 | 68.6 agent minutes | 372,504 | 348,618 agent tokens | 1,315,455 priced |
| BG1796 | $8.07 estimated | 11.7 | 465.7 agent minutes | 372,504 | 580,724 agent tokens | 2,767,293 priced |
| US1360 | $8.49 estimated | 29.2 | 90.9 agent minutes | 931,260 | 367,957 agent tokens | 3,121,303 priced |
| BG1797 | $17.86 estimated | 11.7 | 765.1 agent minutes (2 of 4 agents) | 372,504 | 1,554,322 agent tokens | 5,698,229 priced |
| BG1786 | $12.09 estimated | 11.7 | 359.8 agent minutes (1 of 3 agents) | 372,504 | 1,367,113 agent tokens | 3,654,549 priced |
| US1364 | $6.44 estimated | 11.7 | 107.3 agent minutes | 372,504 | 298,646 agent tokens | 2,317,361 priced |
| US1363 | $3.60 estimated | 17.5 | 48.3 agent minutes | 558,756 | 187,910 agent tokens | 1,249,737 priced |
| US1365 | $5.63 estimated | 11.7 | 150.6 agent minutes | 372,504 | 253,016 agent tokens | 2,057,050 priced |
| BG1798 | $1.71 estimated | 5.8 | 40.1 agent minutes | 186,252 | 110,147 agent tokens | 526,879 priced |
| BG1800 | $1.91 estimated | 11.7 | 13.8 agent minutes | 372,504 | 118,989 agent tokens | 606,383 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 11 | 34 |
| Delivered of the plan | 11 | 34 |
| Added mid-run and delivered | 7 of 7 added | 14 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 54.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1354 | 3 | 3 | delivered | 2 |
| US1355 | 5 | 8 | delivered | 2 |
| US1356 | 2 | 2 | delivered | 1 |
| US1357 | 5 | 8 | delivered | 2 |
| US1358 | 3 | 3 | delivered | 1 |
| US1359 | 3 | 3 | delivered | 2 |
| US1361 | 2 | 2 | delivered | 1 |
| US1362 | 2 | 2 | delivered | 1 |
| BG1795 | 2 | 2 | delivered | 2 |
| BG1796 | 2 | 2 | delivered | 2 |
| US1360 | 5 | 5 | delivered | 2 |
| BG1797 | 2 | 2 | added - release bar margin and the run's own friction (D0667); delivered | 3 |
| BG1786 | 2 | 2 | added - release bar margin and the run's own friction (D0667); delivered | 1 |
| US1364 | 2 | 2 | added - CR0759 under D0671; delivered | 2 |
| US1363 | 3 | 3 | added - CR0759 under D0671; delivered | 1 |
| US1365 | 2 | 2 | added - CR0759 (D0670): the brief's mutant replay becomes opt-in, the third of the v6.4-level defaults; delivered | 1 |
| BG1798 | 1 | 1 | added - the push boundary's full suite is red on it (a tag-less copy reads the 6.5.0 cut's annex version from the working tree); main cannot be pushed until it is fixed; delivered | 1 |
| BG1800 | 2 | 2 | added - the 6.5.1 cut's release record would name 33 reports from earlier releases; fixed before the cut; delivered | 1 |

## Known issues handed over

2 open finding(s) raised in the run, 2 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0760 | High | A land is refused at most once per cause: the builder brief states what the land and commit gates will check, and a builder can run the commit's own selection before hand-back - not-stop-ship, ruled by orchestrator |
| BG1799 | Low | The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling - not-stop-ship, ruled by orchestrator |
| cache-read | close gap | RETRO0162: repair's cache-read share 40.7% is 17.4 points below its mean 58.1% over 5 signed page(s) (RPT0042, RPT0043, RPT0044, RPT0045, RPT0047), more than 10. The retro names repair under `## Cost` |
| cache-read | close gap | RETRO0162: other's cache-read share 41.2% is 10.2 points below its mean 51.4% over 5 signed page(s) (RPT0043, RPT0044, RPT0045, RPT0046, RPT0047), more than 10. The retro names other under `## Cost` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0661) | 2026-12-01T07:38:54Z | 044157fbcdc9f13e |

Signing records the principal, the date and this report's fingerprint against RUN-01M8P5VR.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): v6.5.1 is ready to tag and cuts what users pay per point, measured by a meter that counts every agent |
| open defects | defects vs goal | 0 BLOCKING, 49 leavable |
| batch | caller-check | 6 unit(s) of 18 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| claude-opus-5-5 | 24,651,604 |

Total 24,651,604, of which delegated 19,089,579. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (11 units); reviewer inherit (11 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $307.63 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 22a70b7a-3a7d-4765-af64-d4874a925be4, 61 subagent transcript(s); total agents 62, calls 4,102, priced 104,707,441. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 923 | 27,726,572 | 26.5% | 80.1% | 10.8% | 9.1% | 120,665 | 242,213 |
| builder | 18 | 1,212 | 24,651,251 | 23.5% | 49.1% | 27.0% | 23.9% | 16,392 | 103,545 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 19 | 1,254 | 39,952,587 | 38.2% | 40.7% | 40.3% | 19.0% | 16,293 | 139,144 |
| other | 24 | 713 | 12,377,032 | 11.8% | 41.2% | 28.3% | 30.5% | 16,512 | 75,452 |

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 80.1% | 81.2% | -1.1 points | 5 | RPT0043, RPT0044, RPT0045, RPT0046, RPT0047 |
| builder | 49.1% | 58.4% | -9.3 points | 5 | RPT0043, RPT0044, RPT0045, RPT0046, RPT0047 |
| reviewer | not available | 41.4% | not available - this run's closing reading states no cache-read share for this role | 1 | RPT0047 |
| repair | 40.7% | 58.1% | -17.4 points | 5 | RPT0042, RPT0043, RPT0044, RPT0045, RPT0047 |
| other | 41.2% | 51.4% | -10.2 points | 5 | RPT0043, RPT0044, RPT0045, RPT0046, RPT0047 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 1,392,210 | 0 | 101,884 | 6.8% |
| builder | 2,542,769 | 1,657,664 | 238,213 | 42.7% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 4,043,584 | 7,412,346 | 492,348 | 66.2% |
| other | 2,228,626 | 572,329 | 0 | 20.4% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 3 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 46588945167/46575346914/46426547406 - 3 push-triggered run(s) on main in the run window |
| Lead time for changes | 18h 8m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 63 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 46588945167/46575346914/46426547406 - 3 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 46588945167/46575346914/46426547406 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1; window 2026-09-03 to 2026-12-01 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
| took a solution review | 7 | 5 | 71% | 1.9 | 2.7 | 6,828,864 |
| took none | 11 | 7 | 64% | 1.4 | not taken | 1,527,435 |

**Review yield.** What the run's review spend bought, over every unit the delivery review judged
in the run. Rounds count verdict rows, one per seat per round, to two places; the Solution review
section splits its units by group to one place. A REJECT naming two kinds of finding counts under
both. A blocking new finding is a `[new]` marked BLOCKING. A [gap] never blocks, so the gap count is
of REJECTs that named one beside a blocking finding. Regressions caught counts each unit once, so a
regression named again after a failed repair does not count twice.

- Read from sdlc-studio/reviews/critic-verdicts.md
- Units the delivery review judged: 18
- Verdict rows per judged unit: 1.56
- REJECTs: 6, of which 1 name a [regression], 5 a [new] marked BLOCKING and 5 a [gap]
- Units whose REJECTs named a [regression]: 1 of 18, 5.6 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M84Z8Z | RPT0043 | 2026-11-24 | $2.94 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0043.json |
| RUN-01M866KQ | RPT0044 | 2026-11-24 | $2.94 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0044.json |
| RUN-01M87B5M | RPT0045 | 2026-11-25 | $4.70 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0045.json |
| RUN-01M89MN1 | RPT0046 | 2026-11-26 | $9.81 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0046.json |
| RUN-01M8B7DJ | RPT0047 | 2026-11-28 | $6.75 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0047.json |
| this run | this page | not signed | $5.70 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 3 time(s), 0 of them by citing a
precedent; the operator ruled 4 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

11 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 2 | 0 | 2 | 7 candidate catch(es) over 3 runs |
| links | 1 | 0 | 1 | 1 candidate catch(es) over 3 runs |
| markdown | 2 | 0 | 2 | 1 candidate catch(es) over 3 runs |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| neutrality | 2 | 0 | 2 | 2 candidate catch(es) over 3 runs |
| repo-writes | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| style | 2 | 0 | 2 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| unit-tests | 0 | 0 | 0 | 2 candidate catch(es) over 3 runs |

### Lessons

26 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
| LC-010 | the push gate and CI disagree on the runner | graduating (CR0712) | 0 | 4 |
| LC-018 | a doc claim checked by reading | graduating (CR0643) | 1 | 105 |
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
