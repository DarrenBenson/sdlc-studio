# BG2072: lane land question gate: empty Widen Affects, the home-lane isolated check, parenthetical paths and bulleted fields are unpinned or misread

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py, changelog.d/US1460.md, changelog.d/BG2072.md
> **Origin:** gap (US1460)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:31Z

## Summary

In lib/lanes.py: an empty 'Widen Affects:' line yields no paths and refuses with '(the question names none)' but no test pins it (a mutant at ~1488 survives); the isolated=True loop (~1508) cannot find a file for home lanes; a path carrying a parenthetical note still refuses after full widening because tokens are compared to Affects verbatim; bulleted or bold field lines ('- Widen Affects:', '**Sibling:**') are not read, so they read as naming none; the AC3 Answered-by test does not assert the file is kept under landed/. changelog.d/US1460.md has 'A Answered-by' for 'An Answered-by'.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py::`_question_fields`
- .claude/skills/sdlc-studio/scripts/lib/lanes.py::`_question_refusal`
- .claude/skills/sdlc-studio/scripts/lib/lanes.py::`_refuse_unanswered_questions`
- .claude/skills/sdlc-studio/scripts/sprint.py lane land

## Steps to Reproduce

1. Land a unit whose question has `Widen Affects:` with an empty value: refuses, unpinned.
2. Write `Widen Affects: src/a.py (new)` and widen Affects to src/a.py: still refuses.
3. Write `- Widen Affects: src/a.py`: read as naming none.

## Proposed Fix

Strip list markers and bold from field keys, drop a trailing parenthetical from each path, pin the empty refusal and the home-lane check, assert the kept file in the Answered-by test, fix the article.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A question file's Sibling, Widen Affects and Answered-by fields are read the same however a builder formats them, and every refusal and answer path is pinned.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a question with an empty `Widen Affects:`, when land runs, then it refuses naming that the question names none
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_an_empty_widen_affects_refuses
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a path with a parenthetical note or a bulleted field line, when land runs after a full widening, then the question is answered
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_decorated_fields_and_paths_are_read
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given an Answered-by bug, when land runs, then the question file is kept under landed/
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_keeps_the_question_file
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
