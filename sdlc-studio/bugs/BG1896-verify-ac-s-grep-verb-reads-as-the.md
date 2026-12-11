# BG1896: `verify_ac`'s grep verb reads -- as the pattern and an unknown flag such as -n as the pattern, so a criterion can pass by matching the flag text

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py, sdlc-studio/stories/US0536-the-guidance-states-the-fragment-path-as-the.md, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1024 review round 2 (RUN-01M9G9F2), pre-existing
> **Distinct-from:** BG1024

## Summary

`verify_ac.py` `_grep_operands` (~1027) consumes only `-E`, `-q`, `-r`, `-R`, `-i` and `-e`. `--` is not read as the end of flags, so `grep -- -x file` searches for `--`, and an unknown flag becomes the pattern: US0536 AC1's `grep -n 'fragment' .claude/skills/sdlc-studio/reference-doctrine.md` searches for the literal text `-n`, treats `fragment` as a missing path, and passes because the doctrine contains `-n`.

## Steps to Reproduce

1. Run `verify_ac.py` on US0536.
2. Change `fragment` in its Verify line to a word absent from the file: AC1 still passes.

## Proposed Fix

Read `--` as the end of flags; refuse a dash token the verb does not know (or accept `-n` as a no-op) rather than taking it as the pattern; re-check US0536 AC1 against what it means to prove.

## Acceptance Criteria

- [ ] **AC1** Given grep -- -x file, when the verb runs, then -x is the pattern
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepEndOfFlagsTests::test_double_dash_ends_the_flags
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given grep -n PATTERN file where PATTERN is absent from the file, then the criterion fails rather than matching -n
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepEndOfFlagsTests::test_an_unknown_flag_is_never_the_pattern
  - **Verified:** yes (2026-12-11)

## Impact

A Verify line can stay green while checking nothing, which is the failure the executable AC gate exists to stop.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
