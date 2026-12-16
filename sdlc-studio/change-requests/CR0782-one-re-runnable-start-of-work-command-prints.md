# CR-0782: One re-runnable start-of-work command prints the session digest the agent-instructions start steps ask for

> **Status:** In Progress
> **Decomposed-into:** EP0413
> **Priority:** Medium
> **Type:** Feature
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status_start.py, .claude/skills/sdlc-studio/scripts/tests/test_status.py
> **Date:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T10:04:01Z

## Summary

The agent-instructions template asks an agent, at the start of every session and after every compaction, to read the last review digest, run status and hint, recall lessons and read the doctrine. A Copilot agent skipped most of them and, asked why, said that after a compaction it loses track of what it has already read, so a command it can re-run is more reliable than a list it must remember. Add one command (`/sdlc-studio start`, script form `status.py start`) that runs the start-of-work steps and prints one digest: the LATEST review digest's owed items, the rendered status dashboard, the hint, the lessons recall for the open work, the doctrine's one-line pointer, and reconcile detect's drift count. It records when it last ran in sdlc-studio/.local, and the status dashboard says when it has not run in the current session. templates/agent-instructions.md's start-here list becomes that one command.

## Acceptance Criteria

- [ ] Given a project with a review digest, lessons and open work, when the start command runs, then it prints the digest's owed items, the status dashboard, the hint, the recalled lessons and the drift count in one output and exits 0, and a second run prints the same
- [ ] Given the start command has not run since the session began, when the status dashboard renders, then it names the start command as not run; after it runs, the line is gone
- [ ] Given templates/agent-instructions.md, when init writes a project's agent instructions, then the start-here list names the one command (skill form and script form)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Raised |
