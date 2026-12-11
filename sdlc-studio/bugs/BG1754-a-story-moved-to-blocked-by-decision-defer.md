# BG1754: A story moved to Blocked by decision defer --block stays Blocked after its last blocking decision is resolved

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py, changelog.d/BG1754.md
> **Evidence:** an independent reviewer's verdict in run twenty-six (RUN-01M87B5M), recorded as non-blocking and pre-existing at the unit's base (BG1335, engineering seat, verdict dc661386c2cf-328e7e0b)
> **Created:** 2026-11-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M87B5M - raised during the run, 2026-11-25T08:32:42Z

## Summary

`sprint decision defer --block` moves a story to Blocked. Resolving the last blocking decision clears the run state's block, but the story's own status stays Blocked, so it never returns to the batch on its own. Also `deferred_units` drops the unit when its first decision is answered, even if another is still open.

## Steps to Reproduce

1. `sprint decision defer --block` a question for a story in the batch.
2. `sprint decision resolve` it.
3. The story's status is still Blocked.

## Proposed Fix

On the last blocking decision's resolve, restore the status the story held before the block, and keep a unit in `deferred_units` while any of its decisions is open.

## Acceptance Criteria

- [ ] **AC1** A story moved to Blocked by `sprint decision defer --block`: when `sprint decision resolve` answers its last open blocking decision, the story's Status returns to the status it held before the block. Fails on: the story left Blocked
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_resolving_the_last_blocking_decision_restores_the_prior_status
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** A story with two blocking decisions open stays Blocked, and stays in `blocked_units`, when only the first is resolved. Fails on: the status restored while a blocking decision is still open
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_a_story_stays_blocked_while_another_blocking_decision_is_open
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** A unit with two decisions deferred stays in `deferred_units` after the first is resolved, and leaves it when the last is. Fails on: the unit dropped from `deferred_units` with a decision still open
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_deferred_units_keeps_a_unit_while_any_of_its_decisions_is_open
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-25 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
