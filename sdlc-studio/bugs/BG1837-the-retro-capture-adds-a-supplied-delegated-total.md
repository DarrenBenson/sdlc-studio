# BG1837: The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_reads_true.py, changelog.d/BG1837.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T16:42:17Z

## Summary

`retro.run_attributed_tokens` decides whether a supplied `--delegated-tokens` total is already inside the reading from `run_state.run_token_total(state, cap)` for a Claude capture (retro.py ~2975), which reads the run's STAMPS only and ignores `cap`. A run opened before any sub-agent transcript existed has an open stamp with `subagents: False`; by close the session's subagents directory is populated, so `cap` itself says `includes_subagents: True` and its delta already holds those agents, yet `whole` stays False and every untagged delegated total is added on top. Reproduced on current main with the test fixture (open the run, then add `<session>/subagents/agent-a1.jsonl` with 300,000 tokens and 400,000 more on the main thread, record a 300,000 delegated total): the capture publishes 1,000,000 with measured 700,000 plus delegated 300,000, and its basis says the agent 'is counted in both'. BG1828 fixed the same ordering gap for non-Claude harnesses by reading the capture's own reading as the closing stamp (`run_state.total_closing_on`) and deliberately left the Claude path on stamps.

## Steps to Reproduce

1. Open a run (`run_state.open_run`) while the session has no `<session>/subagents/` directory, so the open stamp carries `subagents: False`.
2. Let sub-agents run, so the session transcript gains `<session>/subagents/agent-*.jsonl` records, and record their reported total with `run_state.record_delegated_tokens`.
3. Call `retro.run_attributed_tokens(root, retro_id)`: `delegated_tokens` is the supplied figure, `tokens` is the measured delta plus it, and the basis admits the agent is counted in both.

## Proposed Fix

Decide `whole` for a Claude capture the way the other harnesses are decided: treat the capture's own reading as the closing stamp (`run_state.total_closing_on(state, cap)`) so a reading that holds its sub-agents suppresses the supplied total. Update the `run_attributed_tokens` docstring and the 'meter stamps do not say theirs did' basis branch to match, and keep the existing stamp-only expectations that the report tests pin by giving them a stamp that really lacks the flag.

## Acceptance Criteria

- [ ] **AC1** Given a Claude run whose only stamp predates its sub-agents and a session reading that holds their transcripts, when retro accuracy captures the run with a supplied delegated total, then the Tokens actual is the measured delta alone and the basis says the supplied total is not added
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::StaleOpenStampTests::test_a_claude_reading_holding_subagents_is_not_topped_up_by_a_supplied_total
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** Given the same run whose reading holds no sub-agent transcripts, when a delegated total is supplied, then it is still added and the figure is still labelled a lower bound
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::StaleOpenStampTests::test_a_reading_without_subagent_transcripts_still_adds_the_supplied_total
  - **Verified:** yes (2026-12-09)

## Impact

A published retro Tokens actual and the tokens-per-point figure derived from it count a delegated agent's spend twice for any run opened before its first sub-agent. The report, which stamps a closing reading afterwards, then adds nothing, so the retro and the report disagree about the same run. Filed Medium: it inflates a velocity input and is the common shape (a run opens at plan time, agents come later); a supplied total is optional, so some runs never meet it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
