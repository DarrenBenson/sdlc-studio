# BG2154: Three refusals on an unreadable record have no test that fails without them

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, changelog.d/BG2154.md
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
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_an_unreadable_run_record_holds_no_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The behaviour described is corrected: `critic._holds_outside_text` when git cannot answer, `transition._open_run_holds` when the run record is unreadable, and `transition.small_change_standing`...
  - **Verify:** manual - retired by US1491: the history search and its kept answers were removed, and every brief of every project fences its text (US1488)
  - **Verified:** manual (2026-12-28) - retired, superseded by US1491
- [ ] **AC3** The proposed fix lands, pinned by a test: One test for each branch, with a positive control.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_a_review_that_cannot_be_read_is_a_refusal
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Taken into run 5 to hold the release bar, each criterion given its test. The gaps the review of BG2171 named are pinned beside them |
| 2026-12-23 | Claude (v6.8 run 5) | AC2 names the test that holds it now: BG2142 replaced the reader it was about with `lib/outside_text.py`, which reads a history git cannot search as holding outside text |
