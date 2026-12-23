# BG2186: A close that fails after its status write keeps an unknown reviewer model and does not warn

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py, changelog.d/BG2186.md
> **Origin:** regression (BG2182)
> **Evidence:** BG2182's round 2 APPROVE (7e13dc06fc62), found by its qa reviewer
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T04:40:49Z

## Summary

`transition.py set --verdict` warns of an unknown reviewer model when the move succeeds or only its carry fails. When it fails after the status write, as on a damaged index file, the verdict row stays with its model `unknown` and nothing says so. The command does exit 1 with the error.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Give a project's story `_index.md` a byte that is not UTF-8.
2. Run `transition.py set --id <story> --status "Won't Implement" --verdict APPROVE --reviewer a --author b`.
3. It exits 1, the verdict row is left reading `unknown`, and no warning is printed.

## Proposed Fix

Warn wherever the row is kept: after the attempt, for each id whose verdict row still stands.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A verdict row left with an unknown model is always warned of by the command that wrote it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_close_that_fails_with_its_row_kept_warns
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `transition.py set --verdict` warns of an unknown reviewer model when the move succeeds or only its carry fails.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_close_that_fails_with_its_row_kept_warns
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Warn wherever the row is kept: after the attempt, for each id whose verdict row still stands.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_close_that_fails_with_its_row_kept_warns
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
