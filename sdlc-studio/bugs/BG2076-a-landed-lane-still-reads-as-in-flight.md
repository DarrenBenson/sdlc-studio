# BG2076: A landed lane still reads as in flight in the lane brief and the dashboard, and cost --anatomy puts every lane agent under other

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, changelog.d/BG2076.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_in_flight.py
> **Origin:** gap (RUN-01M9ZQN0 goal panel, 2026-12-16)
> **Evidence:** Goal panel of RUN-01M9ZQN0 (qa, engineering and product seats each reported it)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:09:21Z

## Summary

At the close of RUN-01M9ZQN0, with every batch unit landed through `sprint lane land`, `sprint.py lane brief` still warned that US1460 was briefed and never returned and that US1399 is in flight, and `status.py start` showed remaining=1. `sprint.py cost --anatomy` showed the builder, reviewer and repair roles at 0 agents and 51 agents under other, so the per-role dollar split was unusable for a run whose lanes were spawned by hand as general-purpose agents and landed with `lane land`.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- `.claude/skills/sdlc-studio/scripts/cost_anatomy.py`
- .claude/skills/sdlc-studio/scripts/status.py

## Steps to Reproduce

1. Land a unit with `sprint.py lane land` after building it in a hand-spawned agent (no `lane return`).
2. Run `sprint.py lane brief --units <another unit>`: it names the landed unit as in flight or never returned.
3. Run `sprint.py cost --anatomy`: builder and reviewer show 0 agents.

## Proposed Fix

Have `lane land` clear the unit's in-flight brief record the way `lane return` does, and attribute a transcript to builder or reviewer from the brief it was spawned with when the agent type is general-purpose.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit landed by `lane land` is never named as in flight or unreturned, and a lane agent's cost is counted under the role it was briefed for.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_in_flight.py::LandedLaneTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a unit landed by `sprint lane land` without a `lane return`, when `sprint lane brief` runs for another unit, then it does not name the landed unit as in flight or never returned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_in_flight.py::LandedLaneTests::test_a_landed_unit_is_not_in_flight
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
