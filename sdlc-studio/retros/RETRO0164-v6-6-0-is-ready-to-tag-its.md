# RETRO-0164: v6.6.0 is ready to tag: its notes say only what the code does and its disclosure meets the bar

> **Date:** 2026-12-05
> **Run:** RUN-01M8XZ1C
> **Batch:** BG1805, BG1807, BG1809, BG1808, BG1812, BG1813

## Keep

- One Opus qa reviewer per unit, against Sonnet builders (D0676). Every BLOCKING finding was caught before its unit moved: four REJECTs on BG1807 and BG1808, and each fix's review found the stale notes claim the next unit fixed.
- Following a review's [pre-existing] finding through to the tag. BG1809's review found the repair-cache default the notes misstated (BG1812). BG1812's review found the fallback that lost it and the advice the notes lacked (BG1813). v6.6.0 now states each role's default as the code returns it, and the TRD records the same.
- Asking the operator only at a genuine decision. That meant rounds 3 and 4 for BG1808 (D0685, D0686) and BG1809's self-referential criterion (D0690). Everything else ran without a question.
- `sprint drive step --after <agent>` for every land and accept. It priced each return, wrote the review prompt and committed the paperwork, so one log line per step was enough to read.
- Checking a landed commit against the hand-in inspected before the land. BG1812's builder sent a second hand-back mid-land, and comparing the file and line counts showed nothing had moved.

## Stop

- Stop writing a criterion that judges a population its own unit belongs to. BG1809's AC2 asked for `known_issues.py bar` in BG1809's own delivery, and the bar counts BG1809 until it is Fixed, so it could never pass (D0690, CR0770).
- Stop scoping a notes correction by file. BG1809, BG1812 and BG1813 each found the same stale cache claim on one more page (the notes, then docs/existing-users.md, then reference-config.md and the TRD). Three units and three reviews did what one claim-wide search would have done.
- Stop suggesting trailer wording to a builder that the builder cannot make true. The orchestrator's prompt gave BG1809's builder the trailer "BG1809 amends the [6.6.0] entry in CHANGELOG.md directly", and BG1809 changed no CHANGELOG line. The false trailer is in the history (7689990db).
- Stop handing over with a FRESH reviewer named for a carried unit. A carried unit admits only the reviewer whose REJECT it carried, and the session-2 handover note had to be corrected by hand.

## Try

- [new: search by claim before scoping a notes fix] Before filing a unit that corrects a release-notes claim, `git grep` the claim across docs/, CHANGELOG.md, the skill's reference pages and sdlc-studio/trd.md, and put every page that states it in the unit's Affects (CR0770 AC5). The orchestrator runs that search before `file_finding.py file`, and the brief names each hit, so one review judges the claim everywhere it is made.
- [new: judge the bar after the move] A unit that regenerates the disclosure judges `known_issues.py check` in its delivery, and the release-pages step judges `bar` once the unit is Fixed (D0690). The orchestrator writes such a criterion as `check` alone, and runs `bar` after the move to Fixed, before the tag-check.
- [new: price a long run by its sessions] Price each session that touched the run's window with `sprint cost --anatomy --transcripts <dir holding that session only>`, and sum the results. This run's opening session read $1.02 that way, and a second-day session that continues after compaction is still one session.

## Cost

- **Scope:** 6 units, 12 points, all Fixed. The plan of 4 units and 8 points (BG1805, BG1807, BG1808, BG1809) grew by BG1812 (1 point) and BG1813 (3 points), each filed from the review before it under the Sprint Goal.
- **Total:** $60.45 over two sessions, priced by `sprint cost --anatomy` within the run's window at the shipped price table. That was $1.02 for the opening (cb86c5c0, 2026-12-03) and $59.43 for the rest (2bfcb4c9, 2026-12-03 to 2026-12-05, one session through two compactions). That is **$5.04 a point**, against D0666's $3 target and run thirty's $2.60.
- **What the session figure also carries:** orchestrator turns spent off the run, namely reading a vendor paper (CR0767), diagnosing an outside agent's pricing report (CR0768, CR0769, D0687-D0689) and the operator's ETA question.
- **By role:** orchestrator $29.20 (48%), reviewers on Opus $22.73 (38%), builders on Sonnet $6.10 and repairs on Sonnet $1.40 (12%). The orchestrator averaged 182k of context a call, over the 150k budget. The handover line fired twice, and the operator resumed in the same session.
- **Rounds:** BG1808 took four rounds (D0685, D0686) and BG1807 two. The other four passed at round one. BG1808's three REJECTs and their repairs are most of the spend above the target.
- **Pushes:** six through the boundary gate on devserver1 (1,393 s to 2,173 s), each followed by a green CI run before the next.

## Gaps owed (D0670)

Each [gap] is recorded on its unit's APPROVE row and holds no unit.

- BG1805: AC4's `lane run --model` behaviour unpinned.
- BG1807: test docstring wording.
- BG1808 r4: mutant L1 (`reversed()` at critic.py:590, case S8), a comment that says "later" for "earlier", and a 139-character docstring line.
- BG1809: four gaps. Its CHANGELOG trailer is false, its pin test was loose, the unmapped-tier case was missing, and an empty `FILED_IN_RUN` leaves a branch unkilled. BG1812 closed the pin-test and tier gaps.
- BG1812: five gaps. The untested branches and wording points that BG1813 did not take.
- BG1813: six gaps. Its AC1 test lacks the `routing: on` case, the `TypeError` arm is unpinned, a `templates/sdlc-studio/.config.yaml` could shadow the defaults, AC3's condition is unpinned, there is one heading wording point, and two docstrings.

One [pre-existing] finding from BG1813's review is not filed: a 400-digit integer in `routing.cache_minutes` raises `OverflowError`. No real configuration reaches it, so under the standing rule to file only user-visible defects it is noted here and not filed. BG1813's other [pre-existing] finding, the TRD's stale cache default, was corrected in 2b0a7d662.

## Known issues carried

| id | ruling | ruled by | date |
| --- | --- | --- | --- |
| CR0767 | not-stop-ship | orchestrator | 2026-12-05 |
| CR0768 | not-stop-ship | orchestrator | 2026-12-05 |
| CR0769 | not-stop-ship | orchestrator | 2026-12-05 |
| CR0770 | not-stop-ship | orchestrator | 2026-12-05 |

CR0767 (token-yield ideas from a vendor paper), CR0768 (dollars lead every cost figure, D0687) and CR0769 (drive checks the machine's load, D0688) are improvements that D0689 places after CR0762. None is a defect a user meets in 6.6.0. CR0770 carries this run's tooling frictions to v6.7 under LC-043. Each friction is an operator's hand step, not a wrong result.

`tools/known_issues.py bar` reports D0560's bar met: 49 open findings, all Low, none at Medium or above. The v6.6.0 tag is the operator's to take, and D0684 has this run stop and ask before pushing it.

## Estimate vs actual

<!-- accuracy:begin (generated by retro.py accuracy --write) -->

| Unit | Points | Estimate (plan-time) | Actual | Ratio (est/actual) | Tokens/pt | Size | Wall | Model |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BG1805 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1807 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1809 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1808 | 2 | 410,752 | - | **UNMEASURED** (no telemetry token record) | - | - | - | - |
| BG1812 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| BG1813 | - | - | - | **UNFORECAST** (no plan-time forecast recorded; no telemetry token record) | - | - | - | - |
| **Batch (rated units only)** | **0** | **0** | **0** | - | **-** | | **24372s** | - |

**0 of 6 unit(s) measured; 4 of 6 forecast at plan time.**

**Priced cost: not stated.** not attributable: RUN-01M8XZ1C took its baseline in session cb86c5c0-e680-4988-abe2-03bea632749f.jsonl but this close is running in 2bfcb4c9-a867-483f-b6d0-4772e2f01c70.jsonl - two different meters, so their difference is not a spend

**Velocity (points/elapsed-hour): UNMEASURED.** No run-state elapsed for this sprint (an interactive sprint's wall-clock would count operator-away gaps as sprint time). Supply a real elapsed with `accuracy --elapsed-hours H` to record it - descriptive, never a target.

  secondary (points/worker-hour): UNMEASURED - no runner worker-time records (an interactive sprint has none).

Review passes - read from the verdict ledger:

  code review: 10 pass(es) over 6 unit(s), 4 rejected
Unmeasured: BG1805, BG1807, BG1809, BG1808. They are excluded from the batch ratio - an unmeasured unit is not evidence that the estimate was right.
Unforecast: BG1812, BG1813. No plan-time forecast was recorded for them, so they are excluded too. The estimate is NOT re-derived from today's constants: a number computed at judgement time, by the model being judged, is not a prediction.
No unit in this batch is rated, so this sprint says nothing about the estimator's accuracy.

Forecast by `TOKENS_PER_POINT=205376`, recorded at plan time. OUT-OF-SAMPLE: forecast by the constants in force, on a sprint they were not fitted to. This is the only kind of row that tells you anything.

Ratio is estimate / actual: above 1 the plan over-forecast, below 1 it under-forecast. Nothing is re-fitted here - see VELOCITY.md for the trend across sprints, and change the constants only on evidence a human has looked at.
<!-- accuracy:end -->

## Persona learnings

<!-- persona-learnings:begin (generated by sprint close) -->
No approved learning awaits listing for RUN-01M8XZ1C.

qa has adverse evidence (bug:BG1812, bug:BG1813) and no learning listed.

0 of 10 verdict rows name no seat.
<!-- persona-learnings:end -->
