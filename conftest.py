"""Confine a pytest session's temporary files to one directory, removed when the session ends.

Tests call `tempfile.mkdtemp()` without removing what they made, and so do the subprocesses they
spawn: one run of both suites left 225 entries, about 1,900 inodes, and a sprint of runs used up
/tmp's inodes mid-commit (BG0753). Chasing each fixture is a dozen modules of edits that the next
fixture undoes, so the session owns the directory instead. For the whole run `tempfile.tempdir`
and `TMPDIR` name a private directory under the one the run was given, so the tests, their
subprocesses and pytest-xdist's workers (started after this, inheriting it) all write there, and
it is removed at unconfigure, green or red.

It lives at the repository root, the one conftest every session over either test tree loads. A
conftest inside each tree cannot work: both trees are packages named `tests`, so pytest resolves
both files to the module `tests.conftest` and refuses the second in any session that spans the
two, which is the push's full suite. `tools/skill-tests.sh` confines the unittest runner, which
never loads a conftest, the same way.

The session also turns git's automatic maintenance off (BG0782). Every `git commit` a fixture
makes starts `git maintenance run --auto --detach`, and from git 2.55 (CI's) that process outlives
the commit and writes into `.git` while the temporary directory is being removed, which fails a
green test on teardown (BG0711). The setting is appended through `GIT_CONFIG_COUNT`/`KEY`/`VALUE`,
so every git process under the session reads it whatever `GIT_CONFIG_GLOBAL` a fixture sets, and
an entry the caller already made stays in force.

Each test also starts with no agent harness named or signalled (BG1197). The token meter reads
the store of the harness the environment names, so a suite run inside Cursor, Copilot CLI or
OpenCode chose that harness for tests whose fixture is a Claude transcript, and they failed. Before each test `_no_harness_selected` clears every variable
`token_meters.selection_variables()` names, read afresh, so a harness or a reader's signal added
later is cleared without an edit here, and puts back what it cleared after the test. A test that
sets one in `setUp` or its body keeps it; one set in `setUpClass` or `setUpModule` is cleared.

The session also records no red detail (BG1731). CI's corpus-verify step exports
`SDLC_VERIFY_RED_DETAIL`, the file `verify_ac` appends each red Done criterion's output to, in the
environment that starts the tests too, so every fixture story a test verified wrote its red there:
129 of one run's 131 blocks were fixtures', burying the two real ones, and each batched red's rerun
spawned a test a second time. Every session, a worker included, unsets it in `pytest_configure`
and `pytest_unconfigure` puts it back; a test that sets it for itself keeps it.

The session also gets a private home (BG1249). A meter's step-3 probe looks for a harness's store
under `HOME` and the XDG directories, so a session that kept the operator's opened the live
`~/.codex`, `~/.copilot` and `~/.local/share/opencode` stores, and a reviewer's mutant that wrote
would have written to them. The owning session points `HOME` and each of `XDG_DATA_HOME`,
`XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `XDG_CACHE_HOME` at `PRIVATE_HOME`'s directories under the
private directory, unsets each of `HARNESS_HOMES`, and seeds the home's `.gitconfig` with a test
identity, since a fixture commit that sets none reads it from `HOME`. The seed's path is built
from the private directory, never from `HOME`, and the seed never replaces a file: a mutant that
left `HOME` unmoved wrote the identity over the operator's `~/.gitconfig` (BG1300), and a session
that finds a `.gitconfig` already there stops naming it and keeps its private directory. A child
Python derives its user site from `HOME`, and a base interpreter may find pytest only there
(BG0978), so `PYTHONUSERBASE` is pinned to the user base read before `HOME` moves. Workers and nested runs
inherit all of it, and `pytest_unconfigure` puts each variable back.
"""
import importlib
import os
import shutil
import site
import sys
import tempfile
from pathlib import Path

import pytest

#: The private directory's name, set by whichever run owns it. A session that finds TMPDIR already
#: naming it - an xdist worker, or a pytest run nested in a confined run - uses it and leaves the
#: removal to the owner.
OWNER_VAR = "SDLC_TEST_TMPDIR"

_owned = None   # (private dir, TMPDIR before, marker before, tempfile.tempdir before)
_git_config_before = None   # the GIT_CONFIG_* variables this session set, as they were
_home_before = None   # each variable `_move_home` set or unset, as it was
_red_detail_before = None   # (RED_DETAIL_VAR as it was,) while this session has it unset


#: The tests that read this repository's own backlog records: its stories, bugs, change
#: requests, epics, RFCs, plans, reviews, reports or `decisions.md`, which change with every
#: commit the project makes. Each entry is a node id relative to the repository root - a module, a
#: class or a test - and `mark_repo_records` gives every test it names the `repo_records` marker
#: at collection. The push's plan leaves the marked tests out and the weekly `skill-unittest` job
#: runs them (`gate.py run_tests_plan`). The list is kept here, not as a decorator in each module,
#: so a module is not edited to move its tests; `tools/tests/test_repo_records_marker.py` sweeps
#: both test trees for a reader left off it and for an entry that names no test. The sweep reads
#: syntax: it sees a path built from the repository root, inline or through a constant, a
#: class attribute or a step-by-step join. A test that hands the bare root to a library function
#: is outside its reach, so those are named by hand in that test's ROOT_HANDED.
REPO_RECORDS = (
    ".claude/skills/sdlc-studio/scripts/tests/test_backfill_audit_runs.py::TheLiveCorpusAgreesTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_close_owed.py::TriageClosureCoverageTests::test_the_live_corpus_covers_the_two_triage_closures_and_nothing_else",
    ".claude/skills/sdlc-studio/scripts/tests/test_conformance.py::DocDriftResidualTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_conformance.py::RetiredUnbuiltTests::test_the_retired_skeletons_need_no_waiver",
    ".claude/skills/sdlc-studio/scripts/tests/test_conformance.py::VerifierGroomingTests::test_the_refused_population_matches_the_shipped_scan",
    ".claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefTierTests::test_the_corpus_spans_more_than_one_band",
    ".claude/skills/sdlc-studio/scripts/tests/test_critic_record_asterisk_escape.py::CriticLedgerMd037Tests::test_the_ledger_lints_with_md037_on",
    ".claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_the_evidence_page_names_each_delegated_signature",
    ".claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::CanonicalColumnsTests::test_the_canonical_columns_match_the_repositorys_live_index",
    ".claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::DepsThreeStatesTests::test_all_three_states_are_present_in_the_LIVE_repository",
    ".claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_fingerprint.py::FingerprintAnnexTests::test_the_annex_procedure_recomputes_filed_fingerprints_in_isolation",
    ".claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_schema_one_is_documented_as_it_stands",
    ".claude/skills/sdlc-studio/scripts/tests/test_file_finding_steps_commands.py::StepsGuardTests::test_an_open_fence_is_closed_on_its_own_marker_so_the_criterion_still_parses",
    ".claude/skills/sdlc-studio/scripts/tests/test_lane_critic.py",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_advisory_warnings.py::RetiredCriteriaTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_backlog_sweep.py::BacklogSweepTests::test_every_ruled_item_is_terminal_with_its_reason",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py::BriefProvenanceGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py::CoverageOptInTests::test_block_still_refuses_with_no_date_cutoff",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py::CoverageOptInTests::test_coverage_is_off_by_default",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py::CoverageOptInTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_cr_filing.py::CrDocTruthTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_duplicate_selectors.py::RetiredCriteriaTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_gate_lanes.py::RetiredCriteriaTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth.py::DepthGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_plan_phase.py::PlanPhaseGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_plan_review.py::PlanReviewGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_repair_ledger.py::RepairLedgerGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_signoff_verbs.py::SignoffVerbsGoneTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_no_testplan_tooling.py::TestPlanToolingGoneTests::test_the_shape_tool_is_gone_and_rulings_are_frozen",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py::OneVerdictLedgerTests::test_no_stamp_names_a_deleted_test",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_report_known_issue_rulings.py::KnownIssueRulingTests::test_signed_pages_stay_valid",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_report_operator_interventions.py::OperatorInterventionTests::test_a_page_signed_before_the_rule_still_checks_valid",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_retired.py::RetiredCriteriaTests::test_no_d0259_criterion_reads_red",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_stamps_k_terms.py::StampsKTermTests::test_the_repository_carries_no_dead_k_term",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_tag_no_close_owed.py::TagNoCloseOwedTests::test_no_stamp_names_the_retired_flag",
    ".claude/skills/sdlc-studio/scripts/tests/test_lean_tracked_run_record.py::TrackedRunRecordTests::test_this_repos_signed_reports_check_in_a_clean_clone",
    ".claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SpawnedColumnIsRepairableTests::test_the_rest_of_the_row_survives_an_escaped_pipe",
    ".claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SupersessionLiveCorpusTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py::CacheReadTrendTests::test_the_section_holds_at_sign_and_an_older_page_renders",
    ".claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_no_split_reads_not_measured_and_an_older_page_renders",
    ".claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_a_signed_page_holds_and_an_older_page_renders",
    ".claude/skills/sdlc-studio/scripts/tests/test_rfc.py::AcceptedTrancheDecisionsClosedTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_root_census.py",
    ".claude/skills/sdlc-studio/scripts/tests/test_self_check_hunk_binding.py::HunkBindingTests::test_the_pages_and_the_log_header_describe_the_hunk_binding",
    ".claude/skills/sdlc-studio/scripts/tests/test_shell_hazard_rate.py::MeasuredCatchRateTests::test_the_excluded_artefact_is_excluded_for_a_true_positive",
    ".claude/skills/sdlc-studio/scripts/tests/test_solution_review_report.py::SolutionReviewReportTests::test_the_section_holds_at_sign_and_an_older_page_renders",
    ".claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::TickVerificationReadsTheRungTests::test_the_row_resolves_without_the_waiver",
    ".claude/skills/sdlc-studio/scripts/tests/test_transition.py::CoverageGateTests::test_an_uncovered_added_line_refuses_the_terminal_transition_and_a_covered_unit_passes",
    ".claude/skills/sdlc-studio/scripts/tests/test_validate.py::FreshArtefactPlaceholderTests::test_a_fresh_request_placeholder_is_a_warning",
    ".claude/skills/sdlc-studio/scripts/tests/test_validate.py::FreshArtefactPlaceholderTests::test_a_request_past_its_opening_status_still_errors",
    ".claude/skills/sdlc-studio/scripts/tests/test_validate.py::RepeatedFieldTests::test_the_live_corpus_holds_no_repeated_single_valued_field",
    ".claude/skills/sdlc-studio/scripts/tests/test_validate.py::UngroomedMarkerTests::test_validate_and_conformance_agree_on_every_shipped_story",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::AcFingerprintTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::CanonicalPlacementTests",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::DuplicateVerifierTests::test_the_named_stories_no_longer_share_a_selector",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::DuplicateVerifierTests::test_us0163_acs_select_different_suites",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::StackedVerifierTests::test_a_decorated_terminal_status_is_exempt_and_an_unreadable_one_fails_closed",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::StackedVerifierTests::test_no_ac_block_in_the_workspace_stacks_verifiers",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::StagedStampsTests::test_bg0585_ac6_rests_on_a_live_selector",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::StampResolutionTests::test_the_command_exits_non_zero_on_a_story_whose_stamped_verifier_cannot_resolve",
    ".claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::US0166Ac3Tests",
    "tools/tests/test_adr011_agreement.py::Adr011AmendmentIsMarked::test_the_history_row_cites_d0062_and_a_missing_row_fails_loud",
    "tools/tests/test_availability_contract.py::AvailabilityContractAgrees::test_a_missing_passage_or_row_fails_rather_than_reporting_clean",
    "tools/tests/test_availability_contract.py::AvailabilityContractAgrees::test_the_branch_is_recorded_as_a_decision_row",
    "tools/tests/test_corpus_verify_env.py",
    "tools/tests/test_doc_claims.py::FixedGateClaimTests::test_bg1039_names_tests_that_exist_and_records_their_run",
    "tools/tests/test_engineering_leaders_page.py::EngineeringLeadersPageTests::test_every_dollar_figure_cites_its_report",
    "tools/tests/test_enterprise_doc.py::EnterpriseDocTests::test_cost_commands_exist_and_figures_cite_signed_reports",
    "tools/tests/test_epic_index_derived.py",
    "tools/tests/test_evidence_page_committed.py::CommittedEvidencePageTests::test_the_committed_page_matches_the_reports",
    "tools/tests/test_known_issues.py::DepthFieldCountsTests::test_no_depth_field_states_a_criterion_count_the_artefact_contradicts",
    "tools/tests/test_lean_commit_lanes.py::LaneListTests::test_the_roster_criteria_are_retired",
    "tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_existing_users_has_the_64_to_65_upgrade_path",
    "tools/tests/test_lean_prd_refresh.py::PrdBaselineTests::test_every_capability_since_july_has_a_row",
    "tools/tests/test_lean_release_notes_v62.py::ReleaseNotesTests::test_every_changed_behaviour_names_what_to_do",
    "tools/tests/test_lean_release_notes_v62.py::ReleaseNotesTests::test_the_notes_lead_with_what_changed_for_you",
    "tools/tests/test_lean_release_notes_v63.py::ReleaseNotesTests::test_every_changed_behaviour_names_what_to_do",
    "tools/tests/test_lean_release_notes_v63.py::ReleaseNotesTests::test_the_notes_lead_with_what_changed_for_you",
    "tools/tests/test_lean_release_notes_v64.py::ReleaseNotesTests::test_every_cost_figure_names_its_signed_report",
    "tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_every_cost_figure_names_its_signed_report",
    "tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_64_upgrade_path_is_given",
    "tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_cost_section_names_every_run_that_built_65",
    "tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_quality_figures_name_their_decisions",
    "tools/tests/test_lean_release_notes_v65.py::RulingCommitTests",
    "tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_no_verify_line_writes_a_tracked_file",
    "tools/tests/test_lean_specs_v63.py::SpecsV63Tests::test_the_prd_inventory_names_63s_features",
    "tools/tests/test_lean_specs_v64.py::SpecsV64Tests::test_the_prd_inventory_and_flags_name_64s_features",
    "tools/tests/test_lean_specs_v64.py::SpecsV64Tests::test_the_tsd_names_the_sweep_marker_and_the_push_noise_gate",
    "tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_inventory_and_flags_name_65s_features",
    "tools/tests/test_lean_trd_refresh.py::TrdAdr012Tests",
    "tools/tests/test_lean_trd_refresh.py::TrdBuiltStateTests::test_no_story_called_open_reads_done",
    "tools/tests/test_lean_trd_refresh.py::TrdSignatureRulingTests::test_rfc0060_d6_is_closed_with_a_pointer_to_rfc0065",
    "tools/tests/test_lean_trd_refresh.py::TrdSignatureRulingTests::test_the_trd_records_the_deferred_signature_ruling_as_an_adr",
    "tools/tests/test_lean_tsd_script_pin.py::ScriptTestsLaneTests::test_the_script_tests_criteria_are_retired",
    "tools/tests/test_lean_value_docs.py::ValueDocsTests::test_the_whitepaper_is_v6_and_carries_the_ratchet",
    "tools/tests/test_lint_corpus.py::CorpusLaneRunsOnThisRepo::test_no_accepted_rfc_here_has_a_pending_decision",
    "tools/tests/test_lint_corpus.py::CorpusLaneRunsOnThisRepo::test_rfc0063_deferred_workstreams_name_a_request_or_ruling",
    "tools/tests/test_lint_workflow_coverage.py::CorpusJobEnvironmentTests::test_the_baseline_names_its_ci_run",
    "tools/tests/test_package_metadata.py::PackageMetadataTests::test_cr0742_records_the_about_text_and_whether_it_was_applied",
    "tools/tests/test_persona_coherence.py::CardsStateTheRunTests::test_the_shipped_primarys_six_end_goals_stand_with_evidence",
    "tools/tests/test_persona_coherence.py::CardsStateTheRunTests::test_trevors_card_names_the_one_signature_and_each_primary",
    "tools/tests/test_persona_coherence.py::TwoPrimaryCastTests::test_the_maintainer_cards_evidence_resolves_and_states_the_boundary",
    "tools/tests/test_supersession_records.py",
    "tools/tests/test_token_premise.py::ThePremiseIsGoneFromEveryLiveFile::test_a_missing_d0020_row_fails_rather_than_passing_silently",
    "tools/tests/test_token_premise.py::ThePremiseIsGoneFromEveryLiveFile::test_the_d0020_citation_is_borne_out_by_the_file_it_names",
    "tools/tests/test_token_premise.py::TokenPremiseMatchesTheCode",
)


def mark_repo_records(items, listed=REPO_RECORDS):
    """Give each collected test `listed` names the `repo_records` marker."""
    wanted = set(listed)
    for item in items:
        parts = item.nodeid.split("[", 1)[0].split("::")
        if any("::".join(parts[:n]) in wanted for n in range(1, len(parts) + 1)):
            item.add_marker(pytest.mark.repo_records)


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Mark first, so the `-m` deselection that follows reads the marker."""
    mark_repo_records(items)
_refused = None   # the `.gitconfig` the seed found already there; its directory is not removed

#: Each variable the owning session points under the private directory, and where.
PRIVATE_HOME = {"HOME": "home", "XDG_DATA_HOME": "home/.local/share",
                "XDG_CONFIG_HOME": "home/.config", "XDG_STATE_HOME": "home/.local/state",
                "XDG_CACHE_HOME": "home/.cache"}
#: The harness homes that name a store outright, wherever `HOME` is; the session unsets them.
HARNESS_HOMES = ("CODEX_HOME", "COPILOT_HOME", "CLAUDE_CONFIG_DIR", "OPENCODE_DB")
USER_BASE_VAR = "PYTHONUSERBASE"
#: The file `verify_ac` appends each red criterion's output to; no session carries it.
RED_DETAIL_VAR = "SDLC_VERIFY_RED_DETAIL"
#: The private home's `.gitconfig`: an identity for a fixture commit that sets none.
TEST_IDENTITY = "[user]\n\tname = sdlc-studio tests\n\temail = tests@sdlc-studio.invalid\n"

MAINTENANCE_OFF = ("maintenance.auto", "false")

#: The skill's scripts directory, whose `lib.token_meters` names the variables that choose a meter.
SCRIPTS = Path(__file__).resolve().parent / ".claude" / "skills" / "sdlc-studio" / "scripts"
METERS = "lib.token_meters"


def harness_variables():
    """The variables `token_meters.selection_variables()` names, read now. `lib` is imported as
    the tests import it, from `SCRIPTS`, which is on `sys.path` only for that import. A copy of
    this file with no `lib/token_meters.py` under its `SCRIPTS`, and none imported, names none."""
    meters = sys.modules.get(METERS)
    if meters is None:
        if not (SCRIPTS / "lib" / "token_meters.py").is_file():
            return []
        sys.path.insert(0, str(SCRIPTS))
        try:
            meters = importlib.import_module(METERS)
        finally:
            sys.path.remove(str(SCRIPTS))
    return meters.selection_variables()


@pytest.fixture(autouse=True)
def _no_harness_selected(monkeypatch):
    """Clear each harness variable for one test; `monkeypatch` puts back what it cleared."""
    for name in harness_variables():
        monkeypatch.delenv(name, raising=False)


def _git_config_entries():
    count = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    return [(os.environ.get(f"GIT_CONFIG_KEY_{i}"), os.environ.get(f"GIT_CONFIG_VALUE_{i}"))
            for i in range(count)]


def _turn_git_maintenance_off():
    """Append `maintenance.auto=false` to the environment's git config after what is there. A
    session that inherits it (an xdist worker, a run nested in a confined one) adds nothing."""
    global _git_config_before
    entries = _git_config_entries()
    if MAINTENANCE_OFF in entries:
        return
    n = len(entries)
    names = ("GIT_CONFIG_COUNT", f"GIT_CONFIG_KEY_{n}", f"GIT_CONFIG_VALUE_{n}")
    _git_config_before = {name: os.environ.get(name) for name in names}
    os.environ.update(zip(names, (str(n + 1), *MAINTENANCE_OFF)))


def _restore(saved):
    for name, value in saved.items():
        if value is None:
            os.environ.pop(name, None)
        else:
            os.environ[name] = value


def _seed_identity(gitconfig):
    """Create `gitconfig` holding `TEST_IDENTITY`, never replacing a file already there. A file
    there is not the session's: it is left byte-identical, `_refused` keeps the private directory
    from removal, and the session stops naming the path (BG1300)."""
    global _refused
    try:
        with open(gitconfig, "x", encoding="utf-8") as seed:
            seed.write(TEST_IDENTITY)
    except FileExistsError:
        _refused = gitconfig
        pytest.exit(f"conftest.py: {gitconfig} already exists, so the session did not write its "
                    "test identity over it and leaves its private directory in place",
                    returncode=pytest.ExitCode.USAGE_ERROR)


def _move_home(private):
    """Point `PRIVATE_HOME`'s variables under `private`, unset `HARNESS_HOMES`, pin the user base
    and seed the home's `.gitconfig`. Only the session that owns `private` calls it. The seed's
    path is built from `private`, never read back from `HOME`: a mutant that left `HOME` unmoved
    wrote the test identity over the operator's `~/.gitconfig` (BG1300)."""
    global _home_before
    user_base = site.getuserbase()      # read before HOME moves, since it derives from HOME
    _home_before = {name: os.environ.get(name)
                    for name in (USER_BASE_VAR, *PRIVATE_HOME, *HARNESS_HOMES)}
    os.environ[USER_BASE_VAR] = user_base
    for name, relative in PRIVATE_HOME.items():
        path = Path(private, relative)
        path.mkdir(parents=True, exist_ok=True)
        os.environ[name] = str(path)
    for name in HARNESS_HOMES:
        os.environ.pop(name, None)
    _seed_identity(Path(private, PRIVATE_HOME["HOME"], ".gitconfig"))


def _unset_red_detail():
    """Unset `RED_DETAIL_VAR` for the session, remembering what it held."""
    global _red_detail_before
    if RED_DETAIL_VAR in os.environ:
        _red_detail_before = (os.environ.pop(RED_DETAIL_VAR),)


def pytest_configure(config):
    global _owned
    _turn_git_maintenance_off()
    _unset_red_detail()
    current = os.environ.get("TMPDIR")
    if current and os.environ.get(OWNER_VAR) == current:
        tempfile.tempdir = current      # tempfile may have cached another directory before this ran
        return
    private = tempfile.mkdtemp(prefix="sdlc-tests-")
    _owned = (private, current, os.environ.get(OWNER_VAR), tempfile.tempdir)
    os.environ["TMPDIR"] = os.environ[OWNER_VAR] = private
    tempfile.tempdir = private
    _move_home(private)


def pytest_unconfigure(config):
    global _owned, _git_config_before, _home_before, _refused, _red_detail_before
    if _red_detail_before is not None:
        os.environ[RED_DETAIL_VAR] = _red_detail_before[0]
        _red_detail_before = None
    _restore(_git_config_before or {})
    _git_config_before = None
    _restore(_home_before or {})
    _home_before = None
    if _owned is None:
        return
    private, env, owner, cached = _owned
    _owned = None
    tempfile.tempdir = cached
    _restore({"TMPDIR": env, OWNER_VAR: owner})
    if _refused is None:
        shutil.rmtree(private, ignore_errors=True)
    _refused = None
