# BG2125: US1048 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-scripts.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py, changelog.d/BG2125.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/reference-scripts-verify.md
> **Origin:** gap (US1048)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T06:21:33Z

## Summary

US1048 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] A protected file declared as `./src/b.py` passes the protected check: the two glob loops match the raw declared path (small\_change.py:168-173), while the repair normalises only the outgrown and run-share comparisons. Probe with `protected: ['src/b*.py']`: Affects src/b.py exits 1 with protected-path, Affects ./src/b.py prints "fits the small-change path" with exit 0 and start records a base. `src//b.py` and a glob written `./src/b.py` pass the same way. The code did this at 8e050614c too and round one missed it, but the repair now says "paths compare normalised" (reference-scripts-verify.md) and that `./` names are read correctly (changelog.d/US1048.md); [new] One file declared twice as `src/a.py, ./src/a.py` is counted as two production files and refused (small\_change.py:160-165), the same unnormalised list; [gap] The run-share normalisation is unpinned: comparing the raw declared set (small\_change.py:179) leaves both test files green

## Reach

- `.claude/skills/sdlc-studio/scripts/small_change.py`
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- .claude/skills/sdlc-studio/reference-config.md
- .claude/skills/sdlc-studio/reference-scripts.md
- .claude/skills/sdlc-studio/reference-scripts-surface.md
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py`
- changelog.d/US1048.md
- tools/test-noise-baseline.json
- .claude/skills/sdlc-studio/reference-scripts-verify.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1048 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1048 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1048 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] A protected file declared as `./src/b.py` passes the protected check: the two glob loops match the raw declared path (small\_change.py:168-173), while the repair normalises only the outgrown and run-share comparisons. Probe with `protected: ['src/b*.py']`: Affects src/b.py exits 1 with protected-path, Affects ./src/b.py prints "fits the small-change path" with exit 0 and start records a base. `src//b.py` and a glob written `./src/b.py` pass the same way. The code did this at 8e050614c too and round one missed it, but the repair now says "paths compare normalised" (reference-scripts-verify.md) and that `./` names are read correctly (changelog.d/US1048.md)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_every_spelling_of_a_path_reads_as_one_file
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] One file declared twice as `src/a.py, ./src/a.py` is counted as two production files and refused (small\_change.py:160-165), the same unnormalised list
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_one_file_declared_in_several_spellings_is_one_production_file
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] The run-share normalisation is unpinned: comparing the raw declared set (small\_change.py:179) leaves both test files green
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_a_run_share_is_found_whatever_the_spelling
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1048 AC1 still passes: Given a bug whose Affects names one existing production file and one production file not yet created, when `small_change.py check --unit` runs, then it exits non-zero naming both files and the limit of one.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_more_production_files_than_the_limit_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1048 AC2 still passes: Given three units, one whose Affects matches a `small_change.protected` glob, one matching `review.spec_paths`, and a story whose `Affects production runtime` is true, when `small_change.py check` runs on each, then each exits non-zero naming its own reason: the path and glob, or the field.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_each_protected_surface_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1048 AC3 still passes: Given three units, one an open run's batch holds, one declaring a file an open run's batch unit also declares, and one checked while a run awaits signature, when `small_change.py check` runs on each, then each exits non-zero naming the run, with the shared file or the report awaiting signature.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_each_collision_with_a_run_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** US1048 AC4 still passes: Given a unit that fails three conditions, when `small_change.py check` runs, then all three reasons print in one pass and nothing is written, and `small_change.py start` refuses the same unit with the same reasons.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_every_reason_is_named_in_one_pass_by_both_verbs
  - **Verified:** yes (2026-12-22)
- [ ] **AC9** US1048 AC5 still passes: Given a started small change with an uncommitted edit to a production file its Affects does not name, when `small_change.py check` runs, then it exits non-zero saying the change no longer qualifies, naming the file.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_a_change_that_outgrew_its_declaration_no_longer_qualifies
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
