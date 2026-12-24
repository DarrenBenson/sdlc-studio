# BG2208: A small change whose only criteria heading sits in a code fence can drop a clause after approval

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py
> **Origin:** gap (BG2183)
> **Evidence:** the qa review of BG2183, sdlc-studio/reviews/verdicts/BG2183/feca85baaa76-7cfa1819.txt
> **Distinct-from:** BG2183
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T12:53:42Z

## Summary

BG2183 holds a small change to the criteria its review approved by a digest of the lines under the criteria heading. `small_change.criteria_token` asks `verify_ac.has_criteria_section` whether the page has one, and that answers yes for a heading inside a code fence. The digest then opens no section, and the runner reads no criterion there either, so it holds nothing. The brief still shows the text after the heading. A clause can be dropped after the approval and the unit still closes on a ticked criterion. `validate.py check` refuses such a page, and no page in this repository has the shape.

## Reach

- `.claude/skills/sdlc-studio/scripts/small_change.py`

## Steps to Reproduce

1. Give a bug on the small-change path a page whose only `## Acceptance Criteria` heading is inside a code fence, with its criterion and a clause under it elsewhere.
2. Take it to an independent APPROVE.
3. Drop the clause and set the bug Fixed: it closes.

## Proposed Fix

Read the criteria wherever they sit when no heading outside a fence opens a section.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every clause a review brief shows under the criteria is part of the record a small change's close is held to, whatever headings the page has
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_clause_the_brief_showed_is_compared_whatever_the_headings
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** What a run or a close writes, and a note under another heading, is still no change
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_what_a_run_and_a_close_write_is_no_change .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_clause_the_brief_showed_is_compared_whatever_the_headings
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests |
