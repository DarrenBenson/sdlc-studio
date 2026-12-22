# US1421: docs/harnesses.md says why the source lives under .claude/skills/, how each harness installs it, and that nothing requires Claude Code or a Claude model

> **Status:** Done
> **Risk-class:** standard
> **Delivers:** CR0772
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** docs/harnesses.md, tools/tests/test_harness_matrix_doc.py, tools/tests/test_harness_neutral_docs.py, changelog.d/US1421.md
> **Epic:** EP0402
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** docs/harnesses.md says why the source lives under .claude/skills/, how each harness installs it, and that nothing requires Claude Code or a Claude model
**So that** CR0772 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: harnesses.md says why the source lives under .claude/skills/sdlc-studio/

- **Given** docs/harnesses.md
- **When** read for the section
- **Then** it says the source sits there because this repository dogfoods it in Claude Code, that it is only this repository's own copy, and that the installers copy it to each harness's own folder. Fails on: a section that reads the path as a dependency
- **Verify:** grep "dogfoods it in Claude Code" docs/harnesses.md
- **Verified:** yes (2026-12-22)

### AC2: The page says nothing in the skill requires Claude Code or a Claude model

- **Given** the same section
- **When** read for the claim
- **Then** it states it in one sentence, and the page test still passes. Fails on: a claim the matrix contradicts
- **Verify:** pytest tools/tests/test_harness_matrix_doc.py tools/tests/test_harness_neutral_docs.py
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
