# US1403: drive step reads the load average and outside test runs before it starts an agent, with a threshold and mode in config and a faked-load fixture for each branch

> **Status:** Draft
> **Risk-class:** elevated
> **Delivers:** CR0769
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md
> **Epic:** EP0396
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** drive step reads the load average and outside test runs before it starts an agent, with a threshold and mode in config and a faked-load fixture for each branch
**So that** CR0769 is delivered by work that can be planned and checked

## Acceptance Criteria

> **Ungroomed - acceptance criteria are a grooming placeholder** - author each criterion and its Verify check against this story's slice while grooming, before it is planned to Done. Shape: `templates/core/story.md`. Verifier guidance: `reference-verify.md`.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
