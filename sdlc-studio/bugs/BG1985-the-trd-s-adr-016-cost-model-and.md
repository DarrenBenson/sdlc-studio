# BG1985: The TRD's ADR-016, cost model and 6.6.2 revision row predate the delta's two-seat repair, lane-run totals and new ledger

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/trd.md
> **Evidence:** RV0031 TRD-1, TRD-2, TRD-4
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:42Z

## Summary

Three TRD claims went stale in 6.6.2. ADR-016's Decision (trd.md:1562-1564) says only the seat whose REJECT stands is briefed on a re-review; since BG1753 (37440e762) a top-risk unit's repair is briefed to every seat that judged the delivery before the REJECT, and an earlier APPROVE no longer counts (`critic.repair_seat`, `lanes._record_and_brief`). The cost model (trd.md:917-921) says a reading holding delegated agents' spend is the whole figure; since BG1738 and BG1919 a headless lane run's totals are added over every meter, a subagent-holding one included (`run_state.delegated_split` docstring). The 6.6.2 revision row (trd.md:1794) says the runs fixed defects inside the existing design, though US1438 added a feature and BG1753 changed the design ADR-016 records.

## Steps to Reproduce

1. Read trd.md:1562-1564 against `critic.repair_seat` in .claude/skills/sdlc-studio/scripts/critic.py.
2. Read trd.md:917-921 against `run_state.delegated_split` in .claude/skills/sdlc-studio/scripts/run_state.py.
3. Read trd.md:1794.

## Proposed Fix

Scope ADR-016's sentence to units below the top risk class and state the every-seat repair rule above it; say a reading holding subagents is whole except for lane runs, whose totals are added over it; reword the 6.6.2 revision row to name US1438's ledger and BG1753's design change, and add a revision row for this repair.

## Acceptance Criteria

- [ ] **AC1** Given ADR-016, when read, then it scopes the single-seat briefing to units below the top risk class and states that a top-risk repair is briefed to every seat that judged the delivery
  - **Verify:** manual read ADR-016 in sdlc-studio/trd.md: single-seat briefing is scoped below the top risk class and the every-seat repair rule is stated
- [ ] **AC2** Given the cost model in section 10, when read, then it says a lane run's totals are added over every meter, a subagent-holding one included
  - **Verify:** manual read section 10 of sdlc-studio/trd.md: lane-run totals are added over every meter
- [ ] **AC3** Given the 6.6.2 revision row, when read, then it names the spend-correction ledger and the BG1753 change to the review design
  - **Verify:** manual read the 6.6.2 revision row of sdlc-studio/trd.md: US1438's ledger and BG1753 are named

## Impact

An engineer reading the TRD gets the wrong briefing rule for top-risk repairs and the wrong reading of a lane run's cost.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
