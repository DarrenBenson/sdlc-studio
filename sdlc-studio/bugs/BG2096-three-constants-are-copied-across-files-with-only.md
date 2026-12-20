# BG2096: Three constants are copied across files with only a comment to keep them in step

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, tools/tests/test_lint_workflow_coverage.py, changelog.d/BG2096.md
> **Origin:** gap (BG2052, BG2060, US1461)
> **Evidence:** sdlc-studio/reviews/RV0033 CODE-6
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:48Z

## Summary

RV0033 CODE-6: the lane's verifier timeout (sprint.py `LANE_VERIFY_TIMEOUT`) copies gate.py `VERIFY_TIMEOUT` and ignores `SDLC_VERIFY_TIMEOUT`; the out-of-batch base key is spelt in both sprint.py and critic.py; lib/lanes.py's gate-host probe copies `GATE_DIR` from tools/remote-gate.sh.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- tools/remote-gate.sh

## Steps to Reproduce

Change one copy of each and run the suite: nothing fails.

## Proposed Fix

Import `gate.VERIFY_TIMEOUT` (honouring its override) and `critic.OUT_OF_BATCH_BASE`, and pin `GATE_DIR` against remote-gate.sh in a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each of these values has one definition, or a test fails when the copies differ.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SharedConstantsTests
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: the lane's verifier timeout is gate.py's `VERIFY_TIMEOUT` and honours `SDLC_VERIFY_TIMEOUT` as gate.py does; sprint.py holds no second copy.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SharedConstantsTests::test_lane_verify_timeout_is_gates_and_honours_sdlc_verify_timeout
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: the out-of-batch base key is spelt once (`critic.OUT_OF_BATCH_BASE`) and sprint.py reads it from there, so changing one spelling cannot pass the suite.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SharedConstantsTests::test_out_of_batch_base_key_is_critics_constant
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: lib/lanes.py's gate-host probe directory equals `GATE_DIR` in tools/remote-gate.sh, read from the script.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_gate_host_probe_dir_matches_remote_gate_sh_gate_dir
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
