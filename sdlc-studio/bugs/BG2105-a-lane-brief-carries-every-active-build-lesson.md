# BG2105: A lane brief carries every active build lesson for every unit, so two thirds of a 28k-character brief is lessons and a three-unit lane repeats them three times

> **Status:** Open
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_lessons.py, tools/test-noise-baseline.json, changelog.d/BG2105.md
> **Origin:** gap (2026-12-20 v6.8 run 2 cost review)
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-20T23:17:54Z

## Summary

Measured on RUN-01MAAV49 at 427f18980: `sprint.py lane brief --units BG2103` is 28,067 characters, BG2104 27,674, BG2100 29,584. In each, the 'Lessons for build (51 of 51 active)' block is 18,219 characters (65%), because `lessons.phase_digest` gives build every active lesson while plan and review cap at `INJECT_MAX` (5). `lane brief --units BG2103 BG2104 BG2100` is 85,420 characters, the lesson block printed once per unit. No brief option trims it. At the v6.8 target of $1.00 a point a builder's first read of the brief is a large fixed share of a 1-point unit's cost.

## Reach

- .claude/skills/sdlc-studio/scripts/lessons.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

1. Open a run with a 1-point bug.
2. `python3 .claude/skills/sdlc-studio/scripts/sprint.py lane brief --units <id> | wc -c` prints about 28,000.
3. The lines from 'Lessons for build' to the self-check passes are about 18,000 characters.
4. Brief three units in one lane: the block appears three times.

## Proposed Fix

Rank build lessons by relevance to the unit (Affects paths, tags, hits) and cap them like plan and review, with a pointer to the full list; print a multi-unit lane's lesson block once. Keep a lesson whose graduation CR is open reachable by the pointer rather than dropping it silently.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A lane brief carries each lesson at most once and only the lessons relevant to its units, with the rest named by a pointer.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_lessons.py
- [ ] **AC2** AC2: A one-point unit's lane brief is at least a third shorter than at 427f18980, and a three-unit lane prints the lesson block once.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_lessons.py
  - **Verify:** manual compare `sprint.py lane brief` sizes for BG2103 alone and BG2103 BG2104 BG2100 at 427f18980 and after the fix

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
| 2026-12-21 | Claude (orchestrator) | Widened Affects to sprint.py and a new test_lane_brief_lessons.py on the builder QUESTION: the lane brief filters lessons at render in sprint.py; phase_digest and BG1482 AC1 (the build digest carries every live class) stay as they are |
| 2026-12-21 | Claude (orchestrator) | Widened Affects to tools/test-noise-baseline.json for the new test module's noise entry |
