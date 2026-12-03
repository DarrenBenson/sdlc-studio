# EP0389: A sprint costs less per point in any harness

> **Status:** In Progress
> **Derived Point Total:** 21
> **Parent:** CR0761
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0761. Delivers the work CR0761 requested.

## Story Breakdown

- [x] [US1371: `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers and show spend by role and by model, naming unpriced tokens](../stories/US1371-sprint-cost-anatomy-and-sprint-report-name-reviewer.md)
- [x] [US1372: `routing` takes a tier for each role, the lane brief names the roles that inherit the session's model, and a reviewer is never routed below its builder without a decision row](../stories/US1372-routing-takes-a-tier-for-each-role-the.md)
- [ ] [US1373: A lane resumes an agent only while its prompt cache is likely warm, and past that starts a fresh agent from a short handover, counting resumes and fresh starts in the report](../stories/US1373-a-lane-resumes-an-agent-only-while-its.md)
- [x] [US1374: Past its context budget the orchestrator hands over to a fresh context at the next wave boundary, and a harness that cannot restart it records the skip](../stories/US1374-past-its-context-budget-the-orchestrator-hands-over.md)
- [ ] [US1375: Cut v6.6.0](../stories/US1375-cut-v6-6-0.md)

## Acceptance Criteria (Epic Level)

- [ ] `routing` takes a tier for each role (builder, repair and reviewer), which a project maps to its own model ids. With no map, or in a harness that cannot choose a model, each role inherits the session's model, and the lane brief says which roles inherited.
- [ ] A reviewer is never routed to a smaller tier than its builder unless a decision row in decisions.md allows it.
- [ ] A lane resumes an agent only while its prompt cache is likely to be warm. The cache lifetime is configured, defaulting to five minutes, or one hour where the harness keeps it. Past that, the lane starts a fresh agent with a short handover (the brief plus the last verdict or refusal), and the report counts resumes and fresh starts separately.
- [ ] Once the orchestrator's context passes its budget (default 150k tokens), it hands over to a fresh context at the next wave boundary, from a handover file that `sprint` writes. In a harness that cannot restart the orchestrator, the run continues and records that the handover was skipped.
- [ ] `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers, and show spend by role and by model. Tokens from a model the price table does not know are named as unpriced, so each cut here is measured, not assumed.

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
