# US1371: `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers and show spend by role and by model, naming unpriced tokens

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0761
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/lib/prices.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py, changelog.d/US1371.md, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html
> **Epic:** EP0389
> **Points:** 3
> **Persona:** Maya Okafor

## User Story

**As** Maya Okafor, a solo founder-engineer who pays for every token her sprints spend
**I want** `sprint cost --anatomy` and `sprint report` to count every reviewer as a reviewer and show what each role spent on each model, naming tokens no price covers
**So that** each of v6.6's cost cuts is measured, not assumed

## Acceptance Criteria

### AC1: a reviewer no verdict names is still counted as a reviewer

- **Given** a session transcript in which an agent ran a review (spawned as `sdlc-reviewer`, or from a `critic.py brief`) but no recorded verdict names it
- **When** `sprint.py cost --anatomy` runs
- **Then** that agent's tokens are counted under the reviewer role, not under other
- **Fails on:** HEAD, which counts an agent as a reviewer only when a recorded verdict names it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_a_reviewer_no_verdict_names_is_still_counted_as_a_reviewer
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py cost --anatomy`

### AC2: spend is shown by role and by model

- **Given** a session whose builders ran on one model and whose reviewers and orchestrator ran on another
- **When** `sprint.py cost --anatomy` and `sprint.py report` run
- **Then** each shows, for each role, the tokens and the priced cost on each model
- **Fails on:** HEAD, which shows spend by role and by model separately but not one split by the other
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_spend_is_shown_by_role_and_by_model
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py cost --anatomy` and `sprint.py report`

### AC3: tokens from an unpriced model are named

- **Given** agents on a model id the price table does not know
- **When** both commands run
- **Then** a row names that model as unpriced with its tokens, and the priced total says it excludes them
- **Fails on:** a total that silently prices unknown tokens at zero
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_tokens_from_an_unpriced_model_are_named_as_unpriced
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py cost --anatomy` and `sprint.py report`

## Summary

CR0761's cuts move work between roles and models: builders to a cheaper tier, fresh agents instead of cold resumes, an orchestrator handover. Run twenty-nine's anatomy could not show the effect. Reviewers no verdict named fell into other, and spend was not split by role and model together. This story comes first so the rest of the run can be measured.

## Scope notes

- A report already signed must render as before; check the frozen report-input tests before changing a section's shape.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0761 and the run-twenty-nine evidence |
