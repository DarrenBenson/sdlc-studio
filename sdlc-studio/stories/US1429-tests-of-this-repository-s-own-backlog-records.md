# US1429: Tests of this repository's own backlog records carry a marker, run in the weekly job and stay out of the per-push plan

> **Status:** Draft
> **Depends on:** US1425
> **Risk-class:** high
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** conftest.py, pytest.ini, .claude/skills/sdlc-studio/scripts/gate.py, .github/workflows/lint.yml, tools/tests/test_repo_records_marker.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py, sdlc-studio/tsd.md, changelog.d/US1429.md
> **Epic:** EP0403
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Tests of this repository's own backlog records carry a marker, run in the weekly job and stay out of the per-push plan
**So that** CR0773 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The backlog-record tests are marked from one list, and a sweep finds any left out

- **Given** a marker `repo_records` registered in `pytest.ini` beside `serial_only` and `boundary_only`, applied at collection (before `-m` deselects) by the repository-root `conftest.py` from one list of node ids (module, class or test) kept there, and a sweep over both test trees
- **When** the sweep runs over a fixture tree holding a test that reads its repository's own `sdlc-studio/stories/` and is not listed, the same test listed, and a test that writes and reads an `sdlc-studio/` of its own under a temporary root; and then over this repository
- **Then** over the fixture it names the unlisted reader alone and refuses a list entry that no longer collects a test; over this repository it names nothing, the list is not empty, and every listed test reads this repository's backlog records (stories, bugs, change requests, epics, RFCs, plans, reviews, reports or `decisions.md`). Fails on: HEAD, where no marker exists and every such test runs on every push; a sweep that matches the text `sdlc-studio` and so names every fixture builder; or a stale entry that marks nothing
- **Verify:** pytest tools/tests/test_repo_records_marker.py::RepoRecordsMarkerTests::test_a_sweep_names_every_unlisted_backlog_record_test

### AC2: The push plan leaves them out and the weekly job runs them

- **Given** a fixture project with one listed test and one unlisted test in each test tree, one of the listed ones `serial_only`
- **When** the push's full-suite lane (`gate.py --boundary push --only full-suite`), each per-push suite command and the weekly job's command (each read from lint.yml) are run over it
- **Then** the push lane and every per-push command run the unlisted tests and none of the listed ones, in the parallel and the serial phase alike; the weekly job runs every listed test in both trees with `SDLC_STUDIO_BOUNDARY_SUITE=1`; the exclusion is in the push plan's own pytest arguments (`run_tests_plan`), so a Verify line or a plain `pytest` naming a listed test still runs it; and a commit's selected run is unchanged. Fails on: HEAD, where every push runs them; a marker that leaves them out everywhere; or an exclusion written into `pytest.ini`'s `addopts`, which makes every Verify line naming a record test select nothing
- **Verify:** pytest tools/tests/test_repo_records_marker.py::RepoRecordsMarkerTests::test_the_push_plan_leaves_them_out_and_the_weekly_job_runs_them

### AC3: Every listed test is moved, none deleted

- **Given** this repository's list
- **When** the weekly job's command and each per-push suite command are collected (`--collect-only`) over this tree
- **Then** every listed node id is collected by the weekly command and by no per-push command, and this story's commit deletes no test: it states the suite's collected count before and after, and the two are equal. Fails on: a record test deleted to take it off the push, or listed and then collected by nothing
- **Verify:** pytest tools/tests/test_repo_records_marker.py::RepoRecordsMarkerTests::test_every_listed_test_is_collected_by_the_weekly_job_alone

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 3 criteria with executable Verify lines. Points 3 -> 5: a survey on 2026-12-06 found about 59 test modules (21 skill, 38 tools) that build paths from this repository's own `sdlc-studio/`, each needing a per-test call on whether it reads a backlog record, where the story was sized on two. Affects: the marker is applied from one list in conftest.py rather than a decorator in each module, so test_lean_retired.py and test_lean_advisory_warnings.py drop out and the prune and setup stories (US1427, US1428, US1430, US1431) do not contend for those modules; adds pytest.ini (marker registration), test_lean_test_selection.py (it pins `run_tests_plan`'s exact arguments), tsd.md (the weekly job's row) and changelog.d/US1429.md (gate.py ships) |
