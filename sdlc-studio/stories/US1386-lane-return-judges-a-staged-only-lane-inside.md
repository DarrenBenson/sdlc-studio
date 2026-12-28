# US1386: lane return judges a staged-only lane inside its worktree, so the lane's new tests are present

> **Status:** Superseded
> **Superseded-by:** BG2262
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, changelog.d/US1386.md
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** lane return judges a staged-only lane inside its worktree, so the lane's new tests are present
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A staged lane is judged where its work is

- **Given** a lane whose new tests are staged in its worktree and absent from the main checkout
- **When** `lane return --units <id>` is run before the landing, and again after it
- **Then** the first runs the criteria in the worktree and the second at the root, and each says where it ran. Fails on: a new test reported missing before the landing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::WorktreeReturnTests::test_a_staged_lane_is_verified_in_its_worktree

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
| 2026-12-28 | Claude (v6.9 run 3) | Superseded by BG2262, which carries the round 3 findings and settles them with a simpler design |
