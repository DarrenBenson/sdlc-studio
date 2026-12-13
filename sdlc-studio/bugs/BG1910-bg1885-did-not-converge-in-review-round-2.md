# BG1910: BG1885 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9J4FZ - raised during the run, 2026-12-11T16:43:18Z

## Summary

BG1885 was rejected at round 2, the review cap, by qa-seat-BG1885 (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] `_is_filed` reduces the Status with the static `sdlc_md.STATUS_VOCAB[found[1]]` (critic.py:2694) instead of `sdlc_md.status_vocab(found[1], repo_root)`, so on a schema v3 project, where `file_finding` files every new bug and change request at status `inbox` (file\_finding.py:2742), and on any project that declares an extra status under `status_vocab.<type>`, `canonical_status` returns None and an item citing that open bug is read as unfiled, which breaks AC3 there (probe in a detached worktree with `schema_version: 3` and an extra `Gated` bug status: `(BG0777)` at `inbox` and `(BG0778)` at `Gated` both returned finding, `Open` returned filed; at the unit's base and at round 1 both read as filed); swapping in `status_vocab(found[1], repo_root)` turns both to filed with all 9 tests still green, so no test pins the v3 or project-extension case either

## Steps to Reproduce

1. Read the round 2 REJECT of BG1885 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1885 again in a later run.

## Acceptance Criteria

- [ ] **AC1** The round 2 REJECT finding no longer holds: BLOCKING: [regression] `_is_filed` reduces the Status with the static `sdlc_md.STATUS_VOCAB[found[1]]` (critic.py:2694) instead of `sdlc_md.status_vocab(found[1], repo_root)`, so on a schema v3 project, where `file_finding` files every new bug and change request at status `inbox` (file\_finding.py:2742), and on any project that declares an extra status under `status_vocab.<type>`, `canonical_status` returns None and an item citing that open bug is read as unfiled, which breaks AC3 there (probe in a detached worktree with `schema_version: 3` and an extra `Gated` bug status: `(BG0777)` at `inbox` and `(BG0778)` at `Gated` both returned finding, `Open` returned filed; at the unit's base and at round 1 both read as filed); swapping in `status_vocab(found[1], repo_root)` turns both to filed with all 9 tests still green, so no test pins the v3 or project-extension case either
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC2** BG1885 AC1 still passes: Given a pre-existing item whose text contains CRC32 and no bug id, when `carried_split` runs, then the item is a finding
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_a_crc32_is_not_a_filing
  - **Verified:** yes (2026-12-13)
- [ ] **AC3** BG1885 AC2 still passes: Given a pre-existing item that names an id in passing or cites a Fixed bug, then the item is a finding
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_in_passing_or_fixed_id_is_not_a_filing
  - **Verified:** yes (2026-12-13)
- [ ] **AC4** BG1885 AC3 still passes: Given a pre-existing item citing an open bug, then it is still set apart as filed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_open_bug_citation_is_a_filing
  - **Verified:** yes (2026-12-13)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Filed |
