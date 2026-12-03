# US1372: `routing` takes a tier for each role, the lane brief names the roles that inherit the session's model, and a reviewer is never routed below its builder without a decision row

> **Status:** Done
> **Depends on:** US1366
> **Risk-class:** elevated
> **Delivers:** CR0761
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/route.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_route.py, .claude/skills/sdlc-studio/scripts/tests/test_effort_setting.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, .claude/skills/sdlc-studio/scripts/tests/test_config.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py, sdlc-studio/.config.yaml, changelog.d/US1372.md
> **Epic:** EP0389
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation whose teams use different coding agents
**I want** `routing` to take a tier for each role, builder, repair and reviewer, which my project maps to its own models
**So that** builder work runs on a cheaper tier in whichever coding agent a team uses, while review never drops below the work it judges

## Acceptance Criteria

### AC1: a role's tier is named in the lane brief with the project's model

- **Given** a project config declaring `routing.roles: {builder: medium, repair: medium}` and `routing.models: {medium: <id>}`
- **When** `sprint.py lane brief --units <id>` runs, and the repair brief with `--repair`
- **Then** each brief names the role's tier and the model id the project mapped it to, and the plan's lane record stores the tier
- **Fails on:** HEAD, which has no per-role tier
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_role_tier_is_named_in_the_lane_brief_with_the_projects_model
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief`

### AC2: a role with no mapped tier inherits, and the brief says so

- **Given** a config with no `routing.roles`, or a role whose tier has no `routing.models` entry
- **When** the lane brief runs
- **Then** it says which roles inherit the session's model, and names no model id the project did not declare
- **Fails on:** a default that names a vendor's model, which a harness on another vendor cannot spawn
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_role_with_no_mapped_tier_inherits_and_the_brief_says_so
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief`

### AC3: a reviewer below its builder is refused without a decision row

- **Given** `routing.roles.reviewer` set to a smaller tier than `routing.roles.builder`
- **When** `sprint.py plan` runs
- **Then** it refuses, naming both tiers, unless `routing.roles.reviewer_below_builder` names a decision id present in `decisions.md`; an id absent from the log is refused too
- **Fails on:** HEAD, which has no such check for tiers
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_reviewer_below_its_builder_is_refused_without_a_decision_row
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py plan`

### AC4: this repository routes builders and repairs as D0676 rules

- **Given** this repository's `sdlc-studio/.config.yaml`
- **When** the lane brief for any unit runs here
- **Then** the builder and repair roles name the tier D0676 sets for them and the reviewer inherits; the config maps that tier to the alias the operator's harness accepts, not a dated model id
- **Fails on:** HEAD, where D0676 is applied by hand
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_this_repository_routes_builders_and_repairs_as_d0676_rules
- **Verified:** yes (2026-12-03)
- **Caller:** `sprint.py lane brief`, run by this repository's orchestrator

## Summary

Run twenty-nine ran every agent on one model, and builders and repairs took 62% of the spend (CR0761). D0676 moves them to a cheaper tier by hand. This story makes the tier a config key for each role, mapped to model ids by the project, so it works in any harness. A role with no map inherits the session's model and the brief says so, and a reviewer may not sit below its builder without a decision row.

## Scope notes

- Role tiers use the tier names `routing.models` already maps. They apply when declared, whatever `routing.enabled` says; `routing.enabled` stays the switch for difficulty routing.
- Mirror `routing.effort`'s `reviewer_below_builder` rule rather than adding a second mechanism.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0761 and the run-twenty-nine evidence |
