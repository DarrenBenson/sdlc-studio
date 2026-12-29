# BG2253: lane land without an agent id leaves a remade worktree's fresh agent out of the cost

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lanes.py, tools/test-noise-baseline.json
> **Origin:** gap (US1385)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:25Z

## Summary

When a repair agent is started fresh in a remade worktree and `lane land` is run without `--agent`, the agent's spend belongs to no role and nothing says so.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lanes.py`

## Steps to Reproduce

Land a repair from a remade worktree without --agent, then run sprint.py cost --anatomy: the agent is under other.

## Proposed Fix

Have lane land say which agent it could not name, and how to name it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** `lane land` without an agent id, on a worktree a repair remade, says that the agent's cost has no role and names the flag that gives it one; with an agent id, or a worktree whose name gives it, it says nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lanes.py::UnnamedRepairAgentTests::test_a_landing_with_no_agent_id_says_so

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
