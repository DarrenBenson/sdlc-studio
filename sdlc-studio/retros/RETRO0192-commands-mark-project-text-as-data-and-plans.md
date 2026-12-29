# RETRO-0192: Commands mark project text as data and plans budget their tests, at the cost of one very large change

> **Date:** 2026-12-29
> **Run:** RUN-01MAYEFF
> **Batch:** BG2264, BG2262, BG2263, US1488, US1489, US1490, US1486, US1487, BG2242, BG2254, BG2257, BG2258, US1491, BG2274

## Keep

- Comparing old and new behaviour from outside the unit. 3,644 runs of each version, 206 steps of ordinary work and a reading of 2,962 messages from the source let the reviewers read the exceptions and not 6,600 changed lines.
- Planting faults in the checking tool itself. A comparison that found nothing twice had, each time, not run at all.
- Holding the last review to the patch since the approvals. It read 491 lines and took under eight minutes.

## Stop

- Calling a difference intended without opening it. One line of the goal review brief was wrongly fenced, the comparison showed it, and it was waved through; the full suite caught it.
- Asking for a census as part of a repair. The instruction to convert every message in eight scripts turned a repair of eight findings into about 600 changed calls.
- Repairing only the examples a review names. Round 1 named three refusals, the repair missed them, and a sweep then found about a dozen more of the same kind.
- Leaving a recorded lesson unread. Three new tests patched a module that other tests reload, which LC-060 warns of; two failed in the commit's full suite and cost another 30 minutes.

## Try

- When a finding names a kind of fault, write the sweep that lists every instance before the repair, and give the list to the reviewer.
- Size a change that every command goes through by its call sites, not by its idea, and split it before the build.

## What this run's record covers

- **Delivered:** 14 units: the three Medium bugs carried from run 2, four Low bugs, the marking of project text in every brief (US1488, US1491) and in every command (US1489, US1490, BG2274), and test budgets (US1486, US1487).
- **Moved to run 4:** seven Low bugs (BG2237, BG2238, BG2240, BG2244, BG2253, BG2255, BG2256), when the printing function took their budget.
- **A third review.** US1490 used its two rounds. Darren Benson allowed one more (D0782), and it was approved. US1489 and BG2274 were approved in the second round, and the third confirmed both after the last fixes.
- **The goal is judged partial.** It had two parts, read by a judge who had not worked on the run.
  - "An agent reads project text as data in every brief and command": in plain text, yes. No planted word stood outside a marked block in any brief or command the judge ran through a pipe. JSON output is not marked, and `sprint plan --format json` carries a file name and a title as they are. The page says so. Many of the 60 or so other commands only reached a usage error in the judge's empty project, so its run shows little about them; the comparison above covers more.
  - "Tests are budgeted before they are written": for the planner, yes. `sprint plan` printed each unit's tests by tier before the test file existed. The builder's brief does not state that budget, the figure counts the Verify lines and limits nothing, and the cost reads unknown in a new project.
- **What the marking does not cover:** what a git hook, a test runner or another program prints, a file an agent opens for itself, and project text that is itself JSON. The page says so.
- **For run 4.** 20 bugs are open, all Low. The tag needs fewer than 10, so at least 11 must close.

## Cost

- **Scope:** dollars are list prices, and count this session and its subagents once.
- **Cause:** the printing function took about half of the run: one build, a repair, a wrap-up, three rounds of review and the comparison.
- **The report's figure is too low.** The meter read $113.04 at 01:39Z on 2026-12-29 and lost records after that. The recomputed total is in the spend corrections ledger beside the report.
- **Limit:** $125, raised to $132 for the closing steps.
- **An incident:** on 2026-12-28 a test fixture of BG2264 started test workers without limit and used up this machine's memory for four minutes. Tests with parallel workers now run only under a hard memory and task limit.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2237 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2238 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2240 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2244 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2253 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2255 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2256 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2265 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2266 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2267 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2268 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2269 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2270 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2271 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2272 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2273 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2275 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2276 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2278 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |
| BG2279 | not-stop-ship | Claude (orchestrator) | 2026-12-29 |

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BG2264 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2262 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2263 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1488 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1489 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1490 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1486 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1487 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2242 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2254 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2257 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2258 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1491 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2274 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **276571s** | - |

**0 of 14 unit(s) measured; 12 of 14 forecast at plan time.**

**Priced cost: 40,539,620 priced input-equivalent tokens**, 1,039,477 per point over 39 delivered points. Read once per message from the main thread and every subagent transcript. Estimated US dollars: $89.33, $2.29 per point, covering 100.0% of the priced tokens; price table effective 2026-12-22. Each component is its count times its weight, a fixed-weight comparison unit, not the run's cost.

- input: 2,300 x1
- output: 1,244,329 x5
- cache write 5m: 9,349,550 x1.25
- cache write 1h: 1,351,085 x2
- cache read: 199,265,674 x0.1

**Sprint tokens/point: 306,340** (11,947,264 tokens over 39 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 25 pass(es) over 14 unit(s), 10 rejected

Second review seats on 1 high-class unit(s) - read from the verdict ledger:

  second seat product: caught nothing after the first seat approved, over 1 unit(s)
Unmeasured: BG2264, BG2262, BG2263, US1488, US1489, US1490, US1486, US1487, BG2242, BG2254, BG2257, BG2258. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: US1491, BG2274. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=269512`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01MAYEFF.

product has adverse evidence (bug:BG2279) and no learning listed.

qa has adverse evidence (bug:BG2275, bug:BG2278, bug:BG2279) and no learning listed.

0 of 25 verdict rows name no seat.
<!-- persona-learnings:end -->
