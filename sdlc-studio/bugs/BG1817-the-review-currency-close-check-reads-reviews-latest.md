# BG1817: The review-currency close check reads reviews/LATEST.md as current after a commit that changed only its close-status block, so a sign's stamp clears review debt no review paid

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** gate.py `_review_current` (`latest_dt` from `review_prep._modified_iso`) and `_only_close_status_block_differs`; a consuming project's unified review of 2026-12-06 read the lane at its sign commit and got count 0
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-06T11:21:48Z

## Summary

gate.py `_review_current` takes the anchor's time from the last commit touching reviews/LATEST.md (`review_prep._modified_iso`) and calls an artefact stale only when that time AND the review record both say so. `sprint sign` commits a change to the close-status block alone, which moves the anchor time past every artefact the run changed. The lane then reports 'current with all artefacts' while the prose is from an older review. `_only_close_status_block_differs` already exempts an uncommitted stamp; a committed one is not exempted.

## Steps to Reproduce

In a consuming project on 6.6.0: run a unified review, change artefacts over a run, close and sign it without re-running the review. Read `gate._review_current` at the sign commit: count 0, 'current with all artefacts'. Seen in a consuming project with 145 artefact files changed since the anchor's prose was written.

## Proposed Fix

Date the anchor from the last commit that changed LATEST.md outside its close-status block, and fall back to the current behaviour when git cannot tell.

## Acceptance Criteria

- [ ] **AC1** Given a review anchor whose last commit changed only its close-status block, and an artefact changed after the review's prose commit, when the review-currency lane runs, then it reports that artefact stale
- [ ] **AC2** Given an anchor whose prose was re-written after the artefact changed, when the lane runs, then it reports current

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
