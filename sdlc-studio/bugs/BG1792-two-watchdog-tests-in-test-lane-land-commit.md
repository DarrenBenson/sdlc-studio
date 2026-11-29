# BG1792: Two watchdog tests in `test_lane_land_commit_timeout_group` kill the lane once the hook has started, before the watchdog is armed, so under load the watchdog never fires and they read red

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py
> **Evidence:** Release boundary rehearsal on devserver1 at f87642a7c (2026-11-29, 02:44Z): `[FAIL] module-alone [1149.5s]: 1 module(s) red when run alone - test_lane_land_commit_timeout_group [parallel]: FAIL: test_the_watchdog_gives_the_group_the_bound_s_own_grace ... AssertionError: True is not false : the watchdog left the command running`. The tree's lanes.py is unchanged since the 96a50499c boundary run, where the module passed. The watchdog program (`lanes.py` `_WATCHDOG`) exits without a kill on end-of-file before the group id, and `_bounded` arms it after `Popen` returns. A remark, outside this bug: the same order leaves a narrow window in which a lane process dying between `Popen` and `arm` orphans the command, the window this test hits when it kills at that moment.
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T02:46:34Z

## Summary

`lib/lanes.py` `_bounded` starts the command with `subprocess.Popen` and only then calls `arm(proc.pid)`, which writes the group id to the watchdog's pipe. `test_the_watchdog_gives_the_group_the_bound_s_own_grace` waits only until the hook has written `hook.pid`, and `test_a_land_stopped_while_the_hook_runs_leaves_neither_running` until it has written `child.pid`. Each then kills the process running the lane. On a loaded machine that process can be killed after the hook has started but before `arm` has written, so the watchdog reads end-of-file with no group id and exits, as its program says it should, and the hook outlives the test's wait. The test then reads red although the watchdog did what it is built to do.

## Steps to Reproduce

1. Run the release boundary's module-alone lane (`gate.py --boundary release`, 560 modules on 8 workers): at f87642a7c on devserver1 it failed `test_lane_land_commit_timeout_group` `LandCommitTimeoutKillsHooksTests.test_the_watchdog_gives_the_group_the_bound_s_own_grace` with `AssertionError: True is not false : the watchdog left the command running`. 2. The same module passed alone in the boundary run on 96a50499c, and in the full suite of both runs. 3. Widen the window by hand: in a scratch copy, sleep a second between `Popen` and `arm(proc.pid)` in `_bounded`. Both tests then read red every time.

## Proposed Fix

Make each test kill the lane only once the watchdog is armed. Have the runner the test starts wrap `lanes._watchdog` so its `arm` writes a marker file after the real `arm` has written the group id, and have the test wait for that marker, with a bounded deadline, as well as for the pid file. For the land test, wrap `_watchdog` the same way through the land's own process. The watchdog itself stays real, so each test still proves the group is ended when the lane dies.

## Acceptance Criteria

- [ ] **AC1** `test_the_watchdog_gives_the_group_the_bound_s_own_grace` kills the lane's runner only once the watchdog has been handed the group id, so it reads green when a second's delay is put between starting the command and arming the watchdog, and still reads red when the watchdog is started with `KILL_GRACE` whatever grace it was handed.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_the_watchdog_gives_the_group_the_bound_s_own_grace
  - **Verified:** yes (2026-11-29)
- [ ] **AC2** `test_a_land_stopped_while_the_hook_runs_leaves_neither_running` stops the land only once the commit's watchdog is armed, so it reads green under the same delay, and still reads red when `_bounded` runs the commit with no watchdog.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_a_land_stopped_while_the_hook_runs_leaves_neither_running
  - **Verified:** yes (2026-11-29)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
