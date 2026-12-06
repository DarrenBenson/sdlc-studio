# BG1816: sprint sign stops at a unit the close carried as a ruled known issue, because the seal bar is judged over the whole batch before the carried rulings are read

> **Status:** Open
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_seal_finding_in_batch.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Evidence:** A consuming project's RPT0013 sign on 2026-12-06 (two batch units with a ruled standing REJECT), relayed by its session; code order sprint.py `_seal_units`: owed at the `seal_bar_unmet` line before `_carried_rulings`
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T11:14:55Z

## Summary

`_seal_units` (sprint.py near 7987) computes `owed` with `seal_bar_unmet` over every batch unit and returns 1 before it reads `_carried_rulings` (near 8001). A unit with a standing round-1 REJECT that the operator ruled not-stop-ship, and that the close filed as carried, not delivered, in its retro's Known issues carried, therefore stops `sprint sign` with 'it owes: independent APPROVE verdict'. The close accepts the ruling and the sign refuses it, contradicting doctrine rule 22 (a finding that is ruled is answered). The only way through is `batch drop`, which `close --dry-run` itself says answers only a unit carrying no standing REJECT, and which re-records the unit as unanswered.

## Steps to Reproduce

In a consuming project on the 6.5.1 skill, close a run whose batch holds two units with a standing round-1 REJECT, ruled not-stop-ship and listed in the retro's Known issues carried. The close files the page with them as carried, not delivered. Run `sprint.py sign`: it prints `sign STOPPED at <unit>: it owes: independent APPROVE verdict` for both and seals nothing.

## Proposed Fix

Read the carried rulings before the seal bar, and judge `seal_bar_unmet` only over units the close did not carry with a usable ruling (`ok` true), so close and sign agree on what is answered.

## Acceptance Criteria

- [ ] **AC1** Given a closed run whose retro carries a unit with a standing REJECT under a usable ruling, when `sprint sign` runs, then it seals the run, leaves that unit at its status and records it as carried, never as unanswered
- [ ] **AC2** Given the same run whose retro row for that unit is not a usable ruling, when `sprint sign` runs, then it still stops at the unit with the seal bar's reason

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
