# CR-0780: The operator signs a run with one skill command, /sdlc-studio sprint sign "<name>", instead of typing the script path and flags

> **Status:** In Progress
> **Decomposed-into:** EP0406
> **Priority:** Medium
> **Type:** Feature
> **Affects:** .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/help/arguments.md, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Date:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T08:43:57Z

## Summary

Signing a run today means typing `python3 <skill>/scripts/sprint.py sign --report RPTxxxx --principal "<name>"`. The report already defaults to the one the run names, so the only thing the operator needs to say is who signs. Add a skill command, `/sdlc-studio sprint sign "<name>"`, that runs the same `sprint.py sign` with the principal taken from the argument and the report left to its default, keeping every refusal the script makes (a principal who authored or reviewed a unit, a changed page or tree, a report not the run's). The script entry stays as it is for any harness without slash commands; the command is routed from help/sprint.md like the other sprint verbs, and the script's own refusal and next-step lines name the command so an operator is never told to type the long form. Optional flags (--strike, --strike-reason, --delegated --decision) pass through unchanged.

## Acceptance Criteria

- [ ] Given a run closed and awaiting signature, when the operator runs `/sdlc-studio sprint sign "<name>"`, then the run is signed exactly as `sprint.py sign --principal "<name>"` signs it, with the report the run names and no --report typed
- [ ] Given a principal who authored or reviewed a unit, when the command is run with that name, then it is refused with the same message the script gives today
- [ ] Given the close's next-step line and every sign refusal, when they tell the operator how to sign, then they name `/sdlc-studio sprint sign "<name>"`, not the script path

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Raised |
