# US1362: An irreversible action waits for the operator on its own while every independent lane of an autonomous run keeps going

> **Status:** Done
> **Gap hold:** closed by 8d7caf8bbee086093722b33fcf9a51dd5e3d8b12
> **Risk-class:** elevated
> **Delivers:** CR0758
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-agent-prompt-template.md, .claude/skills/sdlc-studio/scripts/tests/test_irreversible_action_waits_alone.py, changelog.d/, changelog.d/US1362.md
> **Epic:** EP0387
> **Points:** 2
> **Depends on:** US1361
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** an irreversible action in one of my teams' unattended runs to wait on its own for the team's engineer, who runs the sprint, while every other lane keeps building
**So that** one question asked while the engineer is away does not hold every lane until they answer, and the record I read names the one action that waited

## Acceptance Criteria

### AC1: the sprint reference says only the action waits

- **Given** `reference-sprint.md`'s section "A question only the operator can answer"
- **When** an autonomous run meets an irreversible action (a push, a tag, a release, a deletion
  outside the batch) or an action outside its operating domain while the operator is away
- **Then** the section says that only that action waits: the run asks without blocking, with a
  plain message to the operator or `sprint.py decision defer` for a unit, never with a question
  tool that blocks the orchestrator's turn, such as Claude Code's AskUserQuestion, while the
  operator is away; every independent lane keeps building, landing and reviewing; and the section
  no longer says the run stops
- **Fails on:** HEAD's "The run stops for exactly two things"
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_irreversible_action_waits_alone.py::IrreversibleWaitTests::test_the_sprint_reference_says_only_the_action_waits
- **Verified:** yes (2026-11-30)
- **Caller:** the sprint orchestrator, which reads this section when it meets an irreversible action

### AC2: the agent prompt template carries the same rule

- **Given** `reference-agent-prompt-template.md`
- **When** the orchestrator builds a wave or lane prompt from it
- **Then** the template carries AC1's rule in the same sentence, word for word, so the two pages
  cannot drift apart, and the test reads that sentence from both pages
- **Fails on:** HEAD's template, which says nothing about how an irreversible action waits
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_irreversible_action_waits_alone.py::IrreversibleWaitTests::test_the_prompt_template_carries_the_same_rule
- **Verified:** yes (2026-11-30)
- **Caller:** the sprint orchestrator, building a wave prompt from the template

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Dani Okafor (BG1992) | I-want and So-that lines reworded: the team's engineer, who runs the sprint, is the operator an irreversible action waits on; Abena reads the record and signs, as her card gives her |
