# US1388: The review brief's verdict contract shows a BLOCKING item with its tag first, by example

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/US1388.md
> **Epic:** EP0390
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The review brief's verdict contract shows a BLOCKING item with its tag first, by example
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The verdict contract shows a tagged finding

- **Given** any review brief
- **When** its verdict contract is read, and the example in it is recorded
- **Then** it shows one BLOCKING item with its tag first, and `critic.py record` takes that example as written. Fails on: a contract with no example, or an example the recorder refuses
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::VerdictContractExampleTests::test_the_contract_shows_a_tagged_finding_the_recorder_takes
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
