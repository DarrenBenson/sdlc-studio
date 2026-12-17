# BG2054: sprint breakdown tracebacks on a sprint-plan.json that is valid JSON but not an object

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py, changelog.d/BG2054.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** regression (BG2030)
> **Evidence:** RUN-01M9Y2N9, BG2030 QA verdict 7194657ae9a8
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:45:32Z

## Summary

BG2030's `_reader_takes_low` calls `plan.get` on whatever `read_json` returns (sprint.py), so a sprint-plan.json holding `[]` makes `breakdown --worklist RPT0001` exit with an AttributeError traceback where the base never read the plan, against the changelog's 'a refusal, not a traceback'. The plan reader's status compare normalisation (`.strip().upper()`) is also unpinned. Raised by BG2030's QA review.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Write `[]` to sdlc-studio/.local/sprint-plan.json and run `sprint.py breakdown --worklist RPT0001`.

## Proposed Fix

Guard with `isinstance(plan, dict)` and treat anything else as no plan; pin it and a mixed-case report id.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No worklist reader tracebacks on a plan file it cannot use.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: BG2030's `_reader_takes_low` calls `plan.get` on whatever `read_json` returns (sprint.py), so a sprint-plan.json holding `[]` makes `breakdown --worklist...`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Write `[]` to sdlc-studio/.local/sprint-plan.json and run `sprint.py breakdown --worklist RPT0001`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: Guard with `isinstance(plan, dict)` and treat anything else as no plan; pin it and a mixed-case report id.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
