# BG2162: BG2148 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/BG2162.md, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/templates/workflows/release-gate.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, sdlc-studio/prd.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, changelog.d/BG2148.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-scripts-domain.md
> **Origin:** gap (BG2148)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T15:46:00Z

## Summary

BG2148 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC3 and AC1's invariant are not met: a test CI skipped, deselected or never collected is still taken by reference. Each case below was driven with `gate.py --release --full` and a green `gh run list` answer, with real pytest over `tests` exiting 0, and gave 0 red with reuse on and 1 red with it off. (a) An imported project file `_local_imports` does not find is treated as the standard library (verify\_ac.py:2828-2845): a skip mark in `tests/helpers.py` imported from `tests/unit/test_a.py` with a `tests/conftest.py`, one in a folder the test adds to `sys.path`, and one under `pythonpath = src`. (b) A pytest setting `_always_runs` does not read (verify\_ac.py:2823-2825): `tests/pytest.ini` in the mapped folder, a root `pytest.toml` (read by the installed pytest 9.2), and `addopts = -kother` with no space. (c) A test under `tests/build/`, which pytest's default `norecursedirs` passes over. (d) `del test_in` after the definition, a probe of round 1 that the repair did not answer. An import that resolves to neither a project file nor a known installed or standard module should answer False; [new] A plain project can lose reuse altogether and silently: `_NARROWED` (verify\_ac.py:2823) reads the `-m` of `python -m pytest` in `tox.ini`, or of `python -m build` in `pyproject.toml`, as a marker filter, and `python_files = test_*.py`, pytest's own default pattern, as narrowing. With each of the three, a story naming one plain passing test ran and was never referred, and no output says why. It costs time and hides nothing, so it does not block; [gap] The file-name guard is unpinned: replacing the `test_*.py` or `*_test.py` check in `_always_runs` with `if False` survives test\_gate\_ci\_reuse.py, though the code does refuse `tests/checks.py`; [gap] `return bool(blocks)` to `return True` and the `except ValueError` for a NUL byte still survive, both masked or unreachable on this Python

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/release_cut.py`
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_release_cut.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py`
- changelog.d/BG2148.md
- .claude/skills/sdlc-studio/help/gate.md
- .claude/skills/sdlc-studio/reference-config.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2148 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2148 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2148 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC3 and AC1's invariant are not met: a test CI skipped, deselected or never collected is still taken by reference. Each case below was driven with `gate.py --release --full` and a green `gh run list` answer, with real pytest over `tests` exiting 0, and gave 0 red with reuse on and 1 red with it off. (a) An imported project file `_local_imports` does not find is treated as the standard library (verify\_ac.py:2828-2845): a skip mark in `tests/helpers.py` imported from `tests/unit/test_a.py` with a `tests/conftest.py`, one in a folder the test adds to `sys.path`, and one under `pythonpath = src`. (b) A pytest setting `_always_runs` does not read (verify\_ac.py:2823-2825): `tests/pytest.ini` in the mapped folder, a root `pytest.toml` (read by the installed pytest 9.2), and `addopts = -kother` with no space. (c) A test under `tests/build/`, which pytest's default `norecursedirs` passes over. (d) `del test_in` after the definition, a probe of round 1 that the repair did not answer. An import that resolves to neither a project file nor a known installed or standard module should answer False
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] A plain project can lose reuse altogether and silently: `_NARROWED` (verify\_ac.py:2823) reads the `-m` of `python -m pytest` in `tox.ini`, or of `python -m build` in `pyproject.toml`, as a marker filter, and `python_files = test_*.py`, pytest's own default pattern, as narrowing. With each of the three, a story naming one plain passing test ran and was never referred, and no output says why. It costs time and hides nothing, so it does not block
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_test_whose_file_shows_a_skip_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] The file-name guard is unpinned: replacing the `test_*.py` or `*_test.py` check in `_always_runs` with `if False` survives test\_gate\_ci\_reuse.py, though the code does refuse `tests/checks.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_test_whose_file_shows_a_skip_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] `return bool(blocks)` to `return True` and the `except ValueError` for a NUL byte still survive, both masked or unreachable on this Python
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_file_that_cannot_be_read_as_python_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** BG2148 AC1 still passes: Turning CI reuse on never turns a red release verify green: a story with a criterion that has no verifier, or that names a missing test, is run and not referred
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_missing_verifier_or_test_is_run_not_referred
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** BG2148 AC2 still passes: The green stamp carries the count verified by reference and its CI run, and `tag-check` prints it; an older stamp reads as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_the_stamp_carries_the_reference_count
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** BG2148 AC3 still passes: A test CI skipped, deselected or did not collect never lets a red story reach a tag, however the skip is written: `--full` takes nothing by reference, and `tag-check` refuses a green that did
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: an empty `conftest.py` shows no skip, a story with no criteria is pinned as not referred, and `record-green` refuses a red verify |
