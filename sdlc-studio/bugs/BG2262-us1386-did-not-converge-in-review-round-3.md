# BG2262: US1386 did not converge in review: round 3 REJECT findings

> **Status:** Open
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, changelog.d/BG2262.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** regression (US1386)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T08:24:54Z

## Summary

US1386 was rejected at round 3, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. Raised to Medium the same day, so that the tag waits for it. The findings still open: BLOCKING: [regression] a landed unit is judged in a worktree left over from an earlier build of it, not at the root: `lane_tree` takes any worktree whose name or hand-in names the unit and that stages something, and never asks whether the unit has since landed from another one (sprint.py:4780, sprint.py:4785). AC1 says the return after the landing runs at the root. Executed with agent-a1 staging a half-made change and a hand-in for the unit, and agent-a2 building it afresh and landing it: `lane return` says blocked at exit 1 from agent-a1, and `lane accept` of the APPROVE moves the unit to Done and then exits 1 saying AC1 went red after the move, where 57f5dec81 says fixed at exit 0. The same happens with a left-over `lane run` worktree. The other way round, with the leftover holding the new file and a later commit removing it at the root, `lane return` says fixed at exit 0 where 57f5dec81 says blocked. It is live in this repository: asked read-only, `lane_tree` sends BG2211, Fixed and landed from lane-v69gate3 and lane-v69last, to .claude/worktrees/lane-r5sep. A repair built in a fresh worktree must still be found, so the test is whether the worktree holds the landed commit or predates it

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/reference-sprint-toolchain.md
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_return.py`
- changelog.d/US1386.md

## Steps to Reproduce

1. Read the round 3 REJECT of US1386 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1386 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 3 REJECT of US1386 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 3 REJECT finding no longer holds: BLOCKING: [regression] a landed unit is judged in a worktree left over from an earlier build of it, not at the root: `lane_tree` takes any worktree whose name or hand-in names the unit and that stages something, and never asks whether the unit has since landed from another one (sprint.py:4780, sprint.py:4785). AC1 says the return after the landing runs at the root. Executed with agent-a1 staging a half-made change and a hand-in for the unit, and agent-a2 building it afresh and landing it: `lane return` says blocked at exit 1 from agent-a1, and `lane accept` of the APPROVE moves the unit to Done and then exits 1 saying AC1 went red after the move, where 57f5dec81 says fixed at exit 0. The same happens with a left-over `lane run` worktree. The other way round, with the leftover holding the new file and a later commit removing it at the root, `lane return` says fixed at exit 0 where 57f5dec81 says blocked. It is live in this repository: asked read-only, `lane_tree` sends BG2211, Fixed and landed from lane-v69gate3 and lane-v69last, to .claude/worktrees/lane-r5sep. A repair built in a fresh worktree must still be found, so the test is whether the worktree holds the landed commit or predates it
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** US1386 AC1 still passes: A staged lane is judged where its work is
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::WorktreeReturnTests::test_a_staged_lane_is_verified_in_its_worktree

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: a unit can be judged in a left-over worktree. The unit's code was taken out of the tree at this run's close, so the fault cannot happen until it is built again; its last build is in commit 664458eaf |
