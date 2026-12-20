# BG2085: lane run cannot run a repair: it renders only the first-build brief, so repair cost is unmeasured

> **Status:** Fixed
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2085.md
> **Origin:** gap (run 3 (RUN-01MA0PHX))
> **Evidence:** run 3 repairs BG2049, BG2057, BG2080, BG2081 run by hand
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:20Z

## Summary

`sprint.py lane run` renders `lane_brief_text` and never `lane_repair_text` or the restored worktree, so a REJECTed unit cannot be repaired through the lane runner and its repair cost is not recorded the way a build's is.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

REJECT a landed unit, then `sprint.py lane run --units <unit>`: the builder receives the first-build brief.

## Proposed Fix

lane run detects an unanswered REJECT or refused landing and runs the repair brief in the kept worktree, recording a lane-run record like a build.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A repair runs through the same runner as a build and its cost is recorded the same way: a lane-run record with the fields a build's carries, marked as a repair.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_a_repair_run_writes_a_lane_run_record_like_a_build
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane run` on a unit with an unanswered REJECT renders `lane_repair_text`, not `lane_brief_text`, and runs the builder in the unit's kept (restored) worktree.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_lane_run_on_a_rejected_unit_renders_the_repair_brief_in_the_kept_worktree
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: REJECT a landed unit, then `sprint.py lane run --units <unit>`: the builder does not receive the first-build brief.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_lane_run_after_a_reject_does_not_send_the_first_build_brief
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: a unit whose landing was refused is likewise run on the repair brief in its kept worktree, and a unit with neither a REJECT nor a refused landing still gets the build brief (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_lane_run_after_a_refused_landing_runs_the_repair_brief
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
