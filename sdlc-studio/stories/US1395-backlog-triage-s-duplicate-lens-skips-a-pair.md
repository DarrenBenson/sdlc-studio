# US1395: `backlog_triage`'s duplicate lens skips a pair one side rules distinct, by a Distinct-from line or a dated audit ruling naming the other

> **Status:** Draft
> **Risk-class:** elevated
> **Delivers:** CR0771
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/backlog_triage.py, .claude/skills/sdlc-studio/scripts/tests/test_backlog_triage.py, .claude/skills/sdlc-studio/reference-scripts-domain.md
> **Epic:** EP0393
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** backlog_triage's duplicate lens skips a pair one side rules distinct, by a Distinct-from line or a dated audit ruling naming the other
**So that** CR0771 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Given two open artefacts that would pair as duplicate or subsumed, when either carries a

- **Given** {{context}}
- **When** {{action}}
- **Then** {{observable outcome}}
- **Verify:** {{executable check}}

> Transcribed from the request: Given two open artefacts that would pair as duplicate or subsumed, when either carries a `Distinct-from:` line naming the other, then `backlog_triage.py check` does not report the pair

### AC2: Given the same pair, when either carries a dated `audit ruling` revision row naming the other as

- **Given** {{context}}
- **When** {{action}}
- **Then** {{observable outcome}}
- **Verify:** {{executable check}}

> Transcribed from the request: Given the same pair, when either carries a dated `audit ruling` revision row naming the other as distinct, then the pair is not reported, and a ruling that names neither artefact leaves the pair reported

### AC3: Given a pair where only one direction names the other and a third artefact pairs with the first

- **Given** {{context}}
- **When** {{action}}
- **Then** {{observable outcome}}
- **Verify:** {{executable check}}

> Transcribed from the request: Given a pair where only one direction names the other and a third artefact pairs with the first, when the check runs, then only the named pair is suppressed and the third pair is still reported

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
