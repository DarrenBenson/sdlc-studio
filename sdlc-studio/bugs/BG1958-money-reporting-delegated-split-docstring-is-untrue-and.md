# BG1958: Money reporting: `delegated_split` docstring is untrue and reach is hidden when the whole Dollar row is NOT MEASURED

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py,.claude/skills/sdlc-studio/scripts/sprint_report.py,.claude/skills/sdlc-studio/scripts/tests/test_run_state.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py,changelog.d/
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:22:00Z

## Summary

Two reporting gaps from the BG1919 reviews. (1) The docstring of `run_state.delegated_split` (`lib/run_state.py` ~3379) says lane totals are already in a subagent-reading meter, which is untrue for lane runs. (2) `sprint_report.py` ~4369 suppresses the reach line when the whole Dollar row is NOT MEASURED, so a request-billed Copilot lane run goes unnamed.

## Steps to Reproduce

1. Read the `delegated_split` docstring and compare with a lane run, whose totals are not in the meter.
2. Render the report of a request-billed Copilot lane run where the Dollar row is NOT MEASURED.
3. The reach is not named.

## Proposed Fix

Correct the docstring to say when lane totals are and are not in the meter, and name the reach even when the Dollar row is NOT MEASURED.

## Acceptance Criteria

- [ ] **AC1** The `delegated_split` docstring states that a lane run's totals are not in the meter.
  - **Verify:** manual read lib/run_state.py delegated_split docstring and confirm it separates subagent-reading meters from lane runs
- [ ] **AC2** A request-billed Copilot lane run names its reach when the whole Dollar row is NOT MEASURED.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReachWhenDollarNotMeasuredTests::test_request_billed_copilot_lane_run_names_its_reach
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
