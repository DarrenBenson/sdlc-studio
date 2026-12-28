# RETRO-0191: Sprint steps finish by command and a run's cost counts every session, but three units stay open

> **Date:** 2026-12-28
> **Run:** -
> **Batch:** US1376, US1377, US1378, US1380, US1381, US1382, US1383, US1384, US1385, US1387, US1388, US1389, US1390, US1400, US1401, US1402, US1416, US1417, US1418, US1419, US1255, BG2236, BG2246, BG2247, BG2248

## Keep

- Giving a reviewer the class to attack and real runners to attack it with. Real vitest, jest and pytest found the false greens in BG2246 and BG2252; the stubs in the units' own tests agreed with the code each time.
- Running the staged tree's selected tests on the gate host before a commit is tried. It found a race in `drive` (a file missed while another process renamed it) that no test here had shown.
- Putting every third-review request on one card. Six answers came back at once, and the reviews for them ran together.

## Stop

- Guessing where a unit's work is from the files it declares. US1386 was rejected three times, each time for a worktree that looked like the unit's and was not.
- Writing an "in every case" criterion without its limits. BG2252's first criterion covered whatever can fail a run, so each review found one more way, and the last two were older than the unit.
- Answering a small rule with a large reader. US1418's second repair was a 200-line reader of shell lines; the rule that passed is about 50 lines and lets by what it cannot follow.

## Try

- Write the table of cases (whose work, where it is, which state) as the first test of a unit that decides between worktrees, rows or sessions, and have the first review judge the table.
- After a second REJECT, compare leaving the unit out with a third repair before the repair is written, and keep its code separable so that it can be taken out.

## What this run's record covers

- **The goal is judged partial.** It had three parts.
  - "Shipped commands finish every sprint step": not fully. `drive step` and the lane commands now carry a run through dependencies, timeouts, carried units, manual criteria and the paperwork commit. Two steps are still open: a REJECT recorded by hand (US1379, BG2263), and `lane return` of a lane that has not landed (US1386, BG2262). Their code was taken out because it was a regression.
  - "A run's cost counts the right sessions once": in the common cases. A run's cost is read over every session its stamps name, and says when it is only a floor (BG2236, US1390). This run's own reading is such a floor. A session forked from another, which holds copies of its messages, is still counted twice and nothing says so (BG2254).
  - "TypeScript release gates run faster": met by sharing runs, not by skipping stories. In one real TypeScript project, one shared run of 28 seconds answers 548 of its 617 name-only lines; ten such lines took 61 seconds alone and 7 seconds shared. Those figures were timed by hand during the run and no script of them is kept. The goal's second judge timed ten small vitest stories separately: 2.5 seconds before this run and 1.2 seconds after. The changed-only gate still leaves out no story in any of the three real projects tried.
- **Shorter briefs are not claimed.** US1255 lets a lesson class name its files, so that a brief prints only the classes that apply. No class here names any yet, and a brief on this repository is 97 characters longer than before.
- **A false green is left (BG2264).** A pytest worker that fails after its session ends, or by `shouldfail` or `shouldstop` under pytest-xdist 3.5 or older, still reads as a pass in a batched run. It is older than this run, and the page says so.
- **The last round.** Six units had used their reviews. Darren Benson allowed one more for each (D0776 to D0781). US1384, US1390 and US1418 were approved. US1379, US1386 and BG2252 were rejected and are carried as BG2263, BG2262 and BG2264.
- **For run 3.** Start with BG2262, BG2263 and BG2264: each is Medium, so each holds the tag. BG2264's reviewer tried a repair of a few lines, and the verdict describes it.

## Cost

- **Scope:** 28 units built, 80 points; 25 units and 74 points delivered. Dollars are list prices, and count this session and its subagents once.
- **The report's figure is too low.** The session was restored at 08:13Z on 2026-12-28 without records the meter had already counted. The meter had read $89.32 at about 03:50Z that day, and the work since is added to that in the spend corrections ledger beside the report.
- **No unit is priced.** The run record holds no token total from any builder or reviewer, so the cost of a single unit is not known, only the whole run's.
- **Cause:** about four fifths of the dollars are subagents. Thirteen units were rejected at their first review, and six of them needed a third.
- **Cache read:** the orchestrator's cache-read share fell to 50.2% from its 60.9% mean. Two waits outlasted the cache: 268 minutes for the owner's answer and 95 minutes on the release gate. After each, the whole context was written again, about 600,000 tokens, over half of what the orchestrator wrote in the records still held. The records lost at the restore lower the share as well.
- **Budget:** $150 was forecast at the plan. The last round was extra, allowed at about $10.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2262 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2263 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2264 | deferred | Claude (orchestrator) | 2026-12-28 |
| BG2253 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2254 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2255 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2256 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2257 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| BG2258 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |
| CR0802 | not-stop-ship | Claude (orchestrator) | 2026-12-28 |

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US1376 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1377 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1378 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1380 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1381 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1382 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1383 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1384 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1385 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1387 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1388 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1389 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1390 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1400 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1401 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1402 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1416 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1417 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1418 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1419 | 3 | 808,536 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1255 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2236 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2246 | 5 | 1,347,560 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2247 | 2 | 539,024 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2248 | 1 | 269,512 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **-** | - |

**0 of 25 unit(s) measured; 25 of 25 forecast at plan time.**

**Priced cost: not stated.** the token actual already recorded was reused, not re-captured, so no component was read again; the row keeps the Priced/pt it was recorded with

**Sprint tokens/point: 169,948** (12,576,163 tokens over 74 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 40 pass(es) over 25 unit(s), 13 rejected

Second review seats on 1 high-class unit(s) - read from the verdict ledger:

  second seat qa: caught nothing after the first seat approved, over 1 unit(s)
Unmeasured: US1376, US1377, US1378, US1380, US1381, US1382, US1383, US1384, US1385, US1387, US1388, US1389, US1390, US1400, US1401, US1402, US1416, US1417, US1418, US1419, US1255, BG2236, BG2246, BG2247, BG2248. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=269512`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01MAWE1G.

qa has adverse evidence (bug:BG2253, bug:BG2254, bug:BG2255, bug:BG2256, bug:BG2258, bug:BG2252) and no learning listed.

0 of 40 verdict rows name no seat.
<!-- persona-learnings:end -->
