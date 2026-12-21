# BG2101: BG2095 did not converge in review: round 3 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2101.md
> **Origin:** gap (BG2095)
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA5K5R - raised during the run, 2026-12-20T22:31:27Z

## Summary

BG2095 was rejected at round 3, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1's invariant ("an open bug, other than the unit") fails through an alias of the unit: `_answering_bug_gap` checks self-answer by comparing `norm_id` strings (lanes.py:1570), but `find_by_id` then resolves an alias to the unit's own file, from the `Aliases:` line or a synced `GitHub Issue:` number read as `GH<n>` (sdlc\_md.alias\_map, sdlc\_md.py:3051-3076). Executed via `_question_refusal` at HEAD: an In Progress unit BG0101 with `GitHub Issue: #42`, `Aliases: BG0007` and a Reach naming src/sibling.py has its own question released by `Answered-by: GH42` and by `Answered-by: BG0007` ("the filed bug GH42 answered BG0101's question"). A bug's Reach is where its siblings are listed, and 35 artefacts in this repo already carry an alias line, so this is a real route around the self-answer check. The changelog's "refuses ... an `Answered-by:` naming the unit itself" and the docstring's "other than the unit" are FALSE for it. Fix: compare the resolved hit (`hit[0]`, or `extract_record_id(hit[0].stem)`) with the unit's own record, not the typed id, and pin the alias case; [gap] Surviving mutant MA: deleting the `if not wanted` guard (lanes.py:1581-1582) passes all 14 module tests and the 7 LaneRunLandingStateTests. Re-tested in isolation: with it gone, `Answered-by:` an open bug on a question naming no Sibling and no Widen path releases the hold, because an empty wanted list leaves nothing unnamed. The code is right today, but the branch that keeps AC1 true for a pathless question is unpinned; [gap] Surviving mutants carried from the earlier rounds, re-applied at HEAD and still SURVIVED: M6 all-to-any on the sibling paths (lanes.py:1585), M14 dropping the `Widen Affects:` fallback in `_sibling_paths` (lanes.py:1562), M11 terminal-set test instead of the open set (lanes.py:1579) and M15 raw id comparison instead of `norm_id` (lanes.py:1570). The docstring's "every sibling path", the changelog's `Widen Affects:` clause, a bug with no Status line and a case-variant own id are each unpinned; [gap] AC3's test does not reach the self-answer branch: with the self-check deleted it still fails only on the message, as its unit US0101 written under bugs/ is not resolved by `find_by_id` and the hold stands as "is held by no artefact in the project" (test\_lane\_land\_question.py:215-223, executed). A BG-id unit would exercise the real path, and with the alias finding above it should also cover an alias; [gap] Confusing refusal for a lower-case status: a bug with `Status: open` is refused as "is open, not open" (lanes.py:1579-1580, executed), since the status match is case-sensitive. It fails closed, but the message reads as a contradiction; [gap] Stale docstring: lanes.py:3120 still says a question is answered by "a widening of the unit's Affects, or a filed bug", where a filed bug must now be open, other than the unit, and name the sibling path; [new] The path match fails closed on real shapes, unchanged since round one: a Reach bullet with a path then prose (`- src/sibling.py - the formatter`) is read as the whole line and refused, and a backticked Sibling before its line number or a `:12-14` range is mangled (lanes.py:1551, 1560-1561, executed). The refusal names the mangled path, so it is visible, and it does not block; [pre-existing] An `Answered-by:` that fails its check still overrides a full widening of the unit's Affects, as `_question_refusal` returns on the answered branch first (lanes.py:1599-1606). The early return was at the base for an unknown id, and the changelog states the limit

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- changelog.d/BG2095.md

## Steps to Reproduce

1. Read the round 3 REJECT of BG2095 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2095 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 3 REJECT of BG2095 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 3 REJECT finding no longer holds: BLOCKING: [new] AC1's invariant ("an open bug, other than the unit") fails through an alias of the unit: `_answering_bug_gap` checks self-answer by comparing `norm_id` strings (lanes.py:1570), but `find_by_id` then resolves an alias to the unit's own file, from the `Aliases:` line or a synced `GitHub Issue:` number read as `GH<n>` (sdlc\_md.alias\_map, sdlc\_md.py:3051-3076). Executed via `_question_refusal` at HEAD: an In Progress unit BG0101 with `GitHub Issue: #42`, `Aliases: BG0007` and a Reach naming src/sibling.py has its own question released by `Answered-by: GH42` and by `Answered-by: BG0007` ("the filed bug GH42 answered BG0101's question"). A bug's Reach is where its siblings are listed, and 35 artefacts in this repo already carry an alias line, so this is a real route around the self-answer check. The changelog's "refuses ... an `Answered-by:` naming the unit itself" and the docstring's "other than the unit" are FALSE for it. Fix: compare the resolved hit (`hit[0]`, or `extract_record_id(hit[0].stem)`) with the unit's own record, not the typed id, and pin the alias case
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 3 REJECT finding no longer holds: [gap] Surviving mutant MA: deleting the `if not wanted` guard (lanes.py:1581-1582) passes all 14 module tests and the 7 LaneRunLandingStateTests. Re-tested in isolation: with it gone, `Answered-by:` an open bug on a question naming no Sibling and no Widen path releases the hold, because an empty wanted list leaves nothing unnamed. The code is right today, but the branch that keeps AC1 true for a pathless question is unpinned
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 3 REJECT finding no longer holds: [gap] Surviving mutants carried from the earlier rounds, re-applied at HEAD and still SURVIVED: M6 all-to-any on the sibling paths (lanes.py:1585), M14 dropping the `Widen Affects:` fallback in `_sibling_paths` (lanes.py:1562), M11 terminal-set test instead of the open set (lanes.py:1579) and M15 raw id comparison instead of `norm_id` (lanes.py:1570). The docstring's "every sibling path", the changelog's `Widen Affects:` clause, a bug with no Status line and a case-variant own id are each unpinned
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 3 REJECT finding no longer holds: [gap] AC3's test does not reach the self-answer branch: with the self-check deleted it still fails only on the message, as its unit US0101 written under bugs/ is not resolved by `find_by_id` and the hold stands as "is held by no artefact in the project" (test\_lane\_land\_question.py:215-223, executed). A BG-id unit would exercise the real path, and with the alias finding above it should also cover an alias
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** The round 3 REJECT finding no longer holds: [gap] Confusing refusal for a lower-case status: a bug with `Status: open` is refused as "is open, not open" (lanes.py:1579-1580, executed), since the status match is case-sensitive. It fails closed, but the message reads as a contradiction
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC7** The round 3 REJECT finding no longer holds: [gap] Stale docstring: lanes.py:3120 still says a question is answered by "a widening of the unit's Affects, or a filed bug", where a filed bug must now be open, other than the unit, and name the sibling path
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC8** The round 3 REJECT finding no longer holds: [new] The path match fails closed on real shapes, unchanged since round one: a Reach bullet with a path then prose (`- src/sibling.py - the formatter`) is read as the whole line and refused, and a backticked Sibling before its line number or a `:12-14` range is mangled (lanes.py:1551, 1560-1561, executed). The refusal names the mangled path, so it is visible, and it does not block
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC9** The round 3 REJECT finding no longer holds: [pre-existing] An `Answered-by:` that fails its check still overrides a full widening of the unit's Affects, as `_question_refusal` returns on the answered branch first (lanes.py:1599-1606). The early return was at the base for an unknown id, and the changelog states the limit
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC10** BG2095 AC1 still passes: A lane question is released only by a widened Affects or by an open bug, other than the unit, whose Affects or Reach names the sibling path.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_releases_only_an_open_other_bug_holding_the_sibling_path
  - **Verified:** yes (2026-12-21)
- [ ] **AC11** BG2095 AC2 still passes: The behaviour described is corrected: `_question_refusal` refuses an `Answered-by:` naming a bug that is not open, or whose Affects and Reach do not name the sibling path, and the refusal says which.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_a_closed_or_unrelated_bug_keeps_the_hold
  - **Verified:** yes (2026-12-21)
- [ ] **AC12** BG2095 AC3 still passes: Following the recorded steps no longer reproduces the defect: raise a lane QUESTION, write `Answered-by: <the unit's own id>` in the question file, and land: the hold stands.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_the_units_own_id_keeps_the_hold
  - **Verified:** yes (2026-12-21)
- [ ] **AC13** BG2095 AC4 still passes: The proposed fix lands, pinned by a test: an open bug other than the unit whose Affects or Reach names the sibling path still releases the hold (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_an_open_bug_naming_the_sibling_path_releases_the_hold
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
