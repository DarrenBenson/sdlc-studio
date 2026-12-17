# BG2069: Agent-instructions template sits at 4997 of its 5000 characters, and help/init.md still lists the old separate onboarding steps instead of start

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/help/init.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py, changelog.d/BG2069.md
> **Origin:** gap (US1455)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:21Z

## Summary

templates/agent-instructions.md is 4997 characters against the 5,000 cap `test_agent_instructions_budget.py` holds, so any edit refuses until something is cut. help/init.md 'Onboarding an agent to this project' (lines ~247-258) still lists doctrine, seed/check and lessons recall as separate steps, though the template's start-here list is now one step naming `/sdlc-studio start`.

## Reach

- .claude/skills/sdlc-studio/templates/agent-instructions.md
- .claude/skills/sdlc-studio/help/init.md
- `.claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py`

## Steps to Reproduce

1. wc -m .claude/skills/sdlc-studio/templates/agent-instructions.md prints 4997.
2. Read help/init.md onboarding steps 1-4: they do not name start.

## Proposed Fix

Trim the template for headroom and have the onboarding list in help/init.md point at `/sdlc-studio start` for the session-start digest.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The agent-instructions template leaves headroom under its cap, and help/init.md onboarding names the same start step the template does.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given the template, when its characters are counted, then it is at most 4,900 against the 5,000 cap
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests::test_the_template_keeps_headroom
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given help/init.md, when the onboarding steps are read, then they name `/sdlc-studio start`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests::test_init_onboarding_names_start
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
