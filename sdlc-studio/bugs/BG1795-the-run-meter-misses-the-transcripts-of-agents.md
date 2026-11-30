# BG1795: The run meter misses the transcripts of agents a Workflow spawns

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py, .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py
> **Escaped:** yes
> **Shipped-in:** v6.5.0
> **Evidence:** Independent recount of session acd73b30 on 2026-11-29: 1,550 transcripts, 245 of them under `subagents/workflows/wf_fe1e3fc5-85d`/; run 28's window recounted to the cent ($681.72) because no workflow ran inside it
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-29T11:52:32Z

## Summary

Claude Code writes the transcript of each agent its Workflow tool spawns one folder below the session's subagents folder, at `subagents/workflows/<run id>/agent-*.jsonl`. The run meter (`run_state._collect`), the unit reader beside it, the cost-by-role anatomy (`cost_anatomy`) and verdict provenance read `subagents/agent-*.jsonl` only, so a run that drives agents through a Workflow reads short by their whole spend and says nothing, where the meter's own rule is that a short figure is the expensive failure. Seen on 2026-11-29 by an independent recount of this repository's session: it holds 245 such transcripts (one workflow on 2026-11-17, 1,520 calls, $142.86 at list prices). None fell inside a run's window, so no signed figure is wrong; the skill's own commands do not spawn Workflow agents, which is why this is Low.

## Steps to Reproduce

1. In a fixture session folder put one agent transcript at `subagents/agent-a1.jsonl` and one at `subagents/workflows/wf_x/agent-a2.jsonl`, each with one usage record under its own message id.
2. Read the session with `run_state.session_tokens` and with `sprint cost --anatomy`.
3. Both readings count a1's tokens and not a2's.

## Proposed Fix

Read `subagents/**/agent-*.jsonl` at every site that globs the subagents folder, still once per message id, and count a workflow agent under its own role in the anatomy. Test a nested transcript beside a flat one, with a positive control that the flat-only fixture reads as before.

## Root Cause

US1091 (fcb7f0717, 2026-10-22) made the meter read every subagent transcript, and at the time
every one sat directly in `subagents/`, so `subagents/agent-*.jsonl` was the whole set. Claude
Code's Workflow tool later began writing its agents one folder lower, at
`subagents/workflows/<run id>/`; the first such folder in this repository's sessions is dated
2026-11-17, within the 6.5 runs. Nothing re-checked the glob against the harness's layout: the
meter's tests build their own flat fixture folders, so they pin the layout the code assumed
rather than the one the harness writes (LL0020), and the same glob was copied into the cost
anatomy (US1124) and verdict provenance without a shared reader. What would have
caught it is one transcript-listing helper the three readers share, tested against a fixture
shaped like a real session folder, which is the fix BG1795 lands.

## Acceptance Criteria

### AC1: the run meter reads a Workflow agent's transcript

- **Given** a fixture session folder holding `subagents/agent-a1.jsonl` and
  `subagents/workflows/wf_x/agent-a2.jsonl`, each with one usage record under its own message id,
  and a copy of a1's record under the same message id in the nested folder
- **When** `run_state.session_tokens` reads the session
- **Then** a1 and a2 are each counted once, the message id seen in both folders is counted once,
  and a fixture holding only the flat transcript reads exactly as it does at HEAD
- **Fails on:** HEAD, which counts a1 and not a2
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py::WorkflowAgentTests::test_the_meter_reads_a_workflow_agent
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py report`, whose actuals come from `run_state.session_tokens`

### AC2: the cost anatomy and verdict provenance read it too

- **Given** the same fixture
- **When** `sprint.py cost --anatomy` reads the session and verdict provenance looks up a2 by its
  agent id
- **Then** the anatomy counts a2 under the role its own transcript and metadata give, its total
  equals the meter's, and the provenance lookup finds a2's transcript
- **Fails on:** HEAD, whose anatomy omits a2 and whose lookup finds nothing for it
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py::WorkflowAgentTests::test_the_anatomy_and_provenance_read_a_workflow_agent
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py cost --anatomy`, and `critic.py`, which reads verdict provenance

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Filed |
