# BG2153: An upgrade leaves a project's agent cards at their old text and says nothing

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/migrate.py, .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/scripts/tests/test_migrate.py, .claude/skills/sdlc-studio/scripts/tests/test_init.py, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/reference-upgrade.md, .claude/skills/sdlc-studio/reference-scripts-upgrade.md
> **Origin:** gap (US1415)
> **Evidence:** five-leg review before v6.8.0, CODE-5
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:36Z

## Summary

`migrate.py` reports the version and the seats but not a project's copies of the sdlc-builder and sdlc-reviewer definitions, so an upgraded project keeps a reviewer card that lacks the rules on batches, fenced outside text and sleeps in tests. The briefs carry the fence note themselves, so guidance is lost and no gate is.

## Reach

- .claude/skills/sdlc-studio/scripts/migrate.py
- .claude/skills/sdlc-studio/scripts/init.py

## Steps to Reproduce

1. Upgrade an unedited 6.7.0 project and run `migrate.py --apply`.
2. Read `.claude/agents/sdlc-reviewer.md`: it still says it reviews one unit.

## Proposed Fix

Report each agent card that differs from the shipped template, and offer to rewrite one nobody edited.

## Acceptance Criteria

- [ ] **AC1 (invariant)** After `migrate`, a project knows which of its `.claude/agents` cards differ from the shipped ones: a copy of an older shipped text is refreshed by `--apply` and listed, and an edited one is left byte for byte and named with the `diff` to run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::AgentCardTests::test_a_card_nobody_edited_is_refreshed_and_an_edited_one_is_named
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** A current card and a missing one are not reported
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::AgentCardTests::test_a_current_or_missing_card_is_not_reported
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** A card that cannot be read or written is named, and is never listed as refreshed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::AgentCardTests::test_an_unreadable_or_unwritable_card_is_named
  - **Verified:** yes (2026-12-23)
- [ ] **AC4** The cards `init` renders for a harness in `agents.harnesses` are brought up to date the same way, and an edited one is named
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::AgentCardTests::test_the_cards_of_a_selected_harness_are_brought_up_to_date
  - **Verified:** yes (2026-12-23)
- [ ] **AC5** A template that changes without its hash being recorded fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::ShippedDefinitionTests::test_todays_definitions_are_the_last_recorded_ones
  - **Verified:** yes (2026-12-23)
- [ ] **AC6** `migrate` writes no agent card through a symbolic link, whether or not there is a file at its far end: a card that differs from the shipped or generated one there is named, as is a missing harness card, and `init` answers as it did before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::AgentCardTests::test_a_card_reached_through_a_link_is_named_and_never_written
  - **Verified:** yes (2026-12-23)
- [ ] **AC7** Every text a release shipped is recorded, so its unedited cards are refreshed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::ShippedDefinitionTests::test_no_released_definition_is_forgotten
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Criteria written against the fix; two reference pages added to Affects |
| 2026-12-23 | Claude (v6.8 run 5) | After its approval, the gaps the review named were closed: AC6 and AC7 added, the page says a missing harness card is written, and test_status.py no longer loads a second `init` |
| 2026-12-23 | Claude (v6.8 run 5) | Repaired after review: a missing card was still written through a link; AC6 says so, and leaves `init` as it was |
| 2026-12-23 | Claude (v6.8 run 5) | After its approval: a linked card with edits is no longer called missing or older, and AC6 says which missing cards are named |
