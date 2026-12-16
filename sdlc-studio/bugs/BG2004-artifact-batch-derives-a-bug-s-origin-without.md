# BG2004: artifact batch derives a bug's origin without the warning the other filers print

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py
> **Origin:** gap (US1441)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:05:40Z

## Summary

artifact.py batch --type bug writes a derived origin for an item that names none but prints no warning, while `file_finding` and artifact new do, and the US1441 changelog fragment says batch warns too.

## Reach

- artifact.py batch, `cmd_batch` per-item warnings

## Steps to Reproduce

Run artifact.py batch --type bug with an item that has no origin and read stderr

## Proposed Fix

Print the derived-origin warning per item in `cmd_batch`, as it does for a derived reach

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every command that writes a bug with a derived origin warns on stderr once the bug is written
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: artifact.py batch --type bug writes a derived origin for an item that names none but prints no warning, while `file_finding` and artifact new do, and the...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run artifact.py batch --type bug with an item that has no origin and read stderr
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Print the derived-origin warning per item in `cmd_batch`, as it does for a derived reach
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
