# BG2006: lane land cannot see another clone's gate-host run and its 1800s commit cap has no override

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py
> **Origin:** pre-existing (2026-12-14)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9T50K - raised during the run, 2026-12-15T01:05:54Z

## Summary

On a second machine, lane land's commit hooks fall back to a local run when another clone holds the gate host's lock, and a commit touching critic.py or sprint.py selects about 350 modules (about 40 minutes locally), so the land is stopped at the fixed 1800s `COMMIT_TIMEOUT`. The busy marker only covers the same clone.

## Reach

- lib/lanes.py `_await_gate_host` and `_commit`, tools/remote-gate.sh staged lock wait

## Steps to Reproduce

From a second clone, land a unit touching critic.py while another clone's push gate holds the gate host

## Proposed Fix

Have the land check the host's lock itself before the commit, or let the commit cap be configured

## Acceptance Criteria

- [ ] **AC1 (invariant)** A land whose gate host is held by any clone waits for it, or is told before its hooks start, instead of being stopped after 1800s
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The behaviour described is corrected: On a second machine, lane land's commit hooks fall back to a local run when another clone holds the gate host's lock, and a commit touching critic.py or...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: From a second clone, land a unit touching critic.py while another clone's push gate holds the gate host
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host
  - **Verified:** yes (2026-12-16)
- [ ] **AC4** The proposed fix lands, pinned by a test: Have the land check the host's lock itself before the commit, or let the commit cap be configured
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: AC1 carries an executable Verify line naming a module-level test the fix adds |
| 2026-12-16 | Claude | AC2 to AC4 carry AC1's Verify line, the test that pins the fix |
