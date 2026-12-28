# US1487: Refine and sprint plan warn on one end-to-end test per criterion and on open criteria sharing a selector

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0793
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_budget.py, .claude/skills/sdlc-studio/scripts/refine.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-test-e2e-guidelines.md, .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py, changelog.d/US1487.md
> **Epic:** EP0422
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Refine and sprint plan warn on one end-to-end test per criterion and on open criteria sharing a selector
**So that** Abena Osei's End goal 3 is served: Know what each team's delivery costs per point and hold it to a monthly budget, whichever harness a team uses (CR0793 delivers it)

## Acceptance Criteria

### AC1: One end-to-end test per criterion is warned of

- **Given** an open story in which two or more criteria each select a different end-to-end spec
- **When** refine or `sprint plan` prints its budget
- **Then** a warning names the story and the specs and points to one spec that walks the whole path, with a tag for each criterion; a story whose criteria share one spec by tag, or that has one end-to-end criterion, is not warned of
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::EndToEndPerCriterionTests::test_a_spec_for_each_criterion_is_warned_of
- **Verified:** yes (2026-12-28)

### AC2: Two open criteria that share a selector are warned of

- **Given** two open units of the batch, or two criteria of one, whose Verify lines run the same tests though spelled differently
- **When** refine or `sprint plan` prints its budget
- **Then** a warning names both criteria and the line; a closed unit, a manual line and a bug that names its fixing story's test are not warned of
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::SharedSelectorTests::test_two_open_criteria_with_one_selector_are_warned_of
- **Verified:** yes (2026-12-28)

### AC3: Both are advice

- **Given** a batch with both patterns
- **When** `sprint.py plan --write` is run
- **Then** the run opens, the exit code is that of a batch without them, and the end-to-end page describes that form
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_budget.py::AdviceTests::test_the_warnings_refuse_nothing
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
| 2026-12-28 | Claude (v6.9 run 3) | Affects: the module is `lib/story_budget.py`, so it is not read as a test |
