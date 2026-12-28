# BG2247: BG2209 did not converge in review: round 3 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_spend.py, changelog.d/BG2247.md, changelog.d/BG2209.md
> **Origin:** gap (BG2209)
> **Created:** 2026-12-27
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-27T11:20:12Z

## Summary

BG2209 was rejected at round 3, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 is not met by `critic.py record --verdict APPROVE` for a unit carried at the review cap, over a `plan_snapshot` of another type: it exits 2 with the new line, but has already written the APPROVE row and `review_base_out_of_batch`, so the file is not left as it is. The repair reads only `batch_changes` before it writes (critic.py:592-595), while the rejoin after the row reads the snapshot too (`_rejoin_if_discharged`, then `_snapshot_added`, lib/run\_state.py:4003). Driven by the shipped command: an open run, two REJECTs that carry US0001, `plan_snapshot` set to 5, then the APPROVE. With the file repaired, the same APPROVE is refused as past the cap, and the unit never rejoins the batch. The parent wrote the same two things and ended in a traceback, so this is the round 2 fault on one more field; [new] not blocking: `critic.py record --units US0001,US0002`, where only the second unit needs the odd field (`review_base_out_of_batch` with the second out of the batch, or `review_base` or `unit_actuals` with the first out of it), exits 2 with the line after the first unit is recorded, and no summary says one was written, where `_run_batch` gives 1 for a part-written batch. Each unit is itself recorded whole or refused whole

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/retro.py
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_solution_review_spend.py`
- changelog.d/BG2209.md

## Steps to Reproduce

1. Read the round 3 REJECT of BG2209 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2209 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every field `critic.py record` reads or writes on its way, the rejoin after the row included, is checked before anything is written. Over a run state holding any of them in another type the verb exits 2 with one line naming the file and the repair, and the run state and the verdict ledger are left as they were
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::UnreadableRunTests::test_a_record_past_the_cap_writes_nothing_over_a_field_it_cannot_use
  - **Verified:** yes (2026-12-28)
- [ ] **AC2** `critic.py record --units A,B`, where only the second needs the odd field, says the first was recorded and the second was not, and exits as any part-written batch does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::UnreadableRunTests::test_a_part_written_batch_says_which_unit_was_recorded
  - **Verified:** yes (2026-12-28)
- [ ] **AC3** BG2209 AC1 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::UnreadableRunTests::test_no_verb_prints_a_traceback_over_a_run_state_of_the_wrong_shape
  - **Verified:** yes (2026-12-28)
- [ ] **AC4** BG2209 AC2 still passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_solution_review_spend.py::SolutionReviewSpendTests::test_refused_and_unreadable_inputs_record_nothing
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-27 | sdlc-studio | Filed |
| 2026-12-27 | Claude (v6.9 run 2) | Criteria given their tests for v6.9 run 2 |
| 2026-12-27 | Claude (build) | Affects gained BG2209's fragment, whose known-case sentence this fix makes false |
