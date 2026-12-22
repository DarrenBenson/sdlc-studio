# BG2124: The whole-suite lint advice names npx Verify forms the verifier refuses

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py, changelog.d/BG2124.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py
> **Origin:** regression (US1466 (d451f8dc8))
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-22T04:26:56Z

## Summary

`verify_ac.py` lint answers a whole-suite Verify line with advice to write `npx vitest run <file> -t "name"` or `npx playwright test --grep @tag` (`_WHOLE_SUITE_NARROWER`). `verify_ac.py` run refuses both as `unrecognised verifier 'npx'`, exit code 2. The forms that run are `vitest <file> -t "name"` and `shell npx playwright test --grep @tag`. An author who takes the lint's advice gets a red criterion. Found by the full-depth review of US1467, whose story template teaches the same two forms.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- .claude/skills/sdlc-studio/templates/core/story.md

## Steps to Reproduce

Give a story a Verify line `npx vitest run a.test.ts -t "x"`, the form the lint advises, and run verify_ac.py run --id on it: kind invalid, exit code 2.

## Proposed Fix

Name the accepted forms in `_WHOLE_SUITE_NARROWER`, and pin each advised form by putting it through the verifier's own parser.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every Verify form `verify_ac.py lint` advises for a whole-suite line, and every one the story template's Verify note teaches, is one the verifier's own parser accepts. Fails on: an advised `npx vitest` or `npx playwright` line, which the run refuses as an unrecognised verifier
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py::AdvisedFormsTests::test_every_advised_form_is_accepted_by_the_verifier
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
