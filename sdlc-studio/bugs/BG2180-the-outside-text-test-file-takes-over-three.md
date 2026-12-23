# BG2180: The outside-text test file takes over three times as long as it did before run 5's last fixes

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, changelog.d/BG2180.md
> **Origin:** regression (BG2176)
> **Evidence:** qa seat's last review of BG2176 (f200c77659d8), filed after RPT0073 was signed
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:29Z

## Summary

`test_external_text_fence.py` took 118 s for 27 tests at e19d89385, 258 s at c6627f5c0 and 441 s at 4ad9202cf, single runs on a busy host. Each command it starts reads the shipped text in four readings, which adds about a second to every brief in a project that holds an external unit, and one test works out the outside text again for each of several hundred comparisons. The release gate and every full suite pay for it.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py`

## Steps to Reproduce

1. Run `pytest test_external_text_fence.py` at e19d89385 and at 4ad9202cf on the same host and compare the times.

## Proposed Fix

Work out the outside text once per project in the test, and look up only the shipped runs that can match.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The file's time is back near what it was, with every case it holds still run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `test_external_text_fence.py` took 118 s for 27 tests at e19d89385, 258 s at c6627f5c0 and 441 s at 4ad9202cf, single runs on a busy host.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Work out the outside text once per project in the test, and look up only the shipped runs that can match.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::SourceRuleTests::test_changing_the_projects_words_changes_nothing_outside_a_fence
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
| 2026-12-23 | Claude (v6.8 cut run) | Round 1 repair: a held run of one word is cut out again, and AC3 names that test |
| 2026-12-23 | Claude (v6.8 run 5) | Each criterion on how a copy is recognised names the test that holds it now. BG2142 removed the comparison: once a project holds outside text all its text is fenced, so the copies these criteria name are fenced however they are written |
