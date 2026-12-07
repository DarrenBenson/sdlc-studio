# BG1832: CI is red on main: the skill suite under coverage writes its data files into the work tree, which real-tree tests copy and inspect

> **Status:** Fixed
> **Severity:** High
> **Points:** 2
> **Affects:** .github/workflows/lint.yml, .gitignore, tools/tests/test_ci_coverage_core.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_timeout_index_lock.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, changelog.d/BG1832.md
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T16:16:33Z

## Summary

CI run 47852517559 on 45a2d1dee (the first push of RUN-01M96Y8T) failed its `ci` job after 45 min: the skill suite 3 failed of 9,667 in 32m47s, the tools suite 1 failed. Since US1263 runs CI's skill suite as `python3 -m coverage run ... gate.py --boundary push --run-tests` (with US1422's `COVERAGE_CORE`=sysmon), coverage writes parallel data files `.coverage.<host>.pid<N>.<rand>` into the repository root while tests run. (1) `test_cli_grammar.py`::RealTreeMarkerTests (2 tests): copying the real tree hits a data file that vanishes mid-copy (`shutil.Error ... .coverage.runnervm5g69j.pid7649...`), and the control then counts an error. (2) `test_rehearse_release.py`::GreenfieldRehearsalTests::`test_the_rehearsal_writes_nothing_into_the_working_tree` sees `?? .coverage.*` untracked files. US1263's reviewer recorded the `.coverage.*` exposure as a [gap]. (3) `test_lane_timeout_index_lock.py`::TimedOutGitAddLeavesNoLockTests::`test_repeated_timed_out_git_add_loops_leave_no_index_lock` (subtest run 3): 'a killed git add left index.lock' - the slower run under coverage lands the kill mid-write; whether the lane's cleanup has a real race or the test's timing is too tight is for the fix to settle by execution. The previous push's CI (1328250b9) was green; the scheduled run on the same commit failed its `ci` job the same way (its corpus-verify red is the already-acknowledged scheduled failure).

## Steps to Reproduce

`gh run view 47852517559 --log-failed`: the skill suite's short summary lists the three failures above and the tools suite's lists test_rehearse_release; each names a `.coverage.*` path in the repository root or the index lock.

## Proposed Fix

Write coverage's data files outside the work tree in CI (`COVERAGE_FILE` under the runner's temp directory, combined from there for the report), gitignore `.coverage.*` as a backstop, and make the index-lock test hold under a slower run (or fix the cleanup race it exposes).

## Acceptance Criteria

- [ ] **AC1** Given CI's skill-suite step under coverage, when the workflow is read, then coverage's data file (`COVERAGE_FILE`, and so every parallel data file) lies outside the checked-out work tree, the coverage report still reads the combined data, and `.coverage.*` is gitignored
  - **Verify:** pytest tools/tests/test_ci_coverage_core.py::CoverageDataOutsideTreeTests::test_ci_coverage_data_files_live_outside_the_work_tree
  - **Verified:** yes (2026-12-07)
- [ ] **AC2** Given the three real-tree tests and the index-lock test, when they run under coverage with CI's settings (sysmon core, parallel data files, `COVERAGE_FILE` outside the tree), then all pass, and the index-lock test passes three runs in a row
  - **Verify:** shell d=$(mktemp -d) && for i in 1 2 3; do COVERAGE_CORE=sysmon COVERAGE_FILE=$d/.coverage python3 -m coverage run --parallel-mode -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lane_timeout_index_lock.py .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests || exit 1; done && COVERAGE_CORE=sysmon COVERAGE_FILE=$d/.coverage python3 -m coverage run --parallel-mode -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_rehearse_release.py::GreenfieldRehearsalTests::test_the_rehearsal_writes_nothing_into_the_working_tree && test -z "$(git status --porcelain --untracked-files=all -- '.coverage*')"
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
