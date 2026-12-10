# BG1793: lib/lanes.py `_bounded` arms its watchdog only after Popen returns, so a lane process that dies between the two leaves the command it started running

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py, changelog.d/BG1793.md
> **Evidence:** Found by BG1792's qa review (verdict 4d55d49ebffc-fff9d545, a [pre-existing] finding): lanes.py:217-220 and the CLI path at lanes.py:2106-2119 call `arm` after `Popen` returns. BG1792 made its two tests wait for the arming, and left the shipped order as it is, as this bug records.
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T03:33:51Z

## Summary

`_bounded` (lib/lanes.py) starts the command in a session of its own with `subprocess.Popen` and only then calls `arm(proc.pid)`, which hands the watchdog the group id. The CLI path that runs `sprint.py` the same way does likewise. The watchdog's program exits without a kill when its pipe reaches end-of-file before a group id, so a lane process killed after `Popen` returns and before `arm` writes, by a `timeout` around `lane land` or a harness ending the command, leaves the commit's hooks or the critic's replay running in their own session, out of reach of the kill. The window is the few statements between the two calls, so it is rare, but under load it widens: BG1792's two tests hit it until they were made to wait for the arming.

## Steps to Reproduce

1. In a scratch copy of the skill, put `time.sleep(1)` between the `Popen` and `arm(proc.pid)` in `lib/lanes.py` `_bounded`. 2. Start a lane command whose hook traps SIGTERM and runs for minutes, then kill the lane process inside that second. 3. The hook is still running after the kill, and nothing ends its group.

## Proposed Fix

Arm the watchdog before the command can run: for example, start the command stopped behind a pipe the parent releases only after `arm` has written the group id, or have the watchdog itself wait for the pid on its pipe and treat an end-of-file after a started command as the signal to end the group the parent last named. Pin it with a test that kills the lane in the window.

## Acceptance Criteria

- [ ] **AC1** A lane process killed after `_bounded` has started its command and before it would have armed the watchdog leaves no member of the command's group running once the grace has passed, on the `_bounded` path and on the CLI path.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py
  - **Verified:** yes (2026-12-10)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Fixed with US1381 (D0694): the same `_bounded` code and test file in lib/lanes.py; this bug closes when US1381 lands. |
