# RETRO-0161: v6.5.0 is cut and ready to tag, with the solution review, one persona per agent and spend limits in force

> **Date:** 2026-11-28
> **Run:** RUN-01M8B7DJ
> **Batch:** US1332, US1334, US1337, US1340, US1338, US1335, US1294, US1295, US1234, US1235, US1341, US1342, US1343, US1330, US1345, US1346, US1347, US1348, BG1764, US1339, BG1773, US1233, US1349, US1350, US1351, US1352, US1353, BG1765, US1333, BG1772, US1336, BG1768, US1344

## Keep

- Asking the panel before the build. Every unit of 3 points or more, and every high-risk unit, wrote an approach note that qa, product and persona seats judged before any code. BG1780 and BG1783 had their scope corrected in the note, and the cut's note named the eight fragment sentences to correct before `changelog-cut`.
- One persona per agent (D0648). Each seat ran as its own agent. US1330's three GOs came from three agents, each judging the same note digest, and none spoke for another.
- Sending a refused land back to its builder. The cut was refused twice at pre-commit. Each time the builder fixed it in its own unit within minutes, and nobody edited the hand-in.
- Checking a verdict's tags before copying it in. `rec.sh` runs the ISSUES tag check first, so the bare `;` in US1341's and US1330's verdicts went back to the reviewer before anything was recorded.

## Stop

- Stop rewriting the land queue file. One `printf ... > landq.txt` re-queued a land the queue had already popped. Append under `flock` after reading the last pop, and remove lines with `grep -v`.
- Stop running two record waiters in one Bash call when one waits on the other's name. The wrapper shell's command line matched the chain pattern, so both waited on themselves until they were stopped.
- Stop adding a filed bug's Verify lines after its land has written the brief. BG1780, BG1783 and BG1784 each recorded "criteria changed since" against the earlier scope.
- Stop treating a worktree run as the commit's judgement. The cut's PRD history test was green in the worktree and red on the gate host, which judges the staged tree as a commit of its own.

## Try

- [new: rehearse through the gate host] A unit that changes prd.md, and every release cut, runs its selected modules through `tools/remote-gate.sh staged` before hand-in. The land then meets no history check that only the gate host's staged-tree commit can trip.
- [new: the cut carries its exemption] The release cut's commit message carries `Changelog: none - <why>` from the start. The cut folds its own fragment, and the land then passes message-refs on its first attempt.
- [new: Verify lines before the brief] A bug filed mid-run gets its Verify lines in the same paperwork commit that files it, before its land briefs a seat. The recorded scope then matches the scope the seat reviewed.

## Cost

- 33 units and 101 points, all Done or Fixed. The plan held, apart from the solution review widening (D0646, D0648, D0652), which added EP0385 and EP0386 to 6.5.
- The pilot's approach panels ran before US1347 turned the gate on, so their CHANGES rounds stayed outside the ledger (D0655). US1344's product seat recorded its round-four APPROVE past the joint cap, and its two earlier REJECTs stayed scratch-only (D0656). BG1765's product seat did the same at round three (D0650).
- First-round REJECTs from the qa seat on US1352 and US1353, and a CHANGES round on BG1780's approach note, each repaired in the unit.
- Three records warned that the brief scope had changed since the brief (BG1780, BG1783, BG1784): the only change was the Verify lines added after the land.
- The push gate refused twice. The first was the green-run noise budget, fixed in its own unit by BG1785. The second was the cut's own test, which declares CHANGELOG.md its census subject and so turned US0220's CHANGELOG-skip test red. BG1788 removes the header. CI on b2767c2b2 timed out one criterion (US0666 AC1, 300 s) under coverage. It takes 48 s locally and passed in the gate host's full suite on the same commit.
- The cut's land was refused twice before commit, on its own fragment and on the PRD history test (see Try).
- The builder's cache-read share fell to 50.8%, against a mean of 61.2%, and its cache writes rose to 30.5% of its priced cost. 37 builder agents served 33 units. The likely cause is the solution review's two-phase builders: each wrote its approach note, waited hours for the panel's GOs, then built. Builders sent back after a refused land waited too. Each resume came after the prompt cache had expired, so the builder re-wrote its context rather than reading it.

## Not filed (D0561, no user meets a wrong result)

- `critic.py approach record` under a malformed panel prints the panel warning and then a refusal with the same text, so the message appears twice. The refusal itself is correct.
- `critic.py approach spend` prints its off-batch warning after the record is written. The record is right and the warning is still shown.

## Machinery share (D0440)

Run twenty-eight delivered 6.5's operator-facing work, with spend limits, delegated-signature evidence, a person-owned PRD and the cut (US1330). It also delivered the solution review and the one-persona rule (EP0385, EP0386). Both of those change what a person running a sprint sees and approves. The bugs are machinery: the approach roster and the seat read (BG1780, BG1783), a repair's note (BG1779), the noise budget (BG1785), and the carry and diff-coverage faults from runs before this one.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG1786 | not-stop-ship | orchestrator | 2026-11-28 |
| BG1787 | not-stop-ship | orchestrator | 2026-11-28 |
| CR0758 | not-stop-ship | orchestrator | 2026-11-28 |

BG1786 (Low) overstates a unit's spend only when one builder transcript is returned twice, and this run returned none twice. BG1787 (Low) leaves the fragment check off after a cut until a fragment is written: it was true after 6.4.0 too, and the next unit to land writes one. CR0758 (an irreversible action waits for the operator on its own, while the rest of an autonomous run keeps going) was raised during the run. Where it goes is the operator's call: it was asked and is not yet answered, and nothing in 6.5 depends on it.

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US1332 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1334 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1337 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1340 | 1 | 186,252 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1338 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1335 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1294 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1295 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1234 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1235 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1341 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1342 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1343 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1330 | 8 | 1,490,016 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1345 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1346 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1347 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1348 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1764 | 1 | 186,252 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1339 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1773 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1233 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1349 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1350 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1351 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1352 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1353 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1765 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1333 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1772 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1336 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1768 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1344 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **649184s** | - |

**0 of 33 unit(s) measured; 20 of 33 forecast at plan time.**

**Priced cost: 246,155,542 priced input-equivalent tokens**, 2,437,184 per point over 101 delivered points. Read once per message from the main thread and every subagent transcript. Estimated US dollars: $681.72, $6.75 per point, covering 100.0% of the priced tokens; price table effective 2026-11-12. Each component is its count times its weight.

- input: 20,450 x1
- output: 8,467,166 x5
- cache write 5m: 44,811,985 x1.25
- cache write 1h: 3,367,482 x2
- cache read: 1,410,493,172 x0.1

**Sprint tokens/point: 561,060** (56,667,083 tokens over 101 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 72 pass(es) over 33 unit(s), 27 rejected

Second review seats on 12 high-class unit(s) - read from the verdict ledger:

  second seat product: caught 8 of 10 unit(s) after the first seat approved: US1335, US1345, US1346, US1350, US1353, US1333, US1336, US1344

  second seat qa: caught 2 of 2 unit(s) after the first seat approved: US1351, US1352
Unmeasured: US1332, US1334, US1337, US1340, US1338, US1335, US1294, US1295, US1234, US1235, US1341, US1342, US1343, US1330, BG1764, US1339, US1233, BG1765, US1333, US1336. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: US1345, US1346, US1347, US1348, BG1773, US1349, US1350, US1351, US1352, US1353, BG1772, BG1768, US1344. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=186252`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01M8B7DJ.

product has adverse evidence (round:US1351r2, round:US1352r2, bug:BG1780, bug:BG1783) and no learning listed.

qa has adverse evidence (round:US1335r2, round:US1345r2, round:US1346r2, round:US1350r2, round:US1333r3, round:US1336r3, bug:BG1778, bug:BG1779, bug:BG1780, bug:BG1781, bug:BG1783, bug:BG1788) and no learning listed.

0 of 72 verdict rows name no seat.
<!-- persona-learnings:end -->
