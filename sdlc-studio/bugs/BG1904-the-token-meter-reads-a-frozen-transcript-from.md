# BG1904: The token meter reads a frozen transcript from the repository's own project folder when the run is driven from a session started elsewhere, so every run's spend reads zero with no warning

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, changelog.d/
> **Severity:** High
> **Points:** 5
> **Evidence:** this repository's run-state and run-archive, 2026-12-11: RUN-01M9BZ3M, RUN-01M9CSD6, RUN-01M9FYJY, RUN-01M9G9F2 and RUN-01M9J4FZ hold 120 stamps all reading 16,477,788 from a transcript last written 2026-12-08T12:33; `sprint cost --anatomy --transcripts <the live session's folder>` reads 19,110,481 priced tokens for RUN-01M9J4FZ where the default reads 0
> **Distinct-from:** BG1605 (warns only when the project folder is absent; here it exists and holds a stale session)

## Summary

`run_state._harness_transcript_dir` resolves the session transcript from the project folder named after the run's repository root, and `_newest_transcript` takes that folder's newest file. When the orchestrating session was started in another repository's folder, its transcript is filed under that other folder. If the repository's own folder still holds an older session's transcript, the meter reads that frozen file: every stamp carries the same token count, the run's spend reads zero, and BG1605's warning (which fires only when the folder is absent) never fires. Five runs (RUN-01M9BZ3M, RUN-01M9CSD6, RUN-01M9FYJY, RUN-01M9G9F2, RUN-01M9J4FZ) carry stamps all reading 16,477,788 tokens from a transcript last written on 2026-12-08, while the live session's transcript under the other folder grew by 19.1M priced tokens in RUN-01M9J4FZ alone. `sprint cost` and `cost_anatomy` share the same resolution and read the same frozen file.

## Steps to Reproduce

1. Leave a finished session's transcript in the repository's own project folder.
2. Start a new session in a different repository's folder and run `sprint plan --write --root <this repository>`, deliver units, and `sprint close`.
3. Every `session_token_stamps` entry names the old transcript with one unchanging count; the report's spend is zero and no warning is printed.

## Proposed Fix

Resolve the CURRENT session's transcript, not the newest file in the repository's folder: a transcript whose last write is older than the run's open stamp (or than the stamp being taken, by a stated margin) is not the running session. Search the store for the live transcript (for example one modified since the run opened that records work in this repository's root), and when none can be identified, record the stamp as unmeasured and warn naming `SDLC_STUDIO_TRANSCRIPTS`, never a flat reading presented as zero spend. When a run's baseline and closing stamps name different sources, price the run from the closing source's records inside the run's window rather than subtracting counts from two different files.

## Acceptance Criteria

- [ ] **AC1** Given the repository's own project folder holds only a transcript last written before the run opened, and another folder in the store holds a transcript written since the run opened that records work under this repository's root, when a stamp is taken, then its source is the live transcript and its count grows as that transcript grows. Fails on: a stamp naming the frozen transcript
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_a_frozen_own_folder_transcript_yields_to_the_live_one
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given no live transcript can be identified (the only candidate was last written before the run opened and `SDLC_STUDIO_TRANSCRIPTS` is unset), when a stamp is taken and the run is planned or closed, then the stamp is recorded as unmeasured, the command prints a warning naming `SDLC_STUDIO_TRANSCRIPTS`, and the report's cost reads NOT MEASURED rather than zero. Fails on: a flat count from the frozen file, or a zero spend
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_no_live_transcript_is_unmeasured_and_warns
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given a run whose baseline stamp names one transcript and whose closing stamp names another, when the run's spend is computed, then it is priced from the closing transcript's records inside the run's window, not by subtracting counts taken from two files. Fails on: a negative, zero or cross-file difference
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_a_cross_source_run_is_priced_from_its_window
  - **Verified:** yes (2026-12-11)
- [ ] **AC4** Given the same frozen and live transcripts as the first criterion, when `sprint cost --anatomy` runs with no --transcripts, then it reads the live session. Fails on: reading the frozen session
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_cost_anatomy_reads_the_live_session
  - **Verified:** yes (2026-12-11)

## Impact

Every run's cost and the appetite stop silently read zero, so a run can overspend its accepted appetite with no signal and every report states no spend.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Created via `new` (deterministic) |
