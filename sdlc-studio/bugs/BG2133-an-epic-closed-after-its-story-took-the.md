# BG2133: An epic closed after its story took the small-change path is reported as owing a sprint close

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py
> **Origin:** gap (US1050)
> **Evidence:** qa review of US1051, sdlc-studio/reviews/verdicts/US1051/a3929b5cf9b0-0de5f69b.txt
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:59:35Z

## Summary

`close_owed.py detect` excuses a reviewed unit that carries `Small-change`, but not the epic that is marked Done because that unit was its last open story. The epic is then reported as owing a close although no run delivered it.

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`

## Steps to Reproduce

1. Close a story through the small-change path, reviewed and Done.
2. Mark its epic Done.
3. Run `close_owed.py detect`: the epic is listed as owed.

## Proposed Fix

Leave out a container whose children closed since the last close all took the path and are excused.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Work the small-change path excuses from a sprint close is not owed one through its container
- [ ] **AC2** The behaviour described is corrected: `close_owed.py detect` excuses a reviewed unit that carries `Small-change`, but not the epic that is marked Done because that unit was its last open story.
- [ ] **AC3** The proposed fix lands, pinned by a test: Leave out a container whose children closed since the last close all took the path and are excused.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
