# Evidence pack: release 6.6.1

Built by `release_cut.py evidence-pack` from the records committed at `354e7f6a718c`, over the signed reports RPT0052, RPT0053, RPT0054. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### US1264: The green-run noise gate has one implementation that CI and the push both read, and the second copy is retired

- What changed: The green-run noise gate has one implementation that CI and the push both read, and the second copy is retired (3 points).
- Criteria passed:
  - AC1: The push's noise gate and the unittest check refuse the same noisy green run, by one rule Verify: `pytest tools/tests/test_test_noise.py::OneNoiseGateTests::test_ci_and_push_run_the_same_noise_gate_and_agree`
  - AC2: The detector and the ceiling live in one place Verify: `pytest tools/tests/test_test_noise.py::OneNoiseGateTests::test_run_suite_holds_no_second_copy_of_the_noise_gate`
- Independent review: qa-seat-US1264-a8a3e0a3fc43a026d (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1263: CI runs the skill suite through the push gate's own pytest plan, under coverage, so a test green at push is green in CI

- What changed: CI runs the skill suite through the push gate's own pytest plan, under coverage, so a test green at push is green in CI (5 points).
- Criteria passed:
  - AC1: CI runs the skill suite through the push's plan Verify: `pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_runs_the_skill_suite_through_the_push_plan`
  - AC2: CI and the push give the same verdict on a module the two runners split Verify: `pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_and_push_agree_on_a_skill_module_the_runners_split`
  - AC3: The one run is measured under coverage Verify: `pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_the_push_plan_run_writes_coverage_from_one_run`
  - AC4: CI holds the one run to the push's noise gate Verify: `pytest tools/tests/test_lean_one_runner.py::SkillSuiteOneRunnerTests::test_ci_holds_the_skill_suite_to_the_push_noise_gate`
- Independent review: qa-seat-US1263-a7f5284c14489e64f (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1422: The CI coverage run uses coverage's sysmon core on Python 3.12 and later, and the 3.10 floor job prints no coverage warning

- What changed: The CI coverage run uses coverage's sysmon core on Python 3.12 and later, and the 3.10 floor job prints no coverage warning (1 point).
- Criteria passed:
  - AC1: The CI coverage run measures with the sysmon core on Python 3.12 or later Verify: `pytest tools/tests/test_ci_coverage_core.py::CoverageCoreTests::test_the_ci_coverage_run_uses_the_sysmon_core`
  - AC2: The sysmon setting reaches the coverage steps and nothing else Verify: `pytest tools/tests/test_ci_coverage_core.py::CoverageCoreTests::test_the_sysmon_core_is_scoped_to_the_coverage_steps`
- Independent review: qa-seat-US1422-a2241513b98eaae85 (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1423: The ci job splits into parallel jobs for the skill suite with coverage and bandit, tools/tests, and lint with the portable gate and the 3.10 floor, each failing on its own status

- What changed: The ci job splits into parallel jobs for the skill suite with coverage and bandit, tools/tests, and lint with the portable gate and the 3.10 floor, each failing on its own status (3 points).
- Criteria passed:
  - AC1: Each check CI makes runs once, in one of three jobs that run side by side Verify: `pytest tools/tests/test_ci_job_split.py::CiJobSplitTests::test_each_ci_check_runs_once_in_one_of_three_parallel_jobs`
  - AC2: A red suite fails its own job and stops no other Verify: `pytest tools/tests/test_ci_suites_unchained.py::SuitesUnchainedTests::test_each_suite_job_fails_on_its_own_suite_and_waits_on_no_other`
  - AC3: Each suite job installs what its tests need before it runs them Verify: `pytest tools/tests/test_ci_job_split.py::CiJobSplitTests::test_every_suite_job_installs_the_suite_prerequisites_first`
- Independent review: qa-seat-US1423-a8e383ec471c6fff5 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1425: A weekly scheduled CI job runs the skill suite under unittest discover, so the runner-split class stays checked off the per-push path

- What changed: A weekly scheduled CI job runs the skill suite under unittest discover, so the runner-split class stays checked off the per-push path (1 point).
- Criteria passed:
  - AC1: The skill suite runs under unittest discover weekly, and on no push Verify: `pytest tools/tests/test_lean_one_runner.py::WeeklyUnittestLaneTests::test_the_skill_suite_runs_under_unittest_weekly_and_never_on_push`
  - AC2: The weekly lane is red where the two runners split, and the push lane is green Verify: `pytest tools/tests/test_lean_one_runner.py::WeeklyUnittestLaneTests::test_the_weekly_lane_is_red_on_a_pair_only_unittest_splits`
- Independent review: qa-seat-US1425-a11d129bf05e3542c (qa) APPROVE (2026-12-07); qa-seat-US1425-a11d129bf05e3542c APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1426: The push gate's full-suite lane and CI record per-test durations, so a shard split or a speed cut reads measured cost

- What changed: The push gate's full-suite lane and CI record per-test durations, so a shard split or a speed cut reads measured cost (2 points).
- Criteria passed:
  - AC1: The push's full-suite lane records each test's measured seconds Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_the_full_suite_lane_records_each_test_s_measured_seconds`
  - AC2: CI's push-plan runs write the same record and keep it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_ci_s_push_plan_run_writes_and_keeps_the_same_record`
  - AC3: A run keeps the entries it did not measure Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_suite_durations.py::SuiteDurationsTests::test_a_run_keeps_the_entries_it_did_not_measure`
- Independent review: qa-seat-US1426-aa7f499fc62f7f67f (qa) APPROVE (2026-12-07); product-seat-US1426-a00669fb2a796ab8a (product) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1424: The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard

- What changed: The skill suite runs as a sharded matrix in CI, and one combine job judges the noise gate and the coverage floor over every shard (5 points).
- Criteria passed:
  - AC1: Every test runs in exactly one shard Verify: `pytest tools/tests/test_ci_shards.py::ShardSplitTests::test_every_test_runs_in_exactly_one_shard`
  - AC2: The split places whole modules by their measured seconds Verify: `pytest tools/tests/test_ci_shards.py::ShardSplitTests::test_the_split_balances_shards_by_measured_duration`
  - AC3: One combine job judges the coverage floor over every shard Verify: `pytest tools/tests/test_ci_shards.py::ShardCombineTests::test_one_combine_job_judges_coverage_over_every_shard`
  - AC4: The noise gate judges every shard once against the unchanged budget Verify: `pytest tools/tests/test_test_noise.py::ShardedNoiseGateTests::test_the_combine_judges_every_shard_once_and_refuses_a_missing_one`
- Independent review: qa-seat-US1424-a3376780b397d5dbe (qa) APPROVE (2026-12-08); product-seat-US1424-a6183c0a151c4e2b3 (product) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1427: Prune the exact duplicate tests, the double run by import, the deleted-module guards and a stale assertion, each mutation-checked

- What changed: Prune the exact duplicate tests, the double run by import, the deleted-module guards and a stale assertion, each mutation-checked (3 points).
- Criteria passed:
  - AC1: No test module binds another module's test class, so nothing runs twice Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::DoubleRunByImportTests`
  - AC2: The ten exact duplicates are gone and their keepers still kill what they killed Verify: `shell out=$(python3 -m pytest --collect-only -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py .claude/skills/sdlc-studio/scripts/tests/test_validate.py) && ! printf '%s\n' "$out" | grep -qE 'test_sdlc_md\.py::(TableCellsTests|CanonicalStatusTests)::|::test_join_row_round_trips_pipe|::test_no_personas_anywhere_no_findings' && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_table_parsers.py .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PersonaWellFormedTests::test_no_personas_dir_is_noop`
  - AC3: The rename guards go, and the criteria they verified are retired in the D0259 pattern Verify: `shell ! grep -qE 'def test_(no_shipped_file_references_the_old_module_names|the_suites_are_renamed_and_green)\(' .claude/skills/sdlc-studio/scripts/tests/test_readiness.py && grep -q 'retired by US1427' sdlc-studio/stories/US0345-rename-audit-py-and-audit-check-py-update.md && grep -q 'retired by US1427' sdlc-studio/stories/US0346-update-tests-reference-scripts-md-and-changelog.md && grep -q 'retired by US1427' sdlc-studio/bugs/BG1278-bg1274-s-parity-test-fixture-names-the-retired.md && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_readiness.py::RenameTests`
  - AC4: The second-seat limit is stated as standing, not as waiting on stories closed Won't Implement Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::SecondSeatLedgerLimitTests::test_the_limit_is_stated_as_standing`
  - AC5: The commit states the counts, and no stamp or behaviour is lost Verify: `shell git diff --quiet HEAD -- tools/test-noise-baseline.json && test "$(python3 -m pytest --collect-only -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py .claude/skills/sdlc-studio/scripts/tests/test_validate.py .claude/skills/sdlc-studio/scripts/tests/test_readiness.py .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py | grep -c '::')" -le 432`
- Independent review: qa-seat-US1427-a2fae73f33745eed0 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1428: The repeated whole-repo scans in the retired-feature test modules run once, beside the pre-commit lanes that already enforce them

- What changed: The repeated whole-repo scans in the retired-feature test modules run once, beside the pre-commit lanes that already enforce them (5 points).
- Criteria passed:
  - AC1: The surface page is checked against the tree once, and each module keeps its own verb pins Verify: `shell ! grep -l '"docgen\.py"' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_mutation_ledger_retired.py .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_the_surface_page_has_no_drift_and_lists_no_retired_verb`
  - AC2: The shipped scripts are read once for every retired module, key and helper Verify: `shell ! grep -lE 'rglob\("\*\.py"\)' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_shipped_script_reaches_a_retired_name`
  - AC3: The backlog's stamps are checked once, by AST and without git history Verify: `shell ! grep -lE 'r?glob\("\*\.md"\)' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_mutation_ledger_retired.py .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_stamp_names_a_deleted_test`
  - AC4: Nothing a moved scan caught is lost, and the commit states the counts Verify: `shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py`
- Independent review: qa-seat-US1428-r1 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1430: A check of a pure function calls it directly instead of running a whole close or sprint, in the slowest modules by measured duration

- What changed: A check of a pure function calls it directly instead of running a whole close or sprint, in the slowest modules by measured duration (3 points).
- Criteria passed:
  - AC1: The ratio spellings are read off the parser, with one close left for the wiring Verify: `shell test "$(grep -c '_close(' .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py)" -le 1 && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py::GoalNoteRatioSpellingTests`
  - AC2: Answered units are judged by the predicate, not by two closes Verify: `shell awk '/def test_done_fixed_and_rung_end_units_do_not_hold_the_close/{f=1;next} f&&/^    def /{f=0} f&&/_ua_close\(/{n++} END{exit n>0}' .claude/skills/sdlc-studio/scripts/tests/test_sprint.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::UnansweredUnitHoldsTheCloseTests::test_done_fixed_and_rung_end_units_do_not_hold_the_close`
  - AC3: The heading helper is checked directly, with one scaffold left for the wiring Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_the_heading_helper_strips_every_trailing_mark .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_a_goal_derived_h1_carries_no_trailing_punctuation`
  - AC4: The commit states the measured cost before and after, with no test lost Verify: `shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseRetroScaffoldTests::test_the_heading_helper_strips_every_trailing_mark`
- Independent review: qa-seat-US1430-aad88307dbf94af96 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1431: Tests that need a committed git repository copy one shared pre-built fixture instead of running git init and commits each time

- What changed: Tests that need a committed git repository copy one shared pre-built fixture instead of running git init and commits each time (5 points).
- Criteria passed:
  - AC1: gitutil builds one confined template per process and hands each test a clean copy Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::CommittedRepoTemplateTests`
  - AC2: The lane fixture copies the template instead of building its repository Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests::test_the_lane_fixture_runs_no_git_init_or_commit`
  - AC3: The transition and engagement-floor setups take the template, and the duplicated helpers collapse to one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests::test_transition_and_engagement_floor_setups_copy_the_template`
  - AC4: The commit states the measured setup cost before and after Verify: `shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py::TemplateAdoptionTests`
- Independent review: qa-seat-US1431-a77a9e2d12d59233e (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1432: config.get parses each config file once per content, so a close or sprint run reads its settings without re-parsing YAML on every key

- What changed: config.get parses each config file once per content, so a close or sprint run reads its settings without re-parsing YAML on every key (2 points).
- Criteria passed:
  - AC1: Repeated reads of an unchanged config parse each file once Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac1_unchanged_config_is_parsed_once_per_file`
  - AC2: A changed file is read afresh, however quickly it changed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac2_a_rewritten_or_removed_override_is_read_afresh`
  - AC3: A caller cannot change what the next caller reads Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config_parse_cache.py::ConfigParseCacheTests::test_ac3_a_mutated_result_does_not_leak_and_error_paths_are_unchanged`
- Independent review: qa-seat-US1432-a7c5b42dc337d220a (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1815: sprint sign refuses every run closed before 6.6.0: the seal check re-derives the new `roles_models` figure onto a page filed without it

- What changed: sprint sign refuses every run closed before 6.6.0: the seal check re-derives the new `roles_models` figure onto a page filed without it (2 points).
- Criteria passed:
  - AC1: A report filed with no `roles_models` figure revalidates as valid (no change named) and sprint sign seals it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_roles_models_filed_basis.py::RolesModelsFiledBasisTests::test_ac1_a_page_filed_without_roles_models_revalidates_and_seals`
  - AC2: A report filed with `roles_models` still has that figure compared, so an edited `roles_models` is refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_roles_models_filed_basis.py::RolesModelsFiledBasisTests::test_ac2_control_a_page_filed_with_roles_models_still_compares_it`
- Independent review: qa-seat-BG1815-a69a10216debd52db (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1816: sprint sign stops at a unit the close carried as a ruled known issue, because the seal bar is judged over the whole batch before the carried rulings are read

- What changed: sprint sign stops at a unit the close carried as a ruled known issue, because the seal bar is judged over the whole batch before the carried rulings are read (3 points).
- Criteria passed:
  - AC1: Given a closed run whose retro carries a unit with a standing REJECT under a usable ruling, when `sprint sign` runs, then it seals the run, leaves that unit at its status and records it as carried, never as unanswered Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_respects_carried_units.py::SignRespectsCarriedUnitsTests::test_ac1_a_carried_unit_with_a_standing_reject_is_sealed_over`
  - AC2: Given the same run whose retro row for that unit is not a usable ruling, when `sprint sign` runs, then it still stops at the unit with the seal bar's reason Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_respects_carried_units.py::SignRespectsCarriedUnitsTests::test_ac2_control_a_standing_reject_with_no_usable_ruling_still_stops_the_sign`
- Independent review: qa-seat-BG1816-aae475328d38c3014 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1817: The review-currency close check reads reviews/LATEST.md as current after a commit that changed only its close-status block, so a sign's stamp clears review debt no review paid

- What changed: The review-currency close check reads reviews/LATEST.md as current after a commit that changed only its close-status block, so a sign's stamp clears review debt no review paid (2 points).
- Criteria passed:
  - AC1: Given a review anchor whose last commit changed only its close-status block, and an artefact changed after the review's prose commit, when the review-currency lane runs, then it reports that artefact stale, counted and named, not excused as close bookkeeping Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_ac1_a_stamp_only_anchor_commit_leaves_a_later_artefact_stale`
  - AC2: Given an anchor whose prose was re-written after the artefact changed, when the lane runs, then it reports current Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_ac2_control_an_anchor_rewritten_after_the_artefact_reads_current`
- Independent review: qa-seat-BG1817-a4cc0775fdd5c1822 (qa) APPROVE (2026-12-07); product-seat-BG1817-a0167117f7a7d37ab (product) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1818: reconcile never checks an epic-index row written with a ULID id, so the Stories cell stays 0 and detect reports no drift

- What changed: reconcile never checks an epic-index row written with a ULID id, so the Stories cell stays 0 and detect reports no drift (2 points).
- Criteria passed:
  - AC1: Given an epic index whose rows carry ULID ids and a Stories cell below the census count (a stale 0), when `reconcile.py detect` runs, then it reports the cell as `epic-index-derivable` drift and `apply` writes the census count Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests::test_ac1_detect_reports_and_apply_fills_a_ulid_row_stories_cell`
  - AC2: Given the same index with sequential ids, when detect runs, then its result is unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests::test_ac2_control_a_sequential_row_derives_as_before`
- Independent review: qa-seat-BG1818-a1a4d1b3d6bbe66b2 (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1819: reconcile never derives a request whose recorded children are all resolved unless the project enforces the two-backlog workflow

- What changed: reconcile never derives a request whose recorded children are all resolved unless the project enforces the two-backlog workflow (1 point).
- Criteria passed:
  - AC1: Given a project that does not enforce two backlogs and a CR whose recorded children are all resolved, when `reconcile.py detect` runs, then it prints an advisory naming the CR and the command that closes it, reports no drift, and `reconcile.py apply` leaves the CR at its status. Fails on: HEAD, where detect says nothing about the finished CR Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_request_derivation_unenforced.py::UnenforcedRequestDerivationTests::test_ac1_unenforced_detect_advises_a_resolved_cr_without_drift`
  - AC2: Given the same project and a CR with no children, when detect runs, then it reports no undecomposed drift Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_request_derivation_unenforced.py::UnenforcedRequestDerivationTests::test_ac2_control_unenforced_detect_reports_no_undecomposed_drift`
- Independent review: qa-seat-BG1819-a810f34d799f1e86b (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1820: archive.py archive moves nothing in a project on ULID ids, while reconcile's advisory recommends it for the same rows

- What changed: archive.py archive moves nothing in a project on ULID ids, while reconcile's advisory recommends it for the same rows (2 points).
- Criteria passed:
  - AC1: Given a bug index whose terminal rows carry ULID ids, when `archive.py archive --type bug --dry-run` runs, then it names those rows as the ones it would archive Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests::test_ac1_a_dry_run_names_the_terminal_ulid_rows`
  - AC2: Given the same index with sequential ids, when the dry run runs, then its result is unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests::test_ac2_control_a_sequential_index_dry_run_is_unchanged`
- Independent review: qa-seat-BG1820-ac6d116221beb5043 (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1821: reconcile apply writes a ULID epic row's Deps cell in the normalised key spelling (EP01JQK3G1), not the id the project uses (EP-01JQK3G1)

- What changed: reconcile apply writes a ULID epic row's Deps cell in the normalised key spelling (EP01JQK3G1), not the id the project uses (EP-01JQK3G1) (1 point).
- Criteria passed:
  - AC1: Given a ULID epic index whose row for EP-01JQK3F8 has `--` in its Deps cell and whose epic depends on EP-01JQK3G1, when `reconcile.py apply` runs, then the cell reads `EP-01JQK3G1`, the id as the project spells it. Fails on: 7847d94ed, which writes `EP01JQK3G1` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicDepsSpellingTests::test_ac1_apply_writes_the_ulid_dependency_as_the_project_spells_it`
  - AC2: Given the same row with `EP-01JQK3G1` already in its Deps cell, when `reconcile.py detect` and `apply` run, then they report no drift and no 'cannot corroborate' warning for it, and the same check over a sequential-id index derives its Deps cells exactly as before Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicDepsSpellingTests::test_ac2_a_correct_ulid_deps_cell_is_held_and_sequential_ids_are_unchanged`
- Independent review: qa-seat-BG1821-af6237b75afb766a5 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1822: The test-spec index template has no ID column, so artifact new and reconcile apply cannot index a test spec

- What changed: The test-spec index template has no ID column, so artifact new and reconcile apply cannot index a test spec (2 points).
- Criteria passed:
  - AC1: Given a fresh init.py run project on schema v3 and on schema v2, when artifact.py new --type test-spec --title x runs, then it reports indexed=True, the test-specs `_index.md` holds a row linking the new file, and reconcile.py detect reports no missing-row drift Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::TestSpecIndexIndexingTests::test_new_test_spec_is_indexed_on_v3_and_v2`
- Independent review: qa-seat-BG1822-a77052feed3c1aa5c (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1823: reconcile apply writes the dashless normalised key as a ULID row's displayed id, for every type but cr and rfc

- What changed: reconcile apply writes the dashless normalised key as a ULID row's displayed id, for every type but cr and rfc (1 point).
- Criteria passed:
  - AC1: Given a schema v3 project holding a test-spec file and a bug file with ULID ids and no index rows for them, when reconcile.py apply adds the missing rows, then each id cell shows the id with its dash, as the file spells it, and a sequential-id project's added cells are unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MissingRowUlidDisplayIdTests::test_ulid_missing_row_keeps_the_dash_for_every_type`
- Independent review: qa-seat-BG1823-af316e04b151e5c88 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1824: reconcile apply adds a missing index row with its title and epic cells left as --

- What changed: reconcile apply adds a missing index row with its title and epic cells left as -- (2 points).
- Criteria passed:
  - AC1: Given a test-spec file with an Epic field and a title, when reconcile.py apply adds its missing index row, then the Spec cell holds the title and the Epic cell holds the file's epic id, not -- Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MissingRowCellsTests::test_missing_test_spec_row_carries_title_and_epic`
- Independent review: qa-seat-BG1824-a2ac317cd4439cec2 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1825: artifact batch --dry-run previews ULIDs on a v3 project that the real run then does not create

- What changed: artifact batch --dry-run previews ULIDs on a v3 project that the real run then does not create (1 point).
- Criteria passed:
  - AC1: Given a schema v3 project, when artifact.py batch --dry-run previews N items, then its output presents no ULID as an id the real run will create and says ids are minted at write time, while a sequential-id project still previews the exact ids Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BatchDryRunUlidPreviewTests::test_v3_dry_run_does_not_promise_ids_and_v2_still_does`
- Independent review: qa-seat-BG1825-a9f91ebe19ec16f2a (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1826: retro accuracy --write on a closed run replaces the retro's stated priced cost with 'not stated'

- What changed: retro accuracy --write on a closed run replaces the retro's stated priced cost with 'not stated' (2 points).
- Criteria passed:
  - AC1: Given a retro whose accuracy section states a priced cost and its component lines for a recorded actual, when retro.py accuracy --write is run again and reuses that actual, then the priced total and every component line are unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::AccuracyReusedActualTests::test_rewrite_keeps_the_stated_priced_lines`
- Independent review: qa-seat-BG1826-afc990ba9e3d19335 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1827: close --dry-run refuses on outstanding checklist items that the real close carries as known issues, and the checklist says the close refuses

- What changed: close --dry-run refuses on outstanding checklist items that the real close carries as known issues, and the checklist says the close refuses (2 points).
- Criteria passed:
  - AC1: Given a run whose checklist has a NOT RUN compulsory row and no waiver, when close --dry-run and the real close each run over it, then both treat the row the same way (the dry run counts no refusal for an item the real close carries), and neither the close's output nor the filed checklist says the close refuses Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnChecklistTests::test_outstanding_row_is_treated_alike_by_preview_and_close`
- Independent review: qa-seat-BG1827-a899f9ff827a01fe7 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1433: The sprint report leads with one readiness verdict, and its HTML page reads DRAFT while the run is not ready to sign

- What changed: The sprint report leads with one readiness verdict, and its HTML page reads DRAFT while the run is not ready to sign (3 points).
- Criteria passed:
  - AC1: One readiness verdict leads the report, counting every unwaived outstanding or expired item Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReadinessVerdictTests::test_verdict_leads_the_report_and_counts_every_unwaived_item`
  - AC2: The HTML page reads DRAFT until the run is ready to sign Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReadinessVerdictTests::test_html_page_reads_draft_until_ready`
- Independent review: qa-seat-US1433-a473d0daa1e651ccb (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1434: sprint sign refuses a run whose report is not ready to sign, naming each item, until each is answered or waived and the run re-closed

- What changed: sprint sign refuses a run whose report is not ready to sign, naming each item, until each is answered or waived and the run re-closed (3 points).
- Criteria passed:
  - AC1: Sign refuses a run that is not ready, and seals nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::SignReadinessTests::test_refuses_each_unwaived_item_and_seals_nothing`
  - AC2: A waived, re-closed run signs, and STOP-SHIP still does not refuse Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::SignReadinessTests::test_waived_and_reclosed_run_signs_and_stop_ship_still_seals`
  - AC3: The docs say the close carries an item and the sign holds it Verify: `shell ! grep -n 'known issue on the report, not a refusal' .claude/skills/sdlc-studio/reference-sprint.md && ! grep -n 'the close does not refuse over it' .claude/skills/sdlc-studio/help/sprint.md && grep -q 'sign refuses' .claude/skills/sdlc-studio/reference-sprint.md && grep -q 'sign refuses' .claude/skills/sdlc-studio/help/sprint.md`
- Independent review: qa-seat-US1434-add0fcb99d4e7e1ff (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1828: The Copilot meter counts sub-agent usage but says it does not, so a supplied delegated total is counted twice

- What changed: The Copilot meter counts sub-agent usage but says it does not, so a supplied delegated total is counted twice (3 points).
- Criteria passed:
  - AC1: Given a Copilot session whose events hold main and agentId-tagged sub-agent usage records, and a --delegated-tokens total supplied for those agents, when the meter is read and retro accuracy captures the run, then the reading says it includes sub-agents, its basis no longer says delegated spend is outside it, and the Tokens actual is the meter total alone, not the meter plus the supplied figure Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_copilot.py::CopilotSubagentRecordsTests::test_subagent_records_are_counted_flagged_and_not_added_twice`
- Independent review: qa-seat-BG1828-aefd821896932f4a3 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1830: The sprint report shows a ULID unit's id in its normalised key spelling in the unit tables

- What changed: The sprint report shows a ULID unit's id in its normalised key spelling in the unit tables (1 point).
- Criteria passed:
  - AC1: Given a schema v3 run whose batch holds ULID-id stories, when the report is rendered to markdown and HTML, then every unit row shows each id with its dash as its file spells it, and a sequential-id run's rows are unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::UlidUnitDisplayIdTests::test_unit_rows_show_the_id_as_the_file_spells_it`
- Independent review: qa-seat-BG1830-a8b24dd618fe4fbcd (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1831: The push gate is red on main: two landed test modules put a class after the main guard and a new tools test is unattributed

- What changed: The push gate is red on main: two landed test modules put a class after the main guard and a new tools test is unattributed (1 point).
- Criteria passed:
  - AC1: Given main with the two modules and the new tools test as landed, when the hygiene guard and the census attribution test run, then both pass with the census baseline unchanged at 33, and the moved classes' tests are still collected and pass Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement tools/tests/test_test_census.py::RealRepoTests::test_this_repos_test_files_are_mostly_attributed .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests`
- Independent review: qa-seat-BG1831-afd1d54bf2630601e (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1435: The goal-judged checklist row reads NOT RUN when the goal panel did not answer, so the readiness verdict counts it until it is waived

- What changed: The goal-judged checklist row reads NOT RUN when the goal panel did not answer, so the readiness verdict counts it until it is waived (2 points).
- Criteria passed:
  - AC1: A silent goal panel holds readiness until it is answered or waived Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::GoalPanelReadinessTests::test_silent_goal_panel_holds_readiness_until_waived`
- Independent review: qa-seat-US1435-ae1ab5296d3a489d7 (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1832: CI is red on main: the skill suite under coverage writes its data files into the work tree, which real-tree tests copy and inspect

- What changed: CI is red on main: the skill suite under coverage writes its data files into the work tree, which real-tree tests copy and inspect (2 points).
- Criteria passed:
  - AC1: Given CI's skill-suite step under coverage, when the workflow is read, then coverage's data file (`COVERAGE_FILE`, and so every parallel data file) lies outside the checked-out work tree, the coverage report still reads the combined data, and `.coverage.*` is gitignored Verify: `pytest tools/tests/test_ci_coverage_core.py::CoverageDataOutsideTreeTests::test_ci_coverage_data_files_live_outside_the_work_tree`
  - AC2: Given the three real-tree tests and the index-lock test, when they run under coverage with CI's settings (sysmon core, parallel data files, `COVERAGE_FILE` outside the tree), then all pass, and the index-lock test passes three runs in a row Verify: `shell d=$(mktemp -d) && for i in 1 2 3; do COVERAGE_CORE=sysmon COVERAGE_FILE=$d/.coverage python3 -m coverage run --parallel-mode -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lane_timeout_index_lock.py .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests || exit 1; done && COVERAGE_CORE=sysmon COVERAGE_FILE=$d/.coverage python3 -m coverage run --parallel-mode -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_rehearse_release.py::GreenfieldRehearsalTests::test_the_rehearsal_writes_nothing_into_the_working_tree && test -z "$(git status --porcelain --untracked-files=all -- '.coverage*')"`
- Independent review: qa-seat-BG1832-a2f357c85e342be91 (qa) APPROVE (2026-12-07).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### US1436: The operator signs a run by naming only who signs, from one skill command

- What changed: The operator signs a run by naming only who signs, from one skill command (2 points).
- Criteria passed:
  - AC1: A positional name signs exactly as --principal does Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::PositionalPrincipalTests::test_a_positional_name_signs_as_the_principal_flag`
  - AC2: Every refusal the sign makes today holds for the short form Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::PositionalPrincipalTests::test_the_short_form_keeps_every_refusal`
  - AC3: Every hint that tells the operator how to sign names the skill command Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::SignHintTests::test_every_sign_hint_names_the_skill_command_and_keeps_the_script_form`
  - AC4: The sprint help documents the command Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::SignHelpTests::test_the_help_documents_the_one_command_sign`
- Independent review: qa-seat-US1436-a672d09d8ced0d33c (qa) APPROVE (2026-12-08).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-08 over fingerprint ae61d21733d31a27.
- Report: RPT0052.

### BG1844: The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel

- What changed: The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel (1 point).
- Criteria passed:
  - AC1: A report filed on main conforms to the evidence annex, with a catalogue row for every envelope mark `build_report` writes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex`
  - AC2: The fresh-project lean loop closes and signs on shipped defaults with its goal-judged row answered or waived, and sign still refuses a silent panel elsewhere Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_fresh_project_loop.py::FreshLoopTests::test_the_lean_loop_runs_on_shipped_defaults`
- Independent review: qa-seat-BG1844 (qa) APPROVE (2026-12-08).
- Known issues:
  - BG1844 (High): The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1837: The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them

- What changed: The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them (2 points).
- Criteria passed:
  - AC1: Given a Claude run whose only stamp predates its sub-agents and a session reading that holds their transcripts, when retro accuracy captures the run with a supplied delegated total, then the Tokens actual is the measured delta alone and the basis says the supplied total is not added Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::StaleOpenStampTests::test_a_claude_reading_holding_subagents_is_not_topped_up_by_a_supplied_total`
  - AC2: Given the same run whose reading holds no sub-agent transcripts, when a delegated total is supplied, then it is still added and the figure is still labelled a lower bound Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::StaleOpenStampTests::test_a_reading_without_subagent_transcripts_still_adds_the_supplied_total`
- Independent review: qa-seat-BG1837 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1837 (Medium): The retro capture adds a supplied delegated total over a Claude reading that already holds the sub-agents when the run's stamps predate them - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1838: reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID

- What changed: reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID (1 point).
- Criteria passed:
  - AC1: Given a schema v3 artefact whose index row is missing, when reconcile.py apply adds the row, then its Title cell holds the artefact's heading title, not its id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::UlidTitleCellTests::test_added_v3_row_carries_the_title_and_fields_repairs_a_stale_one`
  - AC2: Given a schema v3 artefact whose heading title differs from its index row's Title cell, when reconcile.py fields runs, then it reports the drift and --apply writes the heading title Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::UlidTitleCellTests::test_added_v3_row_carries_the_title_and_fields_repairs_a_stale_one`
- Independent review: qa-seat-BG1838 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1838 (Medium): reconcile apply writes a v3 artefact's id into an added row's Title cell, and the title projection never repairs it, because the heading pattern cannot match a ULID - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1843: reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link

- What changed: reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link (1 point).
- Criteria passed:
  - AC1: Given a story whose Epic field is a markdown link to an existing epic, in either id scheme, when reconcile.py apply derives the Stories by Epic view, then the story sits under the epic's linked heading and no heading is built from the whole field text Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_derived_figures_honest.py::EpicViewLinkedEpicFieldTests::test_a_linked_epic_field_groups_under_the_epic_heading`
- Independent review: qa-seat-BG1843 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1843 (Medium): reconcile apply writes a garbled heading into the story index's Stories by Epic view when a story's Epic field is a markdown link - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1845: US1429's unconverged `repo_records` change sits on main and would ship in v6.6.1, with its and BG1829's changelog fragments

- What changed: US1429's unconverged `repo_records` change sits on main and would ship in v6.6.1, with its and BG1829's changelog fragments (2 points).
- Criteria passed:
  - AC1: US1429's `repo_records` marker, its sweep test and its push exclusion are gone from main, restoring the plan's pre-US1429 commands Verify: `shell test ! -e tools/tests/test_repo_records_marker.py && ! grep -q repo_records conftest.py pytest.ini .github/workflows/lint.yml .claude/skills/sdlc-studio/scripts/gate.py`
  - AC2: Neither US1429 nor BG1829 has a changelog.d fragment, so v6.6.1's notes claim neither Verify: `shell test ! -e changelog.d/US1429.md && test ! -e changelog.d/BG1829.md`
- Independent review: qa-seat-BG1845 (qa) APPROVE (2026-12-09); engineering-seat-BG1845-aa5fbe80b5e13bf89 (engineering) APPROVE (2026-12-09).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1847: The push gate is red: BG1844 changed the PRD and its Changelog table names no row for BG1844

- What changed: The push gate is red: BG1844 changed the PRD and its Changelog table names no row for BG1844 (1 point).
- Criteria passed:
  - AC1: Every commit since 6.1.0 that changed the PRD, BG1844's included, is named by a row of the PRD's Changelog table Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_every_prd_change_since_6_1_0_has_a_changelog_row`
- Independent review: qa-seat-BG1847 (qa) APPROVE (2026-12-09).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1848: The PRD, TRD and TSD do not describe what v6.6.1 ships: sign's readiness refusal, and the suite run under pytest in six CI shards

- What changed: The PRD, TRD and TSD do not describe what v6.6.1 ships: sign's readiness refusal, and the suite run under pytest in six CI shards (2 points).
- Criteria passed:
  - AC1: The PRD's Sprint report and sign row and its Core Behaviours name the readiness verdict, the not-ready refusal and the name-only sign, and no longer say a failed step is not a refusal before sign seals the report, with a Changelog row naming the stories Verify: ``shell grep -q 'NOT READY TO SIGN' sdlc-studio/prd.md && ! grep -q 'not a refusal, and `sprint.py sign`' sdlc-studio/prd.md && python3 -m pytest -q tools/tests/test_lean_prd_refresh.py``
  - AC2: The TRD's Test framework row and the TSD's runner sentence say the suite runs under pytest in six CI shards, and neither says CI runs it under python3 -m unittest Verify: ``shell ! grep -q 'run the skill suite under `python3 -m unittest`' sdlc-studio/trd.md && ! grep -q 'run the skill suite under `python3 -m unittest`' sdlc-studio/tsd.md && grep -q 'six CI shards' sdlc-studio/trd.md && grep -q 'six CI shards' sdlc-studio/tsd.md && ! grep -q 'unittest` runs the suite only\|runs it only in the weekly' sdlc-studio/trd.md sdlc-studio/tsd.md && grep -q 'npm run test:skill' sdlc-studio/trd.md && grep -q 'not ready to sign |' sdlc-studio/tsd.md``
  - AC3: The TRD's close and sign lifecycle rows name the readiness verdict and the sign's refusal of a run not ready Verify: `shell grep -n '^| sign |' sdlc-studio/trd.md | grep -q 'not ready' && grep -n '^| close |' sdlc-studio/trd.md | grep -q 'readiness'`
  - AC4: The TRD and TSD revision histories carry a row naming this change and the post-6.6.0 stories that changed them Verify: `shell grep -q 'BG1848' sdlc-studio/trd.md && grep -q 'BG1848' sdlc-studio/tsd.md`
- Independent review: qa-seat-BG1848 (qa) APPROVE (2026-12-09).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1853: The close says a checklist row past its window is reported not held, then sprint sign refuses the run on that row

- What changed: The close says a checklist row past its window is reported not held, then sprint sign refuses the run on that row (2 points).
- Criteria passed:
  - AC1: The close's checklist step names each row past its window as holding sprint sign until waived, and never as not held Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReportsExpiredRowsTests::test_the_close_says_an_expired_row_holds_the_sign`
  - AC2: The pre-flight and close --dry-run label a row past its window as holding sprint sign, not as reported not blocking, and its remedy names the waiver command Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReportsExpiredRowsTests::test_the_preflight_labels_an_expired_row_as_holding_the_sign`
- Independent review: qa-seat-BG1853 (qa) APPROVE (2026-12-09).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 7e90cf837fc01bdc.
- Report: RPT0053.

### BG1572: The evidence pack crashes with a traceback on a malformed report instead of refusing it by name

- What changed: The evidence pack crashes with a traceback on a malformed report instead of refusing it by name (1 point).
- Criteria passed:
  - AC1: The behaviour described is corrected: The QA review of BG1524 (run sixteen, APPROVE) found that a report the signature check cannot parse raises an uncaught exception, so the pack build stops with... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests::test_a_report_the_signature_check_cannot_parse_is_refused_not_raised`
  - AC2: Following the recorded steps no longer reproduces the defect: Build the evidence pack over a tree holding one report whose signature block is truncated. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests::test_a_truncated_signature_block_gives_no_traceback`
  - AC3: The proposed fix lands, pinned by a test: Catch the parse failure per report and refuse naming the report and the field. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests::test_the_refusal_names_the_report_and_the_field`
- Independent review: qa-seat-BG1572 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1572: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1572 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1018: refine apply --question leaves the request ending on a blank line, which markdownlint refuses (MD012)

- What changed: refine apply --question leaves the request ending on a blank line, which markdownlint refuses (MD012) (1 point).
- Criteria passed:
  - AC1: A request refined with `--question`, appended to or re-consulted, ends with exactly one newline and passes markdownlint Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_consult_section_lints.py::ConsultSectionTests::test_a_consulted_request_ends_with_one_newline`
- Independent review: qa-seat-BG1018 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1018: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1018 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1146: lessons.py revalidate --close appends its Status bullet straight after a paragraph, so the lessons log fails markdownlint MD032

- What changed: lessons.py revalidate --close appends its Status bullet straight after a paragraph, so the lessons log fails markdownlint MD032 (1 point).
- Criteria passed:
  - AC1: A close of a lesson whose body ends in a paragraph line leaves the log clean under the repository's markdownlint config. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lesson_lifecycle.py::RevalidateCloseLintsCleanTests::test_a_close_after_a_paragraph_lints_clean`
  - AC2: A close of a lesson whose body already ends in a list item adds no stray blank line (the positive control). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lesson_lifecycle.py::RevalidateCloseLintsCleanTests::test_a_close_after_a_list_item_adds_no_blank_line`
- Independent review: qa-seat-BG1146 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1146: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1146 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1200: mutation.changed_lines reports no lines when git's color.ui or color.diff is always, because the +++ b/ header arrives wrapped in ANSI codes

- What changed: mutation.changed_lines reports no lines when git's color.ui or color.diff is always, because the +++ b/ header arrives wrapped in ANSI codes (1 point).
- Criteria passed:
  - AC1: With color.ui=always in the repository config, `changed_lines` still reports the changed lines. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation.py::ChangedLinesColourTests::test_color_ui_always_still_reports_changed_lines`
- Independent review: qa-seat-BG1200 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1200: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1200 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1836: artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create

- What changed: artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create (1 point).
- Criteria passed:
  - AC1: Given a schema v3 project, when artifact.py new --dry-run previews one artefact, then its output presents no ULID as the id the real run will create and says ids are minted at write time, while a sequential-id project still previews the exact id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::NewDryRunUlidPreviewTests::test_v3_single_dry_run_does_not_promise_an_id_and_v2_still_does`
- Independent review: qa-seat-BG1836 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1836 (Low): artifact.py new --dry-run on a schema v3 project previews a ULID id that the real run does not create - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1836: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1836 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1841: A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target)

- What changed: A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target) (1 point).
- Criteria passed:
  - AC1: Given an epic whose Blocked By cell is a markdown link to another epic, in either id scheme, when its row cells are derived, then the Deps cell names that one dependency Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::EpicDeclaredDepsLinkedCellTests::test_a_linked_blocked_by_cell_yields_its_one_dependency`
  - AC2: Given a Blocked By cell naming two different epics, when its row cells are derived, then no Deps cell is derived, as before Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::EpicDeclaredDepsLinkedCellTests::test_two_different_epics_still_derive_no_deps_cell`
- Independent review: qa-seat-BG1841 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1841 (Low): A linked Blocked By cell derives no Deps cell, because `epic_declared_deps` counts the id twice (link text and link target) - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1841: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1841 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1846: reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id

- What changed: reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id (1 point).
- Criteria passed:
  - AC1: An added story row's Epic cell names the epic for a dashless or lowercase v3 Epic field, as the Stories by Epic view groups it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::AddedStoryRowEpicCellTests::test_a_dashless_or_lowercase_v3_epic_field_fills_the_epic_cell`
- Independent review: qa-seat-BG1846 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1846 (Low): reconcile apply leaves an added story row's Epic cell empty when the story's Epic field holds a dashless or lowercase v3 epic id - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1846: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1846 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1849: sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2

- What changed: sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2 (1 point).
- Criteria passed:
  - AC1: sprint.py sign takes a person's name that starts RUN, RPT or RETRO but is not an artefact id, and still refuses RPT0001, rpt-0001 and a padded run id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SignNameNotArtefactIdTests::test_a_name_starting_with_an_id_prefix_signs_and_ids_still_refuse`
- Independent review: qa-seat-BG1849 (qa) APPROVE (2026-12-09).
- Known issues:
  - BG1849 (Low): sprint sign refuses a person's name that starts RUN, RPT or RETRO and holds a digit, such as Runa2 - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1849: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1849 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1670: persona_review.remedy names a brief command for a card held by a blocking rule, whose PASS persona_review.py record then refuses

- What changed: persona_review.remedy names a brief command for a card held by a blocking rule, whose PASS persona_review.py record then refuses (1 point).
- Criteria passed:
  - AC1: The behaviour described is corrected: Run twenty's repair builder (RUN-01M7VNR0) found that for a card held by a blocking rule of the persona standard (not by a FAIL row), `persona_review.remedy`... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::BlockedCardRemedyTests::test_a_blocking_rule_hold_names_the_card_fix`
  - AC2: Following the recorded steps no longer reproduces the defect: In a fixture, give a seat card a demographic token (a blocking rule), run `persona_review.py` check to read its remedy, then run the named brief and record a... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::BlockedCardRemedyTests::test_following_the_remedy_clears_a_blocking_rule_hold`
  - AC3: The proposed fix lands, pinned by a test: Have remedy name the card fix (the rule and its line) for a blocking-rule hold, and the brief command only for a FAIL hold; pin both. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::BlockedCardRemedyTests::test_a_fail_hold_still_names_the_brief`
- Independent review: qa-seat-BG1670 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1670: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1670 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG0964: help/refine.md never mentions `--into`, so a story added to an already-refined epic is made with `artifact.py new` and carries no Delivers link

- What changed: help/refine.md never mentions `--into`, so a story added to an already-refined epic is made with `artifact.py new` and carries no Delivers link (1 point).
- Criteria passed:
  - AC1: help/refine.md documents `--into` for both `apply` and `add`, naming the case it serves: a story split out of one already refined into an open epic Verify: `shell grep -q -- '--into' .claude/skills/sdlc-studio/help/refine.md`
- Independent review: qa-seat-BG0964 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG0964: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0964 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1669: reference-scripts-review.md does not describe persona_review.py owed

- What changed: reference-scripts-review.md does not describe persona_review.py owed (1 point).
- Criteria passed:
  - AC1: The behaviour described is corrected: Lane K's builder (RUN-01M7VNR0) added `persona_review.py` owed (US1057), which lists each card owed a review, but reference-scripts-review.md, the script... Verify: `shell grep -q 'persona_review.py owed' .claude/skills/sdlc-studio/reference-scripts-review.md`
  - AC2: Following the recorded steps no longer reproduces the defect: grep -n owed .claude/skills/sdlc-studio/reference-scripts-review.md: no line describes `persona_review.py` owed. Verify: `shell grep -n 'owed' .claude/skills/sdlc-studio/reference-scripts-review.md | grep -q 'persona_review'`
  - AC3: The proposed fix lands, pinned by a test: Add `persona_review.py` owed to reference-scripts-review.md's `persona_review.py` entry with its output and exit codes, then run docgen.py reading-guides. Verify: `shell grep -A12 'persona_review.py owed' .claude/skills/sdlc-studio/reference-scripts-review.md | grep -qi 'exit'`
- Independent review: qa-seat-BG1669 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1669: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1669 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1064: 15 of 69 shipped scripts are tracked without the executable bit the TRD's script contract requires, a regression of CR0064's fix

- What changed: 15 of 69 shipped scripts are tracked without the executable bit the TRD's script contract requires, a regression of CR0064's fix (1 point).
- Criteria passed:
  - AC1: Every shipped script under scripts/ is tracked with mode 100755, and a test fails when one is not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py -k every_script_is_executable`
- Independent review: qa-seat-BG1064 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1064: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1064 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1740: reference-review.md lists the optional claim surfaces without the declared pages

- What changed: reference-review.md lists the optional claim surfaces without the declared pages (1 point).
- Criteria passed:
  - AC1: The behaviour described is corrected: reference-review.md:476 says docstrings, comments, Resolutions and CHANGELOG are optional claim surfaces, but since BG1591 the author self-check also... Verify: `shell grep -n 'optional' .claude/skills/sdlc-studio/reference-review.md | grep -q 'declared page'`
  - AC2: The proposed fix lands, pinned by a test: Name the declared pages among the optional surfaces in that sentence. Verify: `shell grep -n 'optional' .claude/skills/sdlc-studio/reference-review.md | grep -q 'declared page'`
- Independent review: qa-seat-BG1740 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1740: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1740 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### US1437: Cut v6.6.1

- What changed: Cut v6.6.1 (3 points).
- Criteria passed:
  - AC1: every version home names 6.6.1 and the CHANGELOG has its section Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v661.py::ReleaseCutTests::test_every_version_home_and_the_section_name_661`
  - AC2: the notes, pins and known issues name 6.6.1 Verify: `shell python3 tools/known_issues.py check && python3 tools/known_issues.py bar && python3 -m pytest -q tools/tests/test_lean_release_cut_v661.py::ReleaseCutTests::test_the_notes_and_pins_name_661`
  - AC3: the PRD, TRD and TSD headers read 6.6.1 Verify: `pytest tools/tests/test_lean_release_cut_v661.py::ReleaseCutTests::test_the_specs_read_661`
- Independent review: qa-seat-US1437 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): US1437: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1437 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1856: help/refine.md says the Done-epic exception holds for refine add --into, but only apply allows it

- What changed: help/refine.md says the Done-epic exception holds for refine add --into, but only apply allows it (1 point).
- Criteria passed:
  - AC1: help/refine.md scopes the Done-epic exception to refine apply and says add --into refuses a Done epic Verify: `shell grep -n 'Done' .claude/skills/sdlc-studio/help/refine.md | grep -q 'apply'`
- Independent review: qa-seat-BG1856 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1856: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1856 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1857: mutation `changed_lines` reports no lines when the repository sets diff.external

- What changed: mutation `changed_lines` reports no lines when the repository sets diff.external (2 points).
- Criteria passed:
  - AC1: With diff.external set in the repository config, `changed_lines` still reports the changed lines Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation.py::ChangedLinesExternalDiffTests::test_diff_external_still_reports_changed_lines`
- Independent review: qa-seat-BG1857 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1857: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1857 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1858: `scripts/hooks/close_guard.py` is tracked 100644 and the executable-bit test skips hooks/

- What changed: `scripts/hooks/close_guard.py` is tracked 100644 and the executable-bit test skips hooks/ (1 point).
- Criteria passed:
  - AC1: Every script under scripts/hooks/ that carries a shebang is tracked 100755, and a test fails when one is not Verify: `shell git ls-files -s .claude/skills/sdlc-studio/scripts/hooks/close_guard.py | grep -q ^100755 && python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py`
- Independent review: qa-seat-BG1858 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1858: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1858 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1859: `file_finding.py` file --dry-run on a schema v3 project previews a ULID the real filing will not use

- What changed: `file_finding.py` file --dry-run on a schema v3 project previews a ULID the real filing will not use (2 points).
- Criteria passed:
  - AC1: `file_finding.py` file --dry-run on a v3 project shows a placeholder id and says ids are minted at write time Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::FileDryRunUlidPreviewTests`
- Independent review: qa-seat-BG1859 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1859: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1859 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1861: `persona_review` remedy for a card held by a blocking rule and a FAIL row ends on a check that passes while the FAIL still holds

- What changed: `persona_review` remedy for a card held by a blocking rule and a FAIL row ends on a check that passes while the FAIL still holds (2 points).
- Criteria passed:
  - AC1: A card held by both a blocking rule and a FAIL row gets a remedy that ends with the brief step Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::RuleAndFailHoldRemedyTests`
- Independent review: qa-seat-BG1861 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1861: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1861 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1862: `test_lean_lesson_lifecycle.py` defines a test class after its `__main__` guard, failing the repo hygiene test

- What changed: `test_lean_lesson_lifecycle.py` defines a test class after its `__main__` guard, failing the repo hygiene test (1 point).
- Criteria passed:
  - AC1: Every test module's `__main__` guard is its last statement Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement`
- Independent review: qa-seat-BG1862 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1862: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1862 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1863: mutation `changed_lines` reports the wrong line numbers when a textconv diff driver is set

- What changed: mutation `changed_lines` reports the wrong line numbers when a textconv diff driver is set (1 point).
- Criteria passed:
  - AC1: With a textconv driver set for the file's type, `changed_lines` reports the line the change touched Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_textconv.py`
- Independent review: qa-seat-BG1863 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1863: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1863 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1864: lessons propose --accept --dry-run prints the v3 placeholder id but drops the minted-at-write note in text mode

- What changed: lessons propose --accept --dry-run prints the v3 placeholder id but drops the minted-at-write note in text mode (1 point).
- Criteria passed:
  - AC1: lessons propose --accept --dry-run in text mode prints the note `file_finding` returns Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_propose_dry_run_note.py`
- Independent review: qa-seat-BG1864 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1864: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1864 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1865: `persona_review` remedy for a rule-and-FAIL hold with no clear seat names no way out

- What changed: `persona_review` remedy for a rule-and-FAIL hold with no clear seat names no way out (1 point).
- Criteria passed:
  - AC1: A rule-and-FAIL hold with no clear seat names the held seats and how to lift one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_no_seat_way_out.py`
- Independent review: qa-seat-BG1865 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1865: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1865 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1855: BG1849 did not converge in review: round 2 REJECT findings

- What changed: BG1849 did not converge in review: round 2 REJECT findings (1 point).
- Criteria passed:
  - AC3: BG1849 AC1 still passes: sprint.py sign takes a person's name that starts RUN, RPT or RETRO but is not an artefact id, and still refuses RPT0001, rpt-0001 and a padded run id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SignNameNotArtefactIdTests::test_a_name_starting_with_an_id_prefix_signs_and_ids_still_refuse`
- Criteria not ticked: AC1, AC2.
- Independent review: qa-seat-BG1855 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1855: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1855 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1866: the review-currency lane excuses a real AC edit as close bookkeeping under color.ui=always or diff.external

- What changed: the review-currency lane excuses a real AC edit as close bookkeeping under color.ui=always or diff.external (1 point).
- Criteria passed:
  - AC1: Under color.ui=always, diff.external or a textconv driver, a real AC edit is still reported as not close-owned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py`
- Independent review: qa-seat-BG1866 (qa) APPROVE (2026-12-09); engineering-seat-BG1866 (engineering) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1866: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1866 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1867: the review-currency carve-out still excuses an AC edit when a binary or -diff attribute covers the file

- What changed: the review-currency carve-out still excuses an AC edit when a binary or -diff attribute covers the file (1 point).
- Criteria passed:
  - AC1: Under a binary or -diff attribute on the file, a real AC edit is still reported as not close-owned, and the close's own Review-to-Done stamp is still excused under every git setting the tests cover Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::BinaryAttributeAndControlTests`
- Independent review: engineering-seat-BG1867 (engineering) APPROVE (2026-12-09); qa-seat-BG1867 (qa) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1867: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1867 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

### BG1868: the review-currency carve-out skips a changed line whose content starts with ++ or --

- What changed: the review-currency carve-out skips a changed line whose content starts with ++ or -- (1 point).
- Criteria passed:
  - AC1: A changed line inside a hunk whose content starts with ++ or -- is read as review content Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::HunkLineFilterTests`
- Independent review: qa-seat-BG1868 (qa) APPROVE (2026-12-09); engineering-seat-BG1868 (engineering) APPROVE (2026-12-09).
- Known issues:
  - unpriced (close gap): BG1868: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1868 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-09 over fingerprint 60024ff211e729ba.
- Report: RPT0054.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0781 (High): status prints the finished dashboard, so an agent relays it instead of laying it out from JSON - not-stop-ship, ruled by orchestrator.
- CR0775 (P2): sprint plan refuses a repository with no commit, whose empty base ref makes tick verification unanswerable, and an unreviewed Sprint Goal unless told to skip - not-stop-ship, ruled by orchestrator.
- CR0778 (P2): Price a Copilot run's delegated agents per unit and per role from the session's agentId-tagged usage records - not-stop-ship, ruled by orchestrator.
- CR0782 (Medium): One re-runnable start-of-work command prints the session digest the agent-instructions start steps ask for - not-stop-ship, ruled by orchestrator.
- CR0783 (Medium): The router states its help-file gate on one line at the top, and status flags agent instructions left with template placeholders - not-stop-ship, ruled by orchestrator.
- BG1829 (Low): A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot - not-stop-ship, ruled by orchestrator.
- BG1833 (Low): Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window - not-stop-ship, ruled by orchestrator.
- BG1834 (Low): US1429 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by orchestrator.
- BG1835 (Low): BG1829 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by orchestrator.
- BG1839 (Low): artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project - not-stop-ship, ruled by orchestrator.
- BG1840 (Low): reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash - not-stop-ship, ruled by orchestrator.
- BG1842 (Low): A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column - not-stop-ship, ruled by orchestrator.
- CR0776 (P3): sprint plan seats both review seats up front and flags planning-tier units and unowned seams in the batch - not-stop-ship, ruled by orchestrator.
- CR0777 (P3): The close ingests delegated agents' usage, or warns that it is missing, instead of needing --delegated flags on retro accuracy - not-stop-ship, ruled by orchestrator.
- cache-read (close gap): RETRO0166: repair's cache-read share 41.9% is 10.4 points below its mean 52.3% over 5 signed page(s) (RPT0044, RPT0045, RPT0047, RPT0048, RPT0050), more than 10. The retro names repair under `## Cost`.
- retro-validate (close gap): - missing cache-read cause - the close recorded repair's cache-read share 41.9%, -10.4 points against its mean 52.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming repair that says why.
- gate (close gap): retro: batch retro RETRO0166 incomplete - missing cache-read cause - the close recorded repair's cache-read share 41.9%, -10.4 points against its mean 52.3% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming repair that says why.
- BG1850 (Low): `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused - not-stop-ship, ruled by orchestrator.
- BG1851 (Low): close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift - not-stop-ship, ruled by orchestrator.
- BG1852 (Low): sprint sign prints the dashless key, not the file's id, on a schema v3 project - not-stop-ship, ruled by orchestrator.
- BG1854 (Low): A re-close's pre-flight and close --dry-run read the previous attempt's goal panel - not-stop-ship, ruled by orchestrator.
- BG1860 (Low): lessons close still breaks MD032 after an ordered list item or an indented continuation line - not-stop-ship, ruled by orchestrator.
- BG1869 (Low): the review-currency carve-out excuses an added line that merely mentions a close-owned field name - not-stop-ship, ruled by orchestrator.

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
