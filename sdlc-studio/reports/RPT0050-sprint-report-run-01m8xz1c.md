# Sprint Report: RUN-01M8XZ1C

## Goal

v6.6.0 is ready to tag: its notes say only what the code does and its disclosure meets the bar

**Verdict: Judged achieved** - 6 units, 12 points, all Fixed; the notes, changelog, upgrade page, config reference and TRD state the code's cache defaults and model line; bar met at 49 open, all Low

> **Run:** 2026-12-03T12:48:29Z to 2026-12-05T17:23:49Z (52.6h)
> **Verified on:** f2c9c09f6b0455513a9450535e7c8220ec856332   **Fingerprint:** cc1873c1417291cc

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 12 | 12 | 1.0x | 6 of 6 delivered unit(s) |
| Minutes | 74.4 | 406.2 | 5.46x | measured active minutes (spans or agent minutes) against their forecast, over the 6 of 6 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 355.7 | 3155.3 | 8.87x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0045, RPT0046, RPT0047, RPT0048, RPT0049), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 23,268,324 | 22,982,820 | 0.99x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 4,971,753 (input 2,258 x1, output 767,625 x5, cache write 5m 2,117,828 x1.25, cache write 1h 2,084,042 x2, cache read 123,270,681 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Tokens | 2,464,512 | 4,971,753 | 2.02x | the whole run: forecast over 6 of 6 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 8 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 1,915,235 | 0.99x | the Priced cost row over the 12 point(s) of the 6 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Dollar cost | $93.07 | $59.79 | 0.64x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $4.98 | 0.64x | the Dollar cost row over the 12 point(s) of the 6 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1805 | $0.8028 estimated | 12.4 | 29.7 agent minutes, split by points | 410,752 | 82,789 agent tokens, split by points | 567,993 priced, split by points |
| BG1807 | $1.69 estimated | 12.4 | 89.4 agent minutes, split by points | 410,752 | 153,214 agent tokens, split by points | 1,241,905 priced, split by points |
| BG1808 | $3.08 estimated | 12.4 | 225.4 agent minutes, 1 of 3 agent totals split by points | 410,752 | 339,046 agent tokens, 1 of 3 agent totals split by points | 2,161,873 priced, 1 of 3 agent totals split by points |
| BG1809 | $0.4772 estimated | 12.4 | 5.8 agent minutes | 410,752 | 71,961 agent tokens | 294,498 priced |
| BG1812 | $1.16 estimated | 6.2 | 15.2 agent minutes | 205,376 | 115,329 agent tokens | 840,343 priced |
| BG1813 | $1.09 estimated | 18.6 | 40.7 agent minutes | 616,128 | 111,709 agent tokens | 785,464 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 4 | 8 |
| Delivered of the plan | 4 | 8 |
| Added mid-run and delivered | 2 of 2 added | 4 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 12.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1805 | 2 | 2 | delivered | 1 |
| BG1807 | 2 | 2 | delivered | 2 |
| BG1808 | 2 | 2 | delivered | 4 |
| BG1809 | 2 | 2 | delivered | 1 |
| BG1812 | 1 | 1 | added - Sprint Goal: BG1809's qa review found the 6.6.0 notes and changelog state a repair cache default (5 min) the code no longer ships (60 since BG1807); the notes must say only what the code does before the tag (D0684); delivered | 1 |
| BG1813 | 3 | 3 | added - Sprint Goal: BG1812's qa review found BG1807's repair default of 60 is lost in lanes.cache_minutes' fallback, the reference names an unread builder key, and the notes tell a five-minute-card project nothing; the notes must say only what the code does, and an open BG1813 would put the disclosure at 50, over the bar (D0684); delivered | 1 |

## Known issues handed over

4 open finding(s) raised in the run, 2 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0767 | Medium | A lane brief carries only the lessons that apply to its unit, a repair that keeps failing review moves up a model tier, and a repair brief carries the reviewer's reproduction - not-stop-ship, ruled by orchestrator |
| CR0768 | Medium | Dollars from the price table lead every cost figure, and the fixed-weight token figure is kept only as a labelled comparison unit - not-stop-ship, ruled by orchestrator |
| CR0769 | Medium | Drive checks the machine's load and other projects' test runs before it starts a builder or reviewer, and a verifier timeout under load says so - not-stop-ship, ruled by orchestrator |
| CR0770 | Low | The v6.6.0 tag run's tooling frictions: the review cap's carry path, the accept timeout, lane worktrees and self-referential criteria - not-stop-ship, ruled by orchestrator |
| cache-read | close gap | RETRO0164: orchestrator's cache-read share 61.4% is 17.5 points below its mean 78.9% over 5 signed page(s) (RPT0045, RPT0046, RPT0047, RPT0048, RPT0049), more than 10. The retro names orchestrator under `## Cost` |
| report-hold:index-drift | close gap | 1 index/indexes disagree with the tree - sdlc-studio/change-requests/_index.md: CR0761 request-derivable |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0684) | 2026-12-05T17:24:43Z | cc1873c1417291cc |

Signing records the principal, the date and this report's fingerprint against RUN-01M8XZ1C.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): v6.6.0 is ready to tag: its notes say only what the code does and its disclosure meets the bar |
| open defects | defects vs goal | 0 BLOCKING, 49 leavable |
| batch | caller-check | 6 unit(s) of 6 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 4,971,753 |

Total 4,971,753, of which delegated 874,048. Coverage: 1 session(s); 1 session(s) wrote to the run with no closing stamp and are NOT in this total: sha256:3d1cb5665419;
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (4 units); reviewer inherit (4 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $52.29 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $7.49 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 2bfcb4c9-a867-483f-b6d0-4772e2f01c70, 14 subagent transcript(s); total agents 15, calls 1,057, priced 23,126,497; $60.28 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 374 | 10,847,411 | 46.9% | 61.4% | 28.3% | 10.2% | 52,304 | 182,290 |
| builder | 4 | 290 | 4,404,113 | 19.0% | 61.6% | 20.2% | 18.2% | 17,639 | 95,076 |
| reviewer | 8 | 319 | 6,955,003 | 30.1% | 36.6% | 38.1% | 25.3% | 16,970 | 86,406 |
| repair | 2 | 74 | 919,969 | 4.0% | 48.3% | 32.8% | 18.9% | 17,887 | 62,050 |
| other | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-5: 68,398,663 tokens, $30.06; builder on claude-sonnet-5-5: 27,732,320 tokens, $6.10; reviewer on claude-opus-5-5: 27,915,941 tokens, $22.73; repair on claude-sonnet-5-5: 4,626,497 tokens, $1.40.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 61.4% | 78.9% | -17.5 points | 5 | RPT0045, RPT0046, RPT0047, RPT0048, RPT0049 |
| builder | 61.6% | 51.9% | +9.7 points | 5 | RPT0045, RPT0046, RPT0047, RPT0048, RPT0049 |
| reviewer | 36.6% | 44.2% | -7.6 points | 2 | RPT0047, RPT0049 |
| repair | 48.3% | 54.2% | -5.9 points | 5 | RPT0043, RPT0044, RPT0045, RPT0047, RPT0048 |
| other | not available | 50.9% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 662,130 | 0 | 873,530 | 56.9% |
| builder | 444,438 | 0 | 0 | 0.0% |
| reviewer | 896,999 | 1,220,829 | 0 | 57.6% |
| repair | 150,890 | 0 | 0 | 0.0% |
| other | 0 | 0 | 0 | not available - this role wrote no cache |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 6 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 47542501611/47532454890/47325334147/47296461097/47166664912/47143596175 - 6 push-triggered run(s) on main in the run window |
| Lead time for changes | 52h 21m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 26 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 47542501611/47532454890/47325334147/47296461097/47166664912/47143596175 - 6 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 47542501611/47532454890/47325334147/47296461097/47166664912/47143596175 - no push-triggered run on main concluded failure |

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
- Units the delivery review judged: 6
- Verdict rows per judged unit: 1.67
- REJECTs: 4, of which 4 name a [regression], 0 a [new] marked BLOCKING and 3 a [gap]
- Units whose REJECTs named a [regression]: 2 of 6, 33.3 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M87B5M | RPT0045 | 2026-11-25 | $4.70 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0045.json |
| RUN-01M89MN1 | RPT0046 | 2026-11-26 | $9.81 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0046.json |
| RUN-01M8B7DJ | RPT0047 | 2026-11-28 | $6.75 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0047.json |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| RUN-01M8SNP2 | RPT0049 | 2026-12-03 | $2.30 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0049.json |
| this run | this page | not signed | $4.98 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 6 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

0 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | delete candidate: 8 refusal(s) over 3 runs and no candidate catch |
| links | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| neutrality | 0 | 0 | 0 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| style | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |

### Lessons

31 lesson class(es) in force at this close.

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
