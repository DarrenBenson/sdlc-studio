# BG2222: A Ctrl-C while a bounded command is starting leaves that command running

> **Status:** Fixed
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py
> **Origin:** pre-existing (BG1610, 2026-11)
> **Severity:** Low
> **Points:** 2

## Summary

`_bounded` ends the group of the command it runs when its wait is interrupted. The new command can start running a moment before `Popen` returns, and an interruption in that moment is raised outside the block that ends the group, while leaving the watchdog's block stands the watchdog down. So the command and what it started run on in a session of their own. The moment is short, and longer on a loaded machine. It turned `test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates` red in a push gate rehearsed on 2026-12-24, on a machine loaded by BG2220. v6.7.0 has the defect.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

1. Wrap `subprocess.Popen` so that, for the command alone, it waits until the command's child has written its pid, then sends this process SIGINT before returning.
2. Call `lanes._bounded` on a shell that starts `sleep 40` and waits.
3. `KeyboardInterrupt` propagates, and the `sleep` is still running four seconds later.

## Proposed Fix

Where the interruption comes before `Popen` has returned, have the watchdog, which already holds the command's group, end it, in place of standing it down. Look at the other callers of the watchdog for the same moment.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An interruption, by Ctrl-C or an exit, that comes after a bounded command has started and before `Popen` has returned, or as the lane sets out to end the command's group, ends the command's whole group, one that ignores SIGTERM included, on both paths that run a command (`_bounded`, `_run_in_group`), also where the wait for the watchdog runs out before its grace does. Once the lane has ended the group itself, and on an error, the watchdog is stood down as it was
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_a_ctrl_c_as_the_command_starts_leaves_no_member_of_the_group
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** A Ctrl-C while the lane waits for a running command still ends the command's group and propagates
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_a_ctrl_c_during_the_commit_stops_its_group_and_propagates
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-24 | Claude (v6.8 run 5) | Origin confirmed and the criterion written out. The watchdog ends the group, so the lane waits for it for up to 10 seconds and then leaves it to finish |
| 2026-12-24 | Claude (v6.8 run 5) | Review round 1 approved it and found the same gap where a second interruption comes as the group is about to be ended, which v6.7.0 has too. One rule now covers both: the watchdog stands down only once the lane has ended the group. The conditions are pinned, and the test cleans up after a failure |
| 2026-12-24 | Claude (v6.8 run 5) | AC1's second check given a criterion of its own, as one criterion holds one check |
