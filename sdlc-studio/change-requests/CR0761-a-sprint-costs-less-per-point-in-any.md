# CR-0761: A sprint costs less per point in any harness and with any model: builders on a cheaper tier, a fresh agent rather than a cold resume, an orchestrator handover, and a measured docs effort default

> **Status:** In Progress
> **Unrefined:** none
> **Decomposed-into:** EP0389, EP0392
> **Priority:** High
> **Type:** Improvement
> **Size:** L
> **Affects:** .claude/skills/sdlc-studio/scripts/route.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_route.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Evidence:** RPT0048 (Tokens by model, Cost by role, Priced cost row); RETRO0162 Cost and Not filed sections; the operator's answers of 2026-12-01
> **Date:** 2026-12-01
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-01T14:57:28Z

## Summary

Run RUN-01M8P5VR cost $307.63 at list price, or $5.70 a point (RPT0048), and every agent ran on one model. The spend broke down as follows. Builders and repairs took 61.9% of the priced spend. Five-minute cache writes cost $80.82; they came mostly from agents resumed after their cache had expired. The orchestrator took 26.5%, over 923 calls averaging 242k tokens of context. Output, which includes reasoning, cost $79.18. D0666 sets v6.6 at $3 a point. CR0760 cuts refused lands and the orchestrator turns they cost; this CR covers the other four levers. The skill runs in several harnesses and does not always know which model it is on. So every lever here names roles and tiers, never a vendor's model id. Where a harness cannot apply a lever, the run behaves as it does today, and the lane record and the report say so.

## Impact

Every project that runs sprints pays the top model's price for builder work that a cheaper tier does. It also rewrites a whole context each time a cold agent is resumed, and carries the orchestrator's context past its budget. Users on a subscription spend their usage limits the same way.

## Acceptance Criteria

- [ ] `routing` takes a tier for each role (builder, repair and reviewer), which a project maps to its own model ids. With no map, or in a harness that cannot choose a model, each role inherits the session's model, and the lane brief says which roles inherited.
- [ ] A reviewer is never routed to a smaller tier than its builder unless a decision row in decisions.md allows it.
- [ ] A lane resumes an agent only while its prompt cache is likely to be warm. The cache lifetime is configured, defaulting to five minutes, or one hour where the harness keeps it. Past that, the lane starts a fresh agent with a short handover (the brief plus the last verdict or refusal), and the report counts resumes and fresh starts separately.
- [ ] Once the orchestrator's context passes its budget (default 150k tokens), it hands over to a fresh context at the next wave boundary, from a handover file that `sprint` writes. In a harness that cannot restart the orchestrator, the run continues and records that the handover was skipped.
- [ ] The shipped `routing.effort` default for docs units is set from run thirty's measurement. It changes only if the docs units keep their review yield and their output cost falls; otherwise it stays `inherit`.
- [ ] `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers, and show spend by role and by model. Tokens from a model the price table does not know are named as unpriced, so each cut here is measured, not assumed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Raised |
| 2026-12-06 | audit ruling | Still wanted: AC5 refined into US1394 (EP0392) for v6.7 under D0693; every other criterion is delivered. |
