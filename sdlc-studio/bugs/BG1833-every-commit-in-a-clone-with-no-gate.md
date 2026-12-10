# BG1833: Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/repo_writes.py, tools/tests/test_repo_writes.py
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T13:16:10Z

## Summary

gate.py's unit-tests lane calls `record_durations`, which writes `sdlc-studio/.local/suite-durations.json` under `--root` after the selected suites run. `tools/repo_writes.py` compares `.local/` before and after the same window and exempts only the paths in `HARNESS_PATHS` and `HARNESS_DIRS`; `suite-durations.json` is in neither. So a clone that names no `sdlc.gateHost`, where the commit's suites run on this machine, has every commit that runs a unit test refused with `created sdlc-studio/.local/suite-durations.json (gitignored - nothing can restore it)`, the guard's fixture-write message, though every test passed. A clone with a gate host never sees it, because the suites and the record run on the host. Found on StudyPC on 2026-12-08: a paperwork commit (7 modules, green in 21s) and a lane pre-warm (284 modules, green in 352s) were both refused this way; setting `sdlc.gateHost` was the workaround.

## Steps to Reproduce

1. In a clone with no `sdlc.gateHost` and no `sdlc-studio/.local/suite-durations.json`, stage a change that selects any test module.
2. `git commit`.
3. pre-commit and the unit tests pass, then repo-writes fails naming `created sdlc-studio/.local/suite-durations.json`. Once the file exists, the next commit reports it as modified the same way.

## Proposed Fix

Add `sdlc-studio/.local/suite-durations.json` to `HARNESS_PATHS` in `tools/repo_writes.py`, with the writer named beside it as the others are, and pin it with a `repo_writes` test that snapshots, writes the record the way `gate.record_durations` does, and checks no difference is reported.

## Acceptance Criteria

- [ ] **AC1** The unit-tests lane writing its durations record leaves repo-writes green, while a fixture write into .local/ beside it is still reported
  - **Verify:** pytest tools/tests/test_repo_writes.py
  - **Verified:** yes (2026-12-10)

## Impact

This repository's own commit hooks only: tools/ is not shipped, so no consumer of the installed skill meets it. A contributor or agent here with no gate host cannot commit through the hooks without --no-verify, and the guard's message points them at a fixture that does not exist. Workaround: name a gate host (git config sdlc.gateHost). Filed Low because no consumer meets it; it escaped from the push-plan durations record, which was added in this run.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
