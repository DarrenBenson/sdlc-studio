# BG2235: The weekly Lint run is red most weeks because its corpus job runs the criteria under settings no other gate uses

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .github/workflows/lint.yml, conftest.py, tools/tests/test_conftest_env.py, tools/tests/test_boundary_marker.py, .claude/skills/sdlc-studio/scripts/tests/boundary.py, changelog.d/BG2235.md, .claude/skills/sdlc-studio/scripts/verify_ac.py
> **Origin:** pre-existing (before 2026-09)
> **Evidence:** GitHub Actions logs of the scheduled Lint runs, read 2026-12-26
> **Distinct-from:** BG2117, BG1578, BG1731, BG1799, BG1518
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-26T01:41:09Z

## Summary

Of the 15 scheduled Lint runs from 2026-09-14 to 2026-12-21, 12 failed. The logs still held show a different criterion red each time and one shape behind them: a criterion that passes where units are verified, and fails under the weekly corpus job's own conditions. 2026-11-16: US0926 AC1 and US0996 AC3 (BG1578). 2026-11-23: US0253 AC2 and US1112 AC4 (BG1730, BG1731). 2026-11-30 and 2026-12-07: US0031 AC3 and US0284 AC4, over the job's 450 s ceiling (BG1799). 2026-12-21: US1444 AC2, whose test is boundary-only and skips there (BG2117). Each was fixed after it was seen, up to a week late, and all are fixed now. What is left is the difference itself: `remote-gate.sh` and the pre-push hook set `SDLC_STUDIO_BOUNDARY_SUITE=1` and the corpus job does not, so the next criterion that names a boundary-only test goes red there and nowhere else. The failure detail also prints reds that belong to test fixtures (`US0001::AC1 - shell exit 1`, six rows in the 2026-12-21 run) beside the real one.

## Reach

- .github/workflows/lint.yml
- conftest.py

## Steps to Reproduce

1. Read the corpus-verify job of runs 43869298579, 45196238545, 46450377983, 47852744202 and 50793941247.
2. Compare the environment of its verification step in `.github/workflows/lint.yml` with `BOUNDARY_SWITCHES` in `tools/remote-gate.sh`.

## Proposed Fix

Set the boundary switch on the corpus job's verification step, as the release gate does, and pin the two together by a test. Find which test run still appends fixture reds to the file `SDLC_VERIFY_RED_DETAIL` names and stop it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The weekly corpus job sets each switch the release gate sets for its criteria, so a criterion that names a boundary-only test is run there and not skipped
  - **Verify:** pytest tools/tests/test_boundary_marker.py::CorpusJobTests::test_the_corpus_job_sets_the_switches_the_release_gate_sets
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** A red that a test makes in its own fixture is not written to the file the weekly job prints
  - **Verify:** pytest tools/tests/test_conftest_env.py::RedDetailTests::test_a_fixture_red_never_reaches_the_jobs_detail_file
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
