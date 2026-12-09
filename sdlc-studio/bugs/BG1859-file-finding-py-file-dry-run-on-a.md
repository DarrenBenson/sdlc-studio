# BG1859: `file_finding.py` file --dry-run on a schema v3 project previews a ULID the real filing will not use

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Evidence:** QA review of BG1836 (RUN-01M9CSD6), [pre-existing]
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:23Z

## Summary

The sibling of BG1836: `file_finding.py` file --dry-run on a v3 project prints a real-looking minted id (would file BG-01M9CWSK) that the real run will not reuse.

## Steps to Reproduce

On a schema v3 project run file_finding.py file --dry-run with a minimal fields file: it prints a minted BG- id.

## Proposed Fix

Show the same placeholder and minted-at-write note artifact.py new --dry-run now shows.

## Acceptance Criteria

- [ ] **AC1** `file_finding.py` file --dry-run on a v3 project shows a placeholder id and says ids are minted at write time
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::FileDryRunUlidPreviewTests
  - **Verified:** yes (2026-12-09)

## Impact

An operator quotes an id from the preview that never exists.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
