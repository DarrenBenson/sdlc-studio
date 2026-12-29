# BG2279: Sprint sign repeats its refusal line once for each checklist item it holds

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (US1489)
> **Evidence:** US1489 round 2 and US1490 round 3 reviews
> **Created:** 2026-12-29
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-29T13:56:38Z

## Summary

`sprint.py sign` refusing on three checklist items prints `sprint sign refused, for the reason in the fenced block` three times through a pipe, each over a block of one line. One line over one block would do. Beside it, `critic.py approach spend` with no run open shows a tab typed in `--seat` as a space.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Run `sprint.py sign` through a pipe on a run whose checklist holds three unanswered items.

## Proposed Fix

Gather the items and print one refusal over one block.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `sprint.py sign` refusing on three checklist items prints `sprint sign refused, for the reason in the fenced block` three times through a pipe, each over a...
- [ ] **AC2** The behaviour described is corrected: `sprint.py sign` refusing on three checklist items prints `sprint sign refused, for the reason in the fenced block` three times through a pipe, each over a...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Run `sprint.py sign` through a pipe on a run whose checklist holds three unanswered items.
- [ ] **AC4** The proposed fix lands, pinned by a test: Gather the items and print one refusal over one block.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-29 | sdlc-studio | Filed |
