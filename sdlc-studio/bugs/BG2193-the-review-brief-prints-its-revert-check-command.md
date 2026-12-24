# BG2193: The review brief prints its revert-check command with a path most projects do not have

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_start.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_runbook.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (US1049)
> **Evidence:** found while running BG2142's second repair as a reviewer in a trial project, 2026-12-23; critic.py:6641
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T16:14:09Z

## Summary

The review brief's line 'See the criteria fail without the change' names `python3 scripts/verify_ac.py revert-check`. That path exists only when the reader stands in the skill's own folder. A reviewer in a project that installed the skill runs it from the project's top and gets 'No such file or directory'. The brief's own command for running the criteria already gives the whole path. `small_change.py start` prints its next commands in the same short form.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/small_change.py`

## Steps to Reproduce

1. In a project that has the skill installed, print a review brief for a unit with a base: `critic.py brief --unit <id>`.
2. Run its revert-check command from the project's top: Python cannot open the file.

## Proposed Fix

Print the command with the path the brief's own criteria command uses.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every command that `small_change.py start` prints names a script that opens from the project's top, and no brief, refused small-change close or plan prints the short `scripts/` form
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_start.py::SmallChangeStartTests::test_start_moves_the_unit_and_records_its_base
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The brief's revert-check line gives the same path as its command for running the criteria
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Criteria written against the fix; Affects extended to what it touches |
| 2026-12-24 | Claude (v6.8 run 5) | Test only: the third rehearsal's suite refused the test's hand-copied list of four scripts, so it now reads every shipped script |
