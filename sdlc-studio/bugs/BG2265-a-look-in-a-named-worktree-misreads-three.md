# BG2265: A look in a named worktree misreads three edges: a root copy with no criteria, where it ran, and a project in a subdirectory

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (BG2262)
> **Evidence:** Found in the build and review of BG2262 and BG2263, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:26:12Z

## Summary

Three gaps the review of BG2262 left. (1) The root's copy of an artefact is not asked whether shell lines may run when it has no groomed criteria, so a worktree's copy with no external stamp runs its shell line though the root's is stamped external. (2) A return run from inside a linked worktree with no option says it ran at the root. (3) In a project kept in a subdirectory of its repository, `--worktree` finds no artefact; the return is blocked, never wrongly green.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

1. Stamp the root's copy external with no criteria, give the worktree's copy criteria and no stamp, and run `lane return --worktree`. 2. Run `lane return` inside a linked worktree. 3. Run it with `--worktree` for a project in a subdirectory.

## Proposed Fix

Ask the root's text whatever its contract says, name the path the criteria ran in, and look in the worktree at the project's own path below its top.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A look in a named worktree runs no shell the root's copy is refused, names the path it ran in, and works for a project in a subdirectory of its repository
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::NamedWorktreeEdgeTests::test_the_three_edges

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
