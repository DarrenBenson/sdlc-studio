# BG2176: A copy of outside text with invisible characters inside its words prints outside the fence

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2176.md, .claude/skills/sdlc-studio/reference-story.md
> **Origin:** gap (BG2142)
> **Evidence:** product seat's goal judgement at the close of RUN-01MAESWE
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T21:27:21Z

## Summary

`critic._words` compares a copy word by word and keeps characters that print as nothing, such as a zero-width space or a soft hyphen. A copy of an external unit's sentence with one of them inside a word is not matched, so it prints as the project's own text in a brief. It takes a copy that differs from its source in characters nobody can see.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Give an external unit an eleven-word sentence.
2. Copy it into an own unit's criterion with a zero-width space (U+200B) inside two of the words.
3. Run `critic.py brief` for the own unit: the sentence prints outside any fence.

## Proposed Fix

Drop the characters that print as nothing from both sides, and store accented letters one way, before the words are compared.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A copy that differs from its source only in characters that print as nothing, or in how an accented letter is stored, is fenced as its source is. A letter swapped for a look-alike of another alphabet is outside this
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** A copy or its source marked up another way is fenced too: a markdown mark, an HTML tag or a comment inside a word, or a link on some or part of its words. What a link's title says is still compared. Markup that a quote's or a list's own marks break in two is outside this
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Drop the characters that print as nothing from both sides, and store accented letters one way, before the words are compared.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed: the promise covers characters that print as nothing and the two ways an accented letter is stored, and says look-alike letters are outside it |
| 2026-12-22 | Claude (v6.8 run 5) | AC2 widened to the markdown cases the qa goal seat drove: marks inside a word, and links |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: the list of cases became one rule. Each text is compared as written, so nothing fenced before is lost, and as rendered, so tags with attributes, comments and links on part of a word are seen through. The test holds each case the seat named |
| 2026-12-22 | Claude (v6.8 run 5) | Carried at the review cap as BG2178, repaired with it. AC2 states its one limit |
| 2026-12-23 | Claude (v6.8 run 5) | Each criterion on how a copy is recognised names the test that holds it now. BG2142 removed the comparison: once a project holds outside text all its text is fenced, so the copies these criteria name are fenced however they are written |
