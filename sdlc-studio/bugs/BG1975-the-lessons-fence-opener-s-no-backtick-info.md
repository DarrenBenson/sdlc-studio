# BG1975: The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:58:26Z

## Summary

`lessons._FENCE_OPEN_RE` (.claude/skills/sdlc-studio/scripts/lessons.py ~253) reads a backtick fence's info string as `([^`\n]*)`, so a line such as ```` ```a`b ```` opens no fence, as CommonMark requires. No test holds that exclusion: widening the group to `(.*)` survives the whole lessons test set (287 passed on current main, BG1960 QA review). Under the mutant, `_code_spans("Text:\n```a`b\n\n{{ x.y }}\n```\nend")` returns a fence holding the placeholder, where the shipped code returns no span, so a bare placeholder below such a line would be read as quoted template syntax rather than as unfilled. BG1950 and BG1962 pinned the closer and the body; this is the opener's info group, which neither names.

## Steps to Reproduce

1. In .claude/skills/sdlc-studio/scripts/lessons.py change `_FENCE_OPEN_RE`'s info group, the character class that excludes a backtick and a newline, to `(.*)`.
2. Run every .claude/skills/sdlc-studio/scripts/tests/test_lessons*.py and test_lean_lesson*.py module.
3. All pass: the mutant survives.

## Proposed Fix

Add a case to `test_lessons_placeholders.py` whose body has a backtick in a would-be opener's info string followed by a bare placeholder, asserting the add is refused with the bare-placeholder message and `_lint` reports it, so the info-group exclusion is held.

## Acceptance Criteria

- [ ] **AC1** Given a lesson body whose line of three backticks carries a backtick in its info string and a bare placeholder below it, when `lessons add` and the placeholder lint read it, then no fence is opened, the add is refused naming the bare placeholder, and widening `_FENCE_OPEN_RE`'s info group to `(.*)` fails the test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_a_backtick_in_the_info_string_opens_no_fence
  - **Verified:** yes (2026-12-16)

## Impact

A later edit to the opener regex can silently start treating inline-span lines as fences, so a bare placeholder slips into a shipped lesson as if quoted. Low: test gap, no current misbehaviour.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
