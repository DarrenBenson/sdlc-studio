# BG1933: The stale-transcript time in `run_state.resolve_session` is pinned by no test, and `telemetry.py` re-declares the UTC stamp pattern

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/telemetry.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1907 review. `lib/run_state.py` formats the last-written time of a frozen transcript with `sdlc_md._ISO_Z` (the "last written" clause of the no-live-transcript reason), and no test asserts that text. `telemetry.py` line 135 still declares its own `_ISO_Z` with the same format string, a second copy of the shared constant that the one-stamp-reader check (which looks for a hand-rolled parse pattern) does not flag.

## Steps to Reproduce

1. Change the format in `run_state.py`: no test fails. 2. Read `telemetry.py` line 135.

## Proposed Fix

Pin the stale time text with a frozen-transcript fixture and make `telemetry.py` use `sdlc_md._ISO_Z` (or state why it keeps its own), extending the one-stamp check to catch a re-declared constant.

## Acceptance Criteria

- [ ] **AC1** The no-live-transcript reason's last-written time is asserted in a test against a frozen file
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::StaleTranscriptReasonTests::test_the_reason_names_the_last_written_time
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** `telemetry.py` uses `sdlc_md._ISO_Z`, and the one-stamp check fails on a re-declared constant
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py::OneStampReaderTests::test_no_module_redeclares_the_stamp_constant
  - **Verified:** yes (2026-12-12)

## Impact

The reason an operator reads when the meter finds nothing can change shape unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
