# BG1696: sprint drive's headless review passes no effort, while the sprint report says the reviewer ran at the plan's stamp

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_review_effort.py, .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py, changelog.d/BG1696.md
> **Evidence:** lib/drive.py:499 calls lanes.headless_command with no effort; sdlc-studio/reviews/verdicts/BG1539/c6e75ea15079-490ff16f.txt records it [pre-existing].
> **Created:** 2026-11-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-21T21:16:36Z

## Summary

sprint drive runs each unit's review step headless through `lanes.headless_command(w.harness`, brief, w.model, w.root) (lib/drive.py:499) with no effort argument, so the reviewer runs at the harness default. The sprint report's `effort_reviewer` row still reports the plan's stamped effort as the effort a drive-run reviewer was dispatched at, so a reader is told a reviewer effort that was never applied. Run twenty-one's BG1539 fixed the same gap for the builder only. Confirmed by the qa seat in BG1539's review as already true at the run base.

## Steps to Reproduce

1. Plan a run with an effort stamp (for example high) and run it with sprint drive on a headless harness. 2. Read the headless review command drive runs (no effort flag). 3. Run sprint report: `effort_reviewer` reads the plan's stamp as dispatched.

## Proposed Fix

Pass the stamped effort to `headless_command` in `drive._review` the way lane run now does for the builder (`effort_carried)`, and report a reviewer effort the harness could not carry as not applied, as BG1539 does for the builder.

## Acceptance Criteria

- [ ] **AC1** Given a plan row stamping a reviewer effort and a harness `lanes.effort_carried` gives a flag for (the table patched in the test, since `HEADLESS_EFFORT_FLAGS` is empty today), when `sprint drive` runs the unit's review step, then the headless command carries the stamped reviewer effort, read from the row's `reviewer` key, not its `builder` key. Fails on: the review command built with no effort argument.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_review_effort.py::DriveReviewEffortTests::test_review_command_carries_stamped_reviewer_effort
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a run whose units were reviewed by `sprint drive` on a harness whose command carries no effort flag, under a reviewer stamp other than `inherit`, when `sprint_report.py` composes the page, then `effort_reviewer` states those units as configured and not applied, naming the harness, as `effort_builder` does for a headless lane build. Fails on: `effort_reviewer` reporting the plan's stamp as the effort the reviewer was dispatched at.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py::ReportEffortTests::test_drive_reviewer_without_effort_flag_reported_not_applied
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-21 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
