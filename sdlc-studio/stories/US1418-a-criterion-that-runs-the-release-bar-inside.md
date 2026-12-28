# US1418: A criterion that runs the release bar inside a unit the bar counts is refused, naming the self-reference

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, changelog.d/US1418.md, .claude/skills/sdlc-studio/help/bug.md
> **Epic:** EP0401
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A criterion that runs the release bar inside a unit the bar counts is refused, naming the self-reference
**So that** CR0770 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A criterion cannot wait on its own unit

- **Given** a bug whose Verify line runs `known_issues.py bar`, at a severity the bar counts and at one it does not
- **When** it is filed, and planned
- **Then** filing warns and planning refuses the first, naming the criterion and why it can never pass, and both take the second. Fails on: the first planned
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::SelfReferenceTests::test_a_bar_criterion_inside_a_counted_bug_is_refused
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
