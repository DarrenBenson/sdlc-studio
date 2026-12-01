# RETRO-0162: v6.5.1 is ready to tag and cuts what users pay per point, measured by a meter that counts every agent

> **Date:** 2026-12-01
> **Run:** RUN-01M8P5VR
> **Batch:** US1354, US1355, US1356, US1357, US1358, US1359, US1361, US1362, BG1795, BG1796, US1360, BG1797, BG1786, US1364, US1363, US1365, BG1798, BG1800

## Keep

- Asking the operator when the spend showed no gain. Midway through the run, four direct questions led to D0670-D0673, and three costly defaults were turned off in this same run (US1363, US1364, US1365). So 6.5.1 ships at v6.4's review level, rather than promising it for later.
- Sending every refused land back to its builder. The refusals were:
  - claim surfaces, five times;
  - the commit gate's selected tests, four times;
  - reading-guide drift, twice.

  Each went back to the builder whose hand-in it was. Nobody edited a hand-in or a verdict.
- One seat at the v6.4 level for the last units. BG1800 and US1360 each took one reviewer of 7 to 20 calls. The cut's single qa seat still caught a false upgrade sentence before users read it: the notes offered the gap hold, which never shipped in 6.5.0, as a 6.5.0 check to keep.
- Committing a land's self-check records at once, before the next commit. The neutrality lane refuses a tree with deleted tracked records.

## Stop

- Stop approach panels by default. US1355 reached round five, US1357 round four and BG1786 round three, each with three seats, before any code was written. Under D0670 the panels are opt-in.
- Stop gating a follow-on step on a grep of the commit subject. Gate it on drive's `UNIT: landed` line instead: the subject can match before the land has finished.
- Stop telling builders to use bare `git stash`. Every worktree shares the one stash stack. Use a work-in-progress commit or a patch instead.
- Stop filing a finding past `file_finding.py`'s space-before-punctuation warning. BG1798's step text later turned the push gate red through `test_shell_hazard_rate.py`.
- Stop landing while the push gate holds the gate host. US1363's land hit the 1800 s hook cap and had to run again.

## Try

- [new: rehearse the commit's own selection] A builder's rehearsal runs the modules that `gate.py --suite-decision --staged` selects, not the ones the builder names. The cut's rehearsal missed `test_harness_neutral_docs.py`, which the commit selected, and the land was refused on it.
- [new: commit a REJECT row before its light re-review] When a light re-review answers a full REJECT, commit the REJECT's row and its verdict file before the APPROVE. Otherwise the pre-commit conformance lane refuses drive's paperwork, as it did for US1360; 5161ffebd shows the order that passes. CR0760 carries the tool fix.
- [new: accept every Medium before the cut writes its notes] `known_issues.py write` discloses what is open when it runs. Writing it before BG1800 reached Fixed would have disclosed a Medium against the bar.

## Cost

- **Scope:** 18 units and 54 points, all Done or Fixed. The plan of 13 units and 38 points (D0667) grew in four ways:
  - US1355 and US1357 were re-pointed (D0668, D0669), adding 6 points;
  - the re-scope added US1364, US1363 and US1365 (CR0759, D0671), adding 7;
  - the push gate found BG1798;
  - the cut found BG1800.
- **Total:** 104.8M priced tokens over 62 agents and 4,082 calls. That is 1.94M a point, against run 28's 2.44M. RPT0048 prices the run at $307.63, or $5.70 a point. That is within D0665's $5.20 to $5.90 and 16% below run 28's $6.75, but still nearly twice D0666's $3 target for v6.6.
- **By role:**
  - orchestrator: 26.2%, over 903 calls averaging 244k of context, past the 150k budget;
  - builders: 23.6%;
  - repairs and re-reviews: 38.3%;
  - other: 11.9%.

  Repairs re-wrote 7.4M tokens after the 5-minute cache expired. Those were builders resumed after approach panels and refused lands. Their cache-read share fell to 40.7%. Other fell to 41.2%: it holds the reviewers, which the anatomy names under no role, and each was resumed for its next round long after its cache had expired.
- **Rounds:**
  - The approach panels ran before the re-scope (see Stop).
  - After it, US1364 and US1360 each took one REJECT and a repair. BG1800, US1363, US1365 and BG1798 each passed at round one.
  - The deferred accepts moved under the new default, with their [gap]s owed.
- **The push gate refused three times:**
  - the unread red weekly run;
  - BG1798's frozen-notes test in a copy without the tag;
  - the hazard-rate corpus, from BG1798's own step text.

  CI on 5896691ca and the push of e854569ca were green.

## Gaps owed (D0670)

Each [gap] is recorded on its unit's APPROVE row, so none holds a unit:

- US1364: US1352 AC3's "Fails on" line is stale.
- BG1798: a git clone with no tags skips the frozen-notes test silently.
- US1363: AC3's test calls the helpers, not the close or the sign.
- BG1786: five branches are unpinned.
- US1365: a YAML yes or no is read as on or off.
- BG1800: no test covers an untagged project after its first record.
- US1360: `docs/existing-users.md` says 6.5.0 replayed mutants "on every brief". It did so only when the author had recorded mutants.

## Not filed (no user meets a wrong result)

- `sprint cost --anatomy` names no agent as a reviewer in this run. Reviewers are counted under repair and other, so the split by role is approximate, while the total is right.
- `critic.py record` warns that a verdict's bytes differ, with an unknown last writer, when a reviewer edits its own verdict after writing it.
- D0290 still read "the run stops only for an irreversible action" after US1362. D0675 supersedes it.

## Machinery share (D0440)

Run twenty-nine delivered 6.5.1's cut to what users pay:

- the default review is back at v6.4's level (US1363, US1364, US1365);
- builders and repairs keep their prompt cache for an hour (US1361);
- the meter counts Workflow agents (BG1795) and prices every current model (BG1796);
- an irreversible action waits on its own (US1362);
- the cut itself (US1360), with a release record that names only the reports signed since 6.5.0 (BG1800).

The [gap] tag and the seat cards (US1354, US1356), the light re-review (US1357) and the review-spend report (US1359) change what an operator reads and pays for.

The rest is machinery:

- the gap hold, now opt-in (US1355);
- the second seat at round one (US1358);
- the approach note's hand-in (BG1797);
- the double return (BG1786);
- a copy without the tag (BG1798).

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| BG1799 | not-stop-ship | orchestrator | 2026-12-01 |
| CR0760 | not-stop-ship | orchestrator | 2026-12-01 |

BG1799 (Low) is the weekly corpus-verify run timing out `test_gate.py`'s GateRealWrapperTests under batch load. Those tests pass in the gate host's full suite and in CI, so no user meets a wrong result. CR0760 (land and brief refusals cost an orchestrator turn each) is a cost improvement for v6.6, not a defect in what 6.5.1 ships.

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| US1354 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1355 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1356 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1357 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1358 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1359 | 3 | 558,756 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1361 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1362 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1795 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1796 | 2 | 372,504 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| US1360 | 5 | 931,260 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1797 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1786 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1364 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1363 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| US1365 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1798 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1800 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **227057s** | - |

**0 of 18 unit(s) measured; 11 of 18 forecast at plan time.**

**Priced cost: not stated.** the token actual already recorded was reused, not re-captured, so no component was read again; the row keeps the Priced/pt it was recorded with

**Sprint tokens/point: 456,467** (24,649,242 tokens over 54 delivered points, harness-tracked). The token count is deterministic (supply it with `accuracy --tokens N`) - not UNMEASURED. A descriptive velocity, never a target.

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 28 pass(es) over 18 unit(s), 6 rejected

Second review seats on 3 high-class unit(s) - read from the verdict ledger:

  second seat product: caught 3 of 3 unit(s) after the first seat approved: US1354, US1355, US1357
Unmeasured: US1354, US1355, US1356, US1357, US1358, US1359, US1361, US1362, BG1795, BG1796, US1360. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: BG1797, BG1786, US1364, US1363, US1365, BG1798, BG1800. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=186252`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01M8P5VR.

product has adverse evidence (bug:BG1797) and no learning listed.

qa has adverse evidence (round:BG1797r2, bug:BG1797, bug:BG1798, bug:BG1800, bug:BG1793) and no learning listed.

0 of 28 verdict rows name no seat.
<!-- persona-learnings:end -->
