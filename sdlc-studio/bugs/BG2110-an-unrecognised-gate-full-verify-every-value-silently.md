# BG2110: An unrecognised `gate.full_verify_every` value silently disables the scheduled full release verify

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2110.md
> **Origin:** gap (US1469)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-21T03:10:01Z

## Summary

US1469's product review found that `verify_full_due` in gate.py returns None for an unparseable value or n<1, so a typo such as `fortnightly`, `monthly` or `0` reads as never: no full run is ever scheduled and neither the report nor reference-config.md warns. A user who mistypes the setting believes the weekly full verify runs when it does not.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

1. Set gate.full_verify_every: fortnightly in .config.yaml.
2. Run a release verify eight days after the last full run.
3. It runs changed-only with no warning.

## Proposed Fix

Treat an unrecognised value as a warning in the report and fall back to the default schedule (or a full run), never to never.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A misconfigured full-verify schedule never silently disables the full run.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ReleaseModeReportTests::test_an_unrecognised_schedule_is_named_and_falls_back_to_weekly
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** AC2: With `gate.full_verify_every` set to an unrecognised value the release verify report names the bad value and the run falls back to the default schedule.
  - **Verify:** manual set gate.full_verify_every to fortnightly in a fixture and read the release verify report

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
