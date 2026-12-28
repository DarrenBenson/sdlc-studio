# BG2250: US1379 did not converge in review: round 2 REJECT findings

> **Status:** Superseded
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, changelog.d/BG2250.md
> **Origin:** regression (US1379)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:40:13Z

## Summary

US1379 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] `drive step` still drops a reviewer's written REJECT when a different REJECT was transcribed by hand under a `qa` name or a name that is no seat, because `recorded_verdict` with no reviewer takes any such row "in whatever words" as the written file (lib/lanes.py:2401). Executed twice on a standard-class unit: `critic.py record` of a REJECT by `security-seat`, then by `qa-seat-first`, each with one finding, then `drive step --after ra` with a written REJECT holding another finding. Both times it exits 0 saying "REJECT recorded already, so nothing is recorded again", and the written finding is in neither the ledger nor the repair prompt. At 57f5dec81 both runs stop with exit 2, naming the reviewer who must answer. The first run is round one's own standard-class case; [gap] no test pins either round check of `_recorded_reject`: with the count of rounds spent, or the round of the matched row, left out, the Reject tests stay green (lib/drive.py:925, lib/drive.py:932)

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py`
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- changelog.d/US1379.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1379 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1379 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1379 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] `drive step` still drops a reviewer's written REJECT when a different REJECT was transcribed by hand under a `qa` name or a name that is no seat, because `recorded_verdict` with no reviewer takes any such row "in whatever words" as the written file (lib/lanes.py:2401). Executed twice on a standard-class unit: `critic.py record` of a REJECT by `security-seat`, then by `qa-seat-first`, each with one finding, then `drive step --after ra` with a written REJECT holding another finding. Both times it exits 0 saying "REJECT recorded already, so nothing is recorded again", and the written finding is in neither the ledger nor the repair prompt. At 57f5dec81 both runs stop with exit 2, naming the reviewer who must answer. The first run is round one's own standard-class case
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] no test pins either round check of `_recorded_reject`: with the count of rounds spent, or the round of the matched row, left out, the Reject tests stay green (lib/drive.py:925, lib/drive.py:932)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** US1379 AC1 still passes: A REJECT recorded by hand leads to the repair brief
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RecordedRejectTests::test_a_reject_recorded_by_hand_leads_to_the_repair_prompt

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: review findings can be lost |
| 2026-12-28 | operations | Superseded by BG2263, which carries the unit's round 3 findings |
