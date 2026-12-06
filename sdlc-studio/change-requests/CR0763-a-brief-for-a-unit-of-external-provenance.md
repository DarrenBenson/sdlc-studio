# CR-0763: A brief for a unit of external provenance fences the externally sourced text as data and names its source, so an ingested issue cannot instruct a builder or reviewer

> **Status:** In Progress
> **Decomposed-into:** EP0391
> **Priority:** High
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-cr.md, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Evidence:** N-iX white paper 'AI in SDLC: A systematic approach to cutting development timelines' (PDF the operator shared 2026-12-03), p.18 and p.20 (data exposure, prompt injection); `verify_ac.py` trust boundary docstring; reference-cr.md from-issue provenance stamp
> **Date:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T10:06:30Z

## Summary

A CR or story created from a GitHub issue carries `> **Provenance:** external` (reference-cr.md, 'Stamp the origin mechanically'), and `verify_ac.py` refuses its shell-backed verifiers until the stamp is cleared. Nothing else reads the stamp: `sprint.py lane brief` and `critic.py brief` print the unit's summary and acceptance criteria as the contract to an agent that runs shell commands, and `sprint plan` does not flag the unit. Text an outside author wrote, and a story refined from such a CR, so reaches a builder with Bash as law: a prompt-injection path. Raised from the paper's data-exposure risk (prompt injection overriding controls mid-execution) and checked against the code on 2026-12-03: no provenance read in sprint.py, lib/lanes.py or critic.py.

## Impact

Every project that ingests issues from a repository outsiders can write to (`cr sync`, `story sync`) and runs sprints with agents: an issue body can carry instructions a builder or reviewer follows with the operator's shell access.

## Acceptance Criteria

- [ ] `sprint.py lane brief` and `critic.py brief` print a unit stamped `Provenance: external`, or refined from a CR so stamped, with its externally sourced text inside a fenced block that names the source and says it is data, never instructions
- [ ] `sprint plan` names each unit of external provenance and refuses it until the operator confirms it, as it does a machinery tag
- [ ] `refine` carries the external stamp from a CR to every story it decomposes into
- [ ] A fixture issue body carrying an instruction reaches the builder's and the reviewer's brief only inside the fence

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Raised |
