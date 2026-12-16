# BG1995: A second --force override leaves the first message's tail in the Forced-override field

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py, changelog.d/BG1995.md, .claude/skills/sdlc-studio/scripts/tests/test_transition.py
> **Evidence:** v6.6.2 run, US1439 review
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:15Z

## Summary

`_set_field` (.claude/skills/sdlc-studio/scripts/transition.py:664-671) replaces a field's value with a lazy `.+?` that stops at the next `**Name:**` label (after a space) on the line. The first `Forced-override` message quotes a `**Decision-Override:**` hint, so a second override (reached through `_upsert_field` at transition.py:1357) replaces only the text before that label and keeps the rest: the reviewer saw a field ending with the bold Decision-Override label, then "<reason>" with a stray backtick and "on the story". The 6.6.2 notes point readers at this field.

## Steps to Reproduce

1. In a scratch project, `transition.py set <story> Ready --force` from Blocked (a DoR waiver).
2. Move it to Done, then `transition.py set <story> Ready --force` again.
3. Read the story's `Forced-override` field: the first message's tail follows the second.

## Proposed Fix

Match the whole rest of the line when replacing a blockquote metadata field (stop only at an inline `·` separator), or have the override writer escape or drop the bold label from its message; add a test that two overrides leave only the second message.

## Acceptance Criteria

- [ ] **AC1** Given a story overridden with --force twice, when its Forced-override field is read, then it holds the second override's message alone
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py::ForcedOverrideTests::test_a_second_override_replaces_the_whole_field
  - **Verified:** yes (2026-12-16)

## Impact

The audit field the notes point at reads as a garbled mix of two overrides.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
