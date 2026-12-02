# US1367: `sprint lane land` leaves no tracked file deleted at the root after it writes a self-check record

> **Status:** Done
> **Depends on:** US1369, US1370
> **Risk-class:** elevated
> **Delivers:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_self_check_paths.py, changelog.d/US1367.md
> **Epic:** EP0388
> **Points:** 3
> **Persona:** Jonah Reyes

## User Story

**As** Jonah Reyes, team lead of a three-developer team running the skill's sprints on an inherited codebase
**I want** a land to leave no tracked file deleted at the root when it writes a self-check record
**So that** the next commit's neutrality lane does not refuse a change nobody made by hand

## Acceptance Criteria

### AC1: a removed mutant list is not left deleted at the root

- **Given** in a throwaway repository, a lane whose land records a self-check that removes the tracked file `sdlc-studio/reviews/author-mutants/<ID>.json`
- **When** `sprint.py lane land --worktree <path> --units <id>` returns, and, where land names the path for the paperwork commit, the next `sprint.py drive step` commits its paperwork
- **Then** `git status --porcelain` at the root shows no tracked file deleted by that record: either land committed the removal or its output named the path and the paperwork commit carried it
- **Fails on:** HEAD, which leaves the deletion unstaged at the root, so the next commit's neutrality lane refuses
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_self_check_paths.py::LaneLandSelfCheckPathsTests::test_a_removed_mutant_list_is_not_left_deleted_at_the_root
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane land`, and `sprint.py drive step`, which lands through it

### AC2: a written self-check record is committed or named, and nothing else is

- **Given** a lane whose land records a self-check that writes `author-mutants/<ID>.json` and appends its row to `author-self-checks.md`
- **When** land returns
- **Then** both files are committed or named exactly as in AC1, and land commits or names no path outside the records its own self-check step wrote
- **Fails on:** a change that commits every modified file under `sdlc-studio/reviews/`, sweeping in another unit's records
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_self_check_paths.py::LaneLandSelfCheckPathsTests::test_a_written_record_is_committed_or_named_and_nothing_else_is
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane land`

## Summary

A land records the builder's self-check at the root. When that record removes a tracked file under `reviews/author-mutants/`, the removal stays unstaged, and the next commit's neutrality lane refuses (CR0760, item 5). The land must commit what its own self-check step wrote, or name it so drive's paperwork commit carries it.

## Scope notes

- Choose between committing in land and naming the paths; naming is cheaper and avoids a second writer on the root index. Say which in the changelog fragment.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0760 and the run-twenty-nine evidence |
