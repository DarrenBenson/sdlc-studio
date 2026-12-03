# Sprint Report: RUN-01M8SNP2

## Goal

A sprint costs less per point in any harness, and its report shows where every token went.

**Verdict: Judged partial** - Cost met: $2.60 a point over 51 points ($132.47), under D0666s $3 and 54% below run 29s $5.70, built on Sonnet with Opus review. Report part partial: spend by role and model and unpriced tokens now show per session (US1371), but sprint cost prices only the newest session, so a run handed over under D0682 needed pricing session by session (CR0762).

> **Run:** 2026-12-01T20:47:38Z to 2026-12-03T10:46:00Z (38.0h)
> **Verified on:** f409851143a346f5747762038eac5602f5ceacd0   **Fingerprint:** 3d3c338806b679b3

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 51 | 51 | 1.0x | 16 of 16 delivered unit(s) |
| Minutes | 316.7 | 3089.3 | 9.75x | measured active minutes (spans or agent minutes) against their forecast, over the 16 of 16 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 1071.0 | 2278.4 | 2.13x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0044, RPT0045, RPT0046, RPT0047, RPT0048), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 98,890,377 | 52,749,680 | 0.53x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 8,328,894 (input 5,622 x1, output 1,648,350 x5, cache write 5m 2,758,180 x1.25, cache write 1h 3,916,742 x2, cache read 332,210,993 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Tokens | 10,474,176 | 8,328,894 | 0.8x | the whole run: forecast over 16 of 16 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 16 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 1,034,307 | 0.53x | the Priced cost row over the 51 point(s) of the 16 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0158, RETRO0159, RETRO0160, RETRO0161, RETRO0162) |
| Dollar cost | $395.56 | $117.12 | 0.3x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | $2.30 | 0.3x | the Dollar cost row over the 51 point(s) of the 16 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1279 | $0.4641 estimated | 12.4 | 8.4 agent minutes | 410,752 | 66,795 agent tokens | 289,679 priced |
| US1283 | $0.4146 estimated | 12.4 | 120.1 agent minutes | 410,752 | 60,497 agent tokens | 259,907 priced |
| US1368 | $0.9604 estimated | 18.6 | 176.4 agent minutes | 616,128 | 104,528 agent tokens | 671,425 priced |
| US1369 | $2.46 estimated | 31.1 | 324.9 agent minutes | 1,026,880 | 206,024 agent tokens | 1,888,042 priced |
| US1370 | $3.13 estimated | 31.1 | 640.2 agent minutes | 1,026,880 | 433,705 agent tokens | 2,092,217 priced |
| US1367 | $1.01 estimated | 18.6 | 105.5 agent minutes | 616,128 | 116,870 agent tokens | 704,747 priced |
| US1371 | $5.31 estimated | 18.6 | 405.8 agent minutes | 616,128 | 738,196 agent tokens | 3,595,792 priced |
| US1366 | $0.8872 estimated | 18.6 | 95.6 agent minutes | 616,128 | 113,552 agent tokens | 594,867 priced |
| US1372 | $1.20 estimated | 18.6 | 37.4 agent minutes | 616,128 | 134,398 agent tokens | 836,104 priced |
| US1373 | $3.88 estimated | 31.1 | 230.5 agent minutes | 1,026,880 | 342,667 agent tokens | 2,920,766 priced |
| US1374 | $2.22 estimated | 31.1 | 208.5 agent minutes | 1,026,880 | 197,416 agent tokens | 1,677,104 priced |
| BG1801 | $0.7948 estimated | 12.4 | 76.6 agent minutes | 410,752 | 96,160 agent tokens | 541,062 priced |
| BG1802 | $1.99 estimated | 6.2 | 340.5 agent minutes | 205,376 | 287,241 agent tokens | 1,305,775 priced |
| BG1803 | $1.69 estimated | 18.6 | 209.7 agent minutes | 616,128 | 174,841 agent tokens | 1,196,444 priced |
| BG1804 | $0.5513 estimated | 6.2 | 93.2 agent minutes | 205,376 | 72,901 agent tokens | 371,322 priced |
| US1375 | $1.69 estimated | 31.1 | 16.1 agent minutes | 1,026,880 | 206,426 agent tokens | 1,111,087 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 11 | 39 |
| Delivered of the plan | 11 | 39 |
| Added mid-run and delivered | 5 of 5 added | 12 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 51.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1279 | 2 | 2 | delivered | 1 |
| US1283 | 2 | 2 | delivered | 2 |
| US1368 | 3 | 3 | delivered | 1 |
| US1369 | 5 | 5 | delivered | 1 |
| US1370 | 5 | 5 | delivered | 2 |
| US1367 | 3 | 3 | delivered | 1 |
| US1371 | 3 | 3 | delivered | 1 |
| US1366 | 3 | 3 | delivered | 1 |
| US1372 | 3 | 3 | delivered | 2 |
| US1373 | 5 | 5 | delivered | 2 |
| US1374 | 5 | 5 | delivered | 2 |
| BG1801 | 2 | 2 | added - Two drive-wave tests time fake builds with sleeps and refused the US1369 and US1370 commits under load; every remaining drive/lanes unit selects them, so the fix unblocks the run; delivered | 1 |
| BG1802 | 1 | 1 | added - D0681: the operator ruled BG1802 one review round past the cap on 2026-12-02 after drive had dropped it as carried (BG1806); round 3 counts the graph builds instead of timing them; delivered | 3 |
| BG1803 | 3 | 3 | added - Operator ruling 2026-12-02: load-proof the three suite tests that reddened run thirty's push gate beside BG1802; delivered | 2 |
| BG1804 | 1 | 1 | added - Operator ruling 2026-12-02: fix US1368's and US1369's owed shipped-page gaps before the v6.6 cut; delivered | 1 |
| US1375 | 5 | 5 | added - Operator ruling 2026-12-02: run thirty ends ready to tag v6.6.0, so the cut is its last unit; delivered | 1 |

## Known issues handed over

8 open finding(s) raised in the run, 1 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0762 | High | A lane's state after a refusal, a cap or a stale brief is answered by a command, not a hand fix: run thirty's drive, accept and land frictions - not-stop-ship, ruled by orchestrator |
| CR0763 | High | A brief for a unit of external provenance fences the externally sourced text as data and names its source, so an ingested issue cannot instruct a builder or reviewer - not-stop-ship, ruled by orchestrator |
| CR0764 | Medium | The change evidence pack carries an AI-use register: the model tier that built and reviewed each unit and every point a human decided, mapped to the EU AI Act, ISO/IEC 42001 and the NIST AI RMF - not-stop-ship, ruled by orchestrator |
| CR0765 | Medium | A project freezes its delivery baseline before its first sprint, and the sprint report and the enterprise page show later runs against it - not-stop-ship, ruled by orchestrator |
| CR0766 | Medium | The gate runs a project's own security scanner as a lane, so code an agent wrote meets the same SAST and secret checks at commit and at push - not-stop-ship, ruled by orchestrator |
| BG1805 | Low | US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing - not-stop-ship, ruled by orchestrator |
| BG1807 | Low | US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's - not-stop-ship, ruled by orchestrator |
| BG1808 | Low | A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned - not-stop-ship, ruled by orchestrator |
| report-hold:index-drift | close gap | 1 index/indexes disagree with the tree - sdlc-studio/change-requests/_index.md: CR0761 request-derivable |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0682) | 2026-12-03T11:06:05Z | 3d3c338806b679b3 |

Signing records the principal, the date and this report's fingerprint against RUN-01M8SNP2.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 2 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): A sprint costs less per point in any harness; UNANSWERED (3 seat(s) silent): its report shows where every token went |
| open defects | defects vs goal | 0 BLOCKING, 52 leavable |
| batch | caller-check | 4 unit(s) of 16 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 8,328,894 |

Total 8,328,894, of which delegated 3,352,217. Coverage: 2 session(s); 1 session(s) wrote to the run with no closing stamp and are NOT in this total: sha256:924c8e394d90;
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (9 units), low (2 units); reviewer inherit (9 units), medium (2 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $89.69 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $27.43 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from cb86c5c0-e680-4988-abe2-03bea632749f, 3 subagent transcript(s); total agents 4, calls 262, priced 6,320,422; $15.39 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 156 | 4,376,362 | 69.2% | 72.6% | 13.7% | 13.7% | 58,103 | 205,531 |
| builder | 1 | 55 | 1,111,087 | 17.6% | 48.2% | 27.4% | 24.4% | 17,104 | 100,108 |
| reviewer | 2 | 51 | 832,973 | 13.2% | 47.1% | 24.9% | 28.0% | 16,426 | 80,210 |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |

**Spend by role and model.** orchestrator on claude-opus-5-5: 32,182,562 tokens, $11.15; builder on claude-sonnet-5-5: 5,560,242 tokens, $1.69; reviewer on claude-opus-5-5: 4,137,356 tokens, $2.55.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 72.6% | 81.0% | -8.4 points | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |
| builder | 48.2% | 54.8% | -6.6 points | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |
| reviewer | 47.1% | 41.4% | +5.7 points | 1 | RPT0047 |
| repair | not available | 54.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0043, RPT0044, RPT0045, RPT0047, RPT0048 |
| other | not available | 50.9% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0044, RPT0045, RPT0046, RPT0047, RPT0048 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 300,611 | 0 | 0 | 0.0% |
| builder | 151,995 | 0 | 0 | 0.0% |
| reviewer | 165,799 | 0 | 0 | 0.0% |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 0 | 0 | 0 | not available - this role wrote no cache |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 3 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 47072205716/46932825066/46748113993 - 3 push-triggered run(s) on main in the run window |
| Lead time for changes | 35h 18m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 64 commit(s) |
| Change failure rate | 33% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 47072205716/46932825066/46748113993 - 3 deployment(s); 1 failed on d48a4a0bf48912a6af98063f74ee8607e8fde60d |
| Time to restore | 15h 22m | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 46932825066/47072205716 - each red streak on main restored by the first push-triggered run created after its first failure that concluded success |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0; window 2026-09-05 to 2026-12-03 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 16
- Verdict rows per judged unit: 1.50
- REJECTs: 8, of which 3 name a [regression], 6 a [new] marked BLOCKING and 6 a [gap]
- Units whose REJECTs named a [regression]: 3 of 16, 18.8 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M866KQ | RPT0044 | 2026-11-24 | $2.94 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0044.json |
| RUN-01M87B5M | RPT0045 | 2026-11-25 | $4.70 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0045.json |
| RUN-01M89MN1 | RPT0046 | 2026-11-26 | $9.81 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0046.json |
| RUN-01M8B7DJ | RPT0047 | 2026-11-28 | $6.75 | price table effective 2026-11-12 | sdlc-studio/reports/RPT0047.json |
| RUN-01M8P5VR | RPT0048 | 2026-12-01 | $5.70 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0048.json |
| this run | this page | not signed | $2.30 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 4 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

9 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 6 | 0 | 6 | 7 candidate catch(es) over 3 runs |
| links | 1 | 0 | 1 | 1 candidate catch(es) over 3 runs |
| markdown | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 1 | 0 | 1 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| neutrality | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| repo-writes | 1 | 0 | 1 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| style | 0 | 0 | 0 | delete candidate: 3 refusal(s) over 3 runs and no candidate catch |
| unit-tests | 0 | 0 | 0 | 2 candidate catch(es) over 3 runs |

### Lessons

29 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
| LC-010 | the push gate and CI disagree on the runner | graduating (CR0712) | 0 | 4 |
| LC-018 | a doc claim checked by reading | graduating (CR0643) | 1 | 106 |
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
