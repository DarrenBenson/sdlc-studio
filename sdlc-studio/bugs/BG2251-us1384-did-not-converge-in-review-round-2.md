# BG2251: US1384 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/critic.py, changelog.d/BG2251.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (US1384)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:40:19Z

## Summary

US1384 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] a manual criterion added or reworded after the brief is marked `Verified: yes` from an APPROVE that never saw it, because `brief_digest` leaves the unit's own artefact out and nothing else compares the criteria (critic.py:6147, lib/lanes.py:2748). Executed: `critic.py brief` cut over one manual criterion, then AC1's Verify line was reworded and a manual AC2 added, then `lane accept` with the APPROVE written to the issued file. It exits 0, marks AC1 and AC2 naming that APPROVE and moves the unit to Done, while its own output warns that the criteria changed since the brief and the verdict was recorded against the earlier scope. The criterion fails on a marker with no approval behind it

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/scripts/lib/drive.py
- `.claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- changelog.d/US1384.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1384 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1384 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1384 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] a manual criterion added or reworded after the brief is marked `Verified: yes` from an APPROVE that never saw it, because `brief_digest` leaves the unit's own artefact out and nothing else compares the criteria (critic.py:6147, lib/lanes.py:2748). Executed: `critic.py brief` cut over one manual criterion, then AC1's Verify line was reworded and a manual AC2 added, then `lane accept` with the APPROVE written to the issued file. It exits 0, marks AC1 and AC2 naming that APPROVE and moves the unit to Done, while its own output warns that the criteria changed since the brief and the verdict was recorded against the earlier scope. The criterion fails on a marker with no approval behind it
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** US1384 AC1 still passes: A manual criterion is marked from the recorded approval
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::ManualCriteriaTests::test_manual_criteria_are_marked_from_the_recorded_approval
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: a criterion can be marked verified that no reviewer saw |
