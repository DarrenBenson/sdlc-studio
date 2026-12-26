# BG2230: `sprint drive --harness` starts builders without reading the host's load

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py, changelog.d/BG2230.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md
> **Origin:** gap (US1403)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Escaped-via:** US1403
> **Evidence:** read from the code at tag v6.8.0, 2026-12-25, after the release
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:11:28Z

## Summary

The 6.8.0 notes say "The drive reads the host's load", and that it warns or waits "before it starts another builder". Only `sprint drive step` does. `_load_lines` in `lib/drive.py` has one caller, `_next_prompt`, which `drive step` alone reaches. `walk`, the code of `sprint drive --harness <cli>`, starts each builder with no look at the load, so `sprint.drive_load_mode: wait` holds nothing back there. Read from the code, not run. The changelog and `reference-config.md` name `drive step` and are right.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py

## Steps to Reproduce

1. Run `grep -n '_load_lines\|_next_prompt(\|load_probe' .claude/skills/sdlc-studio/scripts/lib/drive.py`.
2. No call is on the path of `walk`.

## Proposed Fix

Read the load in `walk` before each builder start, through the same probe and settings, and name both commands in the pages.

## Root Cause

US1403 put the load check on `drive step`, and its criteria and tests named that command alone. The other ways `sprint drive` starts a builder were not listed, so nobody asked whether each one reads the load. A criterion written over every builder start, as this bug's is, would have caught it: its first repair missed one too, and the review found that by listing them.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every way `sprint drive` starts a builder reads the host's load first: over the threshold, `drive --harness` warns under `warn`, holds the start under `wait`, and reads nothing under `off`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::HeadlessDriveLoadTests::test_the_headless_drive_reads_the_load_before_each_builder
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** The configuration page names both commands that read the load
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py::HeadlessDriveLoadTests::test_the_pages_name_both_commands
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
