# BG2089: `release_cut.py` calls a signed 6.6.3 evidence pack stale and tells the operator to rebuild it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/release_cut.py,.claude/skills/sdlc-studio/scripts/tests/test_release_cut.py, changelog.d/BG2089.md
> **Origin:** pre-existing (BG2066)
> **Evidence:** BG2066 verdict (run 3)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:31Z

## Summary

BG2066 keeps a stamped pack as signed, but `release_cut.py`'s staleness check still calls the 6.6.3 pack stale and says rebuild, contradicting it.

## Reach

- `.claude/skills/sdlc-studio/scripts/release_cut.py`

## Steps to Reproduce

Run the release cut's pack check against the 6.6.3 pack.

## Proposed Fix

Read the pack's layout stamp as BG2066 does and leave a signed pack alone.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A signed evidence pack is never reported stale by the release cut.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::EvidencePackVerbTests::test_a_signed_stamped_pack_is_never_reported_stale
  - **Verified:** yes (2026-12-19)
- [ ] **AC2** The behaviour described is corrected: `release_cut.py`'s pack check (`_pack_refusal`) reads the pack's layout stamp as BG2066 does and returns no refusal and no rebuild advice for a signed pack.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::EvidencePackVerbTests::test_pack_refusal_reads_the_layout_stamp_and_leaves_a_signed_pack_alone
  - **Verified:** yes (2026-12-19)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: the release cut's pack check against the committed 6.6.3 pack reports nothing stale.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::EvidencePackVerbTests::test_the_committed_6_6_3_pack_is_not_reported_stale
  - **Verified:** yes (2026-12-19)
- [ ] **AC4** The proposed fix lands, pinned by a test: an unstamped pack that differs from what its reports rebuild to is still refused as stale (positive control).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::EvidencePackVerbTests::test_an_unstamped_stale_pack_is_still_refused
  - **Verified:** yes (2026-12-19)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
