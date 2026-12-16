# US1456: Lanes spawn the sdlc-builder and sdlc-reviewer agents, whose hand-backs are capped at about 120 words with the detail in the hand-in or verdict file

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/agents/sdlc-builder.md, .claude/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-agent-prompt-template.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/US1456.md
> **Epic:** EP0414
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Lanes spawn the sdlc-builder and sdlc-reviewer agents, whose hand-backs are capped at about 120 words with the detail in the hand-in or verdict file
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0790 delivers it)

## Acceptance Criteria

- **AC1:** The lane brief names the builder agent and caps its hand-back. Given a unit in an open run, when `sprint.py lane brief --units <id>` runs, then its closing commands end with one hand-back line that says to spawn the builder as `sdlc-builder` (`general-purpose` only on a harness with no agent config) and to hand back in at most three lines and about 120 words: the unit, the outcome and the hand-in path, with any further detail written to the hand-in files under `sdlc-studio/.local/lane/`, not returned. Fails on: a brief with no hand-back line, a line that does not name `sdlc-builder`, or one with no word cap or no destination for the detail
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_names_the_builder_agent_and_caps_its_hand_back
  - **Verified:** yes (2026-12-16)
- **AC2:** The review brief has the reviewer write the block and return three lines. Given a unit awaiting review, when `critic.py brief --unit <id> --seat qa` runs, with and without `--rejoinder`, then its verdict-file section tells the reviewer to write the VERDICT block to the verdict file it names and to return at most three lines and about 120 words: the unit, the verdict and the verdict file's path, naming `sdlc-reviewer` as the agent to spawn; the instruction to return the same block is gone, and `neutrality_violations` still passes on the section. Fails on: the brief still asking for the block to be returned, no word cap, or the section naming no agent
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefTests::test_the_reviewer_writes_the_block_and_returns_three_lines
  - **Verified:** yes (2026-12-16)
- **AC3:** Both definitions cap the hand-back in words and say where the detail goes. Given `templates/agents/sdlc-builder.md` and `templates/agents/sdlc-reviewer.md` and this repository's copies under `.claude/agents/`, when each `## Hand-back` section is read, then beside the existing three-line cap it states at most about 120 words and names where the detail goes (the builder: the hand-in files; the reviewer: the verdict file), and each copy matches its template byte for byte. Fails on: either definition or either copy without the word cap or the detail's destination, or a copy differing from its template
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_hand_back_is_capped_in_words_and_names_where_the_detail_goes
  - **Verified:** yes (2026-12-16)

## Summary

From CR0790 item 1. Probed 2026-12-16: both agent definitions already cap the hand-back at three lines, and every documented spawn site (reference-sprint.md Build and Review steps, reference-agent-prompt-template.md, help/sprint.md) already names `sdlc-builder` and `sdlc-reviewer`, pinned by `SpawnSiteTests`. The gap is in what the orchestrator actually hands the agent. The lane brief names no agent and says nothing of the hand-back, so a `general-purpose` builder briefed from it returns at will; and `critic.verdict_file_section` tells the reviewer to write the block to its file "then return the same block", which, the brief being the contract that overrides the definition, makes every reviewer return the full block. This story puts the agent name and the cap into both briefs and the word cap into both definitions. `drive step --after <reviewer>` already reads the verdict from the file the brief issued (`_after_reviewer`, `_briefed`), so the shorter return loses nothing. The seat cards' `Hand-back *(review render)*` are out of scope. Kept at 2 points: three wording changes and their tests.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | sdlc-studio (grooming) | Groomed: three criteria; settled that both definitions already cap at three lines, so the slice is the briefs naming the agent and the cap, and the reviewer brief's "return the same block" replaced; Affects widened by critic.py and test_critic.py |
