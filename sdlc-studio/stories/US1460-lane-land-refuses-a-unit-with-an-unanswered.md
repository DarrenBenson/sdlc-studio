# US1460: lane land refuses a unit with an unanswered QUESTION until an Affects widening answers it

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py, changelog.d/US1460.md
> **Epic:** EP0414
> **Depends on:** US1459
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** lane land refuses a unit with an unanswered QUESTION until an Affects widening answers it
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** lane land refuses an unanswered QUESTION and lands nothing. Given a worktree whose `.sdlc-hand-in/<unit>-question.md` proposes `Widen Affects:` paths that the unit's Affects in the root checkout does not hold, with a staged change and with nothing staged, when `sprint.py lane land --worktree <wt> --units <unit>` runs, then it exits 2 naming the unit, each `Sibling:` path:line, the paths to widen and the two ways to answer, and leaves the target branch's tip, the worktree's index and the question file unchanged; with nothing staged the refusal is the question's, not the nothing-staged one. Fails on: exit 0, any commit, a changed index or question file, or the nothing-staged refusal in place of the question's
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_an_unanswered_question_refuses_and_lands_nothing
  - **Verified:** yes (2026-12-16)
- **AC2:** A widening of Affects answers it, and only a full one. Given the same question, when the unit's `Affects:` field in the root checkout is widened by the ordinary artefact edit to hold every path the question proposes and the builder has staged, then `lane land` lands the unit, prints that the widening answered the question, keeps the question file under the landing's `landed/` folder beside the approach files and clears it from `.sdlc-hand-in/`; a widening holding only some of the paths still refuses, naming the rest. Fails on: a refusal after the full widening, a landing after a partial one, or the question file not kept
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_a_full_widening_answers_the_question_and_keeps_the_file
  - **Verified:** yes (2026-12-16)
- **AC3:** A filed bug answers it in place of a widening. Given the question file carries `Answered-by: <id>`, when `lane land` runs, then for an id that resolves to a bug the project holds (the sibling filed as its own unit with `file_finding.py`) it lands and names the bug, and for an id the project holds no artefact for, or one that is not a bug, it still refuses, naming the id. Fails on: a landing on an unknown or non-bug id, or a refusal on a held bug
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_a_filed_bug_answers_the_question_and_an_unknown_id_does_not
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 4, lane land's half; US1459 defines the outcome and the file. Probed 2026-12-16: `lane land` already refuses an unagreed approach before anything moves (`lanes._refuse_unagreed_approaches`, reading `.sdlc-hand-in/`), and refuses a worktree with nothing staged; the question check follows the approach check's shape and runs before the nothing-staged refusal. There is no Affects-editing command: the "existing Affects edit path" is the ordinary edit of the unit's `Affects:` field, committed on the target branch, which land reads from the root checkout, so a widening goes through it and never through a flag on land. A builder whose sibling should not widen the unit is answered by filing the sibling as a bug, so a wrong question does not hold the lane for good. `drive step --after <builder>` runs land and stops on its refusal, so it needs no change. Kept at 3 points.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: three criteria; answered by a full Affects widening in the root checkout or an Answered-by naming a filed bug; Depends on US1459 |
