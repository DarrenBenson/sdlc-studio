# BG1828: The Copilot meter counts sub-agent usage but says it does not, so a supplied delegated total is counted twice

> **Status:** Fixed
> **Severity:** High
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/meter_copilot.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_copilot.py, changelog.d/BG1828.md, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:03:36Z

## Summary

`meter_copilot._scan`/`read_events` (`lib/meter_copilot.py`:152-224) sum every `session.usage_record`, the sub-agent records Copilot tags with a top-level `agentId` and `usage.initiator: sub-agent` included, yet return `includes_subagents: False` (:223), and the stamp carries `subagents: False` (`lib/run_state.py`:1594, :1633). The capture then treats the meter as leaving agents out: retro.py:2955-3000 adds every `--delegated-*` record on top, and the basis says 'delegated agents' spend not in that reading'. Fixture: two main records read 3,110 tokens; with two agentId-tagged records 34,310; a two-stamp window through `run_token_total` gives 34,270, sub-agents included. The consumer's report RUN-01M989VK reads Tokens 2,642,050 (9.7x) = the meter's 388,574, which already holds its 7 sub-agents, plus 2,253,476 supplied for those same agents; the supplied figure (the agents' `subagent.completed` totalTokens) also counts cache reads, which the meter's `tokens` excludes, so the sum mixes two measures. Reported by a consumer on GitHub Copilot CLI (v6.6.0; the meter, `run_state` token paths and retro capture are unchanged on main), triaged 2026-12-07 at main b4b339a2d by execution in a fixture.

## Steps to Reproduce

Write a Copilot events.jsonl under a scratch COPILOT_HOME (a session.start naming the repo, two main usage records, two with `agentId` and initiator sub-agent), read it through `token_meters` with SDLC_STUDIO_HARNESS=copilot: the total includes the sub-agent records and `includes_subagents` is False. Then run `retro.py accuracy --delegated-tokens N --write`: the Tokens row is the meter total plus N.

## Proposed Fix

Report `includes_subagents: True` for a Copilot reading that holds agentId-tagged records (and say so in the basis), so the capture adds no delegated total over them; refuse or warn on a supplied delegated figure the meter already holds.

## Acceptance Criteria

- [ ] **AC1** Given a Copilot session whose events hold main and agentId-tagged sub-agent usage records, and a --delegated-tokens total supplied for those agents, when the meter is read and retro accuracy captures the run, then the reading says it includes sub-agents, its basis no longer says delegated spend is outside it, and the Tokens actual is the meter total alone, not the meter plus the supplied figure
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_copilot.py::CopilotSubagentRecordsTests::test_subagent_records_are_counted_flagged_and_not_added_twice
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
