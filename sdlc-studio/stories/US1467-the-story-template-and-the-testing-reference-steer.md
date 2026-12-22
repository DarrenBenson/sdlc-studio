# US1467: The story template and the testing reference steer each executable criterion to a named test or tag

> **Status:** In Progress
> **Forced-override:** 2026-12-22: --force waived 1 gate(s) on In Progress - US1467 is Done: moving it back to In Progress would reopen it, which only an explicit ask does
> **Risk-class:** elevated
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/core/story.md, .claude/skills/sdlc-studio/reference-test-best-practices.md, .claude/skills/sdlc-studio/reference-test-e2e-guidelines.md, changelog.d/US1467.md, .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py, tools/test-noise-baseline.json
> **Epic:** EP0417
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The story template and the testing reference steer each executable criterion to a named test or tag
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The story template steers each executable criterion to a named test or tag

- **Given** `templates/core/story.md`
- **When** its Verify guidance is read
- **Then** it names the three narrow forms (a pytest node, vitest `-t`, Playwright `--grep @tag`) and says a whole-suite command is the exception. Fails on: a template whose only example is a bare suite command
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py::SelectorSteerTests::test_template_names_the_narrow_selector_forms
- **Verified:** yes (2026-12-21)

### AC2: The testing reference prefers narrow selectors and end-to-end specs that each walk one user flow

- **Given** `reference-test-best-practices.md` and `reference-test-e2e-guidelines.md`
- **When** each is read
- **Then** best-practices tells the author to select a named test, and the e2e guidelines prefer one spec per user flow with shared setup, tagged per criterion, over one spec per criterion. Fails on: either page silent on the rule
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py::SelectorSteerTests::test_references_state_selector_and_journey_rules
- **Verified:** yes (2026-12-21)

### AC3: The guidance is forward-only

- **Given** the same three files
- **When** they are read for scope
- **Then** each says it applies to new criteria and asks for no rewrite of closed stories (D0259, D0265, CR0584 retired). Fails on: guidance that implies a sweep of closed stories
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_template_selector_steer.py::SelectorSteerTests::test_guidance_is_forward_only
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | transition set --force | forced US1467 -> In Progress, waiving 1 gate(s): US1467 is Done: moving it back to In Progress would reopen it, which only an explicit ask does |
