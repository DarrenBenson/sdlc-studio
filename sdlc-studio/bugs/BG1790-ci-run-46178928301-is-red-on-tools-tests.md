# BG1790: CI run 46178928301 is red on `tools/tests/test_lean_release_verify.py`::ReleaseVerifyTests::`test_the_measured_red_criteria_pass_or_are_retired`

> **Status:** Fixed
> **Severity:** High
> **Points:** 2
> **Affects:** tools/tests/test_lean_release_verify.py
> **Created:** 2026-11-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-28T21:05:32Z

## Summary

CI run 46178928301 on main went red on `tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired`, which no open flaky bug names, so the run is a regression and nothing is pushed until main is green.

## Evidence

The red subtest is `US0666::AC1`, whose Verify line is `shell SDLC_STUDIO_BOUNDARY_SUITE=1 python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_gate.py -k the_rehearsal_lane_runs_at_the_push_and_release_boundaries`. It exited 124 (`timeout`) at the release gate's 300-second verifier ceiling in run 46178928301 on 7d019e174, and the same subtest was red on attempt 1 of run 46104193230 on b2767c2b2 and green on its re-run. Runs 46122746674 (fcc2cb1f6) and 46167539014 (4d1f6f811) were green, and no commit between them touched test_gate.py or the rehearsal lane. The nested test takes 102 s alone at load 4 on the workstation, so on a loaded CI runner it sometimes passes the ceiling.

`test_the_measured_red_criteria_pass_or_are_retired` checks a bare `pytest <node>` verifier only for still selecting a test, since the suite runs that node itself (BG1183), but a `shell` line that runs `python3 -m pytest` over one of this suite's modules falls through to execution, so the rehearsal test runs a second time, nested, under the ceiling.

## Steps to Reproduce

Read the failed log of CI run 46178928301 (gh run view 46178928301 --log-failed), then run each failing test locally: `tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired`.

## Proposed Fix

In `tools/tests/test_lean_release_verify.py`, treat a measured criterion whose Verify lines are each a `shell` run of `python3 -m pytest` over a module of this suite (an optional leading `NAME=value` environment, an optional `-q`, a `-k` expression) as the bare `pytest <node>` case is treated: check that the line still selects at least one test, under the same environment, and do not run it a second time. Any other shell verifier still executes under the release gate's ceiling.

## Acceptance Criteria

- [ ] **AC1** A measured criterion whose Verify line is a `shell` run of `python3 -m pytest` over one module of this suite with a `-k` selection, such as US0666 AC1's, is checked to still select at least one test with the line's own environment, and is not executed a second time; a line whose selection now selects nothing reads red, and a shell line that is not such a run still executes.
  - **Verify:** pytest tools/tests/test_lean_release_verify.py::ShellPytestVerifierTests
  - **Verified:** yes (2026-11-28)
- [ ] **AC2** The measured-red check passes with US0666 AC1 checked by selection, well inside the release gate's 300-second verifier ceiling.
  - **Verify:** pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired
  - **Verified:** yes (2026-11-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-28 | sdlc-studio | Filed |
