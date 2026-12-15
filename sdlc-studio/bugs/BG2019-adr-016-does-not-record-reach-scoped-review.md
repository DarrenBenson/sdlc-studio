# BG2019: ADR-016 does not record Reach-scoped review or the all-pre-existing REJECT that passes its seat

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/trd.md
> **Origin:** gap (US1442)
> **Evidence:** RV0032 TRD-3. The leg suggests folding this into BG1985 (Open, already on ADR-016): decide whether to fold rather than file
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:53Z

## Summary

ADR-016's Decision records what blocks a review but not its extension under D0725 (CR0787): a bug's briefs quote its Reach, a listed path the fix misses is [new] or [gap], an older defect outside it is [pre-existing], and a REJECT holding only [pre-existing] findings on a unit not carried at the cap passes its seat as an APPROVE does, so sprint lane accept moves the unit, a top-risk-class bug's included once its second seat approves. Its statement that lane accept moves a unit whose APPROVE carries gaps is no longer the only accept path. Nothing stated is false.

## Reach

- sdlc-studio/trd.md ADR-016 Decision

## Steps to Reproduce

1. Read sdlc-studio/trd.md ADR-016 Decision (around lines 1530-1577).
2. Compare critic.py only_pre_existing and seat_passed, and changelog.d/US1442.md and BG2010.md.

## Proposed Fix

Add a sentence to ADR-016 naming the Reach scoping and the all-pre-existing REJECT route, citing D0725, with a revision row.

## Acceptance Criteria

- [ ] **AC1 (invariant)** ADR-016 names every route by which a review verdict lets a unit move
  - **Verify:** shell python3 -c "import sys; t=open('sdlc-studio/trd.md').read(); a=t[t.index('### ADR-016:'):t.index('### ADR-017:')]; sys.exit(not all(p in a for p in ['moves a unit whose APPROVE', 'Under D0725 (CR0787) a bug unit is reviewed against its Reach', 'passes its seat as an APPROVE does', 'moves a bug to Fixed the same way', 'holds either verdict until its second seat approves too']))"
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** ADR-016 names the Reach-scoped review and the all-pre-existing REJECT route under D0725
  - **Verify:** manual read ADR-016 in sdlc-studio/trd.md

## Impact

A reader of the ADR does not learn that a REJECT can now cover a unit.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
