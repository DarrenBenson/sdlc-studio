# BG2225: `persona_resolve.py` resolve crashes when the personas memory folder cannot be entered

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_memory.py, .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_memory_store.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the last reviews of v6.8 run 5
> **Distinct-from:** BG2216
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:26:45Z

## Summary

`persona_resolve.py resolve --seat qa` ends in a PermissionError traceback when `sdlc-studio/personas/memory` cannot be entered: `persona_memory.py` asks whether the memory file exists before it reads it, and that question raises. BG2216 answers for a card that cannot be read, not for this folder.

## Reach

- `.claude/skills/sdlc-studio/scripts/persona_memory.py`
- `.claude/skills/sdlc-studio/scripts/persona_resolve.py`

## Steps to Reproduce

1. Run `chmod 000 sdlc-studio/personas/memory`.
2. Run `persona_resolve.py resolve --seat qa` as an ordinary user: it ends in a traceback.

## Proposed Fix

Read a store that cannot be reached as one with an error, naming the path, as a store that cannot be parsed already is.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No persona command ends in a traceback for a memory store it cannot reach
- [ ] **AC2** The behaviour described is corrected: `persona_resolve.py resolve --seat qa` ends in a PermissionError traceback when `sdlc-studio/personas/memory` cannot be entered: `persona_memory.py` asks...
- [ ] **AC3** The proposed fix lands, pinned by a test: Read a store that cannot be reached as one with an error, naming the path, as a store that cannot be parsed already is.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
