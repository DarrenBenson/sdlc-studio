# US1369: A land waits for, or names, a push gate holding the gate host before its commit hooks start

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, tools/remote-gate.sh, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, tools/tests/test_remote_gate_push.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py, tools/tests/test_remote_gate_busy_marker.py, changelog.d/US1369.md
> **Epic:** EP0388
> **Points:** 5
> **Persona:** Jonah Reyes

## User Story

**As** Jonah Reyes, team lead of a three-developer team running the skill's sprints on an inherited codebase
**I want** a land to wait for, or say so, when a push gate holds the gate host, before it starts its commit hooks
**So that** a land is not stopped at its commit timeout for a contention it could have seen

## Acceptance Criteria

### AC1: a land waits or says so while a push gate holds the gate host

- **Given** a project with `sdlc.gateHost` set, and a busy marker showing that a push gate is running on that host
- **When** `sprint.py lane land` reaches its commit step
- **Then** before starting the commit hooks it says the gate host is held by a push gate, then waits for the marker to clear up to a bound it names, or stops with a message naming the wait; it does not start hooks the commit timeout would stop
- **Fails on:** HEAD, which starts the hooks and is stopped at 1800 s (US1363, run twenty-nine)
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_a_land_waits_or_says_so_while_a_push_gate_holds_the_gate_host
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane land`, and `sprint.py drive step`, which lands through it

### AC2: a stale marker does not block a land

- **Given** a busy marker left by a gate that died (its process gone, or older than a stated bound)
- **When** a land reaches its commit step
- **Then** it is not held, and it says the marker was stale
- **Fails on:** a marker that, once leaked, holds every land until someone deletes it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_a_stale_marker_does_not_block_a_land
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane land`

### AC3: without a gate host a land makes no check

- **Given** a project with no `sdlc.gateHost`
- **When** a land runs
- **Then** it behaves as today, and makes no probe and no wait
- **Fails on:** a check that slows or breaks lands in a project without a gate host
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_without_a_gate_host_a_land_makes_no_check
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane land`

### AC4: this repository's push gate holds the marker while it runs

- **Given** `tools/remote-gate.sh`
- **When** it runs a push gate, passing or failing
- **Then** it writes the busy marker before the remote run starts and removes it on every exit, including a failure or an interrupt
- **Fails on:** HEAD, which writes no marker
- **Verify:** pytest tools/tests/test_remote_gate_busy_marker.py::RemoteGateBusyMarkerTests::test_the_gate_holds_its_marker_while_it_runs_and_clears_it_on_exit
- **Verified:** yes (2026-12-02)
- **Caller:** `.githooks/pre-push`, which runs `tools/remote-gate.sh` on every push

## Summary

In run twenty-nine a land's commit hooks hit the 1800 s commit timeout because a push gate held the gate host (CR0760, item 6). The land could not see the contention. A push gate now holds a busy marker for its run, and a land checks it before starting its hooks.

## Scope notes

- The marker is a documented, project-neutral path that any project's push gate may write, so the shipped `lanes.py` does not depend on this repository's `tools/remote-gate.sh`. Put it somewhere every worktree of the clone sees, such as the git common directory.
- This story does not edit `.githooks/pre-push`; if it must, widen Affects, because `.githooks` is high-risk here (D0672).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0760 and the run-twenty-nine evidence |
