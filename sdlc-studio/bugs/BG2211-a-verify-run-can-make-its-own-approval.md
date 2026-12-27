# BG2211: A verify run can make its own approval stale where a Unicode line separator stands before a heading mark

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/BG2211.md
> **Origin:** regression (BG2210)
> **Evidence:** the second qa review of BG2210, sdlc-studio/reviews/verdicts/BG2210/77f7003df2f6-15aa41c9.txt
> **Distinct-from:** BG2210
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T14:31:01Z

## Summary

`verify_ac.py run` writes a page back with a Unicode line separator turned into a newline. Where the separator stands just before `##` text inside the criteria, that text becomes a real heading, the criteria section then ends there, and a small change's close is refused although nobody changed the criteria. It fails safe: approving again clears it, and no page here has the shape. The same review found two unpinned halves of the section reader: that a later plain criteria heading is shown, and that the reading of a page whose fence never closes keeps its first line's indentation.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Give a small change a criterion holding a Unicode line separator (U+2028) directly before `##` and more text.
2. Record an approving review, then run `verify_ac.py run --id <id>`.
3. Close the unit: the close is refused as a change of criteria.

## Proposed Fix

Write the page back with its own line ends, and add the two missing tests.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A verify run writes back each break that only Unicode calls one: what stands after it never becomes a line, also where the run takes evidence out, and the stamp the run writes is read back, also at the end of a page
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_run_leaves_a_break_only_unicode_knows_as_it_stands
- [ ] **AC2** A small change whose criteria hold such a break before a heading mark still closes after a run, and a clause taken out is still refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_run_leaves_a_break_only_unicode_knows_as_it_stands
- [ ] **AC3** A later plain criteria heading is shown in a brief, and the reading of a page whose fence never closes keeps its first line's indentation, each held by a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefCriteriaTests::test_the_first_heading_is_shown_only_when_it_says_more

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests. Not covered: where the break stands before the first criterion, the ready check for `Fixed` still reads it as a heading and refuses, as it did before |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: a page that ends on such a break, and evidence that holds one. AC1 names these breaks alone: a page with Windows line ends is still written back with plain ones, as before |
| 2026-12-24 | Claude (v6.8 run 5) | Round 2 review: the rest of the criterion's own first line is not read as a bullet either |
| 2026-12-26 | Claude (v6.9) | The unreviewed repair brought onto main, with a test that runs twice over a heading and a fence mark after the break on the check's line |
