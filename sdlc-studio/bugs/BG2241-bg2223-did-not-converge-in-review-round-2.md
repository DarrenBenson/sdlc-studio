# BG2241: BG2223 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_refusal.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_brief.py, changelog.d/BG2241.md, .claude/skills/sdlc-studio/scripts/config.py, .claude/skills/sdlc-studio/scripts/lib/conventions.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_config.py, .claude/skills/sdlc-studio/scripts/tests/test_conventions.py
> **Origin:** gap (BG2223)
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T04:06:03Z

## Summary

BG2223 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 is still not met by a refusal of `critic.py brief`: with `personas.standard: zzsecret` in `sdlc-studio/.config.yaml` and a qa seat card that breaks the persona standard (no Pushes Back When or Shadow section), `critic.py brief --unit US0101 --seat qa` exits 2 and prints "personas.standard is 'zzsecret', which is neither block nor report, so it is read as block" on stderr, outside the fence that follows, with no file and no line. The print is persona\_review.py:670, reached through persona\_resolve.py:99, so `persona_resolve.py resolve --seat qa` prints it too, and critic.py:9266 makes the same call for a persona's approach brief. The base did the same, so this is a print the unit missed, and changelog.d/BG2223.md's "A brief command no longer prints the text of a settings file it cannot read or use" stays false. The repair is to name the place with `settings_place`, as the other settings now do, with a case in SettingsRefusalTests that uses a card below the standard

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_brief_mutant_replay_opt_in.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_refusal.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_brief.py`
- changelog.d/BG2223.md
- .claude/skills/sdlc-studio/scripts/config.py
- .claude/skills/sdlc-studio/scripts/lib/conventions.py

## Steps to Reproduce

1. Read the round 2 REJECT of BG2223 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2223 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2223 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 is still not met by a refusal of `critic.py brief`: with `personas.standard: zzsecret` in `sdlc-studio/.config.yaml` and a qa seat card that breaks the persona standard (no Pushes Back When or Shadow section), `critic.py brief --unit US0101 --seat qa` exits 2 and prints "personas.standard is 'zzsecret', which is neither block nor report, so it is read as block" on stderr, outside the fence that follows, with no file and no line. The print is persona\_review.py:670, reached through persona\_resolve.py:99, so `persona_resolve.py resolve --seat qa` prints it too, and critic.py:9266 makes the same call for a persona's approach brief. The base did the same, so this is a print the unit missed, and changelog.d/BG2223.md's "A brief command no longer prints the text of a settings file it cannot read or use" stays false. The repair is to name the place with `settings_place`, as the other settings now do, with a case in SettingsRefusalTests that uses a card below the standard
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** BG2223 AC1 still passes: No refusal of a brief command quotes the text of a settings file it could not read or use: it names the file, and the line where there is one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py::SettingsRefusalTests::test_a_settings_file_that_cannot_be_read_is_named_and_not_quoted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
