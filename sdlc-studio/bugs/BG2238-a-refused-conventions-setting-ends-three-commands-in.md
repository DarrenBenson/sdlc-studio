# BG2238: A refused conventions setting ends three commands in a traceback, and so does config.py show on an unusable settings file

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/conventions.py,.claude/skills/sdlc-studio/scripts/config.py,.claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/persona_memory.py,.claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py,.claude/skills/sdlc-studio/scripts/tests/test_config.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_conventions.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/lib/outside_text.py
> **Origin:** pre-existing (BG2223's repair: the same commands end in a traceback before it, with the value in the text)
> **Evidence:** the BG2223 repair hand-back, 2026-12-26
> **Distinct-from:** BG2223, BG2225
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T03:31:18Z

## Summary

Since BG2223 these messages name the key and the line and quote nothing from the file. They still arrive as a traceback. A refused `conventions` value does this in `sprint.py lane brief`, `sprint.py lane review` and `persona_memory.py learn-brief`. `config.py show` does it on a settings file that will not parse.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/persona_memory.py`
- .claude/skills/sdlc-studio/scripts/config.py

## Steps to Reproduce

1. Give a `conventions` key in `sdlc-studio/.config.yaml` a value its check refuses, and run `sprint.py lane brief`. It ends in a traceback. 2. Put an unclosed quote in the file and run `config.py show`. It ends in a traceback.

## Proposed Fix

Catch the refusal where each command starts and print it as one line with exit 2.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A settings file that cannot be used, or a value in it that is refused, ends a command in a one-line refusal and never a traceback. Each of the four commands prints a one-line refusal naming the setting or the line, exits 2 and shows no traceback
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py::UnusableSettingsTests::test_no_command_ends_in_a_traceback

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
| 2026-12-29 | Claude (v6.9 run 4) | Groomed for the run |
