# BG2183: A small change closes on criteria that were changed after its review approved it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/reference-sprint.md
> **Origin:** pre-existing (2026-12, US1049)
> **Evidence:** BG2143's APPROVE (91a8fe91c5e7), recorded as pre-existing and not filed at the time
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:37Z

## Summary

A unit on the small-change path closes only on the code its approving review read. Its criteria are not compared: one weakened after the APPROVE and run again still closes the unit, so the review approved a promise the unit no longer makes. `transition.small_change_standing` reads the code, the seats and the limits, and never the criteria. An ordinary unit has a run's report and a signature after its review, and this path has neither.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py
- `.claude/skills/sdlc-studio/scripts/small_change.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Take a bug on the small-change path to an independent APPROVE.
2. Reword a criterion to ask for less and point its `Verify:` line at a test that passes, then run `verify_ac.py run`.
3. Set it Fixed: it closes, and nothing names the change.

## Proposed Fix

Keep a digest of the criteria on the verdict row, as the code is kept, and refuse a close whose criteria differ, less the stamps a run writes.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A small change closes only on the criteria its approving review read: any other wording, check or line under them is refused, whether it changed after the approval or while the reviewer read
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_criterion_weakened_after_approval_is_refused .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_every_way_the_criteria_change_is_refused .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_criteria_changed_while_the_reviewer_read_are_refused .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_the_digest_reads_what_the_runner_reads .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_unit_with_no_code_to_record_is_held_to_its_criteria
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** What a run or a close writes is no change: a stamp, its evidence, a tick or a blank line leaves the approval standing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_what_a_run_and_a_close_write_is_no_change
  - **Verified:** yes (2026-12-24)
- [ ] **AC3** An approval that holds no record of the criteria is refused with its remedy, and two seats count only when both read the same criteria
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_an_approval_with_no_record_of_the_criteria_is_refused .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_two_seats_must_judge_the_same_criteria
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests; the reference page joins the Affects, and test_transition.py and test_critic.py leave them |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: the section ends where the brief and the runner end it, and three rules it found unpinned have tests |
