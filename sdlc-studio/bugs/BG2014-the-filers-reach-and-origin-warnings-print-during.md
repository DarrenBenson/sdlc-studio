# BG2014: The filers' reach and origin warnings print during passing tests

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py, changelog.d/BG2014.md
> **Origin:** regression (US1446)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9W4HV - raised during the run, 2026-12-15T06:35:35Z

## Summary

The filers' derived reach, invariant and origin warnings reach stderr in passing tests: a full-suite run under the noise plugin printed 131 diagnostic lines against the recorded 104 (`test_file_finding` 15 against 1, `test_artifact` 10 against 0, `test_bug_reach` 3 and `test_finding_origin` 1 with no entry), so the pre-push noise gate and CI's shard judge fail closed. Found by the release review's test leg.

## Reach

- every test that calls a bug filer without reach, invariant or origin
- tools/test-noise-baseline.json (read, not raised)

## Steps to Reproduce

Run the four test files under the noise plugin and compare with tools/test-noise-baseline.json

## Proposed Fix

Capture stderr in each test that provokes a warning and assert the warning, without raising the noise budget

## Acceptance Criteria

- [ ] **AC1 (invariant)** No passing test prints a filer warning: every warning a test provokes is captured and asserted
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The behaviour described is corrected: The filers' derived reach, invariant and origin warnings reach stderr in passing tests: a full-suite run under the noise plugin printed 131 diagnostic lines...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run the four test files under the noise plugin and compare with tools/test-noise-baseline.json
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests
  - **Verified:** yes (2026-12-15)
- [ ] **AC4** The proposed fix lands, pinned by a test: Capture stderr in each test that provokes a warning and assert the warning, without raising the noise budget
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests
  - **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
