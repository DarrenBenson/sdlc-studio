# BG2025: The shipped-examples extractor never runs a console fence and has unpinned prefix branches and an undocumented placeholder

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/command_audit.py, .claude/skills/sdlc-studio/help/audit.md, .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py, changelog.d/BG2025.md, .claude/skills/sdlc-studio/scripts/tests/test_command_audit.py
> **Origin:** gap (US1444)
> **Evidence:** RV0032 PERSONA-5 (US1444 [gap]s; the cost gap is BG2007 and the census-list gap is in the selection finding)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:14Z

## Summary

US1444's final APPROVE left three [gap]s unfiled. A console fence whose lines start with a $ prompt is never extracted because tokens[0] must be python3 (`command_audit.py` around 1241), so console in `SHELL_LANGS` (1154) does not work as written, and narrowing `SHELL_LANGS` to bash survives the module. Two `_SKILL_PREFIX_RE` branches (the `CLAUDE_SKILL_DIR` default form and the .claude/skills/sdlc-studio/ form, around 1160) are pinned by no test. The literal ... is passed through, though the AC names it as a substituted placeholder and neither the docstring nor help/audit.md says so.

## Reach

- `.claude/skills/sdlc-studio/scripts/command_audit.py` `extract_examples`
- `.claude/skills/sdlc-studio/scripts/command_audit.py` `SHELL_LANGS` and `_SKILL_PREFIX_RE`
- .claude/skills/sdlc-studio/help/audit.md examples section

## Steps to Reproduce

1. Read critic-verdicts.md US1444 final APPROVE (row around 3023).
2. Mutate SHELL_LANGS to bash alone and run test_command_examples.py and test_command_audit.py: green.
3. Add a console fence with a $-prompted skill command to a scratch help page: command_audit.py examples does not list it.

## Proposed Fix

Strip a leading $ prompt before the python3 check (or drop console from `SHELL_LANGS`), pin each prefix branch and the console case with a test, and document how ... is handled in the docstring and help/audit.md.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every fence language and script prefix `command_audit.py` examples declares is extracted, run and pinned by a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_a_console_fence_example_is_extracted .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_each_skill_prefix_branch_is_pinned
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** A console fence with a $-prompted skill command is extracted and run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_a_console_fence_example_is_extracted
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Each `_SKILL_PREFIX_RE` branch is pinned so that removing it fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_each_skill_prefix_branch_is_pinned
  - **Verified:** yes (2026-12-16)

## Impact

A shipped example in a console fence is never checked, and two prefix forms can regress unnoticed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
