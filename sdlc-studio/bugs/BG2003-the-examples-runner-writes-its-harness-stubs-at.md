# BG2003: The examples runner writes its harness stubs at a site the shared-write sweep does not list

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_confinement.py, changelog.d/BG2003.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-14T17:51:41Z

## Summary

Regression from US1444: `command_audit.py` `_scratch_env` writes each harness stub with `write_text` into the run's scratch directory, a site that neither `SHARED_WRITE_ALLOWLIST` nor `NOT_YET_MOVED` names, so `test_confinement.py` SharedFileWriteSweepTests fails on the branch.

## Reach

- `command_audit.py`::`_scratch_env` stub writes
- every `write_text` and `write_bytes` site under scripts/ that the sweep checks

## Steps to Reproduce

python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_confinement.py

## Proposed Fix

List `command_audit.py`::`_scratch_env`::stub in `SHARED_WRITE_ALLOWLIST` as SCRATCH: the stub lives in the run's temporary directory.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every whole-file rewrite site under the skill's scripts is on the allowlist with its kind and reason, or on the not-yet-moved list, so the sweep test passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** The behaviour described is corrected: Regression from US1444: `command_audit.py` `_scratch_env` writes each harness stub with `write_text` into the run's scratch directory, a site that neither...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests
  - **Verified:** yes (2026-12-14)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: python3 -m pytest -q `.claude/skills/sdlc-studio/scripts/tests/test_confinement.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests
  - **Verified:** yes (2026-12-14)
- [ ] **AC4** The proposed fix lands, pinned by a test: List `command_audit.py`::`_scratch_env`::stub in `SHARED_WRITE_ALLOWLIST` as SCRATCH: the stub lives in the run's temporary directory.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
