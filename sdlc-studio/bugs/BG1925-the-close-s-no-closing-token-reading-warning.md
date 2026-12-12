# BG1925: The close's "no closing token reading" warning names the Claude transcript variable for every harness whose reading is None

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

Found by the BG1904 review. `sprint.py` prints `run_state.unmeasured_close_warning` whenever `stamp_tokens` returns None. The text tells the operator to set `SDLC_STUDIO_TRANSCRIPTS` to the folder holding the live session transcript, which is right for a Claude session but wrong for a Cursor run (which has no such folder) and also fires when the live transcript simply holds no usage record.

## Steps to Reproduce

1. Close a run on the Cursor harness whose meter returns no reading. 2. The warning tells the operator to set a transcripts variable that has no effect on that harness.

## Proposed Fix

Word the warning by the harness that was asked and by the reason the reading was None (no transcript, no usage record, harness cannot be read), naming the variable only where it applies.

## Acceptance Criteria

- [ ] **AC1** The unmeasured-close warning names `SDLC_STUDIO_TRANSCRIPTS` only for a harness that reads transcripts from a folder
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UnmeasuredCloseWarningTests::test_the_variable_is_named_only_for_a_transcript_harness
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A transcript with no usage record is worded as such, not as a missing transcript
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UnmeasuredCloseWarningTests::test_a_transcript_without_usage_is_worded_as_such
  - **Verified:** yes (2026-12-12)

## Impact

An operator follows advice that cannot fix the problem.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
