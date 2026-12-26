# BG2237: `persona_memory.py` add ends in a traceback when the memory folder cannot be written

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_memory.py,.claude/skills/sdlc-studio/scripts/tests/test_persona_memory.py,changelog.d/
> **Origin:** pre-existing (the BG2225 review, sdlc-studio/reviews/verdicts/BG2225/738ae93cbdaa-3a7d71eb.txt: the same at the base commit)
> **Evidence:** sdlc-studio/reviews/verdicts/BG2225/738ae93cbdaa-3a7d71eb.txt
> **Distinct-from:** BG2225
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T03:02:42Z

## Summary

BG2225 made a memory store that cannot be reached a clean refusal. A store that can be read but not written still ends `persona_memory.py add` in a traceback: a folder at mode 500 gives PermissionError, and a plain file standing where the folder belongs gives FileExistsError.

## Reach

- `.claude/skills/sdlc-studio/scripts/persona_memory.py`

## Steps to Reproduce

1. In a project with a persona, make the persona memory folder mode 500 and run `persona_memory.py add` for that persona. It ends in a PermissionError traceback. 2. Put a plain file where the folder belongs and run it again. It ends in FileExistsError.

## Proposed Fix

Catch the write error in `add` and refuse with the path and the reason, writing nothing.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: BG2225 made a memory store that cannot be reached a clean refusal.
- [ ] **AC2** Where the memory folder or file cannot be written, `persona_memory.py` add refuses with exit 1, names the path and the reason, prints no traceback and leaves the store as it was
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_memory.py::UnwritableStoreTests::test_add_to_a_store_that_cannot_be_written_is_refused

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
