# CR-0790: Leaner orchestration: capped hand-backs, a blast-radius note and sprint goal in every brief, and a QUESTION outcome for builders

> **Status:** In Progress
> **Decomposed-into:** EP0414
> **Priority:** Medium
> **Type:** Improvement
> **Affects:** sdlc-studio/change-requests/
> **Evidence:** Read-only transcript analysis of RUN-01M9G9F2, RUN-01M9J4FZ, RUN-01M9N1TC, RUN-01M9RZ6R and RUN-01M9SYPR (14/12/2026); REJECTs on BG1889, BG1319, BG1969, BG1906
> **Date:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T23:12:57Z

## Summary

A read-only analysis of the orchestrator's transcripts over the last five delivery runs (2,506 calls, context averaging 244k tokens) found the context dominated by harness overhead (system prompt, tool definitions and listings, about 39%), subagent hand-backs (13.5%, median about 1,700 tokens each) and command output (12%), and found that about 6 to 7 of 33 REJECTs (18 to 21%) traced to a builder guessing, or leaving a sibling instance of its own defect outside Affects, where a question or a note of the change's reach would have prevented it. BG1889 and BG1319 were each rejected on exactly the sibling their builder saw and left; BG1969 (two rounds) and BG1906 never saw theirs. A REJECT round costs about 200k subagent tokens; a capped question costs about 500. Of 385 [gap] and [pre-existing] findings, a hand-graded sample suggests 25 to 55 were preventable by a blast-radius note.

Proposed changes, none made until this CR is approved and run:

1. Capped hand-backs. Builder and reviewer hand-backs return at most about 120 words (outcome, commit, one-line result); detail goes to the hand-in file or the verdict file. Runs use the repository's own sdlc-builder and sdlc-reviewer agent definitions, which already state the cap, in place of general-purpose agents briefed to return full blocks. Estimated saving about 11% of orchestrator context per call.
2. A blast-radius note in every brief. A script (from `repo_map.py`'s dependents index plus a grep of shipped docs and pinning tests) writes 150 to 300 tokens per unit: callers, entry points, shipped docs and tests that pin the behaviour, as path:line. Grooming reads the same note, so Affects is widened before the build rather than after a REJECT. About 45k tokens across a 146-unit window.
3. A one-line sprint goal at the head of every builder and reviewer brief.
4. A QUESTION builder outcome, beside DONE, BLOCKED and HANDOFF. A builder that finds a sibling instance of its own defect class outside Affects, without which its criteria would be false, stops before staging and returns QUESTION with path:line and a proposed Affects widening; lane land refuses a unit with an unanswered QUESTION. A sibling outside the defect class is listed in the hand-in and the build carries on, so waves do not stall on over-asking.
5. Orchestrator setup guidance (documentation, not code): run the orchestrator from the project folder rather than a neighbouring one, turn off MCP servers, plugins and skills the run never uses, and start a fresh session per run or compact at about 250k. Estimated 14 to 22% per call for the harness profile, 15 to 30% for the session policy (overlapping item 1).

Interacting requirements, each to be resolved in its story: the builder agent's outcome contract (.claude/agents/sdlc-builder.md, DONE/BLOCKED/HANDOFF) and the reviewer's (.claude/agents/sdlc-reviewer.md); sprint.py `LANE_OBLIGATIONS` and lane land (where an unanswered QUESTION must refuse); `_approach_hold` (HANDOFF stays the approach-review path, QUESTION is distinct); critic.py brief and `check_budgets`' brief ceiling (the note and goal line must fit, or the ceiling is moved by an explicit ruling); the Affects discipline lane land enforces (a widening answers a QUESTION through the existing Affects edit path, never around it); `repo_map.py` (the note's source); the lessons digest in the brief (CR0789 trims it: sequence the two so budgets are measured once); the hand-in file format (where the detail of a capped hand-back goes); reference-sprint.md and the orchestrator guidance in the doctrine (item 5).

## Impact

Lower orchestrator cost per run (an estimated 25 to 40% of its context combined) and fewer REJECT rounds and follow-up findings, at the cost of one new builder outcome and a generated note per brief.

## Acceptance Criteria

- [ ] builder and reviewer hand-backs in a run are at most about 120 words, with the detail in the hand-in or verdict file, and the run's lanes use the sdlc-builder and sdlc-reviewer agents
  - **Verify:** manual read the hand-backs of the first run after the change: each at most about 120 words
- [ ] every builder and reviewer brief carries a generated blast-radius note of 150 to 300 tokens and a one-line sprint goal, within the brief's budget
  - **Verify:** manual read three briefs from that run for the note and the goal line, and run check_budgets
- [ ] a builder can return QUESTION naming a sibling instance and a proposed Affects widening, and lane land refuses the unit until the question is answered
  - **Verify:** manual in a scratch run, return QUESTION from a lane and see lane land refuse it until answered
- [ ] the orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule
  - **Verify:** manual read the guidance in reference-sprint.md

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Raised |
