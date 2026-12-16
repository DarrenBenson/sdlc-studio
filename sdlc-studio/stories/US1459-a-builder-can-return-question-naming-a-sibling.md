# US1459: A builder can return QUESTION naming a sibling instance of its defect and a proposed Affects widening

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, changelog.d/US1459.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py, .claude/skills/sdlc-studio/scripts/tests/test_approach_note_survives_worktree.py
> **Epic:** EP0414
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** A builder can return QUESTION naming a sibling instance of its defect and a proposed Affects widening
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** The builder definition states the QUESTION outcome and when to use it. Given `templates/agents/sdlc-builder.md` and this repository's copy, when read, then its `## Hand-back` names the outcome as DONE, BLOCKED, HANDOFF or QUESTION, and its `## How you work` says that a sibling instance of the unit's own defect class outside its Affects, without which a criterion would be false, stops the build before staging and returns QUESTION with the question file, while a sibling outside the class is listed in the hand-in and the build carries on, and that HANDOFF stays the approach-review and call-budget path; the copy matches the template byte for byte. Fails on: QUESTION missing from the outcomes, either the stop rule or the carry-on rule missing, or the copy differing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_builder_card_states_the_question_outcome_and_its_bar
  - **Verified:** yes (2026-12-16)
- **AC2:** The lane brief names the question file and its two fields. Given a unit in an open run, when `sprint.py lane brief --units <id>` runs, then its obligations carry one QUESTION line naming the file `.sdlc-hand-in/<unit>-question.md` at the worktree's top (`sdlc-studio/.local/lane/<unit>-question.md` for an `Isolation: home` lane), its two fields, `Sibling: <path>:<line> - <why>` and `Widen Affects: <path>, ...`, the rule to stop before staging, and that `sprint lane land` holds the unit until the question is answered. Fails on: no QUESTION line, another file path, a field missing, or an `Isolation: home` lane's brief naming the worktree folder
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_states_the_question_outcome_and_its_file
  - **Verified:** yes (2026-12-16)
- **AC3:** The sprint help names QUESTION beside HANDOFF. Given `help/sprint.md`, when the paragraph of its `## Lanes: dispatching work and accepting it back` section that describes `HANDOFF.md` is read, then that paragraph names QUESTION, the question file and that `lane land` holds the unit until the question is answered. Fails on: QUESTION named only outside that section, or the paragraph missing the file or the hold
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_help_names_question_beside_handoff
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 4, the builder's half; US1460 is lane land's. Probed 2026-12-16: the builder's outcomes are DONE, BLOCKED and HANDOFF (`.claude/agents/sdlc-builder.md`), and `LANE_OBLIGATIONS` in sprint.py names only BLOCKED. HANDOFF has two uses today, the approach hold (`_approach_hold`) and the call budget, and stays both; QUESTION is distinct. The question file sits beside the approach hold's HANDOFF.md in `lanes.APPROACH_HAND_IN` (`.sdlc-hand-in/`) for the same reason: it is untracked and not ignored, so a harness that removes an unchanged worktree at hand-back keeps it, and a QUESTION builder has staged nothing. The defect-class bar keeps waves from stalling on over-asking: a sibling the criteria do not depend on is listed, not asked. Kept at 2 points.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: three criteria; the question file sits in .sdlc-hand-in/ beside the approach hold's HANDOFF.md |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to test_lane_builder_brief.py and test_lean_lane_brief_repair_scope.py, which pin the brief's obligation row count the QUESTION row changes |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to test_approach_note_survives_worktree.py, which asserts no `.sdlc-hand-in` path in a brief without a solution review; AC2's question file now names one |
