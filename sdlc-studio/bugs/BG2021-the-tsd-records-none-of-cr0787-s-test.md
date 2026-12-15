# BG2021: The TSD records none of CR0787's test-level rules and its Medium SLA no longer matches the stop rule

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/tsd.md
> **Origin:** gap (CR0787)
> **Evidence:** RV0032 TSD-5 (re-checked at 97b10571f; reworded for BG2013's shape rule, `BUG_REACH_RULE_START` is gone); related to BG1988
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:00Z

## Summary

sdlc-studio/tsd.md has had no commit since v6.6.2. It does not say that an open bug in the new shape (a ## Reach heading or an (invariant) criterion), not exempt by `conformance.adopt_after`, must carry a Reach, an invariant first criterion and an Origin, each a validate error (BG2013 replaced the start date with this shape rule). It does not mention the `command_audit.py` examples audit or US1444's suite test that enforces it at push, and has no revision row for either. Its Severity Definitions give Medium a Backlog SLA, while the stop rule plans Medium and higher into the next run and leaves only Low for the backlog.

## Reach

- sdlc-studio/tsd.md Severity Definitions
- sdlc-studio/tsd.md unit tier map and static checks
- sdlc-studio/tsd.md revision table

## Steps to Reproduce

1. git log v6.6.2..97b10571f -- sdlc-studio/tsd.md: empty.
2. Read tsd.md Severity Definitions (around 756-761), the unit tier map and static checks sections.

## Proposed Fix

Add the bug-shape validate rule and the shipped-examples audit to the TSD's static checks and unit tier sections, align the Medium SLA with the stop rule (next run), and add a revision row.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every test-level rule the gate enforces is described in the TSD, and its severity SLAs match the stop rule
  - **Verify:** shell grep -q '^| Medium | .*| Next run; an open one blocks the release |$' sdlc-studio/tsd.md && grep -q '^| High | .*| Next run; an open one blocks the release |$' sdlc-studio/tsd.md && grep -q '^| Low | .*| Backlog, for the next planned sweep; does not block the release |$' sdlc-studio/tsd.md && grep -q '^Two further static checks run outside .npm run lint.\. The bug-shape rule' sdlc-studio/tsd.md && grep '^| Drift and census |' sdlc-studio/tsd.md | grep -q 'bug-origin' && grep -q '^| 2026-12-15 | BG2021 |' sdlc-studio/tsd.md
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The TSD names the bug-shape validate rule and the `command_audit.py` examples audit, with a revision row
  - **Verify:** manual read sdlc-studio/tsd.md static checks and revision table
- [ ] **AC3** The Medium SLA says Medium items go to the next run
  - **Verify:** manual read the Severity Definitions table in sdlc-studio/tsd.md

## Impact

The test strategy misstates the Medium SLA and omits two enforced checks.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
