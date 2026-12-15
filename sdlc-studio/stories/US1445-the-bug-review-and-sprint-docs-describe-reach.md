# US1445: The bug, review and sprint docs describe reach, origin and the stop rule

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-bug.md, .claude/skills/sdlc-studio/help/bug.md, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-doctrine.md, changelog.d/US1445.md, .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py
> **Epic:** EP0409
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The bug, review and sprint docs describe reach, origin and the stop rule
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The bug pages teach reach, invariant and origin

- **Given** `reference-bug.md` and `help/bug.md`
- **When** a filer reads how to file a bug
- **Then** both say a bug names every code path and entry point its defect reaches, carries an invariant criterion worded from its Impact that holds over all of them, and records its origin (regression, gap or pre-existing, with its source); each shows a filing example with those fields that the tool accepts
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py::Cr0787DocsTests::test_the_bug_pages_teach_reach_invariant_and_origin
- **Verified:** yes (2026-12-15)

### AC2: The review and sprint pages state the reach rule and the stop rule

- **Given** `reference-review.md`, `reference-doctrine.md` and `help/sprint.md`
- **When** a reviewer or operator reads them
- **Then** the review page says a reviewer judges a bug unit against its Reach and an older defect outside it is filed as pre-existing and does not block; the sprint help says a close leaves Low follow-ups to the backlog for the next planned sweep, `plan --worklist RPT<n>` takes only Medium and higher unless `--include-low` is given, and only Medium or higher blocks a release
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py::Cr0787DocsTests::test_the_review_and_sprint_pages_state_the_reach_and_stop_rules
- **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
