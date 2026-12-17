# BG2071: US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost'

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py, .claude/skills/sdlc-studio/reference-retro.md, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, changelog.d/BG2071.md
> **Origin:** gap (US1462)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:28Z

## Summary

`cost_anatomy._role_usd` (`lib/cost_anatomy.py`:462) returns None when no model prices and never sums an unpriced model as $0, but no test fails if it does (`test_cost_anatomy_roles_by_model.py`:152 claims the mutant is caught); the 'left out, never $0' clause is unpinned. `cost_anatomy.render`'s role table (line ~837) leads with a priced-tokens column and has no per-role dollars column. reference-retro.md:37 and templates/core/sprint-report.md:222 still say 'priced cost'; the reference-retro sentence is untested.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`::`_role_usd`
- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`::render
- .claude/skills/sdlc-studio/reference-retro.md
- .claude/skills/sdlc-studio/templates/core/sprint-report.md

## Steps to Reproduce

1. Change _role_usd to treat a None usd as 0: test_cost_anatomy_roles_by_model still passes.
2. Read the `sprint cost --anatomy` role table head: role, agents, calls, priced, share... no dollars.
3. grep -n 'priced cost' reference-retro.md templates/core/sprint-report.md.

## Proposed Fix

Add a role with only an unpriced model asserting usd None and 'left out', add a per-role dollars column leading the role table, reword both documents to dollars, and pin the reference-retro sentence.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A role's cost is stated in dollars from priced models only, never counting an unpriced model as $0, and the docs describe the cost as dollars.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given a role whose only model is unpriced, when the anatomy is built, then usd is None and the model is named as left out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_an_unpriced_role_is_none_not_zero
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given the role table, when printed, then each role row carries its dollars
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_role_table_has_a_dollars_column
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given reference-retro.md and the sprint-report template, when read, then neither calls the cost a 'priced cost' in tokens
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_docs_state_the_cost_in_dollars
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
