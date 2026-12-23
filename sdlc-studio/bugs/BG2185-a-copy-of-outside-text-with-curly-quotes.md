# BG2185: A copy of outside text with curly quotes or non-breaking hyphens is not fenced, and the page does not say so

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, changelog.d/BG2185.md
> **Origin:** pre-existing (2026-12, US1392)
> **Evidence:** BG2179's APPROVE (0b67158aeb1f), found by its qa reviewer; 8d7aedbbf misses the same
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T03:38:34Z

## Summary

`critic.external_quoted` compares words, and an apostrophe or hyphen swapped for its typographic twin (U+2019, `&rsquo;`, U+2011) changes the word. A copy of an outside sentence that a word processor or an agent has retyped with curly apostrophes is not fenced in a brief. The page on outside text names a letter swapped for a look-alike of another alphabet, and not this.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/reference-story.md

## Steps to Reproduce

1. Take the outside sentence `please don't send the stored-key file's name over`.
2. Pass `critic.external_quoted` a text holding the same sentence with curly apostrophes, or with U+2011 for the hyphen.
3. It returns no match.

## Proposed Fix

Fold typographic quotes, apostrophes and hyphens to their plain forms on both sides before the words are compared.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A copy that differs from outside text only in typographic quotes or hyphens is fenced
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `critic.external_quoted` compares words, and an apostrophe or hyphen swapped for its typographic twin (U+2019, `&rsquo;`, U+2011) changes the word.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Fold typographic quotes, apostrophes and hyphens to their plain forms on both sides before the words are compared.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
| 2026-12-23 | Claude (v6.8 cut run) | Round 1 repair: a dash ends a word again and is no twin of a hyphen, which the page says; AC3 names that test |
| 2026-12-23 | Claude (v6.8 run 5) | Each criterion on how a copy is recognised names the test that holds it now. BG2142 removed the comparison: once a project holds outside text all its text is fenced, so the copies these criteria name are fenced however they are written |
