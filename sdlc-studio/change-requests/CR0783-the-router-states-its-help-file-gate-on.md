# CR-0783: The router states its help-file gate on one line at the top, and status flags agent instructions left with template placeholders

> **Status:** Proposed
> **Priority:** Medium
> **Type:** Feature
> **Affects:** .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/scripts/tests/test_status.py
> **Date:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T10:04:02Z

## Summary

SKILL.md asks an agent to read help/{type}.md before acting, as step 2 of a numbered list well down the router. A Copilot agent skipped it for `status`, a command that looked too simple to need its help file, and named this as the gap. Separately, its project's AGENTS.md still held the template's {{placeholders}} for the stack, commands and gotchas, which is exactly the context it lost at compaction. Put the gate as one line near the top of SKILL.md (never answer a command before reading its help file), and have the status dashboard and validate report an agent-instructions file (AGENTS.md, CLAUDE.md, .github/copilot-instructions.md) that still holds a `{{placeholder}}`, naming the file and the placeholders.

## Acceptance Criteria

- [ ] Given SKILL.md, when it is read from the top, then a one-line gate saying a command is never answered before its help file is read appears before the first section heading after the title
- [ ] Given a project whose AGENTS.md holds `{{stack}}` and `{{test_command}}`, when validate check runs, then it reports the file and both placeholders; a filled AGENTS.md reports nothing

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Raised |
