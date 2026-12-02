# BG1802: The selection-speed test bounds wall-clock time, so a loaded gate host turns the push gate red

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py, changelog.d/BG1802.md, tools/tests/test_test_census.py
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T11:05:39Z

## Summary

`test_lean_test_selection.py`'s `test_selection_is_fast_on_this_repository` times `gate.py --suite-decision` with time.monotonic and asserts under 3.0 s. Selection takes 1.8 to 4.6 s on this machine at load 5 to 9, the same at origin/main and at the head, so the bound measures the host's load and not the selector. On 2026-12-02 it was the only red test of 11,055 when the push gate ran on devserver1 at load 25 to 28, and it refused run thirty's wave-1 push.

## Steps to Reproduce

Run the push boundary gate on a host at load above 20. Seen in run thirty: push of 004f56276 refused by the full-suite lane with 1 failed and 11,055 passed.

## Proposed Fix

Bound the selector's CPU time rather than its wall-clock time: take resource.getrusage(`RUSAGE_CHILDREN`) user plus system time before and after the subprocess, and assert the delta. The mutant the docstring names (building the whole import graph again, about four seconds of CPU) still fails a CPU bound, and load no longer does.

## Acceptance Criteria

- [ ] **AC1** The selection-speed test bounds the selector's CPU time and passes while the machine is under heavy load
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_is_fast_on_this_repository
  - **Verified:** yes (2026-12-02)
- [ ] **AC2** Rebuilding the whole repository's import graph inside the selection still fails the selection-speed test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_cpu_bound_catches_a_graph_rebuild
  - **Verified:** yes (2026-12-02)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
