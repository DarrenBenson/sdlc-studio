# BG1852: sprint sign prints the dashless key, not the file's id, on a schema v3 project

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py, changelog.d/BG1852.md
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:07:59Z

## Summary

The five-leg review's smoke sign on a v3 project printed `sign: US01M9C8PM -> Done` and a `Refs: US01M9C8PM` trailer, while the file is US-01M9C8PM. `_batch_story_units` returns `norm_id` keys (sprint.py:7961). BG1830 fixed the spelling in the report's unit rows only.

## Steps to Reproduce

1. In a schema v3 project plan, close and sign a run with one story.
2. The sign's progress line and Refs trailer name the dashless key.

## Proposed Fix

Print `sdlc_md.display_id(root`, unit) in the sign's messages and its Refs trailer.

## Acceptance Criteria

- [ ] **AC1** On a schema v3 project, `sprint sign` names each unit by its file's id (`sdlc_md.display_id`, for example `US-01M9C8PM`), never the dashless key, in its `sign: <id> -> <terminal>` progress line, its carried and stopped lines, and its `Refs:` trailer
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py::SignNamesV3FileIdsTests::test_v3_sign_lines_and_refs_trailer_name_the_file_id
  - **Verified:** yes (2026-12-11)

## Impact

A reader cannot grep the trailer's id against the file name on a v3 project.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
