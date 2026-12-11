# BG1899: Four Run A fixes leave surviving mutants: `brief_line` fields, footprint agreement, the signer check and a borrowed criterion expression

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, changelog.d/BG0984.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py
> **Severity:** Low
> **Points:** 2
> **Evidence:** Run A reviews of BG0977, BG1276, BG1466, BG1860, BG1840, BG0984 and BG1839 (RUN-01M9G9F2), gap

## Summary

Each fix shipped with its behaviour right but a gap the suite does not kill. BG0977: four `status.py` `brief_line` fields are unpinned (the review count, the reviews segment, an epics and stories percentage swap, the epic total written as the story total). BG1276: the AC2 agreement test is consistent by construction, so a semicolon-splitting reimplementation of the footprint counter survives. BG1466: the AC1 test skips its schema-row check when the figure equals the signature's value, so a mutant writing the signer into the record survives. BG0984: a criterion edited to match another criterion's existing expression reads as unchanged and keeps its stale Verified date and Evidence; the BG0984 changelog fragment should name the case. The BG1860 nested-bullet, BG1840 Deps-spelling and BG1839 substring-status mutants ride with the behaviour bugs filed for those lines in the same batch.

## Steps to Reproduce

Run `mutation.py` on each named function with its unit's tests: each named mutant survives.

## Proposed Fix

Add one killing assertion per mutant in the unit's existing test file; for BG0984 compare a criterion's expression with its own previous expression (by position or criterion id), not with any expression the previous run saw, and name the case in the fragment.

## Acceptance Criteria

- [ ] **AC1** BG0977: each `brief_line` field (review count, reviews segment, epics and stories percentages, story total) is pinned so its mutant fails
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::BriefLineFieldTests::test_each_brief_line_field_is_pinned
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** BG1276: the footprint agreement test fails for a counter that splits Affects on semicolons
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::FootprintAgreementMutantTests::test_a_semicolon_splitting_counter_disagrees
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** BG1466: the signer-in-record mutant is killed even when the figure equals the signature's value
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::SignerNeverInRecordTests::test_the_signer_never_reaches_the_record
  - **Verified:** yes (2026-12-11)
- [ ] **AC4** BG0984: a criterion edited to match another criterion's existing expression is restamped, not kept with its stale date and Evidence
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py::RestampTests::test_an_expression_borrowed_from_another_criterion_is_restamped
  - **Verified:** yes (2026-12-11)

## Impact

No user-visible defect beyond the BG0984 case; each gap lets a regression in the named line pass the suite.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
