# BG2143: A small fix closes on an approval given before its code changed again, with its criterion never run

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, changelog.d/BG2143.md
> **Origin:** gap (US1048)
> **Severity:** Medium
> **Points:** 2

## Summary

`small_change_standing` asks only whether an independent APPROVE exists. It does not compare the code the reviewer read with the code being closed, and it does not require the unit's criterion or `revert-check` to have been run, though the reference page lists both as part of the path. A fix broken after its approval still moves to Fixed, and `close_owed.py detect` reports nothing owed. Two goal seats reproduced it at the close of RUN-01MAE0K0. The rule for work delivered inside a run was not checked.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py
- `.claude/skills/sdlc-studio/scripts/small_change.py`

## Steps to Reproduce

1. Take a bug down the small-change path to a recorded independent APPROVE.
2. Commit `broken again` to the fixed file.
3. Run `transition.py set --id BG0001 --status Fixed`: it exits 0.
4. Run the bug's criterion: it exits 1. `close_owed.py detect` lists 0 uncovered units.

## Proposed Fix

Refuse the terminal when a file the unit declares changed after the commit its approving verdict was recorded over, naming the file, and require a green recorded run of the unit's executable criteria.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A small fix never closes over code its approving reviewer did not read: a declared file committed, edited, staged or deleted after the approval refuses the move
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCodeTests::test_every_way_a_declared_file_moves_after_approval_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** A declared file changed after the approval makes the move to Fixed exit non-zero and name that file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCodeTests::test_a_file_changed_after_approval_is_named
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A small fix whose executable criterion has no recorded green run is refused at Fixed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCodeTests::test_no_recorded_green_run_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** An approved small fix that is unchanged since its approval and has a green recorded run closes as before, and one already closed stays accounted after later work changes the same file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCodeTests::test_an_unchanged_approved_fix_closes_and_stays_accounted
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
