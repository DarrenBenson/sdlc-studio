# BG1907: `run_state.py` hand-rolls the UTC stamp pattern, so main is red on the one-stamp-reader telemetry check

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, changelog.d/
> **Severity:** High
> **Points:** 1

## Summary

BG1904 added a stale-transcript message to `lib/run_state.py` that formats a time with its own literal "%Y-%m-%dT%H:%M:%SZ" pattern. `test_telemetry.py`::OneStampReaderTests::`test_no_module_hand_rolls_the_pattern` forbids a module carrying its own copy of that pattern (the shared one is `sdlc_md._ISO_Z`), and it fails on main. The landing gate did not select `test_telemetry.py` for that change, so it landed red.

## Steps to Reproduce

On main, run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py -k OneStampReader`: the lib.run_state subtest fails.

## Proposed Fix

Format the stale time through the shared `sdlc_md` pattern rather than a literal in `run_state.py`.

## Acceptance Criteria

- [ ] **AC1** `run_state.py` carries no literal copy of the UTC stamp pattern and the one-stamp-reader check passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py::OneStampReaderTests::test_no_module_hand_rolls_the_pattern
  - **Verified:** yes (2026-12-11)

## Impact

main is red on a telemetry test, so every push-boundary full suite fails and any landing whose selection includes `test_telemetry.py` is refused.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
