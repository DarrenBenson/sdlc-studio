# BG2223: A settings file the tool cannot read has part of its text quoted outside a fence

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_refusal.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_brief.py, changelog.d/BG2223.md, .claude/skills/sdlc-studio/scripts/config.py, .claude/skills/sdlc-studio/scripts/lib/conventions.py, .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_standard_mode.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** BG2142's last QA review, 7041fc474ded-20b90f41
> **Distinct-from:** BG2142
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:26:38Z

## Summary

When `sdlc-studio/.config.yaml` is not valid YAML, or `review.solution_review.panel` in it is not a list, the refusal of `critic.py brief` quotes part of the file's text on stderr, outside any fence. The settings are the operator's own and none of the sources the fence promises to cover, so no criterion of BG2142 fails.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. In a project that holds a stamped artefact, write `review: [` and a line with a marked phrase to `sdlc-studio/.config.yaml`.
2. Run `critic.py brief --unit <id> --seat qa`: stderr quotes the phrase.

## Proposed Fix

Name the file and the line number alone, as the warning about a damaged verdict row does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No refusal of a brief command quotes the text of a settings file it could not read or use: it names the file, and the line where there is one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py::SettingsRefusalTests::test_a_settings_file_that_cannot_be_read_is_named_and_not_quoted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
| 2026-12-26 | Claude (v6.9) | A mistyped `personas.standard` is named by key, file and line. `persona_review.py` and its mode test added to the files touched |
