# BG2145: An unrelated production commit after a small fix starts pushes the fix off the short path

> **Status:** Fixed
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py, changelog.d/BG2145.md
> **Origin:** gap (US1047)
> **Severity:** Low
> **Points:** 1

## Summary

`small_change._since_base` reads every commit since the fix's base, whoever made it. On a shared trunk another unit's commit to a production file makes `small_change.py check` report that the fix no longer qualifies and send it to `sprint plan`. It refuses rather than passes, so nothing unreviewed closes, but the path is short only while nothing else lands.

## Reach

- `.claude/skills/sdlc-studio/scripts/small_change.py`

## Steps to Reproduce

1. Run `small_change.py start` for BG0001 and commit its fix to `src/a.py`.
2. Commit an unrelated change to `src/other.py` under another unit's id.
3. `small_change.py check` says the fix no longer qualifies because `src/other.py` changed since the base.

## Proposed Fix

Leave out a commit whose subject names only other units, and keep counting a commit that names this unit or no unit.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A commit that names no unit still counts against the small fix, as do uncommitted and untracked files
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::OtherUnitsCommitTests::test_unattributed_and_uncommitted_changes_still_count
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** A production commit naming only another unit leaves the small fix qualified
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::OtherUnitsCommitTests::test_another_units_commit_leaves_the_fix_qualified
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A production commit naming no unit, or this unit, still disqualifies it when it leaves the declared files, and so does a file both this unit and another touched
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::OtherUnitsCommitTests::test_a_commit_naming_this_unit_or_none_disqualifies
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
