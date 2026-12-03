# RETRO-0163: A sprint costs less per point in any harness, and its report shows where every token went

> **Date:** 2026-12-03
> **Run:** RUN-01M8SNP2
> **Batch:** US1279, US1283, US1368, US1369, US1370, US1367, US1371, US1366, US1372, US1373, US1374, BG1801, BG1803, BG1804, US1375, BG1802

## Keep

- Building on Sonnet (D0676). All sixteen units were built and repaired on the Sonnet tier, with every reviewer on Opus. Nine of sixteen passed at round one, and the Opus seat caught all eight REJECTs before any unit moved.
- Handing over at drive's handover line (D0682). The cut ran in a fresh session from `sprint.py resume`, with a resume brief instead of a 341k-token context: one build, one land, one review, one accept.
- Running every criterion through the shipped entry point before hand-back (D0682's builder rule). The cut's builder ran its 35 selected modules through `tools/remote-gate.sh staged` and its criteria through `verify_ac`, and it landed first time (f3fe68ccb), where the 6.5.1 cut's land was refused on a module its rehearsal missed.
- `sprint drive step --after <agent>` for every land and accept. It lands, prices, briefs and commits the paperwork in one command, so the orchestrator reads one log line per step.
- Fixing a load flake as its own unit. BG1801, BG1802 and BG1803 turned four disjoint push-gate reds into CPU-time and marker-ordered tests, so the final push gate (1,397 s, 11,082 tests) judged code, not load.

## Stop

- Stop briefing a unit before its Depends on are Done. US1375 was briefed on 2026-12-02 with seven dependencies open, never spawned, and its stale in-flight marker told the next session to await it (CR0762).
- Stop waiting with a polling loop inside an agent. Builders and reviewers ran `while pgrep`, `until [ -s ... ]` and `tail --pid=$(pgrep ...)` waits that matched their own command line or waited on a run that had already ended; more than a dozen were killed, the longest after almost seven hours.
- Stop pushing through a gate host loaded by another project's jobs. Four pushes on 2026-12-02 each went red on a different time bound; D0680 took one push past the gate, and BG1802 and BG1803 fixed the bounds.
- Stop tailing `file_finding.py`'s warnings away. BG1804's filing carried a double space, and only CI's shell-hazard corpus scan caught it (CI run 46932825066), which then refused the next push until it was read.
- Stop running `lane return` before `lane land` for a staged-only lane. It verifies at the root, where the lane's new tests do not exist yet, and records a blocked reading (CR0762).

## Try

- [new: re-read the red run before the push] Read and acknowledge a red push-triggered CI run on main before the final push, by its id with `SDLC_PUSH_ACK_RED`. The pre-push hook refuses until it is read, before the gate host's suite even starts.
- [new: carry frictions as one change request] Carry a run's tooling frictions to the next release as one change request with a criterion each (CR0760, CR0762), not as a bug each. The release bar (D0560) counts open bugs, and a frictions list nobody refines grows it.
- [new: price a handed-over run per session] A run handed over under D0682 spans sessions, and `sprint cost --anatomy` prices only the newest one. Until CR0762 makes the meter follow the run, price each session's transcripts through the meter and sum them.

## Cost

- **Scope:** 16 units and 51 points, all Done or Fixed. The plan of 11 units and 39 points grew by BG1801 to BG1804 (load flakes and shipped-page gaps, 7 points) and the cut US1375 (5 points); the appetite was resized on the record.
- **Total:** $132.47 over three sessions, priced by `sprint cost --anatomy` session by session at the shipped price table: $0.90 (the opening, 2026-12-01), $117.07 (waves 1 to 5) and $14.50 (the cut). That is **$2.60 a point** and 1.15M priced tokens a point, against D0666's $3 target and run 29's $5.70 and 1.94M. The last session's figure includes about one reviewer and some orchestrator turns spent on side work (a bug fix in another project and an outside paper's CRs), so the run's own figure is slightly lower.
- **By role:** orchestrator $62.90 (47%), reviewers on Opus $40.45 (31%), builders and repairs on Sonnet $28.66 (22%), other $0.46. The waves' orchestrator averaged 215k of context a call, over the 150k budget; the cut's session averaged 198k.
- **Rounds:** nine units passed at round one. Eight REJECTs: one each on US1283, US1370, US1374, US1372, US1373 and BG1803, and two on BG1802, whose third round D0681 authorised.
- **The push gate:** four refusals on 2026-12-02, all time bounds under load, then D0680's one push past it. The final push of bd4bdf5d3 passed the gate (1,397 s), after the unread red run 46932825066 was read and acknowledged, and CI run 47072205716 on it was green.

## Gaps owed (D0670)

Each [gap] is recorded on its unit's APPROVE row and holds no unit. US1368, US1369, US1371, US1366, US1367, US1374 and US1373 owe four to six each, and the rest one to three. US1372's and US1373's are filed as BG1805, BG1807 and BG1808. US1375's three are the release-notes figures no test reads, the known-issues check that reads only the count line, and the notes' "the brief says so" sentence, which D0683 requires fixed before the tag.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG1805 | not-stop-ship | orchestrator | 2026-12-03 |
| BG1807 | not-stop-ship | orchestrator | 2026-12-03 |
| BG1808 | not-stop-ship | orchestrator | 2026-12-03 |
| CR0762 | not-stop-ship | orchestrator | 2026-12-03 |
| CR0763 | not-stop-ship | orchestrator | 2026-12-03 |
| CR0764 | not-stop-ship | orchestrator | 2026-12-03 |
| CR0765 | not-stop-ship | orchestrator | 2026-12-03 |
| CR0766 | not-stop-ship | orchestrator | 2026-12-03 |

CR0763 to CR0766 were raised at the close from an outside paper on AI in the SDLC, each a gap older than 6.6, not a change this run made. CR0763 (briefs ignore `Provenance: external`) is the one with a security edge: it needs an outsider's issue ingested and then refined into a sprint, and the verify shell gate already refuses that content's shell verifiers, so it does not stop the cut, but it is High for the next plan. CR0764 to CR0766 add evidence, a baseline and a scanner lane that no shipped feature promises.

BG1805, BG1807 and BG1808 (all Low) are US1372's and US1373's review gaps: unpinned branches, brief wording and a fresh-start admission that outlives its run. Each feature works as its criteria state, so no user meets a wrong result in a run. CR0762 carries run thirty's tooling frictions to v6.7, a cost improvement, not a defect a user meets.

The v6.6.0 tag is not this run's to take (D0682 gives it the cut, push, close and sign). `tools/known_issues.py bar` reports D0560's bar of fewer than 50 open findings NOT met: 52 are open, all Low. Under D0683 the tag waits for a follow-up run that fixes BG1805, BG1807 and BG1808 (49 open) and the notes' "the brief says so" sentence.

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US1279 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1283 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1368 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1369 | 5 | 1,026,880 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1370 | 5 | 1,026,880 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1367 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1371 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1366 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1372 | 3 | 616,128 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1373 | 5 | 1,026,880 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1374 | 5 | 1,026,880 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1801 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1803 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1804 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1375 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1802 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **185357s** | - |

**0 of 16 unit(s) measured; 11 of 16 forecast at plan time.**

**Priced cost: not stated.** not attributable: RUN-01M8SNP2 took its baseline in session 22a70b7a-3a7d-4765-af64-d4874a925be4.jsonl but this close is running in cb86c5c0-e680-4988-abe2-03bea632749f.jsonl - two different meters, so their difference is not a spend

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 24 pass(es) over 16 unit(s), 8 rejected
Unmeasured: US1279, US1283, US1368, US1369, US1370, US1367, US1371, US1366, US1372, US1373, US1374. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: BG1801, BG1803, BG1804, US1375, BG1802. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=205376`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01M8SNP2.

qa has adverse evidence (bug:BG1804, bug:BG1807, bug:BG1808) and no learning listed.

0 of 24 verdict rows name no seat.
<!-- persona-learnings:end -->
