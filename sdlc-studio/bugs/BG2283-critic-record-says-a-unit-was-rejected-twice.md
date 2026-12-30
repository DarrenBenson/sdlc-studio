# BG2283: critic record says a unit was rejected twice when two seats reject the same delivery

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** the independent goal reading of v6.9 run 4, 2026-12-30
> **Created:** 2026-12-30
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MB1EKV - raised during the run, 2026-12-30T15:13:32Z

## Summary

When both seats of a high-risk unit reject one delivery, `critic.py record` writes both rows at round 1, as it should, and then prints that the panel rejected the unit twice and the repair is not converging. No repair exists yet. `escalation_notice` hands `panel_escalation` one verdict for each row, not one for each round. The message changes nothing else: the unit stays in the batch and its repair round is still open.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

In a run holding a high-risk unit, cut a qa and an engineering brief at the same commit, then record a REJECT from each with `critic.py record --brief`. The second record prints the escalation.

## Proposed Fix

Count one verdict for each round, a REJECT where any seat rejected it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An escalation names as many rejections as there were rounds rejected, however many seats rejected each
- [ ] **AC2** Two seats that reject one delivery print no escalation, and a REJECT of its repair does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::EscalationNoticeTests::test_two_seats_rejecting_one_delivery_do_not_escalate

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-30 | sdlc-studio | Filed |
