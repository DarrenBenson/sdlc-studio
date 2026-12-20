# BG2099: BG2087 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py,.claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG2099.md, tools/tests/test_test_noise.py, changelog.d/BG2087.md
> **Origin:** gap (BG2087)
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA5K5R - raised during the run, 2026-12-20T13:21:19Z

## Summary

BG2087 was rejected at round 2, the review cap, by product-seat-BG2087-afa0990ea036d4372 (product), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC4 is not delivered on this repo's own configured commit path: `_inventory_selectors` defers the noise inventory module whenever the SELECTING interpreter lacks pytest (gate.py `_pytest_available`, `needs_pytest` branch, added by 82df5ca54), but the pre-commit hook computes the selection with the local `python3` (.githooks/pre-commit:493) while commit-msg ships the selectors to `sdlc.gateHost` (.githooks/commit-msg:340-345), which runs them under pytest. Here sdlc.gateHost=devserver1 (pytest 9.1.1) and local python3 has no pytest, so `gate.py --suite-decision --changed .claude/skills/sdlc-studio/scripts/tests/test_lean_migrate_config.py` (and `--changed tools/test-noise-baseline.json`) prints "left to the push: tools/tests/test\_test\_noise.py" and no noise selector: an added or removed test module still meets its noise check only at the 25-minute push gate, the exact run 3 refusal the bug exists to stop. At the base ref the module was never selected, so this is not a regression, but the deferral rule is new and keys on the wrong interpreter (it should ask whether the runner, gate host included, has pytest); the AC4 test pins only a mocked `_pytest_available` (test\_gate.py:4046, 4213) so it is green on a host where the behaviour is absent; [gap] the changelog fragment and the INVENTORY\_TESTS comment say the noise module is left to the push "where pytest is absent", which reads as the runner; it is the interpreter running the selection, so the sentence over-claims for a gate-host setup (changelog.d/BG2087.md, gate.py INVENTORY\_TESTS comment); [gap] the deferral reason is appended to `result["reason"]`, which the pre-commit hook prints only on a skip, so on a run the operator is never told the noise check was deferred (.githooks/pre-commit:496-497 reads the reason only in the skip branch); [pre-existing] the bug's Reach names `tools/test_selection.py`, which does not exist and never has (`git log --all -- tools/test_selection.py` is empty); the selection lives in gate.py, which the diff covers, so the Reach line is a grooming error on the artefact, not a missed path in the fix

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- changelog.d/BG2087.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2087 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2087 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2087 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC4 is not delivered on this repo's own configured commit path: `_inventory_selectors` defers the noise inventory module whenever the SELECTING interpreter lacks pytest (gate.py `_pytest_available`, `needs_pytest` branch, added by 82df5ca54), but the pre-commit hook computes the selection with the local `python3` (.githooks/pre-commit:493) while commit-msg ships the selectors to `sdlc.gateHost` (.githooks/commit-msg:340-345), which runs them under pytest. Here sdlc.gateHost=devserver1 (pytest 9.1.1) and local python3 has no pytest, so `gate.py --suite-decision --changed .claude/skills/sdlc-studio/scripts/tests/test_lean_migrate_config.py` (and `--changed tools/test-noise-baseline.json`) prints "left to the push: tools/tests/test\_test\_noise.py" and no noise selector: an added or removed test module still meets its noise check only at the 25-minute push gate, the exact run 3 refusal the bug exists to stop. At the base ref the module was never selected, so this is not a regression, but the deferral rule is new and keys on the wrong interpreter (it should ask whether the runner, gate host included, has pytest); the AC4 test pins only a mocked `_pytest_available` (test\_gate.py:4046, 4213) so it is green on a host where the behaviour is absent
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] the changelog fragment and the INVENTORY\_TESTS comment say the noise module is left to the push "where pytest is absent", which reads as the runner; it is the interpreter running the selection, so the sentence over-claims for a gate-host setup (changelog.d/BG2087.md, gate.py INVENTORY\_TESTS comment)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] the deferral reason is appended to `result["reason"]`, which the pre-commit hook prints only on a skip, so on a run the operator is never told the noise check was deferred (.githooks/pre-commit:496-497 reads the reason only in the skip branch)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [pre-existing] the bug's Reach names `tools/test_selection.py`, which does not exist and never has (`git log --all -- tools/test_selection.py` is empty); the selection lives in gate.py, which the diff covers, so the Reach line is a grooming error on the artefact, not a missed path in the fix
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2087 AC1 still passes: A change that a push-gate inventory test would refuse is refused at the commit that makes it: gate.py's commit-time selection (`select_tests`) adds the inventory tests that read the changed inventory, and the fix stays inside that selection.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_a_change_an_inventory_test_reads_selects_that_inventory_test
- [ ] **AC7** BG2087 AC2 still passes: The behaviour described is corrected: a change to config-defaults.yaml selects, at commit time, the tests that check a retired key's paperwork (`RETIRED_CONFIG_KEYS` in `test_lean_migrate_config.py`, the Breaking fragment and the upgrade-page row).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_a_config_defaults_change_selects_the_retired_key_inventory_tests
- [ ] **AC8** BG2087 AC3 still passes: Following the recorded steps no longer reproduces the defect: `select_tests` over a change that removes a key from config-defaults.yaml returns a resolved selection holding every module the run 3 push gate failed on for that removal, so the commit lane runs them before the push.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_removing_a_config_default_selects_what_the_push_gate_failed_on
- [ ] **AC9** BG2087 AC4 still passes: The proposed fix lands, pinned by a test: adding or removing a test module selects, at commit time, the inventory test that checks the module's noise entry.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::TestSelectionTests::test_adding_or_removing_a_test_module_selects_the_noise_inventory_test

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
