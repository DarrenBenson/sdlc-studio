# BG2244: One seat's approval puts a unit carried at the cap back in the run while another seat's rejection stands

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py,.claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py,changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/reference-review.md
> **Origin:** gap (BG1698)
> **Evidence:** sdlc-studio/reviews/verdicts/BG2152/f068349753ee-fd8b964f.txt
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T05:47:44Z

## Summary

When two seats judge one commit in the last round and one rejects it, the unit is carried and leaves the batch. Recording the other seat's APPROVE then prints that it discharges the carry and adds the unit back. The rejection still stands and `critic.coverage_state` still reads the unit as unreviewed, so nothing closes wrongly, but the batch is wrong and the message tells the operator to close the carry bug. Seen on BG2152 with QA's REJECT and product's APPROVE of a119c742c. The unit was dropped again by hand.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. In an open run, record a round 2 REJECT from one seat, which carries the unit. 2. Record an APPROVE of the same commit from another seat that rejected round 1. 3. The unit rejoins the batch and the notice says its carry is discharged.

## Proposed Fix

Rejoin only when no REJECT stands: ask the coverage reading that already holds it, after the row is written.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A unit carried at the cap rejoins its run only when no seat's rejection of it stands. An APPROVE from one seat leaves the unit out of the batch while another seat's REJECT of the same round stands
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py::CarryDischargeRejoinsBatchTests::test_another_seats_approval_does_not_discharge

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
| 2026-12-29 | Claude (v6.9 run 4) | Groomed for the run |
