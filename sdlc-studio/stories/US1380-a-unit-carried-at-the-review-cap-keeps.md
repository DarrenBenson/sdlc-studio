# US1380: A unit carried at the review cap keeps its round count when batch add re-adds it, so a further round needs a ruling

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py, changelog.d/US1380.md
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A unit carried at the review cap keeps its round count when batch add re-adds it, so a further round needs a ruling
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The round count outlives a carry

- **Given** a unit carried at the review cap and put back by `batch add` in the same run
- **When** `drive step` and `lane brief --repair` name its round, and a further verdict is recorded
- **Then** the round is the one after those the ledger holds, a verdict past the cap is refused without `--ruling`, and the repair brief and the handover name the reviewer whose REJECT carried it. Fails on: a round labelled 1, or a verdict past the cap taken with no ruling
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::ReaddedUnitTests::test_a_readded_unit_keeps_its_rounds_and_needs_a_ruling
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2. Sized down from 3: the ledger already keeps the count; drive's own label does not |
| 2026-12-28 | Claude (v6.9 run 2) | AC1 says "in the same run", on the reviewer's note: a unit taken into a later run starts that run's rounds at 1, as the review reference describes |
