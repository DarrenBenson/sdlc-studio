# BG2147: A release's evidence pack leaves out every fix that took the small-change path, and does not say so

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/reference-scripts-domain.md, docs/engineering-leaders.md, changelog.d/BG2147.md, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/reference-sprint.md, sdlc-studio/trd.md, sdlc-studio/prd.md
> **Origin:** gap (US1051)
> **Evidence:** five-leg review before v6.8.0, PERSONA-1
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:19Z

## Summary

`evidence_pack.build_pack` reads its units from the signed reports it is named, and the small-change path files no report. A fix that took the path ships in the release and appears nowhere in the pack, although the engineering leaders page tells a change board that the pack states what changed for each change.

## Reach

- `.claude/skills/sdlc-studio/scripts/evidence_pack.py`
- `.claude/skills/sdlc-studio/scripts/release_cut.py`

## Steps to Reproduce

1. Close a bug through the small-change path after the last release.
2. Build the next release's pack with `release_cut.py evidence-pack`.
3. The pack does not name the bug, and nothing in it says that other changes shipped.

## Proposed Fix

List the units carrying `Small-change` that reached a delivered terminal since the previous release, under their own heading, each with its commit, its review and the words that no run report or signature covers it. Say the same on the leaders page, the annex and the pack reference.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every change a release ships is either in its evidence pack or named there as left out: a small-change unit that reached a delivered terminal since the previous release is listed with its commit and review, under a heading that says no run report or signature covers it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_since_the_last_release_is_listed
- [ ] **AC2** A pack with none says so, one closed before the previous release is not listed, and a pack written under an earlier annex version still passes its check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_none_an_older_one_and_an_older_pack
- [ ] **AC3** A small change made to a unit a named report also delivered is listed, and the entry says that the report's signature does not cover it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_after_a_signed_run_is_listed_as_unsigned
- [ ] **AC4** A small change that closed since the previous release stays listed when its unit is later reopened or taken by a run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SmallChangeSectionTests::test_a_small_change_later_reopened_or_taken_by_a_run_is_still_listed

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
| 2026-12-22 | Claude (v6.8 run 5) | AC3 and AC4 added for the round 1 REJECT |
