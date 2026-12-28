# US1486: Refine and sprint plan print each story's test budget by tier and its predicted check cost

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0793
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_budget.py, .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/help/refine.md, .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/US1486.md, tools/test-noise-baseline.json
> **Epic:** EP0422
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Refine and sprint plan print each story's test budget by tier and its predicted check cost
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0793 delivers it)

## Acceptance Criteria

### AC1: Refine prints the budget

- **Given** a request broken into stories whose criteria hold Verify lines of several tiers
- **When** `refine.py apply` or `refine.py add` is run
- **Then** each story's line gives its tests by tier (unit, integration, end-to-end, other, manual) and its predicted check cost, and a story with no authored criteria reads as not yet budgeted rather than as zero
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::RefineBudgetTests::test_refine_prints_each_storys_budget
- **Verified:** yes (2026-12-28)

### AC2: Sprint plan prints the same budget

- **Given** a batch of stories and bugs with authored criteria
- **When** `sprint.py plan` is run, with and without `--write`
- **Then** each unit's tests by tier and predicted check cost are printed with a total for the batch, `--format json` holds the same figures, and no batch is refused for them
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::PlanBudgetTests::test_the_plan_prints_each_units_budget_and_a_total
- **Verified:** yes (2026-12-28)

### AC3: The cost says where it comes from

- **Given** one criterion with a recorded run time, one with none in a tier that has recorded times, and one in a tier with none
- **When** the budget is printed
- **Then** the first is priced by its own time, the second by its tier's median and marked as an estimate, and the third is counted as not priced and never as zero
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::PredictedCostTests::test_each_price_names_its_basis
- **Verified:** yes (2026-12-28)

### AC4: A tier is read from the Verify line alone

- **Given** Verify lines for pytest, vitest, jest, Playwright, Cypress, go, http, grep, shell and manual
- **When** each is classified
- **Then** the tier follows the runner and the test's path, and a line the reader cannot place is `other` and never guessed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::TierTests::test_each_runner_has_its_tier
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
| 2026-12-28 | Claude (v6.9 run 3) | Affects: the module is `lib/story_budget.py`, so it is not read as a test; `verify_ac.py` added to record passing run times, `test_verify_ac.py` as its report comparison now drops them; `test-noise-baseline.json` for the new module's entry |
