# BG2089: `release_cut.py` calls a signed 6.6.3 evidence pack stale and tells the operator to rebuild it

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/release_cut.py,.claude/skills/sdlc-studio/scripts/tests/test_release_cut.py
> **Origin:** pre-existing (BG2066)
> **Evidence:** BG2066 verdict (run 3)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:31Z

## Summary

BG2066 keeps a stamped pack as signed, but `release_cut.py`'s staleness check still calls the 6.6.3 pack stale and says rebuild, contradicting it.

## Reach

- `.claude/skills/sdlc-studio/scripts/release_cut.py`

## Steps to Reproduce

Run the release cut's pack check against the 6.6.3 pack.

## Proposed Fix

Read the pack's layout stamp as BG2066 does and leave a signed pack alone.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A signed evidence pack is never reported stale by the release cut.
- [ ] **AC2** The behaviour described is corrected: BG2066 keeps a stamped pack as signed, but `release_cut.py`'s staleness check still calls the 6.6.3 pack stale and says rebuild, contradicting it.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run the release cut's pack check against the 6.6.3 pack.
- [ ] **AC4** The proposed fix lands, pinned by a test: Read the pack's layout stamp as BG2066 does and leave a signed pack alone.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
