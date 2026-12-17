# Sprint Report: RUN-01MA245S

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

v6.7 ships with no Medium bugs: blast-radius notes admit a stale map, and the docs match the release

**Verdict: Judged achieved** - BG2090 (the only Medium) is Fixed on two independent approvals, so the blast note now says when its map is stale; BG2091-BG2093 bring the PRD, help pages, TRD, TSD and seat cards in line with the release, and known_issues bar reads 18 open, none at Medium or above

**Cost:** $7.57, $0.6884 per point; previous signed run RUN-01M9ZQN0: $66.17, $1.10 per point

> **Run:** 2026-12-17T13:52:12Z to 2026-12-17T14:23:47Z (0.5h)
> **Verified on:** c2be92dc0e0c1b23b55c7c347756f412ae98e6c5   **Fingerprint:** d0cf0d349d14d2cd

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 11 | 11 | 1.0x | 4 of 4 delivered unit(s) |
| Minutes | 372.5 | 41.5 | 0.11x | measured active minutes (spans or agent minutes) against their forecast, over the 4 of 4 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 148.8 | 31.6 | 0.21x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0061, RPT0062, RPT0063, RPT0064, RPT0065), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Dollar cost | $33.40 | $7.57 | 0.23x | estimated US dollars: each model's own components in the Priced (comparison unit) row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; adds the totals of 4 delegated agent(s) read from their own transcripts, each model at its own prices; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $3.04 | $0.6884 | 0.23x | the Dollar cost row over the 11 point(s) of the 4 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Priced (comparison unit) | 8,348,780 | 2,873,142 | 0.34x | priced input-equivalent tokens, a fixed-weight comparison unit, not the run's cost, each component times its weight: input + output + cache write 642,279 (input 350 x1, output 89,139 x5, cache write 5m 441,599 x1.25, cache write 1h 111,191 x2, cache read 16,527,162 x0.1); the Tokens row adds the 188,775 supplied by 4 delegated agent(s) to that sum, outside this priced figure; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0175, RETRO0176, RETRO0177, RETRO0179, RETRO0180) |
| Tokens | 2,259,136 | 831,054 | 0.37x | the whole run: forecast over 4 of 4 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading; the 4 lane run total(s) are added, since a lane run is a session of its own that no reading holds |
| Priced per point | 758,980 | 261,195 | 0.34x | the Priced (comparison unit) row over the 11 point(s) of the 4 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0175, RETRO0176, RETRO0177, RETRO0179, RETRO0180) |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG2090 | $0.2830 estimated | 101.6 | 11.5 | 616,128 | 45,769 agent tokens | 159,336 priced |
| BG2091 | $0.3374 estimated | 101.6 | 11.5 | 616,128 | 53,728 agent tokens | 203,418 priced |
| BG2092 | $0.4142 estimated | 101.6 | 12.1 | 616,128 | 63,739 agent tokens | 242,523 priced |
| BG2093 | $0.1366 estimated | 67.7 | 6.4 | 410,752 | 25,539 agent tokens | 76,214 priced |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 4 | 11 |
| Delivered of the plan | 4 | 11 |
| Added mid-run and delivered | 0 of 0 added | 0 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 11.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG2090 | 3 | 3 | delivered | 2 |
| BG2091 | 3 | 3 | delivered | 2 |
| BG2092 | 3 | 3 | delivered | 2 |
| BG2093 | 2 | 2 | delivered | 1 |

## Known issues handed over

1 open finding(s) raised in the run, 1 close gap(s), 0 carried unit(s); 1 handed to the next run, 1 Low left in the backlog for the next planned sweep. Filed bugs by origin: regression 0, gap 0, pre-existing 1, unrecorded 0.

### For the next run

| Issue | Priority | Detail |
| --- | --- | --- |
| cache-read | close gap | RETRO0181: other's cache-read share 31.0% is 15.4 points below its mean 46.4% over 5 signed page(s) (RPT0061, RPT0062, RPT0063, RPT0064, RPT0065), more than 10. The retro names other under `## Cost` |

### Low, left in the backlog for the next planned sweep

| Issue | Priority | Detail |
| --- | --- | --- |
| BG2097 | Low | reference-reconcile.md says status reads reconcile-state.json and prints a reconcile line, but no script reads that file - not-stop-ship, ruled by Claude (orchestrator) |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01MA245S.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 2 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): blast-radius notes admit a stale map; UNANSWERED (3 seat(s) silent): the docs match the release |
| open defects | defects vs goal | 0 BLOCKING, 18 leavable |
| batch | caller-check | 2 unit(s) of 4 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 642,279 |

Total 831,054, of which delegated 188,775. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (4 units); reviewer inherit (4 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $4.62 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $2.96 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from ca5e8144-6c0d-5ed8-a8fb-2f6f5e62d2ce, 172 subagent transcript(s); total agents 10, calls 169, priced 2,873,142; $6.40 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's weighted comparison figure; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 100 | 1,816,239 | 63.2% | 72.9% | 12.2% | 14.8% | 77,596 | 133,589 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 9 | 69 | 1,056,903 | 36.8% | 31.0% | 52.2% | 16.7% | 29,219 | 53,934 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 13,412,666 tokens, $4.62; other on claude-sonnet-5-5: 3,756,775 tokens, $1.79.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 72.9% | 82.5% | -9.6 points | 5 | RPT0061, RPT0062, RPT0063, RPT0064, RPT0065 |
| builder | not available | 50.4% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0051, RPT0052, RPT0057, RPT0058, RPT0061 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 48.3% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0048, RPT0050, RPT0052, RPT0061 |
| other | 31.0% | 46.4% | -15.4 points | 5 | RPT0061, RPT0062, RPT0063, RPT0064, RPT0065 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 111,191 | 0 | 0 | 0.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 441,599 | 0 | 0 | 0.0% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 9 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; with no forge run data a deployment is counted as a commit on main inside the run window | on demand | git history - 9 commit(s) on main inside the run window |
| Lead time for changes | 0h 20m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 9 commit(s) |
| Change failure rate | NOT MEASURED - no forge run data | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | no push-triggered CI run is readable for this run window |
| Time to restore | NOT MEASURED - no forge run data | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | no push-triggered CI run is readable for this run window |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-19 to 2026-12-17 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 4
- Verdict rows per judged unit: 1.75
- REJECTs: 3, of which 0 name a [regression], 3 a [new] marked BLOCKING and 3 a [gap]
- Units whose REJECTs named a [regression]: 0 of 4, 0.0 per hundred judged units
- Bugs the run filed: 1, 0.25 per judged unit; gaps left recorded rather than filed: 16

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Basis | Source |
| --- | --- | --- | --- | --- | --- | --- |
| RUN-01M9T50K | RPT0061 | 2026-12-15 | $4.50 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0061.json |
| RUN-01M9WQJZ | RPT0062 | 2026-12-15 | $1.99 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0062.json |
| RUN-01M9WXY2 | RPT0063 | 2026-12-15 | $4.05 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0063.json |
| RUN-01M9Y2N9 | RPT0064 | 2026-12-16 | $1.81 | price table effective 2026-11-30 | - | sdlc-studio/reports/RPT0064.json |
| RUN-01M9ZQN0 | RPT0065 | 2026-12-16 | $1.10 | price table effective 2026-11-30 | basis changed: added dollar_cost_lead | sdlc-studio/reports/RPT0065.json |
| this run | this page | not signed | $0.6884 | price table effective 2026-11-30 | - | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

1 gate(s) were not holding when this page was derived

- **D0533** - rule:sprint-checklist:goal-seat-reviewed (2026-11-18T19:22:52+00:00): Run seventeen's goal was never seat-reviewed before the plan: the review on record was of an earlier run's goal, and sprint plan printed advice and opened the run (BG1601). The window closed at the plan, so the operator authorised this waiver on 2026-11-18 to record the process failure; it is not a judgement that the review was unneeded. [kind: expired] [authorised by: Darren Benson]

### Lane yield

2 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | delete candidate: 11 refusal(s) over 3 runs and no candidate catch |
| markdown | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |
| message-refs | 2 | 0 | 2 | delete candidate: 2 refusal(s) over 3 runs and no candidate catch |
| repo-writes | 0 | 0 | 0 | 6 candidate catch(es) over 3 runs |
| unit-tests | 0 | 0 | 0 | 1 candidate catch(es) over 3 runs |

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
