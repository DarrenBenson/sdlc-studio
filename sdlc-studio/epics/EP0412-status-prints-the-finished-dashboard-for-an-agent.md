# EP0412: status prints the finished dashboard for an agent to relay

> **Status:** In Progress
> **Derived Point Total:** 7
> **Parent:** CR0781
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** M

## Summary

Decomposed from CR0781. Delivers the work CR0781 requested.

## Story Breakdown

- [x] [US1449: status.py dashboard prints the Visual Dashboard layout with the values pillars computes, and status routes to it](../stories/US1449-status-py-dashboard-prints-the-visual-dashboard-layout.md)
- [x] [US1450: The dashboard's suggested step names the skill command first and the script form second](../stories/US1450-the-dashboard-s-suggested-step-names-the-skill.md)
- [ ] [US1451: Every status JSON form names the template that renders it and the command that renders it](../stories/US1451-every-status-json-form-names-the-template-that.md)
- [ ] [US1452: dashboard --brief prints the documented one-line summary from the same renderer](../stories/US1452-dashboard-brief-prints-the-documented-one-line-summary.md)

## Acceptance Criteria (Epic Level)

- [ ] Given a project with requirements, code and tests, when `status.py dashboard` runs, then it prints the help/status.md Visual Dashboard layout (REQUIREMENTS, CODE, TESTS, REVIEWS, BUGS / BACKLOG, NEXT STEPS) with the values `status.py pillars` computes, and exits 0
- [ ] Given the dashboard's suggested step, when it names an action that has a skill command, then it names `/sdlc-studio <type> <action>` first and the script form second
- [ ] Given `status.py pillars --format json`, when it prints, then its output names the template it is rendered by (help/status.md#visual-dashboard) and the command that renders it
- [ ] Given `status.py dashboard --brief` (and the documented `/sdlc-studio status --brief`), when it runs, then it prints the one-line summary help/status.md documents

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
