# BG1905: BG1884 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py, .claude/skills/sdlc-studio/help/lessons.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lessons.py
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9J4FZ - raised during the run, 2026-12-11T14:06:27Z

## Summary

BG1884 was rejected at round 2, the review cap, by qa-seat-BG1884 (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] a triple-backtick fence that holds a blank line no longer exempts the template syntax inside it: the repair's blank-line guard `(?:(?!\n[ \t]*\n).)+?` in \_CODE\_SPAN\_RE (lessons.py:250) applies to fences as well as inline spans, so the body "Fenced:" then a fence holding `{{ user.name }}` (the value has inner spaces), a blank line and "more" is refused with ['{{ user.name }}'] at main 4f7922d59, where the round-1 regex at 21e104344300 wrote it (outside list empty, run by execution). A multi-line Jinja snippet with a blank line between blocks is refused the same way. This contradicts the repair's own docstring (lessons.py:256, a placeholder "inside a code span, which includes a triple-backtick fence" passes) and the help line telling authors to quote template syntax in backticks. AC1's fenced subtest and WriterAndLintAgreeTests.ACCEPTED hold no blank line, so the suite stays green. The fix is to match a backtick fence as a block before the inline-span rule, and pin a fence with a blank line in AC1's accepted shapes; [gap] WriterAndLintAgreeTests (test\_lessons\_placeholders.py) asserts the writer's rule and \_lint agree, but \_lint is defined as a call to that same function, so the two assertions agree by construction. The real pin of the round-1 defect is the shipped-lesson test calling \_lint, which holds because no shipped lesson yet quotes a placeholder

## Steps to Reproduce

1. Read the round 2 REJECT of BG1884 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1884 again in a later run.

## Acceptance Criteria

- [ ] **AC1** The round 2 REJECT finding no longer holds: BLOCKING: [regression] a triple-backtick fence that holds a blank line no longer exempts the template syntax inside it: the repair's blank-line guard `(?:(?!\n[ \t]*\n).)+?` in \_CODE\_SPAN\_RE (lessons.py:250) applies to fences as well as inline spans, so the body "Fenced:" then a fence holding `{{ user.name }}` (the value has inner spaces), a blank line and "more" is refused with ['{{ user.name }}'] at main 4f7922d59, where the round-1 regex at 21e104344300 wrote it (outside list empty, run by execution). A multi-line Jinja snippet with a blank line between blocks is refused the same way. This contradicts the repair's own docstring (lessons.py:256, a placeholder "inside a code span, which includes a triple-backtick fence" passes) and the help line telling authors to quote template syntax in backticks. AC1's fenced subtest and WriterAndLintAgreeTests.ACCEPTED hold no blank line, so the suite stays green. The fix is to match a backtick fence as a block before the inline-span rule, and pin a fence with a blank line in AC1's accepted shapes
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC2** The round 2 REJECT finding no longer holds: [gap] WriterAndLintAgreeTests (test\_lessons\_placeholders.py) asserts the writer's rule and \_lint agree, but \_lint is defined as a call to that same function, so the two assertions agree by construction. The real pin of the round-1 defect is the shipped-lesson test calling \_lint, which holds because no shipped lesson yet quotes a placeholder
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** BG1884 AC1 still passes: Given a lesson body quoting template syntax in a code span, when lessons add --global runs, then the lesson is written
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_accepts_quoted_template_syntax
  - **Verified:** yes (2026-12-13)
- [ ] **AC4** BG1884 AC2 still passes: Given a lesson carrying one of the template's own unfilled section placeholders, then it is still refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_refuses_a_template_section_placeholder
  - **Verified:** yes (2026-12-13)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | sdlc-studio | Filed |
