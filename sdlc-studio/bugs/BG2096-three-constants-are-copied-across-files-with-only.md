# BG2096: Three constants are copied across files with only a comment to keep them in step

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py,.claude/skills/sdlc-studio/scripts/lib/lanes.py,.claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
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
- [ ] **AC2** The behaviour described is corrected: RV0033 CODE-6: the lane's verifier timeout (sprint.py `LANE_VERIFY_TIMEOUT`) copies gate.py `VERIFY_TIMEOUT` and ignores `SDLC_VERIFY_TIMEOUT`; the...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Change one copy of each and run the suite: nothing fails.
- [ ] **AC4** The proposed fix lands, pinned by a test: Import `gate.VERIFY_TIMEOUT` (honouring its override) and `critic.OUT_OF_BATCH_BASE`, and pin `GATE_DIR` against remote-gate.sh in a test.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
