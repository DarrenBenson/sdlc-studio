# BG2154: Three refusals on an unreadable record have no test that fails without them

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py
> **Origin:** gap (US1050)
> **Evidence:** five-leg review before v6.8.0, TSD-3
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:39Z

## Summary

`critic._holds_outside_text` when git cannot answer, `transition._open_run_holds` when the run record is unreadable, and `transition.small_change_standing` when the review cannot be read all refuse today. Each can be turned to pass with its module still green.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Make any of the three return the passing answer on its error branch.
2. Run its test module: it stays green.

## Proposed Fix

One test for each branch, with a positive control.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each branch that refuses on an unreadable record is held by a test
- [ ] **AC2** The behaviour described is corrected: `critic._holds_outside_text` when git cannot answer, `transition._open_run_holds` when the run record is unreadable, and `transition.small_change_standing`...
- [ ] **AC3** The proposed fix lands, pinned by a test: One test for each branch, with a positive control.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
