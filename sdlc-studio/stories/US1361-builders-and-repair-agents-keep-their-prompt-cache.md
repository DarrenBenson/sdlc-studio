# US1361: Builders and repair agents keep their prompt cache for an hour, so a repair after a review round reads its context instead of writing it again

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** RFC0069
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/agents/sdlc-builder.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py, .claude/skills/sdlc-studio/reference-sprint.md, changelog.d/, changelog.d/US1361.md
> **Epic:** EP0387
> **Points:** 2
> **Depends on:** US1354
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** the shipped builder agent, which builders and repair agents run under, to keep its prompt cache for an hour while the reviewer keeps the five-minute default
**So that** a builder sent back for a repair reads its context from cache instead of paying to write it all again

## Acceptance Criteria

### AC1: the shipped builder definition keeps a one-hour cache and the reviewer does not

- **Given** the shipped `templates/agents/sdlc-builder.md` and `templates/agents/sdlc-reviewer.md`
- **When** the block between each definition's opening `---` fences is read with `yaml.safe_load`
- **Then** the builder's carries `experimental: {cacheTtl: 1h}`, the nested key Claude Code's
  sub-agents page documents (<https://code.claude.com/docs/en/sub-agents.md>, confirmed against
  that page before it is written and cited in the fragment), not a top-level `cacheTtl`; the
  reviewer's carries no `experimental.cacheTtl`; and the existing tests that read either
  definition's frontmatter, such as the tool restriction, still pass with the nested key
- **Fails on:** HEAD, whose builder frontmatter carries no cache key
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_builder_keeps_its_cache_for_an_hour_and_the_reviewer_does_not
- **Verified:** yes (2026-11-30)
- **Caller:** the sprint wave and `sprint.py lane`, which spawn builders and repair agents as `sdlc-builder`

### AC2: a new project is seeded with it, and this repository's copy matches

- **Given** a fixture project with no `.claude/agents/`
- **When** `init.py` runs its agents stage
- **Then** the seeded `.claude/agents/sdlc-builder.md` carries the same nested key, the seeded
  reviewer carries none, and this repository's `.claude/agents/sdlc-builder.md` still matches the
  template byte for byte
- **Fails on:** HEAD, whose seeded builder carries no cache key
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_init_seeds_the_builder_s_one_hour_cache
- **Verified:** yes (2026-11-30)
- **Caller:** `init.py`, agents stage

### AC3: the Build step says why the two agents cache differently, and the limits

- **Given** `reference-sprint.md`'s Build step
- **When** a reader looks for why builders and reviewers keep different cache lifetimes
- **Then** the Build step says that the builder definition keeps a one-hour prompt cache so a
  repair resumed within the hour reads its context instead of writing it again; that the
  reviewer keeps the five-minute default because a round-two resume usually comes later than an
  hour and a one-hour write costs 1.6 times a five-minute one; that the key needs Claude Code
  2.1.248 or later and is ignored while a subscription draws on usage credits; and that
  `subagentPromptCacheTtl` or `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` overrides it for every
  subagent
- **Fails on:** HEAD's Build step, which says nothing about the cache
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_build_step_says_why_builders_cache_for_an_hour
- **Verified:** yes (2026-11-30)
- **Caller:** the sprint orchestrator, which reads the Build step before it spawns a builder

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
