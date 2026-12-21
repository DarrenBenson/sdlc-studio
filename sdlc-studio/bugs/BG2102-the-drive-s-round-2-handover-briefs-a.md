# BG2102: The drive's round-2 handover briefs a full-band unit at the light tier, so sprint sign later refuses its APPROVE

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, changelog.d/BG2102.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** pre-existing (2026-12)
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA5K5R - raised during the run, 2026-12-20T22:35:14Z

## Summary

After a REJECT and a relanded repair, sprint.py drive step prints a round-2 handover prompt for a fresh reviewer whose brief derives the light tier, even when the unit's risk band tiers full. The round-2 APPROVE is recorded light, the run closes, and sprint sign then refuses the report because the unit owes a review at the depth its risk band demands, which the review cap leaves no round for. In RUN-01MA5K5R this hit BG2084, BG2085, BG2094 and BG2095, and each needed a ruling (D0738 to D0741) for a third round.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Land a unit whose risk band tiers full, REJECT it at round 1, and reland the repair.
2. The drive prints BG-review-r2.txt, and its brief reports review tier: light.
3. Record that reviewer's APPROVE, close the run, then run sprint sign: it stops at the unit, which owes a review at its risk band's depth.

## Proposed Fix

Derive the handover brief's tier from the unit's risk band as critic.py brief does, never lighter for a repair round. Or have the close refuse, before the report is filed, a light APPROVE on a full-band unit while a round is still left.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every brief a review round is taken from is at least as deep as the unit's risk band demands.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::RoundTwoHandoverBriefTierTests::test_a_full_band_unit_is_briefed_for_round_two_at_the_full_tier
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** A round-2 handover brief for a unit whose risk band tiers full is taken at the full tier.
  - **Verify:** manual - drive a full-band unit through a REJECT and a repair, and read the tier its round-2 handover brief reports

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
