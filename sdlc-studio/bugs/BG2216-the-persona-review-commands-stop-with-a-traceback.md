# BG2216: The persona review commands stop with a traceback where the personas folder cannot be read

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/persona_gen.py, .claude/skills/sdlc-studio/scripts/persona_memory.py, .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the third qa review of BG2206, sdlc-studio/reviews/verdicts/BG2206/3c1112608c3d-f4f692c7.txt
> **Distinct-from:** BG2189
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:23:21Z

## Summary

Where `sdlc-studio/personas/` may not be entered, `persona_review.py check` and `persona_review.py owed` end in a PermissionError traceback instead of a line that names the folder. BG2206 corrected the review dispatch and `persona_resolve.py` for the same folder; these two commands are outside its reach. `persona_review.py brief` and `record`, `persona_gen.py` and `persona_memory.py` end the same way, and `validate.py seats` reads a seats folder it cannot open as one with no cards.

## Reach

- `.claude/skills/sdlc-studio/scripts/persona_review.py`
- .claude/skills/sdlc-studio/scripts/validate.py

## Steps to Reproduce

1. In a project with persona cards, take every permission from `sdlc-studio/personas/`.
2. Run `persona_review.py check` and `persona_review.py owed`.
3. Each ends in a traceback.

## Proposed Fix

Ask once, before any command lists cards, whether each folder of cards can be read, and refuse in a line that names the one that cannot.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No command of `persona_review.py`, `persona_gen.py`, `persona_memory.py`, nor `validate.py personas`, `seats` or `serves`, ends in a traceback for a folder of cards it cannot read, or passes over the cards in it: each exits 2 with a line naming the folder
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py::UnreadableFolderTests::test_each_command_that_lists_cards_names_the_folder_it_cannot_read
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Reach widened to the other persona commands, which had the same fault |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: `validate.py serves` asks too, and AC1 names the commands it covers; `persona_resolve.py` keeps its own refusal and its exit of 1 |
