# BG2195: The first brief in a new checkout waits about 13 seconds for the history search

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py
> **Origin:** regression (BG2142)
> **Evidence:** timed on this repository while repairing BG2142, 2026-12-23; `lib/outside_text.py`:93
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T16:14:15Z

## Summary

Whether a project's history holds outside text is searched for once and kept under `.local/`, by commit. A new worktree has no such answer, so the first command there that prints project text searches the whole history again. On this repository that takes about 13 seconds. The answer is right, and later calls are quick.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/outside_text.py`

## Steps to Reproduce

1. Add a worktree of this repository.
2. Time the first `critic.py brief` in it, then a second one.

## Proposed Fix

Let a linked worktree start from the answer the main checkout keeps, when that answer's commit is an ancestor of its own.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A linked worktree does not search again the commits the main checkout has already searched, and gives the same answer
  - **Verify:** manual - retired by US1491: the history search and its kept answers were removed, and every brief of every project fences its text (US1488)
  - **Verified:** manual (2026-12-28) - retired, superseded by US1491
- [ ] **AC2 (invariant)** An answer that another search gave, or whose commit is no ancestor of the worktree's own, is not taken
  - **Verify:** manual - retired by US1491: the history search and its kept answers were removed, and every brief of every project fences its text (US1488)
  - **Verified:** manual (2026-12-28) - retired, superseded by US1491

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests; AC2 and AC3, which repeated the summary and the fix, replaced by one about which answers are taken. An answer kept before this change says nothing of its search, so each checkout searches its history once more |
