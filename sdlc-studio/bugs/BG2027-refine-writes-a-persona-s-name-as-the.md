# BG2027: refine writes a persona's name as the As-line and a fixed So-that that names no persona goal

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/scripts/tests/test_refine.py, changelog.d/BG2027.md
> **Origin:** pre-existing (before v6.6.2)
> **Evidence:** RV0032 PERSONA-6 (pre-existing; not reported by RV0031 or earlier)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:21Z

## Summary

Every story refine writes reads As a <persona name> ... So that <CR> is delivered by work that can be planned and checked (refine.py around 241); 423 stories carry the fixed benefit. The As-line is a name, not a role, and no story states which of the persona's End goals it serves (US1441 serves Abena Osei's End goal 4 but does not say so), so persona fit must be rebuilt from the CR.

## Reach

- .claude/skills/sdlc-studio/scripts/refine.py story writer
- sdlc-studio/stories written by refine

## Steps to Reproduce

1. Read US1440 to US1446 As and So-that lines.
2. grep -c the fixed benefit string over sdlc-studio/stories: 423.
3. Read refine.py around line 241.

## Proposed Fix

Have refine write the persona's role in the As-line and a benefit linked to a named End goal (or ask for one), pinned by a test in `test_refine.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every story refine writes names its persona's role and the End goal it serves
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::test_story_names_persona_role_and_end_goal
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** A story refine writes names the persona's role and an End goal in its So-that
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::test_story_names_persona_role_and_end_goal
  - **Verified:** yes (2026-12-16)

## Impact

Stories do not show which user goal they serve, weakening persona review.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
