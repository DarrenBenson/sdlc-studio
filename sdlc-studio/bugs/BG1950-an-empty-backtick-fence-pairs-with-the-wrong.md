# BG1950: An empty backtick fence pairs with the wrong closer in the lesson placeholder rule

> **Status:** Fixed
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

The fence alternative 4149bdbc4 (BG1905) added to `_CODE_SPAN_RE` in lessons.py takes its body as a greedy optional, `(?:.*?\n)?`, so an empty fence (an opening backtick line followed straight by its closing line) skips its own closer and runs on to the next fence line. The placeholder rule then misreads code both ways: a lesson with a bare {{ a.b }} in prose between an empty fence and a later fence is written, and a lesson whose placeholder sits inside a closed fence after an empty one is refused. Found by BG1884's round-3 independent review, which carried BG1884 (D0713). At 4149bdbc4^ the same inputs pair correctly, so it is a regression of this run.

## Steps to Reproduce

1. lessons add --global with a body: Empty:, an empty triple-backtick fence, then {{ a.b }} in prose, a fence, more, a fence, end. It is written (rc 0). 2. A body: Empty:, an empty fence, prose, blank line, a closed fence holding code {{ c.d }}, end. It is refused (rc 2).

## Proposed Fix

Make the fence body optional lazy, `(?:.*?\n)??`, so an empty fence closes on its own closing line, and pin an empty fence followed by prose and a second fence in both the accepted and the refused shapes.

## Acceptance Criteria

- [ ] **AC1** Given an empty backtick fence followed by prose holding a bare placeholder and then a second fence, when lessons add --global writes it, then it is refused naming the placeholder
  - **Verify:** pytest -x .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::EmptyFenceTests::test_an_empty_fence_does_not_exempt_later_prose
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** Given an empty backtick fence followed by prose and then a closed fence holding a placeholder, when lessons add --global writes it, then it is accepted
  - **Verify:** pytest -x .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::EmptyFenceTests::test_an_empty_fence_keeps_a_later_fence_exempt
  - **Verified:** yes (2026-12-13)

## Impact

A lesson with an unfilled placeholder can reach the shared registry, and a correct lesson quoting template syntax in a fence can be refused.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Created via `new` (deterministic) |
