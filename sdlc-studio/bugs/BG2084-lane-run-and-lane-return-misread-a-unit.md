# BG2084: lane run and lane return misread a unit's landing state

> **Status:** Open
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (run 3 (RUN-01MA0PHX))
> **Evidence:** $S/close3-findings.txt tooling notes; sched3-status.jsonl
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:17Z

## Summary

`sprint.py lane run` starts a fresh build for a unit already landed and accepted this run (BG2070, BG2052). `lane return` accepted BG2049's repair while its repair land had been refused, priced BG2044 from its first no-op lane-run record rather than the run that built it, and a lane run on a unit whose earlier builder left an answered hand-in question (BG2045) staged nothing and exited 0 in under a minute.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

Land and accept a unit, then `sprint.py lane run --units <unit>`: a new build starts. Refuse a repair land, then `lane return --units <unit>`: it returns.

## Proposed Fix

lane run refuses a unit landed or Fixed in the open run; lane return requires the landed commit of the latest brief and prices from the latest lane-run record; widening Affects clears an answered question file.

## Acceptance Criteria

- [ ] **AC1 (invariant)** lane run builds only a unit with no landed delivery outstanding, and lane return reports and prices only the landed delivery of the latest brief.
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane run` starts a fresh build for a unit already landed and accepted this run (BG2070, BG2052).
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Land and accept a unit, then `sprint.py lane run --units <unit>`: a new build starts.
- [ ] **AC4** The proposed fix lands, pinned by a test: lane run refuses a unit landed or Fixed in the open run; lane return requires the landed commit of the latest brief and prices from the latest lane-run record...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
