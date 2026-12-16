# EP0414: Leaner orchestration: capped hand-backs, a blast-radius note and goal in every brief, and a QUESTION outcome

> **Status:** In Progress
> **Derived Point Total:** 14
> **Parent:** CR0790
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0790. Delivers the work CR0790 requested.

## Story Breakdown

- [x] [US1456: Lanes spawn the sdlc-builder and sdlc-reviewer agents, whose hand-backs are capped at about 120 words with the detail in the hand-in or verdict file](../stories/US1456-lanes-spawn-the-sdlc-builder-and-sdlc-reviewer.md)
- [x] [US1457: `repo_map` writes a blast-radius note per unit naming its callers, entry points, shipped docs and pinning tests as path:line](../stories/US1457-repo-map-writes-a-blast-radius-note-per.md)
- [ ] [US1458: Builder and reviewer briefs open with the sprint goal and carry the unit's blast-radius note within the brief budget](../stories/US1458-builder-and-reviewer-briefs-open-with-the-sprint.md)
- [ ] [US1459: A builder can return QUESTION naming a sibling instance of its defect and a proposed Affects widening](../stories/US1459-a-builder-can-return-question-naming-a-sibling.md)
- [ ] [US1460: lane land refuses a unit with an unanswered QUESTION until an Affects widening answers it](../stories/US1460-lane-land-refuses-a-unit-with-an-unanswered.md)
- [x] [US1461: The orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule](../stories/US1461-the-orchestrator-guidance-names-the-run-folder-the.md)

## Acceptance Criteria (Epic Level)

- [ ] builder and reviewer hand-backs in a run are at most about 120 words, with the detail in the hand-in or verdict file, and the run's lanes use the sdlc-builder and sdlc-reviewer agents
- [ ] every builder and reviewer brief carries a generated blast-radius note of 150 to 300 tokens and a one-line sprint goal, within the brief's budget
- [ ] a builder can return QUESTION naming a sibling instance and a proposed Affects widening, and lane land refuses the unit until the question is answered
- [ ] the orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
