# BG2212: Six messages name a skill script by a path that does not open from the project's top

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_start.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the second qa review of BG2193, sdlc-studio/reviews/verdicts/BG2193/17542320dcc8-a4ce24ec.txt
> **Distinct-from:** BG2193
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T14:47:21Z

## Summary

Some commands advise a next step as `scripts/<name>.py ...`, without `python3` and without the path to the skill. Run as printed from the project's top, it does not open. The places are three messages in `reconcile.py`, two in `lessons.py` and one in `retro.py`. The `reconcile.py detect` advice to run `scripts/archive.py archive` was reproduced; the other five were read. BG2193 corrected the same fault in the four scripts of the small-change path, and its test looks only for `python3 scripts/`, so it does not see these.

## Reach

- .claude/skills/sdlc-studio/scripts/reconcile.py
- .claude/skills/sdlc-studio/scripts/lessons.py
- .claude/skills/sdlc-studio/scripts/retro.py

## Steps to Reproduce

1. In a project with closed units enough for `reconcile.py detect` to advise archiving, run it from the project's top.
2. Copy the command it advises, `scripts/archive.py archive ...`.
3. The shell finds no such file.

## Proposed Fix

Print each through `sdlc_md.script_command`, as BG2193 does, and widen its test to the form without `python3`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No message of a shipped script names a next step by a path short of the script, with `python3` or without
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_start.py::SmallChangeStartTests::test_start_moves_the_unit_and_records_its_base
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** The archive advice of `reconcile.py detect` runs as printed from the project's top
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_start.py::SmallChangeStartTests::test_the_archive_advice_runs_as_printed_from_the_projects_top
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests |
