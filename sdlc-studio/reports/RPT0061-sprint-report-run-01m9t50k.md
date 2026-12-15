# Sprint Report: RUN-01M9T50K

READY TO SIGN

## Goal

CR0787: a bug fix covers the whole defect it names, and a sweep stops re-raising its own Low follow-ups

**Verdict: Judged achieved** - Every bug filer now records the defect's reach, an invariant and its origin, validate judges bugs written in that shape (honouring adopt_after), sweeps stop re-raising their own follow-ups, and the merge with v6.6.2 is reconciled by BG2012 to BG2014.

> **Run:** 2026-12-14T11:46:00Z to 2026-12-15T10:41:45Z (22.9h)
> **Verified on:** 6513d2f45a5634d4c859545154381817d0e21a9a   **Fingerprint:** 921859cd7ef3152a

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 31 | 31 | 1.0x | 13 of 13 delivered unit(s) |
| Minutes | 1049.7 | 643.4 | 0.61x | measured active minutes (spans or agent minutes) against their forecast, over the 13 of 13 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 330.6 | 1375.8 | 4.16x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0055, RPT0056, RPT0057, RPT0058, RPT0059), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 38,007,736 | 51,300,896 | 1.35x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 11,097,738 (input 4,644 x1, output 1,214,010 x5, cache write 5m 9,087,314 x1.25, cache write 1h 791,770 x2, cache read 322,835,200 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; the meter was re-read at the close of 2026-12-15T10:40:57Z, after the run was reopened at 2026-12-15T08:35:49Z, so this figure runs from the run's open to that close; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173) |
| Tokens | 6,366,656 | 11,097,738 | 1.74x | the whole run: forecast over 13 of 13 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 15 delegated total(s) supplied are not added |
| Priced per point | 1,226,056 | 1,654,868 | 1.35x | the Priced cost row over the 31 point(s) of the 13 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173) |
| Dollar cost | $152.03 | $139.50 | 0.92x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $4.90 | $4.50 | 0.92x | the Dollar cost row over the 31 point(s) of the 13 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1446 | $6.01 estimated | 101.6 | 59.3 agent minutes | 616,128 | 536,235 agent tokens | 2,081,261 priced |
| US1440 | $5.43 estimated | 67.7 | 110.8 agent minutes | 410,752 | 635,343 agent tokens | 1,765,803 priced |
| US1441 | $9.27 estimated | 101.6 | 62.0 agent minutes | 616,128 | 508,670 agent tokens | 3,680,381 priced |
| US1442 | $6.95 estimated | 101.6 | 67.7 agent minutes | 616,128 | 490,184 agent tokens | 2,582,151 priced |
| US1443 | $6.73 estimated | 67.7 | 154.3 agent minutes | 410,752 | 670,262 agent tokens | 2,285,060 priced |
| US1444 | $5.87 estimated | 169.2 | 63.0 agent minutes | 1,026,880 | 474,232 agent tokens | 2,131,296 priced |
| US1445 | $2.42 estimated | 33.9 | 8.5 agent minutes | 205,376 | 175,606 agent tokens | 873,811 priced |
| BG2002 | $0.8678 estimated | 33.9 | 5.9 agent minutes | 205,376 | 73,453 agent tokens | 309,157 priced |
| BG2003 | $1.06 estimated | 33.9 | 13.2 agent minutes | 205,376 | 108,096 agent tokens | 352,587 priced |
| BG2010 | $5.84 estimated | 101.6 | 60.3 agent minutes | 616,128 | 482,430 agent tokens | 2,087,294 priced |
| BG2012 | $0.9381 estimated | 67.7 | 11.0 agent minutes, split by points | 410,752 | 91,908 agent tokens, split by points | 319,872 priced, split by points |
| BG2013 | $1.41 estimated | 101.6 | 16.5 agent minutes, split by points | 616,128 | 137,861 agent tokens, split by points | 479,808 priced, split by points |
| BG2014 | $0.9381 estimated | 67.7 | 11.0 agent minutes, split by points | 410,752 | 91,907 agent tokens, split by points | 319,872 priced, split by points |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 7 | 19 |
| Delivered of the plan | 7 | 19 |
| Added mid-run and delivered | 6 of 6 added | 12 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 31.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1446 | 3 | 3 | delivered | 3 |
| US1440 | 2 | 2 | delivered | 2 |
| US1441 | 3 | 3 | delivered | 1 |
| US1442 | 3 | 3 | delivered | 4 |
| US1443 | 2 | 2 | delivered | 2 |
| US1444 | 5 | 5 | delivered | 1 |
| US1445 | 1 | 1 | delivered | 1 |
| BG2002 | 1 | 1 | added - Regression from US1444 that reddens the commit gate on the run's branch; it blocked US1443's landing; delivered | 1 |
| BG2003 | 1 | 1 | added - no reason recorded; delivered | 1 |
| BG2010 | 3 | 3 | added - no reason recorded; delivered | 2 |
| BG2012 | 2 | 2 | added - no reason recorded; delivered | 1 |
| BG2013 | 3 | 3 | added - no reason recorded; delivered | 1 |
| BG2014 | 2 | 2 | added - no reason recorded; delivered | 1 |

## Known issues handed over

31 open finding(s) raised in the run, 0 close gap(s), 0 carried unit(s); 3 handed to the next run, 28 Low left in the backlog for the next planned sweep

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| CR0788 | Medium | Prevent or retire lesson LC-061 (a reviewer's in-scope pre-existing shape becomes a bug at once) - deferred, ruled by Claude (orchestrator) |
| CR0789 | Medium | Spike: a shared test-workspace builder, judged by replaying five fixed bugs before and after - deferred, ruled by Claude (orchestrator) |
| CR0790 | Medium | Leaner orchestration: capped hand-backs, a blast-radius note and sprint goal in every brief, and a QUESTION outcome for builders - deferred, ruled by Claude (orchestrator) |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1980 | Low | critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the refusal only surfaces at sign or evidence-pack time - deferred, ruled by Claude (orchestrator) |
| BG1982 | Low | The PRD has no requirement for the Definition of Ready at transition, the forced Done reopen or the spend-correction ledger, and its transcripts default is stale - deferred, ruled by Claude (orchestrator) |
| BG1983 | Low | Four CHANGELOG 6.6.2 entries name no unit id, so two of them cannot be traced to a bug - deferred, ruled by Claude (orchestrator) |
| BG1984 | Low | The 6.6.2 notes and CHANGELOG say the meter finds the live transcript wherever the harness filed it, which is broader than the search - deferred, ruled by Claude (orchestrator) |
| BG1985 | Low | The TRD's ADR-016, cost model and 6.6.2 revision row predate the delta's two-seat repair, lane-run totals and new ledger - deferred, ruled by Claude (orchestrator) |
| BG1986 | Low | The v6.6.1 and v6.6.2 cut modules hard-code the 6.7 Coverage tail and will fail at the 6.7.0 cut - deferred, ruled by Claude (orchestrator) |
| BG1987 | Low | Three test modules are never selected by a change to their subject and one is credited to the wrong script - deferred, ruled by Claude (orchestrator) |
| BG1988 | Low | Four 6.6.2 commits changed TSD prose with no revision row - deferred, ruled by Claude (orchestrator) |
| BG1989 | Low | The carve-out may still excuse a key in one deeply nested quote and fence shape recorded in BG1970's APPROVE - deferred, ruled by Claude (orchestrator) |
| BG1990 | Low | A `test_gate` comment says an item comment ended by a blank line is CommonMark, where only markdown-it reads it so - deferred, ruled by Claude (orchestrator) |
| BG1991 | Low | `review_prep` counts a persona unused when its display name wraps across a line or holds doubled spaces - deferred, ruled by Claude (orchestrator) |
| BG1992 | Low | US1362 and US1438 still cast Abena Osei in roles her card does not give her, and BG1977 item 1 is already met - deferred, ruled by Claude (orchestrator) |
| BG1993 | Low | A triaged bug can reach Fixed with its triage scaffold lines unreplaced - deferred, ruled by Claude (orchestrator) |
| BG1994 | Low | An eval fixture still teaches the bug command without summary, steps or fix, and the doc test that pins them scans only top-level docs - deferred, ruled by Claude (orchestrator) |
| BG1995 | Low | A second --force override leaves the first message's tail in the Forced-override field - deferred, ruled by Claude (orchestrator) |
| BG1996 | Low | US1439 AC1 checks six of the 138 folded fragments - deferred, ruled by Claude (orchestrator) |
| BG1997 | Low | US1427 AC5's stamps-staged clause is pinned by no Verify - deferred, ruled by Claude (orchestrator) |
| BG1998 | Low | The release gate's per-verifier ceiling is not measured on the gate host, so a slow criterion reads red - deferred, ruled by Claude (orchestrator) |
| BG1999 | Low | The TRD's .local state table omits four files shipped code writes, and no test checks writer to row - deferred, ruled by Claude (orchestrator) |
| BG2000 | Low | The carve-out's code reader over-reads a numbered heading item after a paragraph and a line after a nested item's fence - deferred, ruled by Claude (orchestrator) |
| BG2001 | Low | The Ctrl-C lane-land test's timer.stop() call site is unpinned - deferred, ruled by Claude (orchestrator) |
| BG2004 | Low | artifact batch derives a bug's origin without the warning the other filers print - deferred, ruled by Claude (orchestrator) |
| BG2005 | Low | The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch - deferred, ruled by Claude (orchestrator) |
| BG2006 | Low | lane land cannot see another clone's gate-host run and its 1800s commit cap has no override - deferred, ruled by Claude (orchestrator) |
| BG2007 | Low | The shipped-examples test costs about 53 seconds on every commit that selects it - deferred, ruled by Claude (orchestrator) |
| BG2008 | Low | A Reach heading inside a code fence still counts as the bug's Reach - deferred, ruled by Claude (orchestrator) |
| BG2009 | Low | The lane criteria parser refuses a story heading of the form AC1 (invariant) - deferred, ruled by Claude (orchestrator) |
| BG2011 | Low | Reach and invariant filing has six unpinned or overstated edges - deferred, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson (entered under delegation, authorised by decision D0729) | 2026-12-15T10:44:46Z | 921859cd7ef3152a |

Signing records the principal, the date and this report's fingerprint against RUN-01M9T50K.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | not run - a goal panel needs at least one seat - an empty panel returns a verdict nobody gave |
| open defects | defects vs goal | 0 BLOCKING, 37 leavable |
| batch | caller-check | 12 unit(s) of 13 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 11,097,738 |

Total 11,097,738, of which delegated 4,476,187. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder NOT MEASURED - the plan on disk is not the plan the run record names (sha256:5521a3f730da3a9f7efd386ad61842e9db8ad38d2878f27de91d3a5ab2c75986); reviewer NOT MEASURED - the plan on disk is not the plan the run record names (sha256:5521a3f730da3a9f7efd386ad61842e9db8ad38d2878f27de91d3a5ab2c75986).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $138.37 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $1.13 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 7c142c0d-37cf-471b-9747-cab295ba71f5, 37 subagent transcript(s); total agents 38, calls 2,138, priced 51,300,896; $139.50 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 500 | 14,434,634 | 28.1% | 81.6% | 11.0% | 7.4% | 180,297 | 237,093 |
| builder | 11 | 725 | 16,862,832 | 32.9% | 60.8% | 25.1% | 14.0% | 57,912 | 146,208 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 2 | 116 | 2,405,522 | 4.7% | 58.6% | 28.5% | 12.9% | 58,200 | 126,321 |
| other | 24 | 797 | 17,597,908 | 34.3% | 50.2% | 36.6% | 13.2% | 57,563 | 117,338 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 118,761,558 tokens, $34.19; builder on claude-opus-5-5: 106,472,996 tokens, $46.93; repair on claude-opus-5-5: 14,715,079 tokens, $6.80; other on claude-opus-5-5: 91,314,611 tokens, $50.45; other on claude-sonnet-5-5: 2,668,694 tokens, $1.13.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 81.6% | 81.0% | +0.6 points | 5 | RPT0052, RPT0057, RPT0058, RPT0059, RPT0060 |
| builder | 60.8% | 50.6% | +10.2 points | 5 | RPT0050, RPT0051, RPT0052, RPT0057, RPT0058 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | 58.6% | 49.2% | +9.4 points | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | 50.2% | 53.3% | -3.1 points | 5 | RPT0052, RPT0057, RPT0058, RPT0059, RPT0060 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 686,465 | 0 | 105,305 | 13.3% |
| builder | 1,667,613 | 1,724,507 | 0 | 50.8% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 264,305 | 284,017 | 0 | 51.8% |
| other | 2,604,800 | 2,542,072 | 0 | 49.4% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 6 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49425968549/49414085817/49407012127/49371968168/49349418821/49318011171 - 6 push-triggered run(s) on main in the run window |
| Lead time for changes | 20h 48m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 50 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 49425968549/49414085817/49407012127/49371968168/49349418821/49318011171 - 6 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 49425968549/49414085817/49407012127/49371968168/49349418821/49318011171 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-17 to 2026-12-15 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 13
- Verdict rows per judged unit: 1.62
- REJECTs: 6, of which 0 name a [regression], 6 a [new] marked BLOCKING and 6 a [gap]
- Units whose REJECTs named a [regression]: 0 of 13, 0.0 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| RUN-01M9J4FZ | RPT0057 | 2026-12-12 | $2.16 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0057.json |
| RUN-01M9N1TC | RPT0058 | 2026-12-13 | $2.56 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0058.json |
| RUN-01M9RZ6R | RPT0059 | 2026-12-14 | $3.17 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0059.json |
| RUN-01M9SYPR | RPT0060 | 2026-12-14 | $7.06 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0060.json |
| this run | this page | not signed | $4.50 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 2 time(s), 0 of them by citing a
precedent; the operator ruled 1 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

8 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 7 | 3 | 4 | 3 candidate catch(es) over 3 runs |
| repo-writes | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

### Lessons

50 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 1 | 5 |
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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 3 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |
| LC-057 | select the hygiene and census tests whenever a test module changes | active | 0 | 0 |
| LC-058 | re-rule the story a bug fix contradicts in the same unit | active | 0 | 0 |
| LC-059 | run out-of-Affects mutants by hand and record them apart | active | 0 | 0 |
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 0 |
| LC-061 | a reviewer's in-scope pre-existing shape becomes a bug at once | graduating (CR0788) | 0 | 2 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
| LC-066 | a bug's criteria assert the invariant its Impact states | active | 0 | 0 |
| LC-067 | each review seat gets its own helper folder and brief | active | 0 | 0 |
