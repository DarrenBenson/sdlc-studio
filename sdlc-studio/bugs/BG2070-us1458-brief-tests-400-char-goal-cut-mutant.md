# BG2070: US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, changelog.d/US1458.md, changelog.d/BG2070.md
> **Origin:** gap (US1458)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:24Z

## Summary

`test_the_goal_and_note_fit_the_brief_byte_ceiling` (`test_lane_builder_brief.py`:532) names the 400-character goal cut as a caught mutant but its 1,250-character goal plus note stays under the 1,600-byte bound, so the mutant survives. The AC1 test uses a 300-character goal, so a cut at 199 or 201 passes (`GOAL_LINE_MAX` = 200, critic.py:5136). An AC2 test passes when the brief carries a truncated blast note. changelog.d/US1458.md opens 'Both lane briefs' though critic.py brief is the review brief.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py`
- critic.py `GOAL_LINE_MAX`
- changelog.d/US1458.md

## Steps to Reproduce

1. Set the goal cut to 400 and run the AC3 test: passes.
2. Set it to 199 or 201 and run AC1: passes.
3. Read changelog.d/US1458.md line 3.

## Proposed Fix

Size the AC3 goal and bound so a 400 cut fails, add exact 200 and 201 character goals, assert the full blast note in the AC2 brief, and word the fragment 'the lane brief and the review brief'.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each mutant a US1458 test docstring claims to catch fails that test, and the goal cut is pinned at exactly 200 characters.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given goals of 200 and 201 characters, when a brief opens, then the 200 is whole and the 201 ends in '...' at 200
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_the_cut_is_exactly_200_characters
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a goal cut at 400, when the byte-ceiling test runs, then it fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_a_400_cut_breaks_the_byte_ceiling
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given a brief whose blast note is truncated, when AC2 runs, then it fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_a_truncated_blast_note_fails_ac2
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
