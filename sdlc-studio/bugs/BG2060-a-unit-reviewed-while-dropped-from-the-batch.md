# BG2060: A unit reviewed while dropped from the batch and then re-added reads unreviewed at the close

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2060.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (critic.py record, REVIEW_BASE)
> **Evidence:** RUN-01M9Y2N9 close --dry-run on 2026-12-16: BG2009 and BG2024 uncovered
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T13:28:54Z

## Summary

critic.py record fixes a unit's `REVIEW_BASE` only while the open run's batch holds it (`_mark_review_base`). BG2009 and BG2024 were dropped from RUN-01M9Y2N9's batch to finish in a manual lane (the BG2037 workaround), approved there, and re-added with `sprint batch add`. The re-add records no base, so `_delivery_base` returns None, `verdict_for` reads no verdict for the current delivery, and `coverage_state` reads both units unreviewed: `sprint close --dry-run` reports them covered by no independent review though each holds an independent APPROVE.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- sprint.py batch add

## Steps to Reproduce

Drop a unit from an open run's batch, record its APPROVE with critic.py record, re-add it with sprint batch add, then run `sprint.py close --dry-run`: the unit is listed as covered by no independent review.

## Proposed Fix

When batch add re-admits a unit whose delivery verdict was recorded while it was out of the batch, fix its `REVIEW_BASE` at the rows that precede that delivery, or have record mark the base for a unit the open run dropped and may re-add.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An independent verdict recorded for a unit's current delivery covers it at the close, whether or not the batch held it at the moment of recording.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::ReviewBaseForDroppedUnitTests::test_a_verdict_recorded_while_the_unit_was_out_of_the_batch_covers_it_at_close
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The behaviour described is corrected: critic.py record fixes a unit's `REVIEW_BASE` only while the open run's batch holds it (`_mark_review_base`).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::ReviewBaseForDroppedUnitTests::test_a_verdict_recorded_while_the_unit_was_out_of_the_batch_covers_it_at_close
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Drop a unit from an open run's batch, record its APPROVE with critic.py record, re-add it with sprint batch add, then run `sprint.py close --dry-run`: the unit...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BatchReaddReviewBaseTests::test_close_dry_run_after_a_batch_re_add_reports_the_unit_reviewed
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** The proposed fix lands, pinned by a test: When batch add re-admits a unit whose delivery verdict was recorded while it was out of the batch, fix its `REVIEW_BASE` at the rows that precede that...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BatchReaddReviewBaseTests::test_close_dry_run_after_a_batch_re_add_reports_the_unit_reviewed
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
