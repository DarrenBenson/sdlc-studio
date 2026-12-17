# BG2087: A retired config key or a new test module reaches only the push gate before its coupled edits are checked

> **Status:** Open
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py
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

- [ ] **AC1 (invariant)** A change that a push-gate inventory test would refuse is refused at the commit that makes it.
- [ ] **AC2** The behaviour described is corrected: Retiring a config default needs `RETIRED_CONFIG_KEYS`, a Breaking fragment and an upgrade-page row; a new test module needs a noise entry.
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Remove a key from config-defaults.yaml and commit: the commit passes; the push gate fails `test_lean_migrate_config`, `test_lean_breaking_inventory` and...
- [ ] **AC4** The proposed fix lands, pinned by a test: Select those lean tests in the commit lane when config-defaults.yaml or a test module is added or removed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
