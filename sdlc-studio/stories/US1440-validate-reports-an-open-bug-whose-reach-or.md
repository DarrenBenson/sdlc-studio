# US1440: Validate reports an open bug whose reach or invariant criterion is missing or a placeholder

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, changelog.d/US1440.md, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py
> **Epic:** EP0409
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Validate reports an open bug whose reach or invariant criterion is missing or a placeholder
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Invariant: Validate reports every open bug under the rule that lacks a real reach or invariant

- **Given** a throwaway project holding Open and In Progress bugs created on or after the rule's start date (one named constant in `validate.py`): one with no `## Reach` section, one with an empty Reach, one whose Reach holds a `{{...}}` placeholder, one with no `(invariant)` criterion, one whose invariant criterion is a placeholder, and one complete bug
- **When** `validate.py check` runs
- **Then** it reports an error for each of the five incomplete bugs, naming the bug and what is missing, and none for the complete one; the same check runs through `gate.py`. Fails on: any of the five passing, or the complete bug being flagged
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_each_incomplete_open_bug_is_reported_and_the_complete_one_is_not
- **Verified:** yes (2026-12-14)

### AC2: Bugs outside the rule are not flagged

- **Given** an Open bug created before the rule's start date with no Reach section, and a Fixed or Closed bug created after it with no Reach section
- **When** `validate.py check` runs
- **Then** neither is reported, so the existing backlog and closed history do not turn the gate red
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_legacy_and_terminal_bugs_are_not_flagged
- **Verified:** yes (2026-12-14)

### AC3: This repo's own tree validates clean under the rule

- **Given** this repository's `sdlc-studio/` tree with the rule in force
- **When** `validate.py check` runs over it
- **Then** it reports no reach or invariant error
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_this_repo_validates_clean_under_the_rule
- **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
