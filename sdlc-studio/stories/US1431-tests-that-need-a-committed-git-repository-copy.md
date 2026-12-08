# US1431: Tests that need a committed git repository copy one shared pre-built fixture instead of running git init and commits each time

> **Status:** Done
> **Depends on:** US1426
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/gitutil.py, .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py
> **Epic:** EP0403
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Tests that need a committed git repository copy one shared pre-built fixture instead of running git init and commits each time
**So that** CR0773 is delivered by work that can be planned and checked

### Targets (measured by the design pass, 2026-12-06)

Timed in-process on this machine at a load average of about 20 to 23 on 8 cores, so read the
figures as relative. US1426's per-test durations, once landed, are the figure to quote in the
commit.

| Setup | Where | Git processes | Measured |
| --- | --- | --- | --- |
| `_LaneFixture.setUp`: init, add, commit, `config core.hooksPath`, `worktree add` | `test_lane_land.py:104`, inherited by 154 tests in 11 modules (`test_lane_land.py` 76, `test_self_check_before_commit.py` 19, `test_lane_land_replay.py` 14, `test_solution_review_land.py` 14, `test_lane_land_commit_timeout_group.py` 11, and six more) | 5 | 0.18 to 0.23 s |
| `_git_repo`: init, add, commit | `test_transition.py:128`, the coverage-gate fixture | 3 | 0.07 to 0.10 s |
| eight copies of `_init_repo` (init plus two `git config user.*` calls that `gitutil.git_env` already makes redundant) and `_repo` | `test_engagement_floor.py:472, 530, 744, 1309, 1350, 1461, 1840, 2043`; 37 call sites | 3 | 0.036 to 0.054 s |
| `shutil.copytree` of a committed repo | the replacement | 0 | 0.012 to 0.035 s |
| copy, index refresh, hooksPath, `worktree add` | the lane fixture after the change | 3 | 0.13 to 0.19 s |

**A trap the design pass found:** a plain `copytree` of a committed repository reads DIRTY to the
plumbing (`git diff-index --quiet HEAD` exits 1), because the copied index holds the template's
stat data. `git status` and porcelain `diff` refresh and hide it; code under test that uses
plumbing does not. The copy must refresh the index (`git update-index -q --refresh`) before a
test sees it.

**Expected payoff is modest:** about two to three git processes saved per lane test and one to
two per transition or engagement setup, roughly 20 s of CPU across the 154 lane tests at this
load. The worktree stays per test: its metadata holds absolute paths, so copying it would need
`git worktree repair`, which costs the same as `worktree add`.

## Acceptance Criteria

### AC1: gitutil builds one confined template per process and hands each test a clean copy

- **Given** a new `gitutil` helper (for example `committed_repo(dest, files=None)`) that builds a template repository once per process and per distinct file set, under the temp root and through `gitutil.git`, and copies it to `dest`
- **When** `test_gitutil_fixture_template.py` calls it twice for one file set, once for another, commits in one copy, and runs it with `GIT_DIR` and `GIT_INDEX_FILE` exported at a victim repository
- **Then** each copy has a branch `main` with one commit holding exactly the files given, reads clean under `git diff-index --quiet HEAD` (and a control copy made without the refresh reads dirty, so the refresh is what makes it clean), the second call for the same file set spawns no `git init` or `git commit`, a commit in one copy leaves the template and the other copy at their own HEAD, a different file set gets its own template, and the victim repository's index and HEAD are unchanged. Fails on: a copy that plumbing reads as dirty, a template rebuilt per test, copies that share state, or a template build that escapes the confinement `gitutil` exists to give
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::CommittedRepoTemplateTests
- **Verified:** yes (2026-12-08)

### AC2: The lane fixture copies the template instead of building its repository

- **Given** `_LaneFixture.setUp` in `test_lane_land.py`, which every lane-land test in 11 modules inherits, and which runs init, add, commit, `config core.hooksPath` and `worktree add` for each test
- **When** its repository comes from the AC1 template (files and stories as today), and the hooks path and the builder's worktree are set on the copy
- **Then** a second `setUp` in one process runs no `git init`, `git add` or `git commit` and at most three git processes, and every test in the 11 modules that inherit `_LaneFixture` passes with the same collected count as at HEAD (no test is deleted or skipped by this change). Fails on: a lane test still paying for a fresh repository, or a fixture change that turns a landing test red or skipped
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests::test_the_lane_fixture_runs_no_git_init_or_commit
- **Verified:** yes (2026-12-08)

### AC3: The transition and engagement-floor setups take the template, and the duplicated helpers collapse to one

- **Given** `test_transition.py::_git_repo` and the eight `_init_repo` helpers and `_repo` in `test_engagement_floor.py`
- **When** each is replaced by a copy of the AC1 template (an initialised repository with no commit where the test commits its own files, as the engagement-floor tests do), through one module-level helper per module, and the two redundant `git config user.*` calls are dropped
- **Then** a second call of either module's helper in one process runs no `git init` and no `git config`, `test_engagement_floor.py` defines one repository helper rather than nine, and both modules pass with the same collected count as at HEAD (120 and 211 test methods by `def test_` count). Fails on: a duplicated setup helper left behind, or a conversion that changes what a git-reading test sees
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests::test_transition_and_engagement_floor_setups_copy_the_template
- **Verified:** yes (2026-12-08)

### AC4: The commit states the measured setup cost before and after

- **Given** US1426's per-test durations for the 11 lane modules, `test_transition.py` and `test_engagement_floor.py` at the parent commit
- **When** the unit is committed
- **Then** the commit message states the summed duration of those modules before and after from the same source, and the test count, which is unchanged, and `tools/test-noise-baseline.json` is unchanged. Fails on: a speed claim with no measured before and after, or a raised noise baseline
- **Verify:** shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 4 criteria over 3 named setups (the lane fixture shared by 154 tests in 11 modules, the transition coverage-gate repo, the engagement-floor's nine init helpers), each measured; records the index-refresh trap a plain copy hits. Affects and Points held at 5: the payoff measured is modest (two to three git processes per lane test), and the bigger setup cost found, config-defaults.yaml re-parsed on every config.get, is outside this story. |
