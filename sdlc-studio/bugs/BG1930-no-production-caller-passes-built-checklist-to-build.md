# BG1930: No production caller passes `built_checklist=` to `build_report`, so every build and close pays a second live checklist pass

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1887 builder and review. BG1887 lets `sprint_report.build_report` take a checklist the caller already built, but neither `sprint_report.cmd_build` nor the close in `sprint.py` (the `build_report` call that passes `window_end` and `findings_end`) passes one, so each still makes the live pass the change was meant to remove. `changelog.d/BG1887.md` says so. (The test named `test_a_derivation_with_no_built_checklist_still_makes_the_one_live_pass` does count one pass without a `rep`; that part reads correctly.)

## Steps to Reproduce

1. Patch `sprint_report.checklist` to count calls. 2. Run `sprint_report build` or a close: the checklist is built twice.

## Proposed Fix

Build the checklist once in `cmd_build` and the close and pass it as `built_checklist=`, and add a call-count test at each caller.

## Acceptance Criteria

- [ ] **AC1** `cmd_build` and the close pass `built_checklist=` to `build_report`, so each makes one checklist pass
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_cmd_build_makes_one_checklist_pass
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** The BG1887 changelog fragment states what the callers now do
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_the_bg1887_fragment_states_what_the_callers_do
  - **Verified:** yes (2026-12-16)

## Impact

Each close does redundant work and the changelog states the change as half done.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio | AC2 re-verified under the Verify line BG1961 rewrote on 2026-12-14 (BG1977): `verify_ac.py run --id BG1930` passed both criteria, so the stamp postdates the line |
