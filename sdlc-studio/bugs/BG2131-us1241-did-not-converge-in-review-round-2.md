# BG2131: US1241 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py, changelog.d/BG2131.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (US1241)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:22:33Z

## Summary

US1241 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the brief still names the builder's own family when the only lane run staged nothing: `builder_of` falls back to the latest run when none staged (lib/lanes.py:2740), and that answer hides the recorded `author-model` the brief would otherwise use (critic.py `_dispatch_block`). Executed: one codex record on gpt-5.4 with `staged: []` and a verdict row recording `author-model:claude-opus-5-5` make the brief say to use "--harness claude --model claude-sonnet-5.5 (anthropic, where the builder's gpt-5.4 is openai)". AC1 fails on a line naming the builder's own family. Repair: a run whose record says `staged: []` names no builder, so the recorded author model or "not recorded" stands, with a test for each; [gap] AC4 says the brief states plainly that "this harness offers one model", and the brief now says "the project declares no other model (routing.models is empty)", with the test asserting the criterion's words are absent (test\_reviewer\_family\_dispatch.py). The new sentence is the true one and answers this seat's round-one finding, so the criterion's wording needs amending by its owner rather than the code

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- .claude/skills/sdlc-studio/reference-review.md
- `.claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py`
- changelog.d/US1241.md
- tools/test-noise-baseline.json

## Steps to Reproduce

1. Read the round 2 REJECT of US1241 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1241 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1241 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] the brief still names the builder's own family when the only lane run staged nothing: `builder_of` falls back to the latest run when none staged (lib/lanes.py:2740), and that answer hides the recorded `author-model` the brief would otherwise use (critic.py `_dispatch_block`). Executed: one codex record on gpt-5.4 with `staged: []` and a verdict row recording `author-model:claude-opus-5-5` make the brief say to use "--harness claude --model claude-sonnet-5.5 (anthropic, where the builder's gpt-5.4 is openai)". AC1 fails on a line naming the builder's own family. Repair: a run whose record says `staged: []` names no builder, so the recorded author model or "not recorded" stands, with a test for each
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_a_run_that_staged_nothing_leaves_the_recorded_author_model_to_stand
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] AC4 says the brief states plainly that "this harness offers one model", and the brief now says "the project declares no other model (routing.models is empty)", with the test asserting the criterion's words are absent (test\_reviewer\_family\_dispatch.py). The new sentence is the true one and answers this seat's round-one finding, so the criterion's wording needs amending by its owner rather than the code
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** US1241 AC1 still passes: With the setting on, the brief names where to dispatch the reviewer
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_the_brief_names_a_harness_and_model_of_another_family
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1241 AC2 still passes: With the setting off, the brief carries no dispatch line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_no_dispatch_line_when_the_setting_is_any
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1241 AC3 still passes: Where no other family can be named, the brief says so
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_an_unknown_builder_family_names_no_dispatch
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1241 AC4 still passes: Single-model harness (D0694): no other model to name
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_dispatch.py::ReviewerFamilyDispatchTests::test_a_single_model_harness_names_no_dispatch_and_falls_back_to_nothing
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
