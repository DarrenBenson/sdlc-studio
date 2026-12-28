# BG2209: A run state file damaged in a way JSON allows still stops a brief with a traceback

> **Status:** Superseded
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_spend.py, changelog.d/BG2209.md
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the qa review of BG2204, sdlc-studio/reviews/verdicts/BG2204/18c855164d9e-74181b73.txt
> **Distinct-from:** BG2204
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T13:29:16Z

## Summary

BG2204 answers for a run state file that is cut short. Three other kinds of damage are not answered as it is. A file that is valid JSON of the wrong shape, such as a batch that is a number, ends `critic.py brief` in a TypeError traceback. A file holding bytes that are not UTF-8 gets one line that names neither the file nor the repair, because `run_state.read` catches OSError alone. `critic.py approach spend` over a file cut short exits 1 where the other verbs exit 2. The answers were the same before BG2204. `sprint.py handoff` also ends in a traceback on a file that is not valid JSON, where `critic.py brief` gives one line (`lib/resume_brief.py`).

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/lib/resume_brief.py`

## Steps to Reproduce

1. Write `{"batch": 5, "outcome": "running"}` to `sdlc-studio/.local/run-state.json`.
2. Run `critic.py brief --unit <id> --seat qa`: it ends in a traceback.
3. Write a byte that is not UTF-8 to the file instead and run it again: the one line names no file.

## Proposed Fix

Raise `RunStateError`, naming the file and the repair, for bytes that are not text and for a field of the wrong type, and let `approach spend` pass it on.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Where a run state file is not UTF-8 text, or holds a field of a type that a `critic.py` verb cannot use, the verb exits 2 with one line that names the file and the repair, and leaves the file as it is
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::UnreadableRunTests::test_no_verb_prints_a_traceback_over_a_run_state_of_the_wrong_shape
- [ ] **AC2** `critic.py approach spend` over a run state that cannot be read exits 2, as the other verbs do
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_solution_review_spend.py::SolutionReviewSpendTests::test_refused_and_unreadable_inputs_record_nothing

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests. A field that every reader passes over, whatever its type, is still passed over. Not covered: damage deeper than a field |
| 2026-12-24 | Claude (v6.8 run 5) | First review rejected it: `approach spend` still ended in a traceback over a `report` or a `plan_snapshot` of another type, and wrote the spend before it refused a batch it could not read. Both are answered, the batch being read first. `sprint.py reopen` and `retro.py accuracy --delegated-tokens` answer in one line for a file that is not text, as they did before this change, and now for one cut short too. An `outcome` of any other type is still read as a sealed run, and `approach spend` says so with exit 1 |
| 2026-12-24 | Claude (v6.8 run 5) | Second review rejected it: `critic.py record`, for a unit the open run does not hold, still ended in a traceback over a `review_base_out_of_batch` of another type, and noted a review base before it refused a `batch_changes` it could not read. Both repaired and tested over every field; not reviewed, as both rounds are used |
| 2026-12-24 | Claude (v6.8 run 5) | A repair was rejected in both its review rounds, so this stays open. The second found that `critic.py record`, for a unit outside the open run's batch, could still end in a traceback or write one field before it refused. Both are repaired in a lane, tested and not reviewed |
| 2026-12-25 | Claude (v6.8 run 5) | `sprint.py handoff` added, from BG2142's last QA review |
| 2026-12-26 | Claude (v6.9) | The two unreviewed repairs brought onto main. `sprint.py handoff` and every other `sprint.py` verb now answer in one line too, and `rulings` is one of the typed fields. A `batch` holding a unit that is not text is answered too; other damage deeper than a field is not covered |
| 2026-12-28 | operations | Superseded by BG2247, which carried its last findings and is Fixed |
