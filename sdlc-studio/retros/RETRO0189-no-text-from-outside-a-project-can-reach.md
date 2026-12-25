# RETRO-0189: No text from outside a project can reach a briefed agent as an instruction, however it was copied or reworded

> **Date:** 2026-12-25
> **Run:** RUN-01MAHA74
> **Batch:** BG2139, BG2175, BG2133, BG2155, BG2196, BG2142, BG2189, BG2153, BG2197, BG2193, BG2194, BG2195, BG2198, BG2201, BG2202, BG2203, BG2204, BG2205, BG2206, BG2207, BG2208, BG2210, BG2212, BG2214, BG2215, BG2216, BG2217, BG2219, BG2220, BG2221, BG2222, BG2166, BG2183, BG2213, BG2218, BG2167

## Keep

- Deciding by source, once a promise is absolute. Seven review rounds went into telling a copy by its words, and each found another way to write one. Fencing all of a project's text needed no rule about wording, and it removed more code and page text than it added.
- One test that names no wording: change everything the project says, and require every line outside a fence to stay the same. Given fuller text to read, it found a leak nobody had listed, a persona's name in the panel lines.
- Planting a fault in every section a brief prints. Three of the first 28 went unseen, each because the fixture gave that section nothing to say.
- Rehearsing the full release gate on a throwaway commit while a decision was awaited. It found three red criteria that no commit or push gate runs, and one of them led to a search that made the suite slow.

## Stop

- Reading "suite: all" as every test. `tools/run-suite.sh all` stops at the first red suite, so the tools suite never ran on the first try and three failures were found an hour later.
- Having a repair reviewed on a base that lacks the commit it leans on. BG2211's last round was rejected for lines that were in BG2142's repair and not in the commit the reviewer was given, and no round was left to put it right.
- Writing two checks under one criterion on a page whose commit gate does not read it. The push gate refused it half an hour later.

## Try

- Give a fixture a premise check: before a test says a section is safe, assert that the section printed the planted words at all.
- Run the release gate's verify lane on the changed criteria before the cut, so that a criterion made out of date by the run's own work is found in minutes.

## What this run's record covers

- **The units.** The run was planned for BG2142 and BG2139, and four more joined its batch as it went. Thirty others were fixed beside it, each with its own independent review, and were added to the batch at the close so that one signed report covers all that was delivered. Their forecasts were therefore made after the work and say nothing about the estimator.
- **BG2200.** It carries the findings of BG2142's second rejection and is closed on the same commits. It is left out of the batch so that its five points are not counted twice.
- **BG2142's reviews.** It did not pass first time. QA rejected three rounds and engineering four before both approved it on 2026-12-25, in a last round that Darren Benson allowed (D0756, D0760). The ledger holds engineering's verdicts and QA's last; QA's others are word for word on BG2200's page.
- **The goal is judged partial.** The product seat read it at the close. Once a project is known to hold outside text, every brief fences all project text, however it was copied or reworded, and both reviewers of BG2142 approved that. The goal says "no text", though, and the tool knows outside text by its stamp alone. Text pasted in with no stamp is read as the project's own words. A stamp cleared before it was ever committed is known only to the copy of the project that saw it, so another clone does not fence that text. The seat suggests fencing project text in every project, stamped or not, which would close both.
- **What stays open.** BG2209 was rejected twice. BG2211 was rejected in its last round for lines that are in BG2142's repair and were not in the commit its reviewer was given. Both are Low and wait for v6.9.
- **Repairs to tests alone.** BG2191, BG2192, BG2201, BG2207 and BG2213 changed tests and no shipped code. No limit was raised and no test was skipped or removed.
- **The five-leg review.** RV0034 stands for this release and predates this run. Each fix since had its own independent review, and the release gate runs on the exact commit to be tagged.

## Cost

- **Scope:** 36 units. The dollars are list prices.
- **Cause:** most of it is subagents, and most of those were reviewers and builders of the external text fence, which took five rounds. The security fault (BG2203) took three.
- **Cache read:** orchestrator's cache-read share fell to about 56% from its 68.5% mean. I waited on commit gates and reviewers for longer than the cache lasts, and on the owner's answers overnight, so each return wrote a long context again instead of reading it.
- **The dollar figure is a floor.** The report's Dollar cost reads NOT MEASURED. The session's closing reading is smaller than its opening one (193 million cache-read tokens against 265 million), so some of its transcripts are gone, and what the run spent cannot be had by taking one from the other. For the same reason the report's token, priced and priced-per-point actuals are too low. Its Cost by role table prices the transcripts that are left at list prices: about $130 when this was written, so at least $2.45 a point against the $1.00 target in D0736.
- **Points:** the small fixes each paid for a review, planted faults and a commit gate of 8 to 25 minutes, whatever their size.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG2152 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2199 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2209 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2211 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2223 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2224 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2225 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2226 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |
| BG2227 | not-stop-ship | Claude (orchestrator) | 2026-12-25 |

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BG2139 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2175 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2133 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2155 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2196 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2142 | 1 | 205,376 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG2189 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2153 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2197 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2193 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2194 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2195 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2198 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2201 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2202 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2203 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2204 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2205 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2206 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2207 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2208 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2210 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2212 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2214 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2215 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2216 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2217 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2219 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2220 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2221 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2222 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2166 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2183 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2213 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2218 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG2167 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **-** | - |

**0 of 36 unit(s) measured; 2 of 36 forecast at plan time.**

**Priced cost: not stated.** the token actual already recorded was reused, not re-captured, so no component was read again; the row keeps the Priced/pt it was recorded with

**Sprint tokens/point: 128,861** (6,829,618 tokens over 53 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 72 pass(es) over 36 unit(s), 26 rejected

Second review seats on 3 high-class unit(s) - read from the verdict ledger:

  second seat engineering: caught 1 of 1 unit(s) after the first seat approved: BG2142

  no second-seat verdict on BG2202, BG2219: one seat reviewed each
Unmeasured: BG2139, BG2142. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: BG2175, BG2133, BG2155, BG2196, BG2189, BG2153, BG2197, BG2193, BG2194, BG2195, BG2198, BG2201, BG2202, BG2203, BG2204, BG2205, BG2206, BG2207, BG2208, BG2210, BG2212, BG2214, BG2215, BG2216, BG2217, BG2219, BG2220, BG2221, BG2222, BG2166, BG2183, BG2213, BG2218, BG2167. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=205376`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01MAHA74.

engineering has adverse evidence (bug:BG2223, bug:BG2224) and no learning listed.

qa has adverse evidence (round:BG2139r4, round:BG2142r4, round:BG2142r5, round:BG2142r6, round:BG2153r2, round:BG2183r2, round:BG2213r2, bug:BG2203, bug:BG2204, bug:BG2215, bug:BG2216, bug:BG2220, bug:BG2222, bug:BG2225, bug:BG2201, bug:BG2205, bug:BG2206, bug:BG2208, bug:BG2209, bug:BG2210, bug:BG2211, bug:BG2212, bug:BG2214, bug:BG2218, bug:BG2219, bug:BG2223, bug:BG2224, bug:BG2227) and no learning listed.

0 of 72 verdict rows name no seat.
<!-- persona-learnings:end -->
