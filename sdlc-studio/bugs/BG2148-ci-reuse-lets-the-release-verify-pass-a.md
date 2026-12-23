# BG2148: CI reuse lets the release verify pass a story with no verifier or a deleted test

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/BG2148.md, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md
> **Origin:** gap (US1471)
> **Evidence:** five-leg review before v6.8.0, CODE-1
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:22Z

## Summary

With `gate.ci_reuse.enabled` on, `gate.ci_reuse_split` refers a whole story to a green CI job because the job ran the test files it names. It does not ask whether every criterion has a verifier or whether each named test still exists, so `--release --full` passes stories that fail with reuse off, having run none. `record-green` then stamps the mode `full` with no count of the references, and `tag-check` accepts it. Reuse is off by default.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/release_cut.py`
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Turn on `gate.ci_reuse` with a green CI run on the tree.
2. Give one Done story a second criterion with no `Verify:` line, and another a deleted test node.
3. `gate.py --release --full` passes; with reuse off it is red on both.

## Proposed Fix

Refer a story only when every criterion has a verifier and every node it names is still there, and carry the reference count onto the stamp and what `tag-check` prints.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Turning CI reuse on never turns a red release verify green: a story with a criterion that has no verifier, or that names a missing test, is run and not referred
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_missing_verifier_or_test_is_run_not_referred
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The green stamp carries the count verified by reference and its CI run, and `tag-check` prints it; an older stamp reads as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_the_stamp_carries_the_reference_count
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A test CI skipped, deselected or did not collect never lets a red story reach a tag, however the skip is written: `--full` takes nothing by reference, and `tag-check` refuses a green that did
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
| 2026-12-22 | Claude (v6.8 run 5) | AC3 added for the product seat's REJECT: a test CI skipped or never collected |
| 2026-12-22 | Claude (v6.8 run 5) | AC3 reworded for the round 2 REJECTs: reading the source cannot show that CI ran a test, so a tag takes nothing by reference |
| 2026-12-22 | Claude (v6.8 run 5) | Closed on AC3 as reworded. The wording is provisional: Darren has been asked and has not ruled, and can hold this bug open before the tag |
| 2026-12-23 | Claude (v6.8 run 5) | AC3 stands as reworded by Darren Benson's ruling (D0747) and is no longer provisional |
