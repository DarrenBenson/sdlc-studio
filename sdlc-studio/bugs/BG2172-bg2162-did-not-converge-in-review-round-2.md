# BG2172: BG2162 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, changelog.d/BG2172.md, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/templates/workflows/release-gate.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, sdlc-studio/prd.md, sdlc-studio/trd.md, sdlc-studio/tsd.md, changelog.d/BG2148.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-scripts-domain.md, changelog.d/BG2162.md, tools/remote-gate.sh, tools/tests/test_remote_gate_release.py, tools/tests/test_gate_prereqs.py
> **Origin:** regression (BG2162)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T18:03:40Z

## Summary

BG2162 was rejected at round 2, the review cap, by Claude (product), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] `record-green` now refuses a genuine gate-host green when this clone holds an older red verify record for the same commit (release\_cut.py, the `run.get("count")` check in `record_green`, called by tools/remote-gate.sh:323). Driven with the real remote-gate.sh and its test fixture: a local `last-release-verify.json` with `count` 2 for HEAD, then `push --commit HEAD --release` passing on the host, gives exit 2, "its green could not be recorded here", and no stamp. With release\_cut.py from 43bde1091 the same steps exit 0 and write the stamp. The host's verify record is never brought back, so the check reads another machine's older run as "the last release verify". A red here followed by a pass on the gate host is the ordinary use of that host, and the message offers no way out short of a local full run or deleting the record.; [gap] The same stale local record also decides the host green's other fields: `record_green` would copy a local plain run's `by_reference` rows onto it, and `tag-check` would then refuse it although the host ran `--full`. This follows from the code and was not driven. One repair answers both: let the gate-host route say what it verified, rather than read this clone's record.; [gap] Two mutants survive test\_gate\_ci\_reuse.py over correct code: dropping the `run.get("commit") == sha` half of the new red check, so another commit's red would refuse this one, and dropping `not node.bases` in `_collected_classes`.; [pre-existing] A plain `--release` that refers every story still prints "0 AC(s) not run" beside "not executed here" (gate.py, scope clause).

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/release_cut.py`
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_release_cut.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py`
- changelog.d/BG2162.md
- .claude/skills/sdlc-studio/help/gate.md
- .claude/skills/sdlc-studio/reference-config.md
- .claude/skills/sdlc-studio/templates/workflows/release-gate.md
- .claude/skills/sdlc-studio/reference-scripts-verify.md
- sdlc-studio/prd.md
- sdlc-studio/trd.md
- sdlc-studio/tsd.md
- changelog.d/BG2148.md
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- .claude/skills/sdlc-studio/reference-scripts-domain.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2162 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2162 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2162 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_green_is_recorded_only_for_the_sha_the_host_passed
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] `record-green` now refuses a genuine gate-host green when this clone holds an older red verify record for the same commit (release\_cut.py, the `run.get("count")` check in `record_green`, called by tools/remote-gate.sh:323). Driven with the real remote-gate.sh and its test fixture: a local `last-release-verify.json` with `count` 2 for HEAD, then `push --commit HEAD --release` passing on the host, gives exit 2, "its green could not be recorded here", and no stamp. With release\_cut.py from 43bde1091 the same steps exit 0 and write the stamp. The host's verify record is never brought back, so the check reads another machine's older run as "the last release verify". A red here followed by a pass on the gate host is the ordinary use of that host, and the message offers no way out short of a local full run or deleting the record.
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_green_is_recorded_only_for_the_sha_the_host_passed
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] The same stale local record also decides the host green's other fields: `record_green` would copy a local plain run's `by_reference` rows onto it, and `tag-check` would then refuse it although the host ran `--full`. This follows from the code and was not driven. One repair answers both: let the gate-host route say what it verified, rather than read this clone's record.
  - **Verify:** pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_green_is_recorded_only_for_the_sha_the_host_passed
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] Two mutants survive test\_gate\_ci\_reuse.py over correct code: dropping the `run.get("commit") == sha` half of the new red check, so another commit's red would refuse this one, and dropping `not node.bases` in `_collected_classes`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_test_whose_file_shows_a_skip_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** The round 2 REJECT finding no longer holds: [pre-existing] A plain `--release` that refers every story still prints "0 AC(s) not run" beside "not executed here" (gate.py, scope clause).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_the_stamp_carries_the_reference_count
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** BG2162 AC1 still passes: Every finding the round 2 REJECT of BG2148 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** BG2162 AC2 still passes: The round 2 REJECT finding no longer holds: BLOCKING: [new] AC3 and AC1's invariant are not met: a test CI skipped, deselected or never collected is still taken by reference. Each case below was driven with `gate.py --release --full` and a green `gh run list` answer, with real pytest over `tests` exiting 0, and gave 0 red with reuse on and 1 red with it off. (a) An imported project file `_local_imports` does not find is treated as the standard library (verify\_ac.py:2828-2845): a skip mark in `tests/helpers.py` imported from `tests/unit/test_a.py` with a `tests/conftest.py`, one in a folder the test adds to `sys.path`, and one under `pythonpath = src`. (b) A pytest setting `_always_runs` does not read (verify\_ac.py:2823-2825): `tests/pytest.ini` in the mapped folder, a root `pytest.toml` (read by the installed pytest 9.2), and `addopts = -kother` with no space. (c) A test under `tests/build/`, which pytest's default `norecursedirs` passes over. (d) `del test_in` after the definition, a probe of round 1 that the repair did not answer. An import that resolves to neither a project file nor a known installed or standard module should answer False
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** BG2162 AC3 still passes: The round 2 REJECT finding no longer holds: [new] A plain project can lose reuse altogether and silently: `_NARROWED` (verify\_ac.py:2823) reads the `-m` of `python -m pytest` in `tox.ini`, or of `python -m build` in `pyproject.toml`, as a marker filter, and `python_files = test_*.py`, pytest's own default pattern, as narrowing. With each of the three, a story naming one plain passing test ran and was never referred, and no output says why. It costs time and hides nothing, so it does not block
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_test_whose_file_shows_a_skip_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC9** BG2162 AC4 still passes: The round 2 REJECT finding no longer holds: [gap] The file-name guard is unpinned: replacing the `test_*.py` or `*_test.py` check in `_always_runs` with `if False` survives test\_gate\_ci\_reuse.py, though the code does refuse `tests/checks.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_test_whose_file_shows_a_skip_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC10** BG2162 AC5 still passes: The round 2 REJECT finding no longer holds: [gap] `return bool(blocks)` to `return True` and the `except ValueError` for a NUL byte still survive, both masked or unreachable on this Python
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_file_that_cannot_be_read_as_python_is_run
  - **Verified:** yes (2026-12-22)
- [ ] **AC11** BG2162 AC6 still passes: BG2148 AC1 still passes: Turning CI reuse on never turns a red release verify green: a story with a criterion that has no verifier, or that names a missing test, is run and not referred
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_missing_verifier_or_test_is_run_not_referred
  - **Verified:** yes (2026-12-22)
- [ ] **AC12** BG2162 AC7 still passes: BG2148 AC2 still passes: The green stamp carries the count verified by reference and its CI run, and `tag-check` prints it; an older stamp reads as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_the_stamp_carries_the_reference_count
  - **Verified:** yes (2026-12-22)
- [ ] **AC13** BG2162 AC8 still passes: BG2148 AC3 still passes: A test CI skipped, deselected or did not collect never lets a red story reach a tag, however the skip is written: `--full` takes nothing by reference, and `tag-check` refuses a green that did
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_ci_reuse.py::ReuseNeverHidesARedTests::test_a_full_verify_takes_nothing_by_reference
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: the gate host's green says its verify was full, and a test carries it on to `tag-check` |
