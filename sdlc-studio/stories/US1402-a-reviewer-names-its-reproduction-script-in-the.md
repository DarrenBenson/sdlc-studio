# US1402: A reviewer names its reproduction script in the verdict, the record keeps it, and the repair brief prints it fenced as data

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0767
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py, changelog.d/US1402.md
> **Epic:** EP0395
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A reviewer names its reproduction script in the verdict, the record keeps it, and the repair brief prints it fenced as data
**So that** CR0767 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A reviewer's reproduction reaches the repair

- **Given** a verdict with a `REPRODUCTION:` line naming a script the reviewer wrote
- **When** `critic.py record` records it and `lane brief --repair` is run
- **Then** the script's text is kept beside the verdict file, and the repair brief prints its path and its text, fenced as data, by the quoted REJECT. A verdict with no such line records as it does today. A path that is missing, not text, over 64 KB or outside the reviewer's scratch folder and the repository is refused by name before anything is recorded
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py::ReproductionTests::test_a_named_reproduction_is_kept_and_reaches_the_repair_brief
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
