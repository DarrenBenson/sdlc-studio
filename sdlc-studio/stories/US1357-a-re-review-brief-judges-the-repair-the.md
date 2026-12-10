# US1357: A re-review brief judges the repair: the commits since the REJECT and the prior round's probes, at the light tier unless a prior blocking finding was a regression

> **Status:** Done
> **Gap hold:** closed by 53d135f889b788f89e4cad17c72e0b265b9e54f9
> **Risk-class:** high
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/conformance.py, .claude/skills/sdlc-studio/scripts/tests/test_conformance.py, .claude/skills/sdlc-studio/reference-scripts-review.md, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_from_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, changelog.d/US1357.md
> **Epic:** EP0387
> **Points:** 8
> **Depends on:** US1354
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** a re-review after a REJECT to judge the repair: the commits since the REJECT and the prior round's probes, at the light tier unless a prior blocking finding was a regression
**So that** a reviewer does not re-judge the whole unit at the full tier to check a repair

## Acceptance Criteria

### AC1: a re-review brief judges the repair at the light tier

- **Given** a fixture story US0101 delivered in commit c1, a recorded round-1 REJECT at the full
  tier whose only blocking finding is `[new]`, and a repair commit c2 naming the unit
- **When** `critic.py brief --unit US0101 --seat qa` writes the re-review brief
- **Then** its diff is c2's alone, the commits after the REJECT's brief commit; it lists the
  REJECT's findings with their probes to re-run; it says the earlier delivery was judged in round 1
  and is judged again only where the repair touches it; and its tier is light
- **Fails on:** HEAD, where the re-review brief takes the REJECT's full tier and the unit's whole
  diff
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_re_review_brief_judges_the_repair_at_the_light_tier
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`, which `sprint.py lane land` calls after a repair

### AC2: a prior blocking regression keeps the full tier

- **Given** the same fixture, with the REJECT's blocking finding tagged `[regression]`
- **When** the same brief is written
- **Then** its tier is full and its diff is still c2's alone
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_prior_regression_keeps_the_full_tier
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`

### AC3: a first review is unchanged

- **Given** a fixture story with no recorded verdict
- **When** `critic.py brief --unit <id> --seat qa` runs
- **Then** the brief's diff, tier and contents are those HEAD writes
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_first_review_brief_is_unchanged
- **Verified:** yes (2026-12-01)
- **Caller:** `critic.py brief`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
