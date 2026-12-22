# BG2122: US1473 reached the review cap on a CR0793 criteria count its source did not reproduce

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md, sdlc-studio/retros/evidence/release-gate-v6.7.0-verify-lane.txt
> **Origin:** regression (US1473 (2b5773bd8))
> **Evidence:** critic-verdicts.md: US1473 REJECT round 2, brief fc446aa4cd04.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-22T02:42:03Z

## Summary

US1473's round-two qa REJECT (fc446aa4cd04-618f15f8) found CR0793's release-lane Before row claimed 6381 executable criteria over 2770 Done stories and Fixed bugs, a count its unnamed script could not reproduce: it included Closed bugs and a loose regex. The count is corrected to 6273 executable (1063 manual) over 2682 units, by 5b5e27ce0's own `verify_ac.parse_story`, and the method is named in the CR, but the correction has had no independent review because US1473 is at the review cap.

The independent review found that corrected row wrong too: 2561 s came from the tag push's boundary gate, which runs no verify lane, and 6273 counted bug criteria the lane never walks. The row now holds the v6.7.0 release gate's own printed figures (1930 s, 3756 executable and 479 manual criteria over 1465 stories).

## Reach

- sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md

## Steps to Reproduce

Read CR0793's Release verify lane: before and after section and re-count the Before row's criteria by the method it names.

## Proposed Fix

An independent reviewer re-counts the Before row by the named method and checks each figure against its source; on agreement US1473's criteria are met under the reworded AC3.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every figure in CR0793's release-lane Before row reproduces from the source and method the CR names
  - **Verify:** manual - an independent reviewer checks each figure against the release gate's own log lines the CR names, and re-counts the corpus with 5b5e27ce0's own verify_ac
- [ ] **AC2** The CR names its source precisely enough to repeat: the command, the commit, the kept log and what the lane walks
  - **Verify:** manual - the same reviewer repeats the count from the CR's text alone

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Groomed for run 4: the review it asks for is the work |
