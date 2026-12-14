# Sprint Report: RUN-01M9RZ6R

NOT READY TO SIGN: 1 item(s): goal-judged

Answer each, or waive it on the record: `decisions.py waive --subject rule:sprint-checklist:<item> --rationale '<why>' --authorised-by '<the operator>'`.

## Goal

Every follow-up the first sweep's reviews filed is fixed and independently reviewed, leaving only this sweep's new findings

**Verdict: Judged achieved** - All 13 first-sweep follow-ups (BG1952 to BG1964) plus BG1966 and BG1967 are Fixed on independent review, two seats on each high-risk unit; only this sweep's own findings BG1968 to BG1978 stay open, filed and ruled deferred

> **Run:** 2026-12-14T00:35:10Z to 2026-12-14T08:11:42Z (7.6h)
> **Verified on:** 0153703aeab9132d484e67a41e80a14d482b8361   **Fingerprint:** 68cafa79440f0786

## Estimates

How far the plan's forecast was from what the run took. Points are compared over the
delivered units; minutes over the units' own measured minutes, summed over the units that also
carry a forecast; tokens over the whole run. The run's wall-clock span stands on its own
line with no ratio. Ratio is actual over forecast.

| Measure | Forecast | Actual | Ratio | Over |
| --- | --- | --- | --- | --- |
| Points | 31 | 31 | 1.0x | 15 of 15 delivered unit(s) |
| Minutes | 1049.7 | 1069.4 | 1.02x | measured active minutes (spans or agent minutes) against their forecast, over the 15 of 15 unit(s) planned or added and not dropped that carry both |
| Wall-clock span | 306.9 | 456.5 | 1.49x | the run's minutes, start to end, so waiting counts; never compared with the Minutes row's active work; forecast: the plan's points over points per elapsed hour (measured: median points per elapsed hour of RPT0054, RPT0055, RPT0056, RPT0057, RPT0058), never the active-minutes forecast, which the Minutes row compares; forecasts are descriptive: each is the plan's points times a rate measured from earlier runs, and no ratio refuses or warns |
| Priced cost | 45,225,435 | 37,371,092 | 0.83x | priced input-equivalent tokens, the run's headline cost, each component times its weight: input + output + cache write 6,890,938 (input 3,980 x1, output 1,122,705 x5, cache write 5m 5,131,776 x1.25, cache write 1h 632,477 x2, cache read 240,739,132 x0.1); the sum is the Tokens row; read from the main thread and every subagent transcript, once per message; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0161, RETRO0162, RETRO0165, RETRO0166, RETRO0172) |
| Tokens | 6,366,656 | 6,890,938 | 1.08x | the whole run: forecast over 15 of 15 unit(s) planned or added and not dropped; actual is the run meter, which reads the main thread and every subagent transcript, so the subagents are already in the reading |
| Priced per point | 1,458,885 | 1,205,519 | 0.83x | the Priced cost row over the 31 point(s) of the 15 delivered unit(s), in priced input-equivalent tokens per point; forecast: the plan's points times its priced per point rate (measured: median priced per point of RETRO0161, RETRO0162, RETRO0165, RETRO0166, RETRO0172) |
| Dollar cost | $180.90 | $98.39 | 0.54x | estimated US dollars: each model's own components in the Priced cost row times that model's list prices; price table effective 2026-11-30; covers 100.0% of the priced tokens; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |
| Dollars per point | $5.84 | $3.17 | 0.54x | the Dollar cost row over the 31 point(s) of the 15 delivered unit(s); price table effective 2026-11-30; forecast: the plan's priced forecast at claude-opus-5-5's input price per million, price table effective 2026-11-30 |

Each cell names its source. A figure labelled agent minutes or agent tokens sums the agent
totals tagged to that unit; an unlabelled one is measured over the unit's own open span. The
actual on the Minutes row above sums these minutes over the units that also carry a forecast;
spans of units open at the same time overlap, so that sum can exceed the wall-clock span.

| Unit | Dollars | Forecast minutes | Minutes | Forecast tokens | Tokens | Priced |
| --- | --- | --- | --- | --- | --- | --- |
| BG1952 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 33.9 | 205,376 | 1,268,971 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1952 --agent A` |
| BG1954 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 80.9 | 205,376 | 2,682,479 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1954 --agent A` |
| BG1955 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 94.9 | 616,128 | 3,195,284 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1955 --agent A` |
| BG1956 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 74.9 | 410,752 | 2,163,046 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1956 --agent A` |
| BG1960 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 49.0 | 410,752 | 1,584,818 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1960 --agent A` |
| BG1964 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 124.1 | 410,752 | 3,613,242 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1964 --agent A` |
| BG1953 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 42.6 | 616,128 | 1,449,644 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1953 --agent A` |
| BG1957 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 43.6 | 410,752 | 1,366,678 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1957 --agent A` |
| BG1959 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 134.6 | 410,752 | 3,311,220 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1959 --agent A` |
| BG1961 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 167.0 | 410,752 | 2,275,073 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1961 --agent A` |
| BG1963 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 58.2 | 616,128 | 1,595,991 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1963 --agent A` |
| BG1958 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 55.0 | 410,752 | 870,647 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1958 --agent A` |
| BG1962 | NOT MEASURED - no agent returned for it was priced from its own transcript | 101.6 | 43.1 | 616,128 | 923,731 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1962 --agent A` |
| BG1966 | NOT MEASURED - no agent returned for it was priced from its own transcript | 33.9 | 19.3 | 205,376 | 654,542 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1966 --agent A` |
| BG1967 | NOT MEASURED - no agent returned for it was priced from its own transcript | 67.7 | 48.3 | 410,752 | 861,815 | NOT MEASURED - no agent returned for it was priced from its own transcript - price one with `sprint.py lane return --units BG1967 --agent A` |

## Delivered to plan

| Measure | Units | Points |
| --- | --- | --- |
| Planned | 13 | 28 |
| Delivered of the plan | 13 | 28 |
| Added mid-run and delivered | 2 of 2 added | 3 |
| Dropped | 0 | 0 |
| Carried undelivered | 0 | 0 |

Points here are the sizes the plan recorded: a unit resized since keeps its planned size and
shows its current size below, and an added unit is sized when it is added. Added units are work
outside the plan and are never counted as delivering it. Points delivered at their current
size, plan and added together: 31.

| Unit | Planned points | Points | Outcome | Review rounds |
| --- | --- | --- | --- | --- |
| BG1952 | 1 | 1 | delivered | 1 |
| BG1954 | 1 | 1 | delivered | 1 |
| BG1955 | 3 | 3 | delivered | 2 |
| BG1956 | 2 | 2 | delivered | 2 |
| BG1960 | 2 | 2 | delivered | 2 |
| BG1964 | 2 | 2 | delivered | 2 |
| BG1953 | 3 | 3 | delivered | 1 |
| BG1957 | 2 | 2 | delivered | 1 |
| BG1959 | 2 | 2 | delivered | 3 |
| BG1961 | 2 | 2 | delivered | 2 |
| BG1963 | 3 | 3 | delivered | 1 |
| BG1958 | 2 | 2 | delivered | 1 |
| BG1962 | 3 | 3 | delivered | 1 |
| BG1966 | 1 | 1 | added - found in-run by BG1956's two review seats; fixed in this run; delivered | 1 |
| BG1967 | 2 | 2 | added - found in-run by BG1956's two review seats; fixed in this run; delivered | 1 |

## Known issues handed over

11 open finding(s) raised in the run, 15 close gap(s), 0 carried unit(s)

| Issue | Priority | Detail |
| --- | --- | --- |
| BG1969 | Medium | Bugs minted by artifact.py batch and by triage still carry the {{steps}} and {{fix}} placeholders, and the shipped agent template teaches the refused form - deferred, ruled by Claude (orchestrator) |
| BG1970 | Medium | The review-currency carve-out excuses a close-owned key that CommonMark reads as code after a list item's heading line or after a fence opened in another container - deferred, ruled by Claude (orchestrator) |
| BG1973 | Medium | The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next - deferred, ruled by Claude (orchestrator) |
| BG1968 | Low | BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places - deferred, ruled by Claude (orchestrator) |
| BG1971 | Low | The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment over-claims - deferred, ruled by Claude (orchestrator) |
| BG1972 | Low | The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long - deferred, ruled by Claude (orchestrator) |
| BG1974 | Low | lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment - deferred, ruled by Claude (orchestrator) |
| BG1975 | Low | The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives - deferred, ruled by Claude (orchestrator) |
| BG1976 | Low | A status alias that matches another recognised column name fills that column with the wrong value and drops the status - deferred, ruled by Claude (orchestrator) |
| BG1977 | Low | Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths - deferred, ruled by Claude (orchestrator) |
| BG1978 | Low | Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim - deferred, ruled by Claude (orchestrator) |
| unpriced | close gap | BG1952: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1952 --agent A` |
| unpriced | close gap | BG1954: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1954 --agent A` |
| unpriced | close gap | BG1955: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1955 --agent A` |
| unpriced | close gap | BG1956: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1956 --agent A` |
| unpriced | close gap | BG1960: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1960 --agent A` |
| unpriced | close gap | BG1964: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1964 --agent A` |
| unpriced | close gap | BG1953: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1953 --agent A` |
| unpriced | close gap | BG1957: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1957 --agent A` |
| unpriced | close gap | BG1959: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1959 --agent A` |
| unpriced | close gap | BG1961: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1961 --agent A` |
| unpriced | close gap | BG1963: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1963 --agent A` |
| unpriced | close gap | BG1958: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1958 --agent A` |
| unpriced | close gap | BG1962: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1962 --agent A` |
| unpriced | close gap | BG1966: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1966 --agent A` |
| unpriced | close gap | BG1967: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1967 --agent A` |

## Sign-off

| Signed by | Date | Fingerprint signed |
| --- | --- | --- |
| not yet signed | not yet signed | not yet signed |

Signing records the principal, the date and this report's fingerprint against RUN-01M9RZ6R.

## Appendix

### Goal judgement

What the close judged against the sprint goal: the goal panel's verdict, each open defect ruled
blocking with its reason, the count of blocking and leavable defects, and the caller-check. The
close refuses on none of them; they are here for the signer to weigh.

| Item | Ruling | Detail |
| --- | --- | --- |
| sprint goal | goal panel | UNANSWERED over 1 clause(s), 3 seat(s), no seat matched the author; UNANSWERED (3 seat(s) silent): Every follow-up the first sweep's reviews filed is fixed and independently reviewed, leaving only this sweep's new findings |
| BG1945 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1969 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1970 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| BG1973 | would block a release | priority medium - a release cannot carry it, whatever the clause reasoning says |
| open defects | defects vs goal | 4 BLOCKING, 8 leavable |
| batch | caller-check | 15 unit(s) of 15 ship a mechanism with no named caller |

### Tokens by model

| Model | Tokens |
| --- | --- |
| mixed | 6,890,938 |

Total 6,890,938, of which delegated NOT MEASURED - no delegated agent supplied a total, which is not the same fact as no work having been delegated. Coverage: 1 session(s);
read from stamps, with the opening reading taken from the legacy session_token_baseline this run predates the open stamp.

**Effort.** The reasoning effort each unit's agents were dispatched at, as the plan this run was
opened from stamped it: builder inherit (13 units); reviewer inherit (13 units).

**Prices.** Each model the Dollar cost row priced, at the prices this page was filed with (its
own price table), in US dollars per million tokens, beside that model's dollars.

| Model | Input | Output | Cache write 5m | Cache write 1h | Cache read | Effective | Source | Dollars |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude-opus-5-5 | $4.00 | $20.00 | $5.00 | $8.00 | $0.20 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $95.45 |
| claude-sonnet-5-5 | $2.00 | $10.00 | $2.50 | $4.00 | $0.10 | 2026-11-06 | <https://platform.claude.com/docs/en/about-claude/pricing> (Model pricing table, read 2026-11-06) | $2.94 |

**Cost by role.** The session's spend by role, each cell as `sprint cost --anatomy` prints it,
from 98eadee4-e2a4-402b-bf0e-afd12f29274a, 475 subagent transcript(s); total agents 45, calls 1,835, priced 37,304,019; $98.25 in dollars, no unpriced model's tokens excluded. Priced in input-equivalent tokens; split is each
part's share of the role's priced cost; context is input + cache write + cache read per call.

| Role | Agents | Calls | Priced tokens | Share | Cache read | Cache write | Output | First context | Avg context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| orchestrator | 1 | 378 | 11,007,993 | 29.5% | 82.8% | 11.5% | 5.7% | 143,902 | 242,764 |
| builder | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| reviewer | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| repair | 0 | 0 | 0 | 0.0% | not available | not available | not available | not available | not available |
| other | 44 | 1,457 | 26,296,026 | 70.5% | 56.7% | 24.4% | 18.9% | 53,554 | 105,777 |

**Spend by role and model.** orchestrator on claude-opus-5-5: 91,891,032 tokens, $25.81; other on claude-opus-5-5: 148,144,290 tokens, $69.50; other on claude-sonnet-5-5: 6,968,211 tokens, $2.94.

**Cache-read trend.** Each role's cache-read share in this run, as the Cost by role table states
it, beside its mean over the 5 most recent pages signed before this page was generated that state the role's share, the run's own pages left out. The change is in percentage points; a role no earlier
page measures reads not available, never 0.

| Role | This run | Earlier mean | Change | Runs averaged | Pages averaged |
| --- | --- | --- | --- | --- | --- |
| orchestrator | 82.8% | 76.7% | +6.1 points | 5 | RPT0050, RPT0051, RPT0052, RPT0057, RPT0058 |
| builder | not available | 50.6% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0050, RPT0051, RPT0052, RPT0057, RPT0058 |
| reviewer | not available | 41.0% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0047, RPT0049, RPT0050, RPT0051, RPT0052 |
| repair | not available | 49.2% | not available - this run's closing reading states no cache-read share for this role | 5 | RPT0045, RPT0047, RPT0048, RPT0050, RPT0052 |
| other | 56.7% | 48.4% | +8.3 points | 5 | RPT0047, RPT0048, RPT0052, RPT0057, RPT0058 |

**Cache writes by role.** Each role's cache writes at the run's closing reading, in tokens, split
into growth and re-writes after expiry: growth is a call's cache write within its kind's lifetime of the call before it in its transcript (300 seconds for cache_write_5m, 3,600 seconds for cache_write_1h), and a re-write follows a longer gap and counts the call's whole write, so it overstates by one turn. The re-write share is the role's
re-writes over its cache writes. A role reads not available when any agent in it has a model
call's usage record with no readable timestamp or no message id, and the share of a role that
wrote no cache reads not available, never 0.

| Role | Growth | Re-written after five-minute expiry | Re-written after one-hour expiry | Re-write share |
| --- | --- | --- | --- | --- |
| orchestrator | 473,604 | 0 | 157,699 | 25.0% |
| builder | 0 | 0 | 0 | not available - this role wrote no cache |
| reviewer | 0 | 0 | 0 | not available - this role wrote no cache |
| repair | 0 | 0 | 0 | not available - this role wrote no cache |
| other | 4,368,476 | 763,300 | 0 | 14.9% |

### DORA

| Key | This run | Mapping | Elite band | Derived from |
| --- | --- | --- | --- | --- |
| Deployment frequency | 1 | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up | on demand | forge runs 49238200398 - 1 push-triggered run(s) on main in the run window |
| Lead time for changes | 6h 28m | the span from the run's first commit on main to its last - per-commit lead time is not derived, because the work is committed locally and pushed in batches | under a day | git history - first to last of 48 commit(s) |
| Change failure rate | 0% | a push to main IS the deployment in this trunk-based repository: there is no separate deploy step, and CI on that commit is what decides whether the change stood up; the rate is the share of push-triggered CI runs on main that concluded failure or timed out - a cancelled or skipped run is not a failed deployment | 0-15% | forge runs 49238200398 - 1 deployment(s); 0 failed on none |
| Time to restore | no restore needed | per red streak on main, in creation order, the span from its first failure's conclusion to the conclusion of the first push-triggered run created after it that concluded success, floored at zero; the median over the window's restored streaks, or not restored while the window's last streak is still red | under an hour | forge runs 49238200398 - no push-triggered run on main concluded failure |

### Release change failure rate

NOT MEASURED - no incident recorded: an incident is an issue whose `## Root Cause` section is written, triaged into the escaped bugs it caused; window 2026-09-16 to 2026-12-14 (both days included), 14-day settling period (consulted sdlc-studio/reports/releases.jsonl)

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
- Units the delivery review judged: 15
- Verdict rows per judged unit: 1.47
- REJECTs: 2, of which 2 name a [regression], 0 a [new] marked BLOCKING and 2 a [gap]
- Units whose REJECTs named a [regression]: 2 of 15, 13.3 per hundred judged units

This run's dollars per point beside the 5 most recent runs signed before this page was generated whose latest such page states a dollars per point, the run's own pages left out. Each earlier figure is shown as its page
filed it, under that run's own meter and price table, and is never re-priced, so part of a
difference can be measurement.

| Run | Report | Signed | Dollars per point | Qualifiers | Source |
| --- | --- | --- | --- | --- | --- |
| RUN-01M8XZ1C | RPT0050 | 2026-12-05 | $4.98 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0050.json |
| RUN-01M93MJX | RPT0051 | 2026-12-05 | $3.58 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0051.json |
| RUN-01M96Y8T | RPT0052 | 2026-12-08 | $2.77 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0052.json |
| RUN-01M9J4FZ | RPT0057 | 2026-12-12 | $2.16 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0057.json |
| RUN-01M9N1TC | RPT0058 | 2026-12-13 | $2.56 | price table effective 2026-11-30 | sdlc-studio/reports/RPT0058.json |
| this run | this page | not signed | $3.17 | price table effective 2026-11-30 | this page's Estimates |

### Rulings

Persona seats ruled 0 time(s), 0 of them by citing a
precedent; the operator ruled 0 time(s).

### Waivers in force

no gate stood down for this seal - the log was read and carries no accepted waiver dated inside this report's window

### Lane yield

4 refusal(s) in this run. A refusal is a candidate catch when the next commit changed code or a test from what was refused, paperwork when it changed only artefacts, baselines, indexes or docs, and pending until a commit follows it. The tally is the closing clone's refusal log as the close read it. A measure, not a gate: listing a lane for deletion refuses nothing and
files nothing.

| Lane | Refusals | Candidate catches | Paperwork | Last three runs |
| --- | --- | --- | --- | --- |
| gate | 0 | 0 | 0 | 2 candidate catch(es) over 3 runs |
| links | 0 | 0 | 0 | 3 candidate catch(es) over 3 runs |
| markdown | 3 | 0 | 3 | 1 candidate catch(es) over 3 runs |
| message-refs | 1 | 0 | 1 | delete candidate: 4 refusal(s) over 3 runs and no candidate catch |

### Lessons

48 lesson class(es) in force at this close.

| Lesson | Class | State | Hits this run | Hits in total |
| --- | --- | --- | --- | --- |
| LC-001 | mutant never applied | graduating (CR0751) | 0 | 4 |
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
| LC-061 | a reviewer's in-scope pre-existing shape becomes a bug at once | active | 1 | 1 |
| LC-062 | a bug whose fix contradicts a shipped story goes to the operator at plan time | active | 0 | 0 |
| LC-063 | a version bump names every statement of the version first | active | 0 | 0 |
| LC-064 | a unit that changes a parser is reviewed against a reference parser | active | 0 | 0 |
| LC-065 | a background queue that can fail wakes the orchestrator | active | 0 | 0 |
