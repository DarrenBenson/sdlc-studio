# BG2111: A criterion whose second Verify line is red alone is still listed as flaky and counted in the flake history

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/BG2111.md
> **Origin:** gap (US1470)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-21T03:57:30Z

## Summary

US1470's QA review found that `verify_ac` extends the flaky list from every retried line regardless of the criterion's final result. A criterion with two Verify lines, where line 1 is red in the parallel batch and green alone and line 2 is red alone, correctly fails the lane but is also reported as flaky and counted toward the flake bug candidate, so the report can call a red criterion not counted red.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Write a criterion with two Verify lines: the first red only under parallel load, the second always red.
2. Run the release verify lane.
3. The lane fails, and the report also lists the criterion as flaky.

## Proposed Fix

Add a retried criterion to the flaky list only when the criterion as a whole is green alone.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A criterion the lane judges red is never reported or counted as flaky.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_solo_retry.py::SoloRetryTests::test_a_criterion_red_alone_on_a_second_line_is_not_flaky
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** AC2: A criterion red alone on any Verify line is absent from the report's flaky list and from the flake history.
  - **Verify:** manual run the release verify lane on a fixture criterion with one parallel-only red line and one always-red line and read the flaky list

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
