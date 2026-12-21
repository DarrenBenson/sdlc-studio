# BG2113: `test_sprint.py` has a `__main__` guard above a test class

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py, changelog.d/BG2113.md
> **Origin:** regression (BG2102)
> **Evidence:** devserver1 push gate red on `test_repo_hygiene`; reproduced on agentbox01 21/12.
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (orchestrator); human; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-21T09:10:55Z

## Summary

BG2102 appended RoundTwoHandoverBriefTierTests below the module's `__main__` guard, so a direct run drops that class and `test_repo_hygiene`'s guard-at-EOF test is red, refusing the push.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`

## Steps to Reproduce

Run `.venv/bin/pytest -q .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py`: GuardAtEofTests names test_sprint.py, guard followed by a ClassDef.

## Proposed Fix

Move the `__main__` guard to the true end of `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every test module's `__main__` guard is its last statement.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** RoundTwoHandoverBriefTierTests still runs and passes after the guard moves.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::RoundTwoHandoverBriefTierTests
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | Claude (orchestrator) | Filed |
