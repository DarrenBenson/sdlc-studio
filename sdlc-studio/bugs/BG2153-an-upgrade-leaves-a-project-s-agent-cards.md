# BG2153: An upgrade leaves a project's agent cards at their old text and says nothing

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/migrate.py, .claude/skills/sdlc-studio/scripts/init.py, .claude/skills/sdlc-studio/scripts/tests/test_migrate.py, .claude/skills/sdlc-studio/scripts/tests/test_init.py
> **Origin:** gap (US1415)
> **Evidence:** five-leg review before v6.8.0, CODE-5
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:36Z

## Summary

`migrate.py` reports the version and the seats but not a project's copies of the sdlc-builder and sdlc-reviewer definitions, so an upgraded project keeps a reviewer card that lacks the rules on batches, fenced outside text and sleeps in tests. The briefs carry the fence note themselves, so guidance is lost and no gate is.

## Reach

- .claude/skills/sdlc-studio/scripts/migrate.py
- .claude/skills/sdlc-studio/scripts/init.py

## Steps to Reproduce

1. Upgrade an unedited 6.7.0 project and run `migrate.py --apply`.
2. Read `.claude/agents/sdlc-reviewer.md`: it still says it reviews one unit.

## Proposed Fix

Report each agent card that differs from the shipped template, and offer to rewrite one nobody edited.

## Acceptance Criteria

- [ ] **AC1 (invariant)** After migrate, a project knows which of its agent cards differ from the shipped ones
- [ ] **AC2** The behaviour described is corrected: `migrate.py` reports the version and the seats but not a project's copies of the sdlc-builder and sdlc-reviewer definitions, so an upgraded project keeps a...
- [ ] **AC3** The proposed fix lands, pinned by a test: Report each agent card that differs from the shipped template, and offer to rewrite one nobody edited.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
