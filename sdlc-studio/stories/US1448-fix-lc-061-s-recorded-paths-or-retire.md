# US1448: Fix LC-061's recorded paths or retire the lesson

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0788
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** sdlc-studio/lessons.jsonl,.claude/skills/sdlc-studio/scripts/triage.py,.claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py, changelog.d/US1448.md
> **Epic:** EP0411
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei, running sprints on the skill
**I want** LC-061's recorded failure paths confirmed fixed and the lesson graduated
**So that** plans and reviews stop carrying a rule whose failure can no longer happen

## Acceptance Criteria

### AC1: Both recorded hit paths are fixed and pinned

- **Given** LC-061's two hits: BG1970 (RUN-01M9RZ6R) and the triage placeholder finding on BG1969 (RUN-01M9SYPR)
- **When** a bug is minted by triage from an Issue, and the review-currency carve-out reads a close-owned key in a list item or a foreign fence
- **Then** the triaged bug body carries no `{{...}}` placeholder and validate raises no placeholder finding on it, and the carve-out excuses no such key; each is pinned by a test that fails when the fix is reverted
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py
- **Verified:** yes (2026-12-16)

### AC2: No check is added that retires nothing

- **Given** the paths are already fixed by BG1969, BG1970 and CR0787 (a `[pre-existing]` finding no longer blocks)
- **When** this story lands
- **Then** it adds no new gate, lane or refusal; any test it adds pins an existing fix and names the bug it pins
- **Verify:** manual read the diff: no new gate lane, refusal or baseline entry
- **Verified:** yes (2026-12-16, checked by the orchestrator, not the builder: f4892835b changes only test_issue_triage.py, changelog.d/US1448.md and lessons.jsonl)

### AC3: LC-061 leaves the graduating state

- **Given** LC-061 reads `graduating` with `cr: CR0788` in sdlc-studio/lessons.jsonl
- **When** the story is Done
- **Then** LC-061 reads `graduated` (paths fixed), so the close stops injecting its rule
- **Verify:** shell python3 .claude/skills/sdlc-studio/scripts/lessons.py classes | grep -E "^LC-061 +graduated "
- **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-15 | Claude | Criteria authored for D0732's run 1 |
