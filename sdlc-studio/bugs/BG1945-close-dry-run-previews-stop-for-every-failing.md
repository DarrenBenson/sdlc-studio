# BG1945: close --dry-run previews STOP for every failing chain step the real close carries to the report

> **Status:** Fixed
> **Parent:** CR0786
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py, .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_uncut.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/help/sprint.md, sdlc-studio/stories/US0555-sprint-close-dry-run-reports-every-unmet-prerequisite.md, changelog.d/BG1945.md
> **Severity:** Low
> **Points:** 2

## Summary

Found by the BG1851 product review. `cmd_close` carries every failing chain step to the report and exits 0, but `close_dry_run` marks every failing step other than reconcile and validate as a refusal. With the retro-validate step failing, `sprint close` prints that the issue was carried to the report while `close --dry-run` exits 1 with STOP retro-validate. A failing gate lane is likewise carried by the close but previewed as STOP. BG1827 and BG1851 fixed this one row at a time. The test `test_other_failing_steps_still_preview_as_refusals` pins the divergence as intended, and the sprint.py comment that the close's gate step runs with the close's paperwork in the working tree holds only when a pre-gate step writes a tracked file.

## Steps to Reproduce

On the lean close fixture, make the retro fail validation, then run `sprint.py close --dry-run` and `sprint.py close`: the dry run exits 1 with STOP retro-validate, the close exits 0 and carries it.

## Proposed Fix

Have `close_dry_run` classify each failing step by the same carry rule `cmd_close` uses, so a step the close carries previews as carried. Rewrite the test docstring and the sprint.py comment to match.

## Acceptance Criteria

- [ ] **AC1** every chain step the real close carries to the report previews as carried, not as a STOP, in close --dry-run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CarriedStepParityTests::test_every_carried_step_previews_as_carried
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** the test and comment that described the divergence as intended are corrected
  - **Verify:** manual the sprint.py comment above the pre-flight validate scope and the test docstring no longer describe a STOP the close does not make
- [ ] **AC3** per D0734 (the CR0786 ruling), US0555's criteria, the test_sprint.py close dry-run tests and help/sprint.md say a step the close carries previews as carried with exit 0, and STOP only for a pre-flight row the close stops on before its chain runs
  - **Verify:** manual US0555 carries a revision row naming D0734 and no criterion, test or help sentence calls a carried step a STOP

## Impact

A maintainer previewing a close is told it will stop when it will not, so the preview cannot be trusted for any carried step.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-13 | orchestrator | Carried out of the sweep run unfixed on the operator's ruling D0715; the preview-versus-close behaviour is decided as CR0786, and this bug closes against that decision |
| 2026-12-14 | Darren Benson | Severity re-rated Medium to Low under D0722: dry-run preview only, fails safe by over-warning; CR0786 stays open |
| 2026-12-16 | orchestrator | CR0786 ruled as D0734 (dry run mirrors the close); Affects widened to test_sprint.py, help/sprint.md and US0555, AC3 added for the criteria revision |
| 2026-12-16 | orchestrator | Affects widened to test_close_dry_run_uncut.py, whose two exit-code pins the builder re-ruled to D0734 |
