# BG2009: The lane criteria parser refuses a story heading of the form AC1 (invariant)

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, changelog.d/BG2009.md
> **Origin:** gap (US1446)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:06:14Z

## Summary

sprint.py lane brief reads only '### ACn: Title', so a story criterion headed '### AC1 (invariant): ...' is not parsed as a criterion and has to be written as '### AC1: Invariant: ...'.

## Reach

- the lane's story criterion heading parser

## Steps to Reproduce

Head a story criterion '### AC1 (invariant): x' and run sprint.py lane brief

## Proposed Fix

Accept a parenthesised label between the number and the colon

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every criterion heading the story template allows is parsed as a criterion
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: sprint.py lane brief reads only '### ACn: Title', so a story criterion headed '### AC1 (invariant): ...' is not parsed as a criterion and has to be written as...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Head a story criterion '### AC1 (invariant): x' and run sprint.py lane brief
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Accept a parenthesised label between the number and the colon
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
| 2026-12-16 | orchestrator | Affects moved to lib/sdlc_md.py (the shared AC heading regex the lane brief reads), as the builder found; sprint.py and test_sprint.py need no change |
