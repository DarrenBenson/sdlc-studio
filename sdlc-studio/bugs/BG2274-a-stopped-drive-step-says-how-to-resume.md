# BG2274: A stopped drive step says how to resume in prose, and a brief that could not be cut is said to be not written

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2274.md
> **Origin:** gap (US1488)
> **Evidence:** Found in the review of US1488 and US1491, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T18:17:12Z

## Summary

After a warned accept or a refused paperwork commit, `sprint.py drive step` describes how to resume in prose, though the help page says each stop prints the command. When a saved brief cannot be cut again, `lane review` removes it and prints only `NOT WRITTEN (lane land writes it)`; the reason is only in the file `<unit>-qa.none`. And two facts of the fenced briefs are not pinned by a test: the fence round a stopped step's output in drive's decision record, and the brief drive hands out where the batch spells the unit's id another way.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Refuse a paperwork commit under `drive step` and read the stop. Make the review brief's cut fail with an old brief saved, then run `lane review`.

## Proposed Fix

Print the resume command on a line of the tool's own, with the paths to choose named inside the fence. Name the failed cut and its reason in `lane review`. Add the two tests.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each drive stop prints a command that resumes, and a brief that could not be cut is named with its reason
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::StopTests::test_every_stop_prints_a_command_that_resumes
- [ ] **AC2** The fence round a stopped step's output in drive's record, and the brief drive hands out where the batch spells the unit's id another way, each fail a test when undone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::NothingKeptTests::test_drive_hands_out_the_brief_however_the_id_is_spelled

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
