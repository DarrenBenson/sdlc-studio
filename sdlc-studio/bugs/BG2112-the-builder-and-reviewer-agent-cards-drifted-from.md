# BG2112: The builder and reviewer agent cards drifted from their shipped templates

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md,.claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, changelog.d/BG2112.md
> **Origin:** regression (US1472)
> **Evidence:** devserver1 push gate red on 4 tests in `test_agent_definitions.py`; reproduced on agentbox01 21/12.
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-21T09:10:53Z

## Summary

US1472 changed .claude/agents/sdlc-builder.md and sdlc-reviewer.md but not templates/agents/, so four drift tests in `test_agent_definitions.py` are red and the push gate on devserver1 refuses main.

## Reach

- .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md
- .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md
- .claude/agents/sdlc-builder.md
- .claude/agents/sdlc-reviewer.md

## Steps to Reproduce

Run `.venv/bin/pytest -q .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py`: four tests fail, each naming a card that has drifted from the shipped template.

## Proposed Fix

Carry US1472's load-tolerance and no-live-identifier lines into .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md and sdlc-reviewer.md so each installed card equals its template byte for byte.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every agent card this repo installs under .claude/agents/ is byte-identical to its shipped template under templates/agents/.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** The shipped builder and reviewer templates carry US1472's load-tolerance and no-live-identifier lines, so a fresh install gets them.
  - **Verify:** grep -q "wall-clock" .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
