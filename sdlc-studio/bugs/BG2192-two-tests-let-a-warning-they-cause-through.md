# BG2192: Two tests let a warning they cause through to a passing run's output

> **Status:** Fixed
> **Small-change:** a054a8774d46caaeac429d2b04d7dc0d6c856f43
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, CHANGELOG.md
> **Origin:** regression (BG2187)
> **Evidence:** devserver1's push gate on a054a8774, 2026-12-23
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T09:37:51Z

## Summary

`test_orchestrated_close_records_and_closes` prints the unknown reviewer model warning that BG2182 and BG2186 gave the close, and `test_a_reject_from_no_seat_prints_no_brief_command`, added by BG2187, prints the legacy card warning. A passing full run then prints 105 diagnostic lines against the recorded 104, and devserver1's push gate refused a054a8774 for it with 12,716 tests passed.

## Reach

- `.claude/skills/sdlc-studio/scripts/tests/test_artifact.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`

## Steps to Reproduce

1. Run `pytest -rP .claude/skills/sdlc-studio/scripts/tests/test_artifact.py .claude/skills/sdlc-studio/scripts/tests/test_sprint.py` and read the captured output of the two tests: each holds its warning.

## Proposed Fix

Capture each warning in its test and assert its wording. The recorded limit stays at 104.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Neither test prints the warning it causes
  - **Verify:** shell out=$(python3 -m pytest -q -rP .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::OrchestratedCloseTests::test_orchestrated_close_records_and_closes .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_reject_from_no_seat_prints_no_brief_command) && ! printf '%s' "$out" | grep -qiE '^warning:'
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `test_orchestrated_close_records_and_closes` prints the unknown reviewer model warning that BG2182 and BG2186 gave the close, and...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::OrchestratedCloseTests::test_orchestrated_close_records_and_closes
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Capture each warning in its test and assert its wording.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_reject_from_no_seat_prints_no_brief_command
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
