# BG1929: The grep verb's documented flag contract is stale, a dash token after `-e` is read as a path, and dropping the break after `--` survives

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1896 review. `reference-verify.md` says any dash token other than the listed flags stays the pattern, but `_grep_operands` now refuses a dash token with two or more operands after it unless it follows `--` or `-e`, and the doc does not mention `--` or the refusal. After `-e <pattern>` the loop goes on, so a dash token such as `-x` falls through to `rest` and is taken as a path. A mutant that drops the `break` after `--` survives when a known flag follows `--`.

## Steps to Reproduce

1. `grep -e foo -x path` as a Verify line: `-x` is searched as a path. 2. Remove the `break` after `--`: no test fails.

## Proposed Fix

Refuse (or read) a dash token after `-e` explicitly, document `--`, `-e` and the refusal in `reference-verify.md`, and pin the `--` break with a known flag after it.

## Acceptance Criteria

- [ ] **AC1** A dash token after `-e <pattern>` is refused or read as a flag by a stated rule
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::DashTokenTests::test_a_dash_token_after_e_is_not_a_path
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A known flag after `--` is taken as a path, pinned by a test that fails without the break
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::DashTokenTests::test_a_known_flag_after_double_dash_is_a_path
  - **Verified:** yes (2026-12-12)
- [ ] **AC3** `reference-verify.md` describes `--`, `-e` and the refusal
  - **Verify:** manual read the grep verb paragraph in reference-verify.md and confirm it matches `_grep_operands`

## Impact

A Verify line can pass on a path that is really a mistyped flag.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
