# BG2095: Answered-by releases a lane question on any bug id, the unit's own included

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2095.md
> **Origin:** gap (US1460)
> **Evidence:** sdlc-studio/reviews/RV0033 CODE-4
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:46Z

## Summary

RV0033 CODE-4: `_question_refusal` accepts `Answered-by:` naming any id that resolves to a bug, without checking it is distinct from the unit, open, or about the sibling path, so a builder can answer its own question with the unit's id or an old bug.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Raise a lane QUESTION, write `Answered-by: <the unit's own id>` in the question file, and land: the hold is released.

## Proposed Fix

Refuse the unit's own id and require an open bug whose Affects or Reach names the sibling path.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A lane question is released only by a widened Affects or by an open bug, other than the unit, whose Affects or Reach names the sibling path.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_releases_only_an_open_other_bug_holding_the_sibling_path
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: `_question_refusal` refuses an `Answered-by:` naming a bug that is not open, or whose Affects and Reach do not name the sibling path, and the refusal says which.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_a_closed_or_unrelated_bug_keeps_the_hold
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: raise a lane QUESTION, write `Answered-by: <the unit's own id>` in the question file, and land: the hold stands.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_the_units_own_id_keeps_the_hold
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: an open bug other than the unit whose Affects or Reach names the sibling path still releases the hold (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_an_open_bug_naming_the_sibling_path_releases_the_hold
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
