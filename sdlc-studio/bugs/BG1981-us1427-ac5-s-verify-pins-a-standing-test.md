# BG1981: US1427 AC5's Verify pins a standing test-count ceiling of 432 on four modules, so any later test added there reddens the release gate though the AC only describes the prune commit

> **Status:** In Progress
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/stories/US1427-prune-the-exact-duplicate-tests-the-double-run.md
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T18:39:02Z

## Summary

US1427 AC5 says the prune commit states the collected count before and after for its touched modules and leaves tools/test-noise-baseline.json unchanged. Its Verify instead asserts, at whatever HEAD it runs on, that four of those modules collect at most 432 tests. Ten fixes since v6.6.1 added tests to `test_sdlc_md.py` and `test_validate.py` (BG1969, BG1962, BG1957 and others), so the same command now collects 450 and the v6.6.2 release gate (gate.py --release on devserver1, commit 05fc28211) refused US1427::AC5. The push gate never runs the verify lane, so nothing caught the drift until the release.

## Steps to Reproduce

At 05fc28211 run US1427 AC5's Verify: pytest --collect-only over the four modules counts 450, more than 432, and the shell test fails.

## Proposed Fix

Point the Verify at what AC5 states: the prune commit 687e93f47's message states the before and after counts (476 before, 466 after), and that commit left tools/test-noise-baseline.json unchanged. Both are fixed facts of history, so the check no longer reddens when later units add tests.

## Acceptance Criteria

- [ ] **AC1** US1427 AC5's Verify checks the prune commit 687e93f47 itself: its message states the before and after collected counts, and its diff leaves tools/test-noise-baseline.json unchanged
  - **Verify:** shell python3 .claude/skills/sdlc-studio/scripts/verify_ac.py run --id US1427 --dry-run 2>&1 | grep -q 'fail=0'
- [ ] **AC2** the Verify passes at HEAD with 450 tests collected in the four modules, and fails against a commit message that states no counts
  - **Verify:** manual run the new AC5 Verify with the commit id swapped for 687e93f47's parent and see it fail

## Impact

A false red on the release gate whenever a later unit adds a test to these modules, holding the tag.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
