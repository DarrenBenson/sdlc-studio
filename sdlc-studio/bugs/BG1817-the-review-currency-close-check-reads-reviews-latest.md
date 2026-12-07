# BG1817: The review-currency close check reads reviews/LATEST.md as current after a commit that changed only its close-status block, so a sign's stamp clears review debt no review paid

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py, changelog.d/BG1817.md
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

Date the anchor from the last commit that changed LATEST.md outside its close-status block, and fall back to the current behaviour when git cannot tell. The same commit must also be the base the bookkeeping attribution diffs from (`_anchor_last_commit`, which `_close_owned_change_only` reads). Moving only the time is not enough: every artefact changed before the stamp commit then diffs empty from that commit, is excused as close bookkeeping, and the lane still reads count 0 ('current - the 1 artefact(s) newer than it changed only in close bookkeeping'), checked at HEAD with the time patched to the prose commit.

## Acceptance Criteria

- [ ] **AC1** Given a review anchor whose last commit changed only its close-status block, and an artefact changed after the review's prose commit, when the review-currency lane runs, then it reports that artefact stale, counted and named, not excused as close bookkeeping
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_ac1_a_stamp_only_anchor_commit_leaves_a_later_artefact_stale
  - **Verified:** yes (2026-12-07)
- [ ] **AC2** Given an anchor whose prose was re-written after the artefact changed, when the lane runs, then it reports current
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_ac2_control_an_anchor_rewritten_after_the_artefact_reads_current
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Filed |
| 2026-12-06 | audit ruling | Scheduled under D0696: fixed in the fast-CI sprint's bug lane and shipped in v6.6.1 at that sprint's close. |
| 2026-12-06 | design pass | Groomed: Verify lines for AC1-AC2; AC2 is the control and passes at HEAD. AC1 tightened to 'counted and named, not excused as close bookkeeping', and the Proposed Fix extended to the bookkeeping base commit, because a fix that moves only the anchor time still reads count 0. Affects: a new focused test module replaces the 5,892-line test_gate.py; changelog.d/BG1817.md added. Points kept at 2. Confirmed at HEAD: review commit, artefact commit, then a commit changing only the close-status block reads count 0, 'current with all artefacts'. |
