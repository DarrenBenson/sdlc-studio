# BG1886: A lane whose watchdog has died runs its CLI into SIGPIPE before exec instead of refusing with a LandError

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1793 review (RUN-01M9G9F2), new and gap
> **Distinct-from:** BG1793

## Summary

`lib/lanes.py` `_watchdog` (~2616) says a watchdog that cannot be started is a `LandError` raised before the CLI starts, and `_run_in_group` says a CLI that cannot be executed is a `LandError` raised before `on_start`. If the watchdog process has started and then died, `arm.announce` (the `preexec_fn`) writes the pid to a pipe with no reader, the child is killed by SIGPIPE before it executes, `Popen` returns rc -13 and `on_start` still runs, so the lane reports a CLI failure. The BG1793 test does not check that the command ran, and the no-`killpg` branch is untested.

## Steps to Reproduce

1. Start `_watchdog`, kill the watchdog process, then call `_run_in_group` with a trivial command.
2. The result has returncode -13 and `on_start` was called; no `LandError` is raised.

## Proposed Fix

Make `announce` tolerate a broken pipe (ignore EPIPE in the child, or check the watchdog is alive before spawning and raise `LandError` if not), so a dead watchdog is a refusal before the CLI or a run without one, never a SIGPIPE; test both the dead-watchdog and no-`killpg` paths and assert the command ran.

## Acceptance Criteria

- [ ] **AC1** Given a watchdog that died after starting, when a lane CLI is run, then either a LandError is raised before `on_start` or the command runs to completion; never rc -13
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::WatchdogDeathTests::test_a_dead_watchdog_never_kills_the_child_with_sigpipe
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given no os.killpg, when a lane CLI is run, then it runs with no watchdog and the command's output is returned
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::WatchdogDeathTests::test_no_killpg_runs_without_a_watchdog
  - **Verified:** yes (2026-12-11)

## Impact

A lane fails with an unexplained signal exit and a misleading started record, and the operator is not told the watchdog was the cause.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
