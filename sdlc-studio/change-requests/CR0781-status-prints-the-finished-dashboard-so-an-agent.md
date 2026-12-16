# CR-0781: status prints the finished dashboard, so an agent relays it instead of laying it out from JSON

> **Status:** In Progress
> **Decomposed-into:** EP0412
> **Priority:** High
> **Type:** Feature
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/help/hint.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py
> **Date:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T10:03:59Z

## Summary

A Copilot agent on a consuming project answered `/sdlc-studio status` by running `status.py pillars` and summarising the JSON in its own layout, skipping the three-pillar Visual Dashboard that help/status.md specifies; asked why, it said the script hands it JSON and leaves the rendering to it. status.py's own docstring says Claude renders the dashboard from JSON. On a harness and model that does not load the help file first, the template is simply not used. Add a rendered form: `status.py dashboard` (and `/sdlc-studio status` routed to it) prints the finished dashboard of help/status.md#visual-dashboard - the three pillars, reviews, bugs and backlog, and the NEXT STEPS block with the suggested step from `status.py hint` - so the agent relays printed text. The JSON forms stay for tools. The suggested step names the skill command first and the script form second (`/sdlc-studio sprint sign "<name>"`, not `sprint.py sign --report ... --principal ...`). Every JSON form ends with a pointer naming the template it renders to. The documented one-line `--brief` summary (BG0977) is the same renderer's one-line form.

## Acceptance Criteria

- [ ] Given a project with requirements, code and tests, when `status.py dashboard` runs, then it prints the help/status.md Visual Dashboard layout (REQUIREMENTS, CODE, TESTS, REVIEWS, BUGS / BACKLOG, NEXT STEPS) with the values `status.py pillars` computes, and exits 0
- [ ] Given the dashboard's suggested step, when it names an action that has a skill command, then it names `/sdlc-studio <type> <action>` first and the script form second
- [ ] Given `status.py pillars --format json`, when it prints, then its output names the template it is rendered by (help/status.md#visual-dashboard) and the command that renders it
- [ ] Given `status.py dashboard --brief` (and the documented `/sdlc-studio status --brief`), when it runs, then it prints the one-line summary help/status.md documents

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Raised |
