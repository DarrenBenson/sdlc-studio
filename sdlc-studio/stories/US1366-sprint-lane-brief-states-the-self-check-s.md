# US1366: `sprint lane brief` states the self-check's claim-surface rules and the command that lists the commit's selected test modules

> **Status:** Done
> **Depends on:** US1371
> **Risk-class:** elevated
> **Delivers:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, changelog.d/US1366.md, .claude/agents/sdlc-builder.md
> **Epic:** EP0388
> **Points:** 3
> **Persona:** Jonah Reyes

## User Story

**As** Jonah Reyes, team lead of a three-developer team running the skill's sprints on an inherited codebase
**I want** the lane brief to tell a builder what the land and commit gates will check: the claim surfaces its self-check must use, and the command that lists the test modules its commit will run
**So that** a builder hands back work that lands first time, instead of costing a resume, a re-land and an orchestrator turn for a cause it could have checked

## Acceptance Criteria

### AC1: the brief states the claim-surface rules for its unit

- **Given** a unit whose Affects names `changelog.d/<ID>.md`, and a second unit whose Affects names only the `changelog.d/` directory
- **When** `sprint.py lane brief --units <id>` runs for each
- **Then** the first brief says a claim from `changelog.d/<ID>.md` is required; the second says the fragment path is not a surface there and the changelog claim uses `CHANGELOG`; both say a `.py` path is never a claim surface; and the surfaces each brief lists are exactly those `critic.claim_surfaces` accepts for that unit's Affects
- **Fails on:** HEAD, whose brief prints a flat list of surfaces and none of the three rules, which refused five lands in run twenty-nine
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_states_the_claim_surface_rules_for_the_unit
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane brief`, which the orchestrator hands to each builder

### AC2: the brief prints the command that lists the commit's own test selection

- **Given** any unit
- **When** `sprint.py lane brief --units <id>` runs
- **Then** the brief prints the `gate.py --root . --suite-decision --staged` command the pre-commit hook runs, and tells the builder to run every module it selects, not only the unit's own, before handing back
- **Fails on:** HEAD, which names no selection command, so builders ran their own modules and the commit gate failed on tests outside Affects four times in run twenty-nine
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_prints_the_commits_own_selection_command
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py lane brief`

### AC3: the builder card names the shared stash and the reading-guide drift

- **Given** `templates/agents/sdlc-builder.md`
- **When** it is read
- **Then** it tells a builder not to use `git stash` in a lane worktree, because every worktree of a clone shares one stash stack, and to commit work in progress instead; and to run `docgen.py reading-guides` after moving a heading in a reference page
- **Fails on:** HEAD, whose card says neither
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_builder_card_names_the_shared_stash_and_the_reading_guide_drift
- **Verified:** yes (2026-12-02)
- **Caller:** `.claude/skills/sdlc-studio/templates/agents/sdlc-builder.md`, the agent definition a harness that supports one loads for each builder

## Summary

Run RUN-01M8P5VR lost a builder resume, a re-land and an orchestrator turn to each land refused for a cause the builder could have checked (CR0760). The two commonest were the self-check's claim-surface rules, which the brief listed but never explained, and the commit gate's own test selection, which builders did not run. This story puts both in the lane brief, and the two hazards seen in that run (a shared stash stack, a stale Reading Guide) in the builder card.

## Scope notes

- The brief must stay within the budget `test_lane_brief_budget.py` pins; say each rule in one line.
- Item (4) of CR0760's summary, a repair touching another unit's files, is not in this story.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0760 and the run-twenty-nine evidence |
