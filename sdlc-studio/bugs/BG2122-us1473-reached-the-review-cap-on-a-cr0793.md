# BG2122: US1473 reached the review cap on a CR0793 criteria count its source did not reproduce

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md
> **Origin:** regression (US1473 (2b5773bd8))
> **Evidence:** critic-verdicts.md: US1473 REJECT round 2, brief fc446aa4cd04.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-22T02:42:03Z

## Summary

US1473's round-two qa REJECT (fc446aa4cd04-618f15f8) found CR0793's release-lane Before row claimed 6381 executable criteria over 2770 Done stories and Fixed bugs, a count its unnamed script could not reproduce: it included Closed bugs and a loose regex. The count is corrected to 6273 executable (1063 manual) over 2682 units, by 5b5e27ce0's own `verify_ac.parse_story`, and the method is named in the CR, but the correction has had no independent review because US1473 is at the review cap.

## Reach

- sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md

## Steps to Reproduce

Read CR0793's Release verify lane: before and after section and re-count the Before row's criteria by the method it names.

## Proposed Fix

An independent reviewer re-counts the Before row by the named method and checks each figure against its source; on agreement US1473's criteria are met under the reworded AC3.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every figure in a CR's measurement table reproduces from the source it names.
- [ ] **AC2** The behaviour described is corrected: US1473's round-two qa REJECT (fc446aa4cd04-618f15f8) found CR0793's release-lane Before row claimed 6381 executable criteria over 2770 Done stories and Fixed...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read CR0793's Release verify lane: before and after section and re-count the Before row's criteria by the method it names.
- [ ] **AC4** The proposed fix lands, pinned by a test: An independent reviewer re-counts the Before row by the named method and checks each figure against its source; on agreement US1473's criteria are met under...

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
