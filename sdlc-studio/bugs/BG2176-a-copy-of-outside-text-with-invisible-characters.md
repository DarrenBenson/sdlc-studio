# BG2176: A copy of outside text with invisible characters inside its words prints outside the fence

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, changelog.d/BG2142.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (BG2142)
> **Evidence:** product seat's goal judgement at the close of RUN-01MAESWE
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T21:27:21Z

## Summary

`critic._words` compares a copy word by word and keeps characters that print as nothing, such as a zero-width space or a soft hyphen. A copy of an external unit's sentence with one of them inside a word is not matched, so it prints as the project's own text in a brief. It takes a copy that differs from its source in characters nobody can see.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Give an external unit an eleven-word sentence.
2. Copy it into an own unit's criterion with a zero-width space (U+200B) inside two of the words.
3. Run `critic.py brief` for the own unit: the sentence prints outside any fence.

## Proposed Fix

Drop the characters of Unicode category Cf from both sides before the words are compared.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A copy that reads the same as its source is fenced, whatever invisible characters it holds
- [ ] **AC2** The behaviour described is corrected: `critic._words` compares a copy word by word and keeps characters that print as nothing, such as a zero-width space or a soft hyphen.
- [ ] **AC3** The proposed fix lands, pinned by a test: Drop the characters of Unicode category Cf from both sides before the words are compared.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
