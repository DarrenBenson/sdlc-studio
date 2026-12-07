# BG1829: A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG1829.md, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:03:56Z

## Summary

On a Copilot reading the report says the priced figure was 'read from the main thread only, once per message - a lower bound, since a subagent's transcript was not read' (`sprint_report.py`:3956, keyed on `includes_subagents`), Cost by role says 'no session transcript (*.jsonl) in ~/.claude/projects/...' (`cost_anatomy` via `run_state.py`:1868), and each unpriced unit's remedy is `sprint.py lane return --units <id> --agent A`, which reads an `agent-<id>.jsonl` from the Claude projects store (`run_state.py`:1045, :1078, :1502) that a Copilot project never has. The consumer's RUN-01M989VK carries five close gaps whose only remedy is that command. Reported by a consumer on GitHub Copilot CLI (v6.6.0; the meter, `run_state` token paths and retro capture are unchanged on main), triaged 2026-12-07 at main b4b339a2d by execution in a fixture.

## Steps to Reproduce

Render the sprint report of a run metered by copilot with unpriced units: the priced note, the Cost by role line and each unit's remedy name Claude transcripts.

## Proposed Fix

Word each line for the harness that metered the run: say the Copilot reader does not split by role, and offer `lane return --agent` only where a transcript can exist (otherwise `--tokens N`, labelled supplied).

## Acceptance Criteria

- [ ] **AC1** Given a run metered by copilot with an unpriced unit, when the report is rendered, then neither the priced note nor the Cost by role line names a Claude transcript or the Claude projects store, and the unit's remedy is not lane return --agent; a run metered by claude keeps today's wording
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::CopilotRunWordingTests::test_copilot_run_names_no_claude_transcript_or_agent_remedy

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
