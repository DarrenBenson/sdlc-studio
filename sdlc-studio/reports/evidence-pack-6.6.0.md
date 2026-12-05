# Evidence pack: release 6.6.0

Built by `release_cut.py evidence-pack` from the records committed at `35507e9aa6d2`, over the signed reports RPT0049, RPT0050, RPT0051. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### US1279: A decision rules the high-risk trigger, and US1034, US1035, EP0284 and CR0622 are reconciled with it

- What changed: A decision rules the high-risk trigger, and US1034, US1035, EP0284 and CR0622 are reconciled with it (2 points).
- Criteria passed:
  - AC1: A decision row rules which trigger defines a high-risk unit Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC2: US1034 no longer specifies a second derivation of the seat Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC3: US1035's criteria are written against the delivered Risk-class Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC4: CR0622 and EP0284 point at what was delivered Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
- Independent review: qa-seat-US1279-a9bf85d3b044b26cb (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1283: RFC0060 reads partially superseded and names D0253, D0254 and D0290, and D0236 is superseded in the log

- What changed: RFC0060 reads partially superseded and names D0253, D0254 and D0290, and D0236 is superseded in the log (2 points).
- Criteria passed:
  - AC1: RFC0060 reads Delivered (partially superseded) Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC2: The RFC names the decisions that overturned it and the rulings that stand Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC3: Each Decomposed-into entry shows how it closed Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
  - AC4: D0236 no longer reads as an accepted plan Verify: `manual read the records the criterion names and confirm each reads as stated; paperwork only, no test can pin it`
- Independent review: qa-seat-US1283-ac14abaad560f3392 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1368: `file_finding.py` refuses a flag-passed field carrying a completed-substitution mark and accepts the same text through `--fields-file`

- What changed: `file_finding.py` refuses a flag-passed field carrying a completed-substitution mark and accepts the same text through `--fields-file` (3 points).
- Criteria passed:
  - AC1: a flag field with a substitution mark is refused and mints nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py::FileFindingSubstitutionRefusalTests::test_a_flag_field_with_a_substitution_mark_is_refused_and_mints_nothing`
  - AC2: the same text through `--fields-file` is filed verbatim Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_substitution_refusal.py::FileFindingSubstitutionRefusalTests::test_the_same_text_through_a_fields_file_is_filed_verbatim`
  - AC3: clean text is not refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_shell_hazard_rate.py`
- Independent review: qa-seat-US1368-a15c8f7cd56d3b82c (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1369: A land waits for, or names, a push gate holding the gate host before its commit hooks start

- What changed: A land waits for, or names, a push gate holding the gate host before its commit hooks start (5 points).
- Criteria passed:
  - AC1: a land waits or says so while a push gate holds the gate host Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_a_land_waits_or_says_so_while_a_push_gate_holds_the_gate_host`
  - AC2: a stale marker does not block a land Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_a_stale_marker_does_not_block_a_land`
  - AC3: without a gate host a land makes no check Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_gate_host_busy.py::LaneLandGateHostBusyTests::test_without_a_gate_host_a_land_makes_no_check`
  - AC4: this repository's push gate holds the marker while it runs Verify: `pytest tools/tests/test_remote_gate_busy_marker.py::RemoteGateBusyMarkerTests::test_the_gate_holds_its_marker_while_it_runs_and_clears_it_on_exit`
- Independent review: qa-seat-US1369-a2da86fe1a0edfbea (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1370: `sprint drive step` commits a light re-review's paperwork answering a full REJECT without a refusal from the conformance lane

- What changed: `sprint drive step` commits a light re-review's paperwork answering a full REJECT without a refusal from the conformance lane (5 points).
- Criteria passed:
  - AC1: drive commits a light re-review answering a full REJECT Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py::DrivePaperworkLightRereviewTests::test_drive_commits_a_light_rereview_answering_a_full_reject`
  - AC2: a light re-review answering no recorded REJECT is still refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py::DrivePaperworkLightRereviewTests::test_a_light_rereview_answering_no_recorded_reject_is_still_refused`
- Independent review: qa-seat-US1370-a5bdc569b93e0be9f (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1367: `sprint lane land` leaves no tracked file deleted at the root after it writes a self-check record

- What changed: `sprint lane land` leaves no tracked file deleted at the root after it writes a self-check record (3 points).
- Criteria passed:
  - AC1: a removed mutant list is not left deleted at the root Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_self_check_paths.py::LaneLandSelfCheckPathsTests::test_a_removed_mutant_list_is_not_left_deleted_at_the_root`
  - AC2: a written self-check record is committed or named, and nothing else is Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_self_check_paths.py::LaneLandSelfCheckPathsTests::test_a_written_record_is_committed_or_named_and_nothing_else_is`
- Independent review: qa-seat-US1367-ae732d759d9fd8f7f (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1371: `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers and show spend by role and by model, naming unpriced tokens

- What changed: `sprint cost --anatomy` and `sprint report` name reviewer agents as reviewers and show spend by role and by model, naming unpriced tokens (3 points).
- Criteria passed:
  - AC1: a reviewer no verdict names is still counted as a reviewer Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_a_reviewer_no_verdict_names_is_still_counted_as_a_reviewer`
  - AC2: spend is shown by role and by model Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_spend_is_shown_by_role_and_by_model`
  - AC3: tokens from an unpriced model are named Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::CostAnatomyRolesByModelTests::test_tokens_from_an_unpriced_model_are_named_as_unpriced`
- Independent review: qa-seat-US1371-ada17249935fa1e08 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1366: `sprint lane brief` states the self-check's claim-surface rules and the command that lists the commit's selected test modules

- What changed: `sprint lane brief` states the self-check's claim-surface rules and the command that lists the commit's selected test modules (3 points).
- Criteria passed:
  - AC1: the brief states the claim-surface rules for its unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_states_the_claim_surface_rules_for_the_unit`
  - AC2: the brief prints the command that lists the commit's own test selection Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_prints_the_commits_own_selection_command`
  - AC3: the builder card names the shared stash and the reading-guide drift Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_builder_card_names_the_shared_stash_and_the_reading_guide_drift`
- Independent review: qa-seat-US1366-aad137ca9942137bf (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1372: `routing` takes a tier for each role, the lane brief names the roles that inherit the session's model, and a reviewer is never routed below its builder without a decision row

- What changed: `routing` takes a tier for each role, the lane brief names the roles that inherit the session's model, and a reviewer is never routed below its builder without a decision row (3 points).
- Criteria passed:
  - AC1: a role's tier is named in the lane brief with the project's model Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_role_tier_is_named_in_the_lane_brief_with_the_projects_model`
  - AC2: a role with no mapped tier inherits, and the brief says so Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_role_with_no_mapped_tier_inherits_and_the_brief_says_so`
  - AC3: a reviewer below its builder is refused without a decision row Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_a_reviewer_below_its_builder_is_refused_without_a_decision_row`
  - AC4: this repository routes builders and repairs as D0676 rules Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_routing_role_tiers.py::RoutingRoleTiersTests::test_this_repository_routes_builders_and_repairs_as_d0676_rules`
- Independent review: qa-seat-US1372-abcd429dd59f80ae3 (qa) APPROVE (2026-12-03).
- Known issues:
  - BG1805 (Low): US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1373: A lane resumes an agent only while its prompt cache is likely warm, and past that starts a fresh agent from a short handover, counting resumes and fresh starts in the report

- What changed: A lane resumes an agent only while its prompt cache is likely warm, and past that starts a fresh agent from a short handover, counting resumes and fresh starts in the report (5 points).
- Criteria passed:
  - AC1: past the cache lifetime the lane briefs a fresh agent with a short handover Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_past_the_cache_lifetime_a_fresh_agent_is_briefed_with_a_short_handover`
  - AC2: within the lifetime the lane resumes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_within_the_cache_lifetime_the_lane_resumes_the_agent`
  - AC3: a fresh reviewer of the same seat answers its seat's REJECT Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_a_fresh_reviewer_of_the_same_seat_answers_its_seats_reject`
  - AC4: the report counts resumes and fresh starts Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_the_report_counts_resumes_and_fresh_starts_separately`
  - AC5: an unknown finish time resumes as today and says why Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py::ResumeCacheWarmTests::test_with_no_finish_time_the_lane_resumes_and_says_why`
- Independent review: qa-seat-US1373-ac79faf76779f8891 (qa) APPROVE (2026-12-03).
- Known issues:
  - BG1807 (Low): US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's - not-stop-ship, ruled by orchestrator.
  - BG1808 (Low): A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1374: Past its context budget the orchestrator hands over to a fresh context at the next wave boundary, and a harness that cannot restart it records the skip

- What changed: Past its context budget the orchestrator hands over to a fresh context at the next wave boundary, and a harness that cannot restart it records the skip (5 points).
- Criteria passed:
  - AC1: past the budget at a wave boundary the run writes the handover and says to restart Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_past_the_budget_at_a_wave_boundary_the_run_writes_the_handover`
  - AC2: below the budget nothing is asked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_below_the_budget_no_handover_is_asked`
  - AC3: an unreadable context or a harness that cannot restart is recorded and the run continues Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_a_skipped_handover_is_recorded_and_the_run_continues`
- Independent review: qa-seat-US1374-abd5c7db49c35d356 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### BG1801: Two drive-wave tests time their fake builds with sleeps, so they fail on a loaded machine and refuse every commit that selects them

- What changed: Two drive-wave tests time their fake builds with sleeps, so they fail on a loaded machine and refuse every commit that selects them (2 points).
- Criteria passed:
  - AC1: Two disjoint builds are shown to overlap when one of them starts three seconds late Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_disjoint_builds_overlap_when_one_starts_late`
  - AC2: The conflicting pair's first build lands first when it starts three seconds late Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_the_first_build_lands_first_when_it_starts_late`
  - AC3: A rendezvous whose partner never starts gives up within its bound Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_a_rendezvous_with_no_partner_gives_up_within_its_bound`
- Independent review: qa-seat-BG1801-aef53ec5146fa4b78 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### BG1802: The selection-speed test bounds wall-clock time, so a loaded gate host turns the push gate red

- What changed: The selection-speed test bounds wall-clock time, so a loaded gate host turns the push gate red (1 point).
- Criteria passed:
  - AC1: The selection-speed test bounds the selector's CPU time and passes while the machine is under heavy load Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_is_fast_on_this_repository`
  - AC2: Rebuilding the whole repository's import graph inside the selection still fails the selection-speed test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_cpu_bound_catches_a_graph_rebuild`
- Independent review: qa-seat-BG1802-a9e793b66cc4bc824 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### BG1803: Three suite tests hold time limits sized for an idle machine, so a loaded gate host turns the push gate red

- What changed: Three suite tests hold time limits sized for an idle machine, so a loaded gate host turns the push gate red (3 points).
- Criteria passed:
  - AC1: The verify-lane pool test proves the others ran while the slow probe did, and that the slow probe's overrun still reads red, by marker order rather than by wall-clock seconds, and still fails with its named mutants Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_workers.py::VerifyLaneWorkersTests::test_a_timeout_on_the_pool_still_reads_red`
  - AC2: The `cli_grammar` boundary pair's subprocess limit is a hang guard that holds with the machine under heavy load Verify: `shell SDLC_STUDIO_BOUNDARY_SUITE=1 python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests::test_the_control_is_green_in_either_fragment_state .claude/skills/sdlc-studio/scripts/tests/test_cli_grammar.py::RealTreeMarkerTests::test_the_control_holds_with_no_fragment_directory`
  - AC3: The frozen-notes test's inner run has a hang guard that holds with the machine under heavy load, and still fails when filing a finding reddens a tools test Verify: `pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test`
- Independent review: qa-seat-BG1803-aec2002ffde31e465 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### BG1804: Two shipped pages claim or name more than the release ships: the prose-flag refusal and the gate host's busy marker

- What changed: Two shipped pages claim or name more than the release ships: the prose-flag refusal and the gate host's busy marker (1 point).
- Criteria passed:
  - AC1: The US1368 fragment and reference-scripts-create.md name the prose fields the refusal checks and say list fields such as --ac are not checked Verify: `shell ! grep -n 'a prose field passed as a flag' changelog.d/US1368.md && grep -n -- '--ac' changelog.d/US1368.md .claude/skills/sdlc-studio/reference-scripts-create.md`
  - AC2: help/gate.md describes the gate host's busy marker without naming a repo-only tool Verify: `shell ! grep -n 'tools/remote-gate.sh' .claude/skills/sdlc-studio/help/gate.md && grep -n 'sdlc-gate-busy' .claude/skills/sdlc-studio/help/gate.md`
- Independent review: qa-seat-BG1804-a9d75e241c5f31160 (qa) APPROVE (2026-12-02).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### US1375: Cut v6.6.0

- What changed: Cut v6.6.0 (5 points).
- Criteria passed:
  - AC1: Every version home names 6.6.0 and the CHANGELOG has a [6.6.0] section composed from every pending changelog.d fragment of the run's units, with [Unreleased] empty: `check_versions.py` --strict exits 0 and package.json, package-lock.json and sdlc-studio/.version read 6.6.0 Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v66.py::ReleaseCutTests::test_every_version_home_and_the_section_name_660`
  - AC2: README, docs/INSTALL.md and docs/enterprise.md pin v6.6.0; README links docs/release-notes-v6.6.0.md and calls 6.6.0, and only 6.6.0, the current release; the notes say what changed for a project's cost per point (CR0760's land and brief refusals answered once, CR0761's spend by role and model and its naming of unpriced tokens), that a land waits for a push gate holding the gate host (US1369), and that a light re-review is counted against the REJECT its own commit records (US1370); docs/existing-users.md tells an upgrading project the same; and docs/known-issues.md is cut for 6.6.0 with no open finding above Low Verify: `pytest tools/tests/test_lean_release_cut_v66.py::ReleaseCutTests::test_the_notes_and_pins_name_660`
  - AC3: The TRD records each load-bearing 6.6 decision the run's units ruled (at least D0676 and D0677) as an ADR numbered after ADR-017, with context, alternatives, decision and consequences, or the release notes say why none is needed Verify: `pytest tools/tests/test_lean_release_cut_v66.py::ReleaseCutTests::test_the_trd_records_the_66_decisions`
- Independent review: qa-seat-US1375-a3a274715669defbf (qa) APPROVE (2026-12-03).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0682, on 2026-12-03 over fingerprint 3d3c338806b679b3.
- Report: RPT0049.

### BG1805: US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing

- What changed: US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing (2 points).
- Criteria passed:
  - AC1: `sprint plan` on a project whose config holds a truthy non-mapping `routing` (`routing: on`) prints its plan and exits 0, as `sprint lane brief` already does Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
  - AC2: The brief line for a role whose tier `routing.models` does not map is a sentence that names the tier and says the role inherits the session's model; the invalid `routing.roles` line and the tier case fold in `role_tiers` are each pinned by a test that fails when its branch is removed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
  - AC3: The `routing.roles` not-set brief branch is either reached through `sprint lane brief` by a test, or removed as unreachable Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
  - AC4: reference-sprint.md, help/sprint.md and reference-config.md say what the code does: the Model tier sentence sits after the headless-lane sentence it qualifies, `lane run` is said to read only `--model`, `sprint plan` stamps `role_tiers` only when a role names a tier, and the `routing.roles` default is given as config-defaults.yaml ships it; a test reads each sentence beside the behaviour it states Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- Independent review: qa-seat-BG1805-a8dcde6031a9461bc (qa) APPROVE (2026-12-03).
- Known issues:
  - BG1805 (Low): US1372 review gaps: unpinned role-tier lines, brief wording, reference pages and plan crash on non-mapping routing - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1807: US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's

- What changed: US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's (2 points).
- Criteria passed:
  - AC1: Each of the three mutants (identity-only admission, both finish writers removed, the cache boundary moved) fails `test_resume_cache_warm.py` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
  - AC2: Two lane brief --repair prints for one unit count one start in sprint report's Agent starts line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
  - AC3: The shipped repair cache default matches the builder card's cache lifetime, or reference-config.md says why it differs Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
- Independent review: qa-seat-BG1807-ab95ac08e8fc48c2d (qa) REJECT (2026-12-03); qa-seat-BG1807-a912dd19ce70a826b (qa) APPROVE (2026-12-04).
- Known issues:
  - BG1807 (Low): US1373 review gaps: unpinned reject admission, builder finish writers and cache boundary, a double-counted repair brief, and a repair cache default shorter than the builder card's - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1808: A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned

- What changed: A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned (2 points).
- Criteria passed:
  - AC1: A fresh-start line admits a reviewer only within the run that briefed it: a later run's qa APPROVE leaves the REJECT unanswered and transition.py refuses Done Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
  - AC2: `fresh_admits` refuses a reviewer who authored the REJECT's unit, checked against the REJECT row as well as the APPROVE row Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
  - AC3: The `reject_reviewer` match and the fresh-start branch of `answered_reject` are each pinned: each mutant fails a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
- Independent review: qa-seat-BG1808-a2f0b68cdbfa8d766 (qa) REJECT (2026-12-03); qa-seat-BG1808-a74a6b1aae9612864 (qa) APPROVE (2026-12-04).
- Known issues:
  - BG1808 (Low): A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1809: The 6.6.0 notes over-claim what the lane brief says to a harness that cannot choose a model per agent

- What changed: The 6.6.0 notes over-claim what the lane brief says to a harness that cannot choose a model per agent (2 points).
- Criteria passed:
  - AC1: The notes' sentence about a harness that cannot choose a model per agent states only what the lane brief prints, and a test executes the brief's model line and pins the sentence Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
  - AC2: With BG1805, BG1807 and BG1808 Fixed, docs/known-issues.md and the notes' v6.6.0 count line are regenerated by `tools/known_issues.py` write --release 6.6.0, and `known_issues.py` check exits 0; `known_issues.py` bar is judged once BG1809 is Fixed, by the release-pages step and the tag's pre-push gate (D0690) Verify: `shell python3 tools/known_issues.py check`
  - AC3: `test_lean_release_cut_v66.py` passes against the regenerated page, its `FILED_IN_RUN` naming no finding the page no longer lists Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
- Independent review: qa-seat-BG1809-ac567180896a682c3 (qa) APPROVE (2026-12-05).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1812: The 6.6.0 notes and changelog say the repair cache ships at five minutes, but it has shipped at 60 since BG1807

- What changed: The 6.6.0 notes and changelog say the repair cache ships at five minutes, but it has shipped at 60 since BG1807 (1 point).
- Criteria passed:
  - AC1: The v6.6.0 notes and the CHANGELOG [6.6.0] entry state each role's shipped `routing.cache_minutes` default as the shipped code returns it for a project with no routing config (builder 5, repair 60, reviewer 5), and the upgrade advice asks only for the builder setting a one-hour builder cache needs Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
  - AC2: A test in `tools/tests/test_lean_release_cut_v66.py` reads those defaults through the shipped code and fails when a notes or changelog sentence states another value for any role Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
  - AC3: The notes sentence about a harness that cannot choose a model per agent is pinned whole, so a rewrite that adds a promise the brief does not print fails the test Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
  - AC4: docs/existing-users.md's 6.6 upgrade step states the same shipped defaults and the same builder-only advice as the notes, and the test that pins its upgrade phrases (`UPGRADE_SAYS`) fails when it states another value for any role Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
- Independent review: qa-seat-BG1812-a1cae60ea85583ed3 (qa) APPROVE (2026-12-05).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1813: BG1807's repair cache default of 60 holds only when `routing.cache_minutes` is unset, and a project with a five-minute builder card is told nothing

- What changed: BG1807's repair cache default of 60 holds only when `routing.cache_minutes` is unset, and a project with a five-minute builder card is told nothing (3 points).
- Criteria passed:
  - AC1: `lanes.cache_minutes(root, role)` returns each role's shipped default (builder 5, repair 60, reviewer 5) wherever `routing.cache_minutes.<role>` is unset, not a mapping, or not a positive number, and a test runs the repair brief through `sprint.py lane brief --repair` under `routing: on`, `{repair: 0}` and a scalar `cache_minutes: 60` and finds the 60-minute lifetime in each Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py`
  - AC2: reference-config.md's `routing.cache_minutes` row says no lane reads the builder lifetime today, and names the repair and reviewer lifetimes as the ones `lane brief --repair` and `drive step` read Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
  - AC3: The 6.6 notes, the CHANGELOG [6.6.0] entry and docs/existing-users.md's 6.6 upgrade step tell a project whose builder card keeps the five-minute cache to set `routing.cache_minutes: {repair: 5}`, and `test_lean_release_cut_v66.py` fails when any of the three drops that advice Verify: `pytest tools/tests/test_lean_release_cut_v66.py`
- Independent review: qa-seat-BG1813-ae27a720c5172102d (qa) APPROVE (2026-12-05).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0684, on 2026-12-05 over fingerprint cc1873c1417291cc.
- Report: RPT0050.

### BG1814: A release's evidence pack omits every unit added to its run mid-run, the release's own cut among them

- What changed: A release's evidence pack omits every unit added to its run mid-run, the release's own cut among them (1 point).
- Criteria passed:
  - AC1: `release_cut.py evidence-pack` lists every unit a named signed report records as delivered, planned or added mid-run, and no unit recorded as dropped or carried, and a test runs it over a committed fixture report holding a planned-and-delivered, an added-and-delivered and an added-and-dropped unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py`
  - AC2: Run over RPT0049 and RPT0050, the pack lists all 22 delivered units, US1375 and BG1813 among them Verify: `shell python3 .claude/skills/sdlc-studio/scripts/release_cut.py evidence-pack --version 6.6.0 --reports RPT0049,RPT0050 && test "$(grep -c '^### ' sdlc-studio/reports/evidence-pack-6.6.0.md)" = 22`
  - AC3: The CHANGELOG [6.6.0] entry's Fixed section names BG1814's fix in one line, since the evidence pack shipped in 6.5.1 and its users meet the change Verify: `shell awk '/^## \[6.6.0\]/{f=1} /^## \[6.5.1\]/{f=0} f' CHANGELOG.md | grep -q 'BG1814'`
- Independent review: qa-seat-BG1814-ad17d09994cadc379 (qa) APPROVE (2026-12-05).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0691, on 2026-12-05 over fingerprint 88171eaf445344e8.
- Report: RPT0051.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0762 (High): A lane's state after a refusal, a cap or a stale brief is answered by a command, not a hand fix: run thirty's drive, accept and land frictions - not-stop-ship, ruled by orchestrator.
- CR0763 (High): A brief for a unit of external provenance fences the externally sourced text as data and names its source, so an ingested issue cannot instruct a builder or reviewer - not-stop-ship, ruled by orchestrator.
- CR0764 (Medium): The change evidence pack carries an AI-use register: the model tier that built and reviewed each unit and every point a human decided, mapped to the EU AI Act, ISO/IEC 42001 and the NIST AI RMF - not-stop-ship, ruled by orchestrator.
- CR0765 (Medium): A project freezes its delivery baseline before its first sprint, and the sprint report and the enterprise page show later runs against it - not-stop-ship, ruled by orchestrator.
- CR0766 (Medium): The gate runs a project's own security scanner as a lane, so code an agent wrote meets the same SAST and secret checks at commit and at push - not-stop-ship, ruled by orchestrator.
- report-hold:index-drift (close gap): 1 index/indexes disagree with the tree - sdlc-studio/change-requests/_index.md: CR0761 request-derivable.
- CR0767 (Medium): A lane brief carries only the lessons that apply to its unit, a repair that keeps failing review moves up a model tier, and a repair brief carries the reviewer's reproduction - not-stop-ship, ruled by orchestrator.
- CR0768 (Medium): Dollars from the price table lead every cost figure, and the fixed-weight token figure is kept only as a labelled comparison unit - not-stop-ship, ruled by orchestrator.
- CR0769 (Medium): Drive checks the machine's load and other projects' test runs before it starts a builder or reviewer, and a verifier timeout under load says so - not-stop-ship, ruled by orchestrator.
- CR0770 (Low): The v6.6.0 tag run's tooling frictions: the review cap's carry path, the accept timeout, lane worktrees and self-referential criteria - not-stop-ship, ruled by orchestrator.
- cache-read (close gap): RETRO0164: orchestrator's cache-read share 61.4% is 17.5 points below its mean 78.9% over 5 signed page(s) (RPT0045, RPT0046, RPT0047, RPT0048, RPT0049), more than 10. The retro names orchestrator under `## Cost`.
- cache-read (close gap): RETRO0165: builder's cache-read share 40.9% is 10.7 points below its mean 51.6% over 5 signed page(s) (RPT0046, RPT0047, RPT0048, RPT0049, RPT0050), more than 10. The retro names builder under `## Cost`.

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
