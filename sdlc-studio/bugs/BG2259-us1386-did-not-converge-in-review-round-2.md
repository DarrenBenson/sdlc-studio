# BG2259: US1386 did not converge in review: round 2 REJECT findings

> **Status:** Superseded
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, changelog.d/BG2259.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** regression (US1386)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T01:45:02Z

## Summary

US1386 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] a landed unit is judged in its lane sibling's repair worktree: `lane_tree` takes `lanes.repair_worktree` as the unit's own whenever its land record names that path, though the worktree was restored for another unit of the same lane and its hand-in names only that one (sprint.py:4776). Run with A and B landed from one worktree, A rejected and `lane brief --repair --units A` restoring it, and A's half-made repair staged there, `lane accept` of B's APPROVE exits 1 with B blocked, where the base ref exits 0 with AC1 passed at the root. With B broken at the root by a later commit, `lane return --units B` says fixed from that worktree, where the base ref says blocked; BLOCKING: [regression] `lane return` run from the unit's own worktree is judged in another lane's: `unit_worktrees` leaves out the checkout it is run in, so `lane_tree` finds no worktree of the unit's own and takes the other one staging its file (sprint.py:4782, lib/lanes.py:1188). A linked worktree has no run state either, so a file two units share counts as the unit's alone. Run in agent-a1, which stages A's failing change and its hand-in, with B's lane staging src/shared.py in agent-b1, it returns US0101 fixed at exit 0 from agent-b1, where the base ref returns blocked; [gap] no test fails when the units in flight are left out of `_shared_affects` (sprint.py:4799)

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/reference-sprint-toolchain.md
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_return.py`
- changelog.d/US1386.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1386 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1386 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1386 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a landed unit is judged in its lane sibling's repair worktree: `lane_tree` takes `lanes.repair_worktree` as the unit's own whenever its land record names that path, though the worktree was restored for another unit of the same lane and its hand-in names only that one (sprint.py:4776). Run with A and B landed from one worktree, A rejected and `lane brief --repair --units A` restoring it, and A's half-made repair staged there, `lane accept` of B's APPROVE exits 1 with B blocked, where the base ref exits 0 with AC1 passed at the root. With B broken at the root by a later commit, `lane return --units B` says fixed from that worktree, where the base ref says blocked
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: BLOCKING: [regression] `lane return` run from the unit's own worktree is judged in another lane's: `unit_worktrees` leaves out the checkout it is run in, so `lane_tree` finds no worktree of the unit's own and takes the other one staging its file (sprint.py:4782, lib/lanes.py:1188). A linked worktree has no run state either, so a file two units share counts as the unit's alone. Run in agent-a1, which stages A's failing change and its hand-in, with B's lane staging src/shared.py in agent-b1, it returns US0101 fixed at exit 0 from agent-b1, where the base ref returns blocked
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] no test fails when the units in flight are left out of `_shared_affects` (sprint.py:4799)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** US1386 AC1 still passes: A staged lane is judged where its work is
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::WorktreeReturnTests::test_a_staged_lane_is_verified_in_its_worktree

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: a unit can be judged in another unit's worktree |
| 2026-12-28 | operations | Superseded by BG2262, which carries the unit's round 3 findings |
