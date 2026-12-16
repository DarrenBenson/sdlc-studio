# BG1990: A `test_gate` comment says an item comment ended by a blank line is CommonMark, where only markdown-it reads it so

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** v6.6.2 run, BG1970 review
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:58Z

## Summary

`test_gate.py`:6331 says each key in `test_a_block_ends_with_the_container_it_opened_in` is code "in CommonMark", including `- <!-- c`, a blank line, then a six-space `Verified` line. markdown-it-py reads it so (`html_block` on line 1, `code_block` on line 3), but CommonMark's HTML block type 2 ends only on a line holding `-->` or with its container, and the spec text does not settle whether the blank line ends the item here. The gate's reading is an over-read and fails closed. The control `> <!-- c` with a quoted blank, which holds the comment, is not contrasted.

## Steps to Reproduce

1. Read .claude/skills/sdlc-studio/scripts/tests/test_gate.py:6331-6336.
2. Parse `- <!-- c\n\n      Verified: x\n` with markdown-it-py's commonmark preset: line 3 is a code block.
3. Read CommonMark's HTML block type 2 end condition.

## Proposed Fix

Reword the comment to name markdown-it as the reference for the item-comment-blank shape, and state the asymmetry with the quoted-blank control.

## Acceptance Criteria

- [ ] **AC1** Given the comment above `test_a_block_ends_with_the_container_it_opened_in`, when read, then it names markdown-it, not CommonMark, for the item-comment-blank shape and states the quoted-blank asymmetry
  - **Verify:** manual read .claude/skills/sdlc-studio/scripts/tests/test_gate.py near test_a_block_ends_with_the_container_it_opened_in: markdown-it is named for the item-comment-blank shape

## Impact

A future maintainer may take the shape as settled by the spec and resist a correct change.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
