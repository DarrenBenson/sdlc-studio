# BG2167: A brief fences the project's own Japanese text when it shares one six-letter word with outside text

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** regression (BG2160)
> **Evidence:** driven by the qa reviewer of BG2160 at c7d48b1b2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:55:34Z

## Summary

A copy of outside text is a run of six words, and each letter of a script written without spaces counts as a word. Six letters are often one word there: an external unit that mentions `データベース` (database) fences every criterion of an own unit that mentions it, naming the external unit as the source. The text is still printed, and it errs on the safe side.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. In a project with an external story whose criterion mentions `データベース`, write a story of the project's own that mentions it.
2. Cut its lane brief or its review brief: the criterion is inside an outside-text fence.

## Proposed Fix

Ask a longer run in these scripts, measured as the six-word rule was, without letting a short copied sentence through.

## Acceptance Criteria

- [ ] **AC1 (invariant)** One shared word of an unspaced script is not a copy
- [ ] **AC2** The behaviour described is corrected: A copy of outside text is a run of six words, and each letter of a script written without spaces counts as a word.
- [ ] **AC3** The proposed fix lands, pinned by a test: Ask a longer run in these scripts, measured as the six-word rule was, without letting a short copied sentence through.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
