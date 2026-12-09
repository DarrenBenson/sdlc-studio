# BG1864: lessons propose --accept --dry-run prints the v3 placeholder id but drops the minted-at-write note in text mode

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_propose_dry_run_note.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Evidence:** QA review of BG1859 (RUN-01M9CSD6), advisory [gap]
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T09:35:51Z

## Summary

Since BG1859, `file_finding`'s v3 dry-run returns a placeholder id and a note. lessons propose --accept --dry-run passes the JSON through whole, but its text line prints only the placeholder id, so the operator sees BG-<minted-at-write> with no word on what it means.

## Steps to Reproduce

On a v3 project run lessons propose --accept --id <lesson> --dry-run: the line names BG-<minted-at-write> and no note follows.

## Proposed Fix

Print the result's note on the line after the would-file line when there is one.

## Acceptance Criteria

- [ ] **AC1** lessons propose --accept --dry-run in text mode prints the note `file_finding` returns
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_propose_dry_run_note.py
  - **Verified:** yes (2026-12-09)

## Impact

An operator reads a placeholder as an id.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
