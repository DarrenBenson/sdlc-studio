# BG2163: BG2147 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/reference-scripts-domain.md, docs/engineering-leaders.md, changelog.d/BG2163.md, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/reference-sprint.md, sdlc-studio/trd.md, sdlc-studio/prd.md, .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG2147.md
> **Origin:** gap (BG2147)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:48:10Z

## Summary

BG2147 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] a small change vanishes from the pack when its unit takes the path a second time in the same release, so AC4 fails: `_closed_since` (evidence\_pack.py:677-698) overwrites `closed` at each close and returns only the last. Steps run: release 6.3.0 tagged, BG0010 closed on the path, reopened, closed on the path again, `release_cut.py evidence-pack`. The section has one BG0010 entry, with the second close and the second base. The first close and its commit are named nowhere, though that code ships with no report or signature. The same rule was there at 2489cb68d and round 1 did not name it; [gap] two of the round 1 mutants still survive `SmallChangeSectionTests`: dropping the bare-tag spelling in `_release_commit`, and dropping `CONFIG_REL` from the scratch root; [gap] a unit whose file was deleted after its close reads "Since that close the unit was reopened: it is gone in this release", but it was not reopened (evidence\_pack.py, `_small_changes`)

## Reach

- `.claude/skills/sdlc-studio/scripts/evidence_pack.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py`
- .claude/skills/sdlc-studio/reference-evidence-schema.md
- .claude/skills/sdlc-studio/reference-scripts-domain.md
- docs/engineering-leaders.md
- changelog.d/BG2147.md
- `.claude/skills/sdlc-studio/scripts/release_cut.py`
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py`
- .claude/skills/sdlc-studio/reference-sprint.md
- sdlc-studio/trd.md
- sdlc-studio/prd.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2147 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2147 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2147 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_every_close_since_the_release_is_named_and_none_before_it
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] a small change vanishes from the pack when its unit takes the path a second time in the same release, so AC4 fails: `_closed_since` (evidence\_pack.py:677-698) overwrites `closed` at each close and returns only the last. Steps run: release 6.3.0 tagged, BG0010 closed on the path, reopened, closed on the path again, `release_cut.py evidence-pack`. The section has one BG0010 entry, with the second close and the second base. The first close and its commit are named nowhere, though that code ships with no report or signature. The same rule was there at 2489cb68d and round 1 did not name it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_every_close_since_the_release_is_named_and_none_before_it
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] two of the round 1 mutants still survive `SmallChangeSectionTests`: dropping the bare-tag spelling in `_release_commit`, and dropping `CONFIG_REL` from the scratch root
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_an_untagged_or_unreadable_previous_release
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] a unit whose file was deleted after its close reads "Since that close the unit was reopened: it is gone in this release", but it was not reopened (evidence\_pack.py, `_small_changes`)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_every_close_since_the_release_is_named_and_none_before_it
- [ ] **AC5** BG2147 AC1 still passes: Every change a release ships is either in its evidence pack or named there as left out: a small-change unit that reached a delivered terminal since the previous release is listed with its commit and review, under a heading that says no run report or signature covers it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_since_the_last_release_is_listed
- [ ] **AC6** BG2147 AC2 still passes: A pack with none says so, one closed before the previous release is not listed, and a pack written under an earlier annex version still passes its check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_none_an_older_one_and_an_older_pack
- [ ] **AC7** BG2147 AC3 still passes: A small change made to a unit a named report also delivered is listed, and the entry says that the report's signature does not cover it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_after_a_signed_run_is_listed_as_unsigned
- [ ] **AC8** BG2147 AC4 still passes: A small change that closed since the previous release stays listed when its unit is later reopened or taken by a run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_later_reopened_or_taken_by_a_run_is_still_listed

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
