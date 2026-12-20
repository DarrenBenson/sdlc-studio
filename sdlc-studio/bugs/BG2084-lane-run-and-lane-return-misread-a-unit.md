# BG2084: lane run and lane return misread a unit's landing state

> **Status:** Fixed
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_return.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2084.md, tools/test-noise-baseline.json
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
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::LaneReturnLandingStateTests::test_lane_return_reports_only_the_latest_briefs_landed_delivery
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane run` refuses a unit already landed and accepted, or Fixed, in the open run, naming the landing, instead of starting a fresh build (BG2070, BG2052).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneRunLandingStateTests::test_lane_run_refuses_a_unit_landed_or_fixed_in_the_open_run
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: after a unit's repair land is refused, `lane return --units <unit>` refuses to return it (it requires the landed commit of the latest brief), where today it returns (BG2049).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::LaneReturnLandingStateTests::test_lane_return_refuses_a_unit_whose_latest_repair_land_was_refused
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: lane return prices a unit from its latest lane-run record, not a first no-op one (BG2044).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return.py::LaneReturnLandingStateTests::test_lane_return_prices_from_the_latest_lane_run_record
  - **Verified:** yes (2026-12-20)
- [ ] **AC5** Widening a unit's Affects clears its answered lane question file, so a later lane run builds rather than staging nothing and exiting 0 (BG2045).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneRunLandingStateTests::test_widening_affects_clears_an_answered_question_file
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
