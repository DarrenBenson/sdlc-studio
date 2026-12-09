# BG1853: The close says a checklist row past its window is reported not held, then sprint sign refuses the run on that row

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG1853.md
> **Distinct-from:** BG1601, BG0557, BG1582, BG1827
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9BZ3M - raised during the run, 2026-12-09T02:08:09Z

## Summary

Since US1433 and US1434 (CR0774), an EXPIRED checklist row holds the sign (`sprint_report._HOLDS_THE_SIGN`) and `_unready_refusal` refuses `sprint sign` until it is waived. The close's checklist step still prints '{n} past their window, reported not held: ...' (sprint.py:7370), and the pre-flight and `close --dry-run` label the row '[checklist, reported not blocking]' (`_blocker_label`, sprint.py:9207, from `_checklist_blockers` at 9111). The five-leg review's fresh-consumer smoke test hit it: a first plan with no goal review, a close that said goal-seat-reviewed was 'reported not held', then `sprint.py sign` refused on goal-seat-reviewed, so the operator learns at sign time that a waiver and a second whole close are owed.

## Steps to Reproduce

1. In a fresh project plan a run without `goal-review record`, deliver one unit and run `sprint.py close --retro RETRO0001`.
2. The checklist step prints 'past their window, reported not held: goal-seat-reviewed'.
3. `sprint.py sign "the operator"` refuses: goal-seat-reviewed is expired - not ready to sign.

## Proposed Fix

Say at the close's checklist step, and on the pre-flight and dry-run label, that a row past its window holds `sprint sign` until it is waived, and name the waiver in its remedy.

## Acceptance Criteria

- [ ] **AC1** The close's checklist step names each row past its window as holding sprint sign until waived, and never as not held
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReportsExpiredRowsTests::test_the_close_says_an_expired_row_holds_the_sign
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** The pre-flight and close --dry-run label a row past its window as holding sprint sign, not as reported not blocking, and its remedy names the waiver command
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReportsExpiredRowsTests::test_the_preflight_labels_an_expired_row_as_holding_the_sign
  - **Verified:** yes (2026-12-09)

## Impact

Every fresh project whose first plan skips the goal review is told the row does not hold, then refused at sign, which costs a waiver and a second close: the consumer path CR0774 was raised from.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
