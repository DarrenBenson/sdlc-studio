# Sprint Report: RUN-01M9BZ3M

READY TO SIGN

## Goal

The push gate is green on main, and v6.6.1 has no release-blocking defect open

**Verdict: Judged partial** - Push gate clause met: devserver1's push boundary passed 42ba22a7e with 11,236 tests and CI run 48217931091 was green in 9.5 minutes. Defect clause met for single defects: no bug at Medium or above is open and none is ruled stop-ship (BG1837, BG1838, BG1843, BG1844, BG1845, BG1847, BG1848 and BG1853 Fixed on independent APPROVEs). Not met as a release: D0560's bar of fewer than 50 open bugs fails, 59 Low bugs open, so v6.6.1 waits on an operator ruling.

> **Run:** 2026-12-08T23:29:55Z to 2026-12-09T03:19:46Z (3.8h)
> **Verified on:** 42ba22a7e2838c511f70d8a60cc7894ffea16a46   **Fingerprint:** 7e90cf837fc01bdc

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 12 | 12 | 1.0x | 8 of 8 delivered unit(s) |
| Minutes | 74.4 | 78.8 | 1.06x | measured active minutes (spans or agent minutes) against their forecast, over the 8 of 8 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 432.0 | 229.8 | 0.53x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0048, RPT0049, RPT0050, RPT0051, RPT0052), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 23,268,324 | 0 | 0.0x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 0 (input 0 x1, output 0 x5, cache write 5m 0 x1.25, cache write 1h 0 x2, cache read 0 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Tokens | 2,464,512 | NOT MEASURED - the run meter read no spend between its readings | NOT MEASURED - needs both a forecast and an actual | the whole run: forecast over 8 of 8 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading and the 8 delegated total(s) supplied are not added |
| Priced per point | 1,939,027 | 0 | 0.0x | the Priced cost row over the 12 point(s) of the 8 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0160, RETRO0161, RETRO0162, RETRO0165, RETRO0166) |
| Dollar cost | $93.07 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $7.76 | NOT MEASURED - the reading holds no priced tokens | NOT MEASURED - needs both a forecast and an actual | the Dollar cost row over the 12 point(s) of the 8 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1844 | $1.05 estimated | 6.2 | 5.7 agent minutes | 205,376 | 111,173 agent tokens | 344,432 priced |
| BG1837 | $2.10 estimated | 12.4 | 18.9 agent minutes | 410,752 | 235,359 agent tokens | 655,934 priced |
| BG1838 | $0.9484 estimated | 6.2 | 4.4 agent minutes | 205,376 | 87,331 agent tokens | 306,333 priced |
| BG1843 | $2.09 estimated | 6.2 | 21.2 agent minutes | 205,376 | 240,677 agent tokens | 655,160 priced |
| BG1845 | $1.28 estimated | 12.4 | 12.6 agent minutes | 410,752 | 101,202 agent tokens | 454,058 priced |
| BG1847 | $0.8103 estimated | 6.2 | 3.3 agent minutes | 205,376 | 98,274 agent tokens | 250,501 priced |
| BG1848 | $1.80 estimated | 12.4 | 7.9 agent minutes | 410,752 | 136,236 agent tokens | 646,074 priced |
| BG1853 | $1.15 estimated | 12.4 | 4.8 agent minutes | 410,752 | 116,054 agent tokens | 376,829 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 5 | 7 |
| Delivered of the plan | 5 | 7 |
| Added mid-run and delivered | 3 of 3 added | 5 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 12.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1844 | 1 | 1 | delivered | 1 |
| BG1837 | 2 | 2 | delivered | 2 |
| BG1838 | 1 | 1 | delivered | 1 |
| BG1843 | 1 | 1 | delivered | 2 |
| BG1845 | 2 | 2 | delivered | 2 |
| BG1847 | 1 | 1 | added - push gate refused 9885e4a95 over BG1844's missing PRD Changelog row; the run's goal is a green push gate; delivered | 1 |
| BG1848 | 2 | 2 | added - Five-leg review before v6.6.1 (PRD, TRD, TSD legs): the specs miss sign's readiness refusal and the sharded pytest runner; Medium, and the release bar allows none at Medium; delivered | 2 |
| BG1853 | 2 | 2 | added - Five-leg review before v6.6.1 (CODE leg smoke test): the close says an expired row is not held, then sign refuses on it; Medium, the consumer path CR0774 came from; delivered | 1 |

## Known issues handed over

6 open finding(s) raised in the run, 0 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1846 | Low | reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id - not-stop-ship, ruled by orchestrator |
| BG1849 | Low | sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2 - not-stop-ship, ruled by orchestrator |
| BG1850 | Low | `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused - not-stop-ship, ruled by orchestrator |
| BG1851 | Low | close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift - not-stop-ship, ruled by orchestrator |
| BG1852 | Low | sprint sign prints the dashless key, not the file's id, on a schema v3 project - not-stop-ship, ruled by orchestrator |
| BG1854 | Low | A re-close's pre-flight and close --dry-run read the previous attempt's goal panel - not-stop-ship, ruled by orchestrator |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| Darren Benson | 2026-12-09T06:18:23Z | 7e90cf837fc01bdc |

Signing records the principal, the date and this report's fingerprint against RUN-01M9BZ3M.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 2 clause(s), 3 seat(s), no seat matched the author; achieved: The push gate is green on main; partial: v6.6.1 has no release-blocking defect open |
| open defects | defects vs goal | 0 BLOCKING, 59 leavable |
| batch | caller-check | 7 unit(s) of 8 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 0 |

Total 0, of which delegated 1,126,306. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (5 units); reviewer inherit (5 units).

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
| Deployment frequency | 2 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 48217931091/48209241879 - 2 push-triggered run(s) on main in the run window |
| Lead time for changes | 3h 5m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 27 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 48217931091/48209241879 - 2 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 48217931091/48209241879 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - every release in the window is still inside the 14-day settling period: 6.5.0, 6.5.1, 6.6.0; window 2026-09-11 to 2026-12-09 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 8
- Verdict rows per judged unit: 1.50
- REJECTs: 3, of which 2 name a [regression], 1 a [new] marked BLOCKING and 3 a [gap]
- Units whose REJECTs named a [regression]: 2 of 8, 25.0 per hundred judged units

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

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

1 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | 4 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 1 | 0 | 1 | delete candidate: 5 refusal(s) over 3 runs and no candidate catch |

### Lessons

34 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 3 |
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
| LC-049 | check the hand-in shape before the prewarm | active | 0 | 0 |
| LC-050 | a whole-goal seat answer needs a ruling | active | 0 | 0 |
| LC-051 | a spec claim pins its own row | active | 0 | 0 |

### Not measured

Close checklist rows this run gave nothing to measure. Nothing is known to be wrong, so none is
a known issue; nothing is known to be right, so none reads as done.

| Row | State | Why |
| --- | --- | --- |
| cost: Cost, velocity and estimate accuracy | not measured | no per-unit telemetry, no measured run total and no supplied sprint total, so what this sprint cost is not attributable - which is not zero |
