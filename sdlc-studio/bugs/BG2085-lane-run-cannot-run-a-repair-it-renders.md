# BG2085: lane run cannot run a repair: it renders only the first-build brief, so repair cost is unmeasured

> **Status:** Open
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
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

- [ ] **AC1 (invariant)** A repair runs through the same runner as a build and its cost is recorded the same way.
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane run` renders `lane_brief_text` and never `lane_repair_text` or the restored worktree, so a REJECTed unit cannot be repaired through the lane...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: REJECT a landed unit, then `sprint.py lane run --units <unit>`: the builder receives the first-build brief.
- [ ] **AC4** The proposed fix lands, pinned by a test: lane run detects an unanswered REJECT or refused landing and runs the repair brief in the kept worktree, recording a lane-run record like a build.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
