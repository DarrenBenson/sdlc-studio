# Sprint Report: RUN-01M9T50K

READY TO SIGN

## Goal

CR0787: a bug fix covers the whole defect it names, and a sweep stops re-raising its own Low follow-ups

**Verdict: Judged achieved** - All six CR0787 items shipped and reviewed: bug reach and invariant at filing with validate rules (US1439, US1440), an origin on every finding (US1441), briefs carry the reach and an outside-reach older defect cannot block (US1442), the close stop rule with Low to the backlog (US1443), shipped examples run (US1444), docs (US1445). Two regressions the run caused (BG1979, BG1980) were fixed inside it.

> **Run:** 2026-12-14T11:46:00Z to 2026-12-15T04:17:27Z (16.5h)
> **Verified on:** 2e6b64d881426a1887a6e93207fe221b59195348   **Fingerprint:** 53384b54e38c56e4

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 24 | 24 | 1.0x | 10 of 10 delivered unit(s) |
| Minutes | 812.7 | 604.9 | 0.74x | measured active minutes (spans or agent minutes) against their forecast, over the 10 of 10 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 256.0 | 991.5 | 3.87x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0055, RPT0056, RPT0057, RPT0058, RPT0059), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 29,425,344 | 39,548,193 | 1.34x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 9,060,312 (input 3,570 x1, output 968,220 x5, cache write 5m 7,589,086 x1.25, cache write 1h 499,436 x2, cache read 242,182,939 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173) |
| Tokens | 4,929,024 | 9,060,312 | 1.84x | the whole run: forecast over 10 of 10 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 12 delegated total(s) supplied are not added |
| Priced per point | 1,226,056 | 1,647,841 | 1.34x | the Priced cost row over the 24 point(s) of the 10 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173) |
| Dollar cost | $117.70 | $108.80 | 0.92x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $4.90 | $4.53 | 0.92x | the Dollar cost row over the 24 point(s) of the 10 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1439 | $6.01 estimated | 101.6 | 59.3 agent minutes | 616,128 | 536,235 agent tokens | 2,081,261 priced |
| US1440 | $5.43 estimated | 67.7 | 110.8 agent minutes | 410,752 | 635,343 agent tokens | 1,765,803 priced |
| US1441 | $9.27 estimated | 101.6 | 62.0 agent minutes | 616,128 | 508,670 agent tokens | 3,680,381 priced |
| US1442 | $6.95 estimated | 101.6 | 67.7 agent minutes | 616,128 | 490,184 agent tokens | 2,582,151 priced |
| US1443 | $6.73 estimated | 67.7 | 154.3 agent minutes | 410,752 | 670,262 agent tokens | 2,285,060 priced |
| US1444 | $5.87 estimated | 169.2 | 63.0 agent minutes | 1,026,880 | 474,232 agent tokens | 2,131,296 priced |
| US1445 | $2.42 estimated | 33.9 | 8.5 agent minutes | 205,376 | 175,606 agent tokens | 873,811 priced |
| BG1979 | $0.8678 estimated | 33.9 | 5.9 agent minutes | 205,376 | 73,453 agent tokens | 309,157 priced |
| BG1980 | $1.06 estimated | 33.9 | 13.2 agent minutes | 205,376 | 108,096 agent tokens | 352,587 priced |
| BG1987 | $5.84 estimated | 101.6 | 60.3 agent minutes | 616,128 | 482,430 agent tokens | 2,087,294 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 7 | 19 |
| Delivered of the plan | 7 | 19 |
| Added mid-run and delivered | 3 of 3 added | 5 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 24.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1439 | 3 | 3 | delivered | 2 |
| US1440 | 2 | 2 | delivered | 2 |
| US1441 | 3 | 3 | delivered | 1 |
| US1442 | 3 | 3 | delivered | 4 |
| US1443 | 2 | 2 | delivered | 2 |
| US1444 | 5 | 5 | delivered | 1 |
| US1445 | 1 | 1 | delivered | 1 |
| BG1979 | 1 | 1 | added - Regression from US1444 that reddens the commit gate on the run's branch; it blocked US1443's landing; delivered | 1 |
| BG1980 | 1 | 1 | added - no reason recorded; delivered | 1 |
| BG1987 | 3 | 3 | added - no reason recorded; delivered | 2 |

## Known issues handed over

6 open finding(s) raised in the run, 0 close gap(s), 0 carried unit(s); 0 handed to the next run, 6 Low left in the backlog for the next planned sweep

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1981 | Low | artifact batch derives a bug's origin without the warning the other filers print - deferred, ruled by Claude (orchestrator) |
| BG1982 | Low | The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch - deferred, ruled by Claude (orchestrator) |
| BG1983 | Low | lane land cannot see another clone's gate-host run and its 1800s commit cap has no override - deferred, ruled by Claude (orchestrator) |
| BG1984 | Low | The shipped-examples test costs about 53 seconds on every commit that selects it - deferred, ruled by Claude (orchestrator) |
| BG1985 | Low | A Reach heading inside a code fence still counts as the bug's Reach - deferred, ruled by Claude (orchestrator) |
| BG1986 | Low | The lane criteria parser refuses a story heading of the form AC1 (invariant) - deferred, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson | 2026-12-15T04:19:22Z | 53384b54e38c56e4 |

Signing records the principal, the date and this report's fingerprint against RUN-01M9T50K.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | not run - a goal panel needs at least one seat - an empty panel returns a verdict nobody gave |
| BG1969 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1970 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1973 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 3 BLOCKING, 15 leavable |
| batch | caller-check | 9 unit(s) of 10 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 9,060,312 |

Total 9,060,312, of which delegated 4,154,511. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (7 units); reviewer inherit (7 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $107.85 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $0.9519 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 7c142c0d-37cf-471b-9747-cab295ba71f5, 28 subagent transcript(s); total agents 29, calls 1,636, priced 39,515,686; $108.73 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 303 | 8,485,186 | 21.5% | 80.8% | 11.8% | 7.4% | 180,297 | 227,910 |
| builder | 10 | 673 | 15,743,280 | 39.8% | 61.4% | 24.6% | 14.0% | 57,826 | 148,198 |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 2 | 116 | 2,405,522 | 6.1% | 58.6% | 28.5% | 12.9% | 58,200 | 126,321 |
| other | 16 | 544 | 12,881,697 | 32.6% | 48.6% | 38.2% | 13.2% | 57,507 | 122,301 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 69,182,909 tokens, $20.23; builder on claude-opus-5-5: 100,177,013 tokens, $43.65; repair on claude-opus-5-5: 14,715,079 tokens, $6.80; other on claude-opus-5-5: 64,328,755 tokens, $37.10; other on claude-sonnet-5-5: 2,542,581 tokens, $0.95.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 80.8% | 80.9% | -0.1 points | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0059 |
| builder | 61.4% | 50.6% | +10.8 points | 5 | RPT0050, RPT0051, RPT0052, RPT0057, RPT0058 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | 58.6% | 49.2% | +9.4 points | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | 48.6% | 49.4% | -0.8 points | 5 | RPT0048, RPT0052, RPT0057, RPT0058, RPT0059 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 393,555 | 0 | 105,305 | 21.1% |
| builder | 1,521,700 | 1,580,864 | 0 | 51.0% |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 264,305 | 284,017 | 0 | 51.8% |
| other | 1,738,708 | 2,199,492 | 0 | 55.9% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 6 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49425968549/49414085817/49407012127/49371968168/49349418821/49318011171 - 6 push-triggered run(s) on main in the run window |
| Lead time for changes | 15h 23m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 28 commit(s) |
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
- Units the delivery review judged: 10
- Verdict rows per judged unit: 1.70
- REJECTs: 6, of which 0 name a [regression], 6 a [new] marked BLOCKING and 6 a [gap]
- Units whose REJECTs named a [regression]: 0 of 10, 0.0 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| RUN-01M9J4FZ | RPT0057 | 2026-12-12 | $2.16 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0057.json |
| RUN-01M9N1TC | RPT0058 | 2026-12-13 | $2.56 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0058.json |
| RUN-01M9RZ6R | RPT0059 | 2026-12-14 | $3.17 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0059.json |
| this run | this page | not signed | $4.53 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 2 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 3 | 3 | 0 | 3 candidate catch(es) over 3 runs |
| repo-writes | 1 | 0 | 1 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |

### Lessons

48 lesson class(es) in force at this close.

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
| LC-051 | a spec claim pins its own row | graduating (CR0784) | 0 | 2 |
| LC-052 | a diff parser reads hunk structure | active | 0 | 0 |
| LC-053 | measure a timing diagnosis on a clean and a dirty tree | active | 0 | 0 |
| LC-054 | a reviewer judges in its own worktree | active | 0 | 0 |
| LC-055 | brief every reviewer on tracked-file rules | active | 0 | 0 |
| LC-056 | widen a fallback only where the header has no owner | active | 0 | 0 |
| LC-057 | select the hygiene and census tests whenever a test module changes | active | 0 | 0 |
| LC-058 | re-rule the story a bug fix contradicts in the same unit | active | 0 | 0 |
| LC-059 | run out-of-Affects mutants by hand and record them apart | active | 0 | 0 |
| LC-060 | pin sys.modules for any test that wraps a module a call-time import reads | active | 0 | 0 |
| LC-061 | a reviewer's in-scope pre-existing shape becomes a bug at once | active | 0 | 1 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
