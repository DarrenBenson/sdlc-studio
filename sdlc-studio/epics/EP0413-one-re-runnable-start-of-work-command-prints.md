# EP0413: One re-runnable start-of-work command prints the session digest

> **Status:** Draft
> **Derived Point Total:** 9
> **Parent:** CR0782
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0782. Delivers the work CR0782 requested.

## Story Breakdown

- [ ] [US1453: status.py start prints one digest of owed review items, the dashboard, the hint, recalled lessons, the doctrine pointer and the drift count](../stories/US1453-status-py-start-prints-one-digest-of-owed.md)
- [ ] [US1454: start records its last run under sdlc-studio/.local and the dashboard names it as not run this session](../stories/US1454-start-records-its-last-run-under-sdlc-studio.md)
- [ ] [US1455: The agent-instructions start-here list names the one start command in skill and script form](../stories/US1455-the-agent-instructions-start-here-list-names-the.md)

## Acceptance Criteria (Epic Level)

- [ ] Given a project with a review digest, lessons and open work, when the start command runs, then it prints the digest's owed items, the status dashboard, the hint, the recalled lessons and the drift count in one output and exits 0, and a second run prints the same
- [ ] Given the start command has not run since the session began, when the status dashboard renders, then it names the start command as not run; after it runs, the line is gone
- [ ] Given templates/agent-instructions.md, when init writes a project's agent instructions, then the start-here list names the one command (skill form and script form)

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
