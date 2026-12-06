# US1424: The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard

> **Status:** Draft
> **Depends on:** US1423, US1426
> **Risk-class:** high
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .github/workflows/lint.yml, .claude/skills/sdlc-studio/scripts/gate.py, tools/test_noise.py, tools/tests/test_test_noise.py, tools/tests/test_ci_shards.py
> **Epic:** EP0403
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

> **Ungroomed - acceptance criteria are a grooming placeholder** - author each criterion and its Verify check against this story's slice while grooming, before it is planned to Done. Shape: `templates/core/story.md`. Verifier guidance: `reference-verify.md`.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
