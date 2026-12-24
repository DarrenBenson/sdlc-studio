# BG2210: A brief shows a quoted example in place of the criteria when a fence holds the heading first

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the qa review of BG2208, sdlc-studio/reviews/verdicts/BG2208/798871caf3b8-99786fda.txt
> **Distinct-from:** BG2208
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T13:30:46Z

## Summary

`critic._brief_criteria` takes the first `## Acceptance Criteria` heading on a page, inside a code fence or not. On a page that quotes the heading in a fence above its real section, a review brief shows the text after the quote as the criteria and leaves out all or some of the real ones. `validate.py check` accepts the page. One page here has the shape, BG0290, which is closed. Two smaller effects follow from it on the small-change path since BG2208: an edit to the text after the quote is refused as a change of criteria, and so is a tick on a page whose only criteria heading is fenced, which the validator refuses.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Give a story a Summary that quotes `## Acceptance Criteria` inside a code fence, with its real section below.
2. Run `critic.py brief --unit <id> --seat qa`.
3. The criteria section of the brief holds the text after the quote, and not the story's criteria.

## Proposed Fix

Find the heading by the runner's walk, which passes over fenced lines, and read the same section in the brief and in the small-change digest.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A brief shows every criterion the runner runs, whatever the page quotes in a code fence
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefCriteriaTests::test_a_quoted_heading_never_stands_for_the_criteria .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefCriteriaTests::test_the_first_heading_is_shown_only_when_it_says_more
  - **Verified:** yes (2026-12-24)
- [ ] **AC2** A page with no criteria heading outside a fence, or a fence that never closes, still has its criteria shown
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefCriteriaTests::test_a_page_with_no_heading_outside_a_fence_still_shows_its_criteria
  - **Verified:** yes (2026-12-24)
- [ ] **AC3** The small-change digest reads what the brief shows: any change to it is refused, and what a run or a close writes is none
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_every_way_the_criteria_change_is_refused .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_what_a_run_and_a_close_write_is_no_change .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::ApprovedCriteriaTests::test_a_clause_the_brief_showed_is_compared_whatever_the_headings
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their tests; `verify_ac.py` holds the walk and `small_change.py` reads the brief's text, so both join the Affects |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: the section keeps its first line's indentation, a heading that says more than its two words is shown, and a page with no heading is read past a quoted one |
