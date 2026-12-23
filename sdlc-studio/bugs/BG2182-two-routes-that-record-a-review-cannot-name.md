# BG2182: Three routes that record a review cannot name its model, and two do not say so

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/help/arguments.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py, changelog.d/BG2182.md
> **Origin:** gap (BG2144)
> **Evidence:** BG2144's APPROVE (4373e06cd13d), recorded and not filed at the time
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:34Z

## Summary

`critic.py record` takes `--reviewer-model` and warns when a row's model reads `unknown`. `sprint.py lane accept` passes the warning on and has no flag to act on it. `artifact.py close --verdict --reviewer --author` writes a review row with no model and no warning. `transition.py set --verdict` does the same. All three rows count under no model family.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/artifact.py
- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Run `sprint.py lane accept` on a verdict file whose model cannot be read: the warning names a flag the command does not take.
2. Run `artifact.py close --verdict APPROVE --reviewer a --author b` on a story: the row holds no reviewer model and nothing says so.

## Proposed Fix

Give all three commands `--reviewer-model`, passed to the record, and print the same warning from both closes.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every command that records a review can name its model, and warns when it cannot tell
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_every_recording_command_can_name_the_model
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `critic.py record` takes `--reviewer-model` and warns when a row's model reads `unknown`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_every_recording_command_can_name_the_model
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Give all three commands `--reviewer-model`, passed to the record, and print the same warning from both closes.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_close_holds_the_model_to_a_plain_id
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test; `transition.py set --verdict` is a third route: title, summary, reach and fix widened to it |
| 2026-12-23 | Claude (v6.8 cut run) | Round 1 repair: both closes hold the value to a plain id as `critic.py record` does, and AC3 names that test |
