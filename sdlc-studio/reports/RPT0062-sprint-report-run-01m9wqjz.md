# Sprint Report: RUN-01M9WQJZ

READY TO SIGN

## Goal

Ship v6.6.3 so an upgrading project gets whole-defect bug scoping with every known issue named

**Verdict: Judged partial** - All seven units delivered on independent APPROVE and v6.6.3 is cut with 49 open findings, all Low, disclosed; the goal is met only when the tag is published, which follows the close

> **Run:** 2026-12-15T11:33:28Z to 2026-12-15T12:40:43Z (1.1h)
> **Verified on:** 2ccc6c5984f398630f05f70fc410cff7fe12e7d6   **Fingerprint:** 4f2ab6a906f5ca11

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 9 | 9 | 1.0x | 7 of 7 delivered unit(s) |
| Minutes | 305.0 | 182.0 | 0.6x | measured active minutes (spans or agent minutes) against their forecast, over the 7 of 7 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 295.3 | 67.2 | 0.23x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0057, RPT0058, RPT0059, RPT0060, RPT0061), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 11,034,504 | 6,830,819 | 0.62x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 1,131,426 (input 644 x1, output 160,888 x5, cache write 5m 847,054 x1.25, cache write 1h 122,840 x2, cache read 47,212,378 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0166, RETRO0172, RETRO0173, RETRO0174, RETRO0175) |
| Tokens | 1,848,384 | 1,131,426 | 0.61x | the whole run: forecast over 7 of 7 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 1,226,056 | 758,980 | 0.62x | the Priced cost row over the 9 point(s) of the 7 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0166, RETRO0172, RETRO0173, RETRO0174, RETRO0175) |
| Dollar cost | $44.14 | $17.88 | 0.41x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $4.90 | $1.99 | 0.41x | the Dollar cost row over the 9 point(s) of the 7 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| US1447 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 16.9 | 616,128 | 369,119 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units US1447 --agent A` |
| BG2015 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 29.1 | 205,376 | 708,546 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2015 --agent A` |
| BG2017 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 30.2 | 205,376 | 715,197 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2017 --agent A` |
| BG2018 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 34.3 | 205,376 | 721,525 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2018 --agent A` |
| BG2019 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 31.2 | 205,376 | 715,197 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2019 --agent A` |
| BG2021 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 32.3 | 205,376 | 715,197 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2021 --agent A` |
| BG2034 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 7.9 | 205,376 | 145,014 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG2034 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 6 | 8 |
| Delivered of the plan | 6 | 8 |
| Added mid-run and delivered | 1 of 1 added | 1 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 9.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| US1447 | 3 | 3 | delivered | 1 |
| BG2015 | 1 | 1 | delivered | 1 |
| BG2017 | 1 | 1 | delivered | 1 |
| BG2018 | 1 | 1 | delivered | 1 |
| BG2019 | 1 | 1 | delivered | 1 |
| BG2021 | 1 | 1 | delivered | 1 |
| BG2034 | 1 | 1 | added - US1447's APPROVE recorded four gaps in the 6.6.3 notes; fixed before the tag; delivered | 1 |

## Known issues handed over

2 open finding(s) raised in the run, 8 close gap(s), 0 carried unit(s); 8 handed to the next run, 2 Low left in the backlog for the next planned sweep

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| gate | close gap | review-current: reviews/LATEST.md is current with all artefacts but UNCOMMITTED - commit the close paperwork (re-running `review` will not change this) |
| unpriced | close gap | US1447: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1447 --agent A` |
| unpriced | close gap | BG2015: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2015 --agent A` |
| unpriced | close gap | BG2017: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2017 --agent A` |
| unpriced | close gap | BG2018: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2018 --agent A` |
| unpriced | close gap | BG2019: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2019 --agent A` |
| unpriced | close gap | BG2021: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2021 --agent A` |
| unpriced | close gap | BG2034: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2034 --agent A` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2032 | Low | A bug edited to drop its Reach heading and invariant label escapes all three bug rules with no record - not-stop-ship, ruled by Claude (orchestrator) |
| BG2033 | Low | The test-noise budget has one line of margin and no zero entries for CR0787's new modules - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M9WQJZ.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | partial over 1 clause(s), 3 seat(s), no seat matched the author; partial: Ship v6.6.3 so an upgrading project gets whole-defect bug scoping with every known issue named |
| open defects | defects vs goal | 0 BLOCKING, 49 leavable |
| batch | caller-check | 3 unit(s) of 7 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 1,131,426 |

Total 1,131,426, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (6 units); reviewer inherit (6 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $17.88 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 98eadee4-e2a4-402b-bf0e-afd12f29274a, 516 subagent transcript(s); total agents 11, calls 312, priced 6,856,816; $17.96 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 120 | 3,249,065 | 47.4% | 83.8% | 7.6% | 8.6% | 167,023 | 227,902 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 10 | 192 | 3,607,751 | 52.6% | 55.7% | 29.4% | 14.9% | 61,826 | 109,174 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 27,404,411 tokens, $7.55; other on claude-opus-5-5: 21,068,482 tokens, $10.41.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 83.8% | 81.1% | +2.7 points | 5 | RPT0057, RPT0058, RPT0059, RPT0060, RPT0061 |
| builder | not available | 50.4% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 55.7% | 54.5% | +1.2 points | 5 | RPT0057, RPT0058, RPT0059, RPT0060, RPT0061 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 122,840 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 848,254 | 0 | 0 | 0.0% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 17 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 17 commit(s) on main inside the run window |
| Lead time for changes | 0h 53m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 17 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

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
- Units the delivery review judged: 7
- Verdict rows per judged unit: 1.00
- REJECTs: 0, of which 0 name a [regression], 0 a [new] marked BLOCKING and 0 a [gap]
- Units whose REJECTs named a [regression]: 0 of 7, 0.0 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M9J4FZ | RPT0057 | 2026-12-12 | $2.16 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0057.json |
| RUN-01M9N1TC | RPT0058 | 2026-12-13 | $2.56 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0058.json |
| RUN-01M9RZ6R | RPT0059 | 2026-12-14 | $3.17 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0059.json |
| RUN-01M9SYPR | RPT0060 | 2026-12-14 | $7.06 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0060.json |
| RUN-01M9T50K | RPT0061 | 2026-12-15 | $4.50 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0061.json |
| this run | this page | not signed | $1.99 | price table effective 2026-11-30 | this page's Estimates |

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
| gate | 0 | 0 | 0 | delete candidate: 1 refusal(s) over 3 runs and no candidate catch |
| markdown | 1 | 0 | 1 | delete candidate: 5 refusal(s) over 3 runs and no candidate catch |
| message-refs | 0 | 0 | 0 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |

### Lessons

51 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 5 |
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
| LC-068 | pin the sentence an upgrade note exists to say | active | 0 | 0 |
