# BG1987: Three test modules are never selected by a change to their subject and one is credited to the wrong script

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py, .claude/skills/sdlc-studio/scripts/tests/test_report_waivers_in_force_used.py, .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py, .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py, .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py
> **Evidence:** RV0031 TSD-2, TSD-3, TSD-4
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:24:49Z

## Summary

Commit-time selection misses three modules. `test_lessons_close_ordered_item.py` and `test_lessons_placeholders.py` load `lessons.py` under the spec names `lessons_close_ordered` and `lessons_placeholders_subject`, which `gate._LOADER_NAME` does not map to lessons.py, so `gate.select_tests(".", [".claude/skills/sdlc-studio/scripts/lessons.py"])` selects 40 modules and neither of them; the BG1860, BG1890, BG1011 and BG1884 tests then run only at push. `test_report_waivers_in_force_used.py` (BG1008) imports only `decisions` and the `test_lean_report` fixture, so a `sprint_report.py` change does not select it. `test_spend_correction.py` is selected correctly but `test_census.attribute` credits it to ledger.py by `reference`, because it says "ledger" 28 times meaning the spend ledger.

Widened 2026-12-15 (from BG2020): test_command_examples declares 17 test-census-subject lines but gate.py reads only the first, and test_cr0787_docs and test_bug_reach's shipped-examples test read skill pages without being selected when those pages change; the fix covers these too.

## Steps to Reproduce

1. `python3 -c "import gate; print(gate.select_tests('.', ['.claude/skills/sdlc-studio/scripts/lessons.py']))"` from the scripts folder: neither lessons module is listed.
2. The same for sprint_report.py: test_report_waivers_in_force_used.py is not listed.
3. `test_census.attribute` on test_spend_correction.py returns ledger.py by reference.

## Proposed Fix

Add `# test-census-subject:` markers naming lessons.py to the two lessons modules, `sprint_report.py` to `test_report_waivers_in_force_used.py`, and `lib/spend_corrections.py` (or sprint.py) to `test_spend_correction.py`.

## Acceptance Criteria

- [ ] **AC1** Given a change to lessons.py, when `gate.select_tests` runs, then both lessons modules are selected
  - **Verify:** manual run gate.select_tests on .claude/skills/sdlc-studio/scripts/lessons.py: test_lessons_close_ordered_item.py and test_lessons_placeholders.py are listed
- [ ] **AC2** Given a change to `sprint_report.py`, when `gate.select_tests` runs, then `test_report_waivers_in_force_used.py` is selected
  - **Verify:** manual run gate.select_tests on .claude/skills/sdlc-studio/scripts/sprint_report.py: test_report_waivers_in_force_used.py is listed
- [ ] **AC3** Given `test_spend_correction.py`, when `test_census.attribute` reads it, then it is credited to `spend_corrections.py` or sprint.py, not ledger.py
  - **Verify:** manual run test_census.attribute on test_spend_correction.py: the subject is not ledger.py

## Impact

A lessons.py or `sprint_report.py` commit skips tests that pin its own fixes until the push, and the cost report charges about 370 test lines to an unrelated script.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-15 | sdlc-studio | Widened to the 6.6.3 census gaps; BG2020 closed as its duplicate |
| 2026-12-16 | Claude | Affects widened at repair: the widened Summary names three more modules whose selection headers live in their own files |
