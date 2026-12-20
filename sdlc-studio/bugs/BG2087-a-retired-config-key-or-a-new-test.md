# BG2087: A retired config key or a new test module reaches only the push gate before its coupled edits are checked

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2087.md
> **Origin:** gap (run 3 (RUN-01MA0PHX))
> **Evidence:** push5.log, push6.log, push7.log
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:26Z

## Summary

Retiring a config default needs `RETIRED_CONFIG_KEYS`, a Breaking fragment and an upgrade-page row; a new test module needs a noise entry. None is checked at commit time, so each surfaced in a 25-minute push gate (run 3: four refused pushes for `cost.baseline_per_point` and new test modules).

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `tools/test_selection.py`

## Steps to Reproduce

Remove a key from config-defaults.yaml and commit: the commit passes; the push gate fails test_lean_migrate_config, test_lean_breaking_inventory and test_lean_upgrade_page_docs in turn.

## Proposed Fix

Select those lean tests in the commit lane when config-defaults.yaml or a test module is added or removed.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A change that a push-gate inventory test would refuse is refused at the commit that makes it: gate.py's commit-time selection (`select_tests`) adds the inventory tests that read the changed inventory, and the fix stays inside that selection.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_a_change_an_inventory_test_reads_selects_that_inventory_test
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** The behaviour described is corrected: a change to config-defaults.yaml selects, at commit time, the tests that check a retired key's paperwork (`RETIRED_CONFIG_KEYS` in test_lean_migrate_config.py, the Breaking fragment and the upgrade-page row).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_a_config_defaults_change_selects_the_retired_key_inventory_tests
  - **Verified:** yes (2026-12-20)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: `select_tests` over a change that removes a key from config-defaults.yaml returns a resolved selection holding every module the run 3 push gate failed on for that removal, so the commit lane runs them before the push.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_removing_a_config_default_selects_what_the_push_gate_failed_on
  - **Verified:** yes (2026-12-20)
- [ ] **AC4** The proposed fix lands, pinned by a test: adding or removing a test module selects, at commit time, the inventory test that checks the module's noise entry.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_adding_or_removing_a_test_module_selects_the_noise_inventory_test
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
