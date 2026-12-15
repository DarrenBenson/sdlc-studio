# RETRO-0175: RUN-01M9T50K: a bug fix covers the whole defect

> **Date:** 2026-12-15
> **Run:** RUN-01M9T50K
> **Batch:** US1446, US1440, US1441, US1442, US1443, US1444, US1445, BG2002, BG2003, BG2010, BG2012, BG2013, BG2014

## Keep

- Filing a regression the moment a land is refused, and fixing it through its own lane inside the run. BG2002 (the PRD's PATH row) and BG2003 (the example runner's scratch writes) were both caused by US1444, both found by another unit's commit gate, and both landed and reviewed before the close, so no unit was waived past a red test.
- Asking the reviewer to judge the edge case the builder flagged as untested. US1442's reviewer probed the review cap by both routes, at the head and at its parent, and found a carried bug being moved to Fixed. The repair keyed on the carry, and the round-two probe confirmed both routes now hold it.
- Re-ruling a criterion on the record when the build showed the first wording broke existing callers. D0726 moved a missing origin to derive-and-warn, the same rule US1446 uses for reach, and the story's AC1 and Affects were amended before the land, so the reviewer judged the story as it stood.

- Asking a persona seat for a ruling overnight instead of stopping for the operator. When US1442's full-depth review found a deadlock past the cap, the product seat ruled to fix it in this run (D0727); BG2010 carried the finding, took one repair round and closed with an independent APPROVE.

## Stop

- Starting a land on a second machine while another clone holds the gate host. US1442 was stopped at the 1800s commit cap four times, because its 350-module selection fell back to a local run of about 40 minutes. The lane's busy marker only sees its own clone (now BG2006).
- Letting builders check out a detached HEAD. BG2003's and US1445's worktrees could not be landed until a branch was cut in each.
- Opening a branch for days while another clone releases from main. The release minted this run's ids overnight, the renumber broke the signed report, and the run had to be reopened (D0729) and signed again.
- Trusting the commit gate's selection for a merge of a release. It passed the merge, and the push gate's full suite then found three regressions (BG2012) that the selection never ran.

## Try

- Brief a high-risk repair's round two at the full tier from the start. US1442's light-tier round two counted for the record but not for conformance, so the unit needed a third, full pass.
- Fetch and merge main before a run closes, so ids and the signed report are minted against the tree that will land.
- File a renumber tool: there is no command to rekey a closed run's ids and refile its page, so this run did it by hand.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2004 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2005 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2006 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2007 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2008 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2009 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2011 | deferred | Claude (orchestrator) | 2026-12-15 |
| LC-061 | deferred | Claude (orchestrator) | 2026-12-15 |
| CR0789 | deferred | Claude (orchestrator) | 2026-12-15 |
| CR0790 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1971 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1972 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1974 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1975 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1976 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1977 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1978 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1980 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1982 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1983 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1984 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1985 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1986 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1987 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1988 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1989 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1990 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1991 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1992 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1993 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1994 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1995 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1996 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1997 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1998 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG1999 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2000 | deferred | Claude (orchestrator) | 2026-12-15 |
| BG2001 | deferred | Claude (orchestrator) | 2026-12-15 |

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US1446 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1440 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1441 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1442 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1443 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1444 | 5 | 1,026,880 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1445 | 1 | 205,376 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2002 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2003 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2010 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2012 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2013 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2014 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **38603s** | - |

**0 of 13 unit(s) measured; 8 of 13 forecast at plan time.**

**Priced cost: not stated.** the token actual already recorded was reused, not re-captured, so no component was read again; the row keeps the Priced/pt it was recorded with

**Sprint tokens/point: 292,238** (9,059,383 tokens over 31 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 21 pass(es) over 13 unit(s), 6 rejected
Unmeasured: US1446, US1440, US1441, US1442, US1443, US1444, US1445, BG2012. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: BG2002, BG2003, BG2010, BG2013, BG2014. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=205376`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01M9T50K.

qa has adverse evidence (round:US1442r3, bug:BG2004, bug:BG2005, bug:BG2007, bug:BG2008, bug:BG2011, bug:BG2012, bug:BG2013, bug:BG2014) and no learning listed.

0 of 21 verdict rows name no seat.
<!-- persona-learnings:end -->
