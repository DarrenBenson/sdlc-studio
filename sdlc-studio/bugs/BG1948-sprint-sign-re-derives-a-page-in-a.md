# BG1948: sprint sign re-derives a page in a scratch worktree of the close commit that has no sdlc-studio/.local, so a goal reviewed only in .local reads unreviewed and a stale waiver refuses the seal

> **Status:** Fixed
> **Created:** 2026-12-12
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py, changelog.d/
> **Severity:** High
> **Points:** 2

## Summary

When HEAD has moved past the commit that filed a run's close, sprint sign re-derives the filed page from a detached scratch worktree of that commit (`_tree_of` in sprint.py). A worktree has no untracked or ignored files, so sdlc-studio/.local/goal-review.json is absent there. `_ck_goal_seat_review` then reads no seat review, the goal-seat-reviewed checklist row is no longer RAN, and the standing waiver D0533 for rule:sprint-checklist:goal-seat-reviewed attaches to it, so the Waivers in force figures move and sign refuses RPT0057 as no longer matching (`waivers_count` filed 0, now 1). The close itself read .local and filed the page correctly. Found signing Run B after BG1947 and BG1900's review correction were committed on top of its close.

## Steps to Reproduce

Close a run whose goal review lives in sdlc-studio/.local/goal-review.json, commit the close, commit anything else on top, then run sprint.py sign: it refuses with waiver_id[0] filed None, now 'D0533'.

## Proposed Fix

Give the scratch tree the root's sdlc-studio/.local machine state the close read (copied, read-only, excluding lane worktrees), so the re-derivation reads the same inputs the close did.

## Acceptance Criteria

- [ ] **AC1** sign re-derives a page from the close commit with the same sdlc-studio/.local inputs the close read, so a goal reviewed only in .local still reads reviewed and the page matches
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py::SignRederiveLocalStateTests::test_ac1_the_scratch_tree_reads_the_local_state_the_close_read
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** the scratch tree's .local is a copy: nothing in the root's .local is changed or removed by sign
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py::SignRederiveLocalStateTests::test_ac2_the_scratch_copy_leaves_the_root_local_untouched
  - **Verified:** yes (2026-12-12)

## Impact

A run cannot be signed once any commit lands after its close, which is the normal case when a fix is pushed between close and sign.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-12 | Darren Benson | Created via `new` (deterministic) |
