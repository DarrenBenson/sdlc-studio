# BG1665: critic.py record refuses a parallel second seat's verdict once the first seat's REJECT is recorded, so its REJECT never reaches the ledger

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG1665.md
> **Created:** 2026-11-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-20T12:37:01Z

## Summary

In run twenty (RUN-01M7VNR0) US1055's qa and engineering seats reviewed the same delivery (b30aa999) in parallel and both rejected it on the same blocker. lane accept recorded the qa REJECT as round 1; critic.py record then refused the engineering verdict: 'round 2 of US1055 re-checks the fixes to agent-... (qa)'s REJECT, so it must be recorded by agent-... (qa)'. The engineering REJECT stays as an unrecorded file in reviews/verdicts/US1055/, the ledger shows one seat where two judged, and once the qa seat approves the repair at round 2 the engineering seat can judge it only past the cap under an operator ruling. Related to BG1661 (the sequential case).

## Steps to Reproduce

Brief a high-risk unit's qa and engineering seats on the same delivery, have both write a REJECT, record the qa one with lane accept, then record the engineering one with critic.py record --from-verdict: it is refused as a round from the wrong reviewer.

## Proposed Fix

Count verdicts on the same delivery (same diff fingerprint) from different seats as one round, so a parallel second seat's verdict records beside the first; or have the high-risk plan brief the second seat only after the first seat's verdict is recorded.

## Acceptance Criteria

- [ ] **AC1** Given a top-risk-class unit whose qa and engineering seats both judged the same delivery and whose qa REJECT is recorded at round 1, when the engineering seat's REJECT on that delivery is recorded with `critic.py record --from-verdict`, then it is written beside the qa row at round 1, not refused, and the ledger shows both seats' rows.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::ParallelSeatRoundTests::test_a_parallel_second_seat_reject_records_at_the_first_seat_round
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** After both seats rejected round 1, each rejecting seat may record its round-2 verdict on the repair under the cap, and the unit is not moved to Fixed until both have approved; a reviewer who did not reject is still refused round 2, and a verdict from another seat on a later delivery after a REJECT is still refused as today.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::ParallelSeatRoundTests::test_both_rejecting_seats_judge_round_two_and_others_are_still_refused
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-20 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Fixed with BG1753 (D0694): the same seat and round logic in critic.py; this bug closes when BG1753 is Fixed. |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
