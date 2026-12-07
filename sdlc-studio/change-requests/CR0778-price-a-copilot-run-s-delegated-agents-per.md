# CR-0778: Price a Copilot run's delegated agents per unit and per role from the session's agentId-tagged usage records

> **Status:** Proposed
> **Priority:** P2
> **Type:** Improvement
> **Size:** L
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/meter_copilot.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_copilot.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:04:12Z

## Summary

On Copilot the session events already hold each sub-agent's usage, tagged by agentId with its components, and `subagent.started`/`subagent.completed` give its display name, model and duration, yet per-unit cost, cost by role, the cache trend and agent minutes all read NOT MEASURED, because those paths read Claude transcripts only (`run_state.agent_transcript_tokens`, `cost_anatomy`). Build a per-agent table (agentId -> unit, role, per-model components, minutes from durationMs) from the records, tag the unit from the lane brief, and feed the existing delegated records, so a Copilot run is priced per unit and per role like a Claude one. Use the records for tokens (they carry components in the skill's measure); `subagent.completed` totalTokens counts cache reads and is a cross-check only. Consider splitting. Reported by a consumer on GitHub Copilot CLI (v6.6.0; the meter, `run_state` token paths and retro capture are unchanged on main), triaged 2026-12-07 at main b4b339a2d by execution in a fixture.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
