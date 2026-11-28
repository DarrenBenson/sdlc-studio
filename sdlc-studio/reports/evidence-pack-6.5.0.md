# Evidence pack: release 6.5.0

Built by `release_cut.py evidence-pack` from the records committed at `0e385be32838`, over the signed reports RPT0035, RPT0036, RPT0037, RPT0038, RPT0039, RPT0040, RPT0041, RPT0042, RPT0043, RPT0044, RPT0045, RPT0046, RPT0047. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### BG1507: A reviewer that sets a throwaway HOME and runs git config --global rewrites the operator's real git identity, because XDG_CONFIG_HOME still points at the real ~/.config

- What changed: A reviewer that sets a throwaway HOME and runs git config --global rewrites the operator's real git identity, because XDG_CONFIG_HOME still points at the real ~/.config (3 points).
- Criteria passed:
  - AC1: Given the shipped builder and reviewer cards and this repository's installed copies, when each is read, then it tells the agent to give a fixture its git identity with `-c user.name` and `-c user.email` or a `GIT_CONFIG_GLOBAL` file inside its throwaway directory, never to write the global git configuration, and that redirecting HOME alone does not isolate git. Fails on: either card or either copy silent on git isolation. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_both_cards_forbid_writing_the_global_git_identity`
  - AC2: Given a run opened while the global git identity was one name and email, and that identity then rewritten in the file git reads, when `sprint.py lane land` runs, then it refuses before committing or moving main, naming the file git now reads, the identity recorded at open and the identity found. Fails on: a unit landed under an identity an agent wrote. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_git_identity_guard.py::GitIdentityGuardTests::test_lane_land_refuses_when_the_global_identity_changed_since_the_run_opened`
  - AC3: Given the same changed identity, when `sprint.py sprint close` runs, then it refuses with the same three facts and the run stays open. Fails on: a run closing over commits made under the wrong identity. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_git_identity_guard.py::GitIdentityGuardTests::test_sprint_close_refuses_when_the_global_identity_changed_since_the_run_opened`
  - AC4: Given a run whose recorded identity still matches the one git reads, and a second run opened where no global identity is set at all, when `lane land` and `sprint close` run, then neither is refused on identity; the fixtures point `GIT_CONFIG_GLOBAL` at a file of their own and never touch the host's. Fails on: the guard refusing an unchanged identity, or a test of the guard writing the operator's real configuration. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_git_identity_guard.py::GitIdentityGuardTests::test_an_unchanged_or_unset_identity_lands_and_closes`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues:
  - BG1584 (Low): BG1507 and BG1520 left four checks with no test: --includes, includeIf identities, the self-check-author refusal and the retro's owed branches - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1518: No gate reads the weekly corpus-verify run, the only automated run of every Verify line

- What changed: No gate reads the weekly corpus-verify run, the only automated run of every Verify line (3 points).
- Criteria passed:
  - AC1: Given a clone whose stubbed `gh` reports green push runs and a latest completed scheduled Lint run on main that concluded failure, when a push goes through `.githooks/pre-push`, then the push is refused, naming the scheduled run's id and how to acknowledge it. Fails on: a push that passes while the latest scheduled run is red and unacknowledged. Verify: `pytest tools/tests/test_pre_push_hook.py::ARedMainIsReadBeforeTheNextPushTests::test_a_red_scheduled_run_refuses_the_push`
  - AC2: Given the same clone, when that run's id is acknowledged in the existing acknowledgement file, then the next push proceeds, and a later red scheduled run with a different id refuses again. Fails on: an acknowledgement that silences a later red run, or one that is not remembered. Verify: `pytest tools/tests/test_pre_push_hook.py::ARedMainIsReadBeforeTheNextPushTests::test_an_acknowledged_scheduled_red_is_remembered_and_a_new_one_refuses`
  - AC3: Given a clone whose latest scheduled run concluded success, and separately a clone with no `gh` or no network, when a push goes through the hook, then the first proceeds with no acknowledgement and the second behaves exactly as the push-run read does offline today. Fails on: a green scheduled run refused, or an offline push newly refused. Verify: `pytest tools/tests/test_pre_push_hook.py::ARedMainIsReadBeforeTheNextPushTests::test_a_green_scheduled_run_proceeds_and_offline_is_unchanged`
  - AC4: Given `sdlc-studio/tsd.md`, when its quality-gate table and Pipeline Stages item for the weekly `corpus-verify` job are read, then a row names the pre-push red-main read as the reader of the scheduled run's conclusion. Fails on: the weekly job described with no reader named. Verify: `pytest tools/tests/test_pre_push_hook.py::ARedMainIsReadBeforeTheNextPushTests::test_the_tsd_names_the_reader_of_the_scheduled_run`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1519: The push gate's full-suite lane and gate.py --run-tests pass a run in which no test ran

- What changed: The push gate's full-suite lane and gate.py --run-tests pass a run in which no test ran (5 points).
- Criteria passed:
  - AC1: Given a fixture root whose only test module defines no test, when `gate.py --root <fixture> --boundary push --only full-suite` runs, then the full-suite lane fails saying no test ran and the gate exits non-zero; the same fixture with one passing test passes. Fails on: a PASS line printed over a suite that collected nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FullSuiteCountFloorTests::test_an_empty_suite_fails_the_full_suite_lane`
  - AC2: Given a fixture whose every test is skipped, when the same lane runs, then it fails saying every test was skipped; a fixture with one passing and one skipped test passes, and a secondary phase that collects nothing still passes while another phase ran at least one test. Fails on: an all-skipped suite reading as green, or exit 5 from a secondary phase refusing a suite that did run tests. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FullSuiteCountFloorTests::test_an_all_skipped_suite_fails_and_an_empty_secondary_phase_does_not`
  - AC3: Given a test module that defines no test, and one whose only tests are skipped, when `gate.py --run-tests` runs over each, then it exits non-zero naming the zero count; a module with one passing test exits 0. Fails on: `--run-tests` printing no tests ran and exiting 0. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FullSuiteCountFloorTests::test_run_tests_refuses_a_run_in_which_no_test_ran`
  - AC4: Given a clone with pytest installed, when `.githooks/commit-msg --list` is read against what the hook runs, then every lane it prints either runs on the pytest path or is marked as running only without pytest (`suite-collapse`, `skill-tests` and `tool-tests` today), and `sdlc-studio/tsd.md` states the count floor the gate now holds. Fails on: a lane listed without qualification that does not run on a prepared clone, or a TSD silent on the floor. Verify: `pytest tools/tests/test_commit_msg_hook.py::ACollapsedSuiteLeavesNoReusableGreenTests::test_the_lane_list_marks_lanes_that_run_only_without_pytest`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues:
  - BG1577 (Low): The TSD's full-suite row states BG1519's count floor but not that a commit whose selection holds only push-deferred tests is exempt.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1520: Verdicts recorded through lane accept name no seat, so the seat learning loop has never been fed

- What changed: Verdicts recorded through lane accept name no seat, so the seat learning loop has never been fed (5 points).
- Criteria passed:
  - AC1: Given a lane whose reviewer was briefed with a seat, when `sprint.py lane accept --reviewer` records the verdict with a value such as qa-seat-UNIT-r1, then the ledger's Reviewer cell is written in the holder and role form and `recorded_seat` in `critic.py` returns the briefed seat for that row. Fails on: a row recorded through lane accept for which `recorded_seat` returns nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_the_recorded_reviewer_cell_names_the_briefed_seat`
  - AC2: Given a lane whose brief named a seat, when `lane accept` is given a `--reviewer` value that carries no known seat, then it refuses, naming the known seats, and writes no ledger row; a value carrying the briefed seat is recorded. Fails on: an unattributable reviewer accepted in silence, or a well-formed one refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_a_reviewer_naming_no_known_seat_is_refused`
  - AC3: Given a closed run whose verdict rows all name no seat, when the retro's learnings review runs, then it reports the run's learnings as owed, giving the count of unattributed rows, and not as a clean result; a run with every row attributed and no learning owed still reads clean. Fails on: a wholly unattributed run listed as owing nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro_persona_learnings.py::RetroLearningsTests::test_a_wholly_unattributed_run_is_owed_not_clean`
  - AC4: Given `reference-sprint-toolchain.md`, when its lane accept row is read, then it documents the `--reviewer` value in the holder and role form the `critic.py record` row gives. Fails on: a lane accept row that still documents free text with no seat. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_the_runbook_row_documents_the_seat_form`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues:
  - BG1584 (Low): BG1507 and BG1520 left four checks with no test: --includes, includeIf identities, the self-check-author refusal and the retro's owed branches - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1521: The tag gate checks the known-issues page but never the release bar, so a tag passes with an open High finding

- What changed: The tag gate checks the known-issues page but never the release bar, so a tag passes with an open High finding (3 points).
- Criteria passed:
  - AC1: Given a repository where one commit's bug corpus holds an Open Critical bug and the working tree no longer does, when `tools/known_issues.py bar --at <that commit>` runs, then it reports the release bar is not met and exits 1; `bar --at` a commit with no barred finding open exits 0. Fails on: `bar` rejecting `--at`, or judging the working tree in place of the commit. Verify: `pytest tools/tests/test_known_issues.py::ReleaseBarTests::test_bar_at_judges_the_corpus_at_the_commit`
  - AC2: Given a tag on a commit that holds an Open High bug and a known-issues page agreeing with its corpus, when the tag is pushed through `.githooks/pre-push`, then the push is refused, naming the release bar and the tagged commit; a tag on a commit with no barred finding open passes the tag loop. Fails on: a tag that passes with a Critical or High finding open at its commit. Verify: `pytest tools/tests/test_pre_push_hook.py::TheTagPathReadsTheReleaseBarTests::test_a_tag_with_an_open_high_finding_is_refused`
  - AC3: Given a tagged commit at which the bar cannot run (an exit status other than 0 or 1), when the tag is pushed, then the hook refuses saying the release bar could not run on that commit, in wording distinct from the bar-not-met refusal. Fails on: a could-not-run reported as an open finding, or let through. Verify: `pytest tools/tests/test_pre_push_hook.py::TheTagPathReadsTheReleaseBarTests::test_a_bar_that_could_not_run_is_not_reported_as_a_refusal`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1522: The commit gate reuses a selected green suite verdict for a different selection, skipping the second commit's tests

- What changed: The commit gate reuses a selected green suite verdict for a different selection, skipping the second commit's tests (3 points).
- Criteria passed:
  - AC1: Given a throwaway repository with edits to a.py and b.py, a selected green verdict recorded after a.py alone was staged and committed, when b.py is staged and `gate.py --suite-decision --staged` runs, then it decides to run and selects `test_b.py`. Fails on: a skip with suite-mode reuse because the tracked surface is unchanged. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::SuiteVerdictReuseTests::test_a_selected_green_is_not_reused_for_a_different_selection`
  - AC2: Given a selected green verdict whose recorded selectors include the current selection and an unchanged surface, when `--suite-decision` runs off a boundary, then it reuses the verdict, and a full-mode green keeps its present reuse. Fails on: a fix that ends reuse altogether, so every commit pays the suite again. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::SuiteVerdictReuseTests::test_a_selected_green_is_reused_for_a_subset_of_its_selectors`
  - AC3: Given a selected green verdict that records no selectors, as every record written before this fix does, when `--suite-decision` runs with a non-empty selection, then it decides to run. Fails on: an old record with no selectors read as covering any selection. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::SuiteVerdictReuseTests::test_a_selected_green_with_no_recorded_selectors_is_never_reused`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1523: The second review seat shipped in 6.4 on the single-sequence round ledger that earlier decisions call unsafe for it

- What changed: The second review seat shipped in 6.4 on the single-sequence round ledger that earlier decisions call unsafe for it (3 points).
- Criteria passed:
  - AC2: Given the second-seat section of `reference-sprint.md`, when it is read, then it states the limitation: rounds are one sequence per unit, so at the default cap a second seat's REJECT after a first-seat APPROVE is carried and not repaired, until per-seat rounds (US1032, US1033) land. Fails on: a second-seat section silent on the round ledger. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::SecondSeatLedgerLimitTests::test_the_reference_states_the_single_sequence_limit`
  - AC3: Given a unit with `max_rounds` at its default of 2, when a first-seat APPROVE and then a second-seat REJECT are recorded with `critic.py record`, then the REJECT is round 2 and the unit reads as carried, exactly as the reference states. Fails on: shipped behaviour that differs from the stated interim behaviour. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::SecondSeatLedgerLimitTests::test_a_second_seat_reject_after_an_approve_is_carried`
  - AC4: Given a unit holding a REJECT then an APPROVE, when a second seat's verdict is recorded, then it is refused with a plain message naming the round cap and the single-sequence ledger as the cause; a second-seat verdict that fits within the cap is recorded. Fails on: the generic round refusal that gives an operator no sign the second seat is what hit the cap. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::SecondSeatLedgerLimitTests::test_a_second_seat_verdict_past_the_cap_is_refused_in_plain_words`
- Criteria not ticked: AC1.
- Independent review: qa-seat-BG1523-r1 (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### BG1524: The evidence pack accepts an edited report as signed because it never checks the fingerprint or the run record

- What changed: The evidence pack accepts an edited report as signed because it never checks the fingerprint or the run record (5 points).
- Criteria passed:
  - AC1: Given a fixture clone whose signed report has a figure changed after signing, when `release_cut.py evidence-pack` is run over that report, then it refuses, naming the report as no longer re-deriving its signed fingerprint, and writes no pack. Fails on: a pack written from a report edited after its signature. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SignedReportIsVerifiedTests::test_a_report_edited_after_signing_refuses_the_pack`
  - AC2: Given a signed report whose `signature.principal` was edited while the committed run record under `sdlc-studio/reports/runs` still holds the original, when the pack is built, then it refuses, naming the report and the disagreement on principal. Fails on: the edited principal printed as the accountable person. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SignedReportIsVerifiedTests::test_an_edited_principal_refuses_the_pack`
  - AC3: Given a report whose JSON carries a non-empty `signature.signed_at` while its run record holds no signature, when the pack is built, then it refuses, naming the report as unsigned in the run record. Fails on: `signed_at` alone accepted as proof of a signature. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SignedReportIsVerifiedTests::test_a_report_with_no_signature_in_the_run_record_refuses_the_pack`
  - AC4: Given an untouched signed report whose run record agrees with it, when the pack is built, then it is written, exits 0, and each accountable line names the run record's principal with the verified fingerprint beside it. Fails on: a valid report refused, or an accountable line with no fingerprint to compare. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_accountable.py::AccountableTests::test_the_accountable_line_carries_the_verified_fingerprint`
- Independent review: qa-seat-BG1524-r1 (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1290: A new run can be planned and opened while a closed run awaits signature, and status names each one waiting

- What changed: A new run can be planned and opened while a closed run awaits signature, and status names each one waiting (5 points).
- Criteria passed:
  - AC1: A fresh checkout can plan and open a run over one awaiting signature Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_plan_opens_a_run_over_an_unsigned_committed_run`
  - AC2: The checkout that closed the run can open the next Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_the_closing_checkout_opens_the_next_run_and_an_unclosed_run_still_refuses`
  - AC3: A waiting run is still signed while a later run is open Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_sign_seals_a_waiting_run_without_disturbing_the_open_one`
  - AC4: Status names every run awaiting signature Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_awaiting_signature_status.py::AwaitingSignatureStatusTests::test_status_names_every_run_awaiting_signature`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues:
  - BG1583 (Low): sprint sign names the wrong page when the later run has also closed, and three of US1290's guards have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1291: Sprint sign under delegation requires an accepted authorising decision id and records it in the signature block

- What changed: Sprint sign under delegation requires an accepted authorising decision id and records it in the signature block (3 points).
- Criteria passed:
  - AC1: A delegated signature with no accepted decision is refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_principal.py::DelegatedSignatureTests::test_a_delegated_signature_without_an_accepted_decision_is_refused`
  - AC2: The signature block records the delegation and its decision Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_principal.py::DelegatedSignatureTests::test_a_delegated_signature_records_its_decision_in_the_signature_block`
  - AC3: A signature the operator enters needs no decision Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_principal.py::DelegatedSignatureTests::test_an_undelegated_signature_seals_without_a_decision`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1292: The report page and the evidence pack state that a delegated signature was delegated and name its decision

- What changed: The report page and the evidence pack state that a delegated signature was delegated and name its decision (3 points).
- Criteria passed:
  - AC1: The report page names the decision behind a delegated signature Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::DelegatedSignatureTests::test_the_report_page_names_the_decision_behind_a_delegated_signature`
  - AC2: The evidence pack discloses a delegated signature on each change it accounts for Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::BuildPackTests::test_a_delegated_signature_is_disclosed_with_its_decision`
  - AC3: A report signed by the operator carries no delegation line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::DelegatedSignatureTests::test_an_undelegated_signature_carries_no_delegation_line`
- Independent review: qa-seat-US1292-r1 (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1293: The TRD records the deferred signature ruling as an ADR, the sprint pages describe it and RFC0060 D6 is closed

- What changed: The TRD records the deferred signature ruling as an ADR, the sprint pages describe it and RFC0060 D6 is closed (2 points).
- Criteria passed:
  - AC1: The TRD records the deferred signature ruling as an ADR Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSignatureRulingTests::test_the_trd_records_the_deferred_signature_ruling_as_an_adr`
  - AC2: The sprint pages name the delegation option that sign accepts Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSignatureRulingTests::test_the_sprint_pages_name_the_delegation_option_sign_accepts`
  - AC3: RFC0060's open decision D6 is closed with a pointer to RFC0065 Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSignatureRulingTests::test_rfc0060_d6_is_closed_with_a_pointer_to_rfc0065`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1313: This repository's config declares the D0520 component map, and a test pins each gate script to high

- What changed: This repository's config declares the D0520 component map, and a test pins each gate script to high (2 points).
- Criteria passed:
  - AC1: The gate scripts are high, the other scripts elevated, the rest standard Verify: `pytest tools/tests/test_repo_risk_map.py::RepoRiskMapTests::test_the_gate_scripts_are_high_and_the_other_scripts_elevated`
  - AC2: A bug that changes a gate reads as high in review Verify: `pytest tools/tests/test_repo_risk_map.py::RepoRiskMapTests::test_a_bug_touching_a_gate_reads_high`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1314: Reconcile reports a story whose stamped risk class is below the class its Affects now get from the map, and apply raises it

- What changed: Reconcile reports a story whose stamped risk class is below the class its Affects now get from the map, and apply raises it (3 points).
- Criteria passed:
  - AC1: Reconcile reports a stamped class below what the map now gives Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_risk_class.py::RiskClassDriftTests::test_a_stamp_below_the_map_is_reported`
  - AC2: Apply raises the stamp and never lowers one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_risk_class.py::RiskClassDriftTests::test_apply_raises_open_stamps_and_never_lowers_one`
  - AC3: The drift kind is documented Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile_risk_class.py::RiskClassDriftTests::test_the_reference_names_the_risk_class_kind`
- Independent review: qa-seat-US1314-r1 (qa) APPROVE (2026-11-17).
- Known issues:
  - BG1571 (Low): US1314's tests never pin a raise to a middle class, a story with several Affects files, the open-status scope, or the silent skip of a stamp apply cannot rewrite.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0528, on 2026-11-18 over fingerprint a9daaca50ef063ce.
- Report: RPT0035.

### US1315: The GitHub About description, topics and package.json description name SDLC Studio a harness-agnostic Agent Skill, not a Claude Code skill

- What changed: The GitHub About description, topics and package.json description name SDLC Studio a harness-agnostic Agent Skill, not a Claude Code skill (1 point).
- Criteria passed:
  - AC1: package.json describes a harness-agnostic Agent Skill Verify: `pytest tools/tests/test_package_metadata.py::PackageMetadataTests::test_the_description_and_keywords_are_harness_agnostic`
  - AC2: CR0742 records the exact About text and topics for the owner Verify: `pytest tools/tests/test_package_metadata.py::PackageMetadataTests::test_cr0742_records_the_about_text_and_whether_it_was_applied`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1316: docs/harnesses.md gives a capability matrix for the six harnesses, every cell verified against the installers and scripts or marked untested, with a fallback for every harness-specific feature

- What changed: docs/harnesses.md gives a capability matrix for the six harnesses, every cell verified against the installers and scripts or marked untested, with a fallback for every harness-specific feature (5 points).
- Criteria passed:
  - AC1: The matrix covers six harnesses and seven capabilities Verify: `pytest tools/tests/test_harness_matrix_doc.py::HarnessMatrixDocTests::test_the_matrix_has_six_harnesses_and_seven_capabilities`
  - AC2: Every install path matches the installer Verify: `pytest tools/tests/test_harness_matrix_doc.py::HarnessMatrixDocTests::test_install_paths_match_the_installer`
  - AC3: Every cell is verified or marked untested Verify: `pytest tools/tests/test_harness_matrix_doc.py::HarnessMatrixDocTests::test_every_cell_is_verified_or_marked_untested`
  - AC4: Every harness-specific feature states its fallback Verify: `pytest tools/tests/test_harness_matrix_doc.py::HarnessMatrixDocTests::test_every_harness_specific_feature_names_a_fallback`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1317: docs/enterprise.md answers an enterprise reviewer: harness and models, data, adopting without forking, fitting existing controls, cost, and verification for less experienced engineers, each claim checked against the code

- What changed: docs/enterprise.md answers an enterprise reviewer: harness and models, data, adopting without forking, fitting existing controls, cost, and verification for less experienced engineers, each claim checked against the code (5 points).
- Criteria passed:
  - AC1: The page answers the six questions an enterprise reviewer asks Verify: `pytest tools/tests/test_enterprise_doc.py::EnterpriseDocTests::test_the_page_has_the_six_sections_and_links_the_leaders_page`
  - AC2: The data section names every network call the shipped code makes Verify: `pytest tools/tests/test_enterprise_doc.py::EnterpriseDocTests::test_every_network_call_is_named_in_the_data_section`
  - AC3: The controls map names evidence and claims no certification Verify: `pytest tools/tests/test_enterprise_doc.py::EnterpriseDocTests::test_the_controls_map_names_evidence_and_claims_no_certification`
  - AC4: The cost section's commands exist and its figures come from signed reports Verify: `pytest tools/tests/test_enterprise_doc.py::EnterpriseDocTests::test_cost_commands_exist_and_figures_cite_signed_reports`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues:
  - BG1592 (Low): US1317's enterprise-page tests cannot tell a forecast figure from an actual, miss four network-call shapes, plant no failure for the http address check, and pin no link or key outside the controls section - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1318: The README first screen leads with harness-agnostic and human in the lead, names the six harnesses in one alphabetical table, links the harness and enterprise pages, and moves the sponsorship line to Acknowledgements, no longer than today

- What changed: The README first screen leads with harness-agnostic and human in the lead, names the six harnesses in one alphabetical table, links the harness and enterprise pages, and moves the sponsorship line to Acknowledgements, no longer than today (3 points).
- Criteria passed:
  - AC1: The first screen names the six harnesses and links the two new pages Verify: `pytest tools/tests/test_readme_front_door.py::ReadmeFrontDoorTests::test_the_first_screen_names_six_harnesses_and_links_the_two_pages`
  - AC2: One alphabetical harness table gives install, invocation and a verification command Verify: `pytest tools/tests/test_readme_front_door.py::ReadmeFrontDoorTests::test_the_harness_table_is_alphabetical_with_a_verification_command`
  - AC3: Acknowledgements carries the sponsorship and says Anthropic products are not required Verify: `pytest tools/tests/test_readme_front_door.py::ReadmeFrontDoorTests::test_acknowledgements_carries_the_sponsorship_and_no_anthropic_requirement`
  - AC4: The README is no longer than before Verify: `pytest tools/tests/test_readme_front_door.py::ReadmeFrontDoorTests::test_the_readme_is_no_longer_than_before_cr0742`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1319: The SKILL.md description and compatibility line and llms.txt are harness-neutral, and --agentic states its fallback outside Claude Code

- What changed: The SKILL.md description and compatibility line and llms.txt are harness-neutral, and --agentic states its fallback outside Claude Code (3 points).
- Criteria passed:
  - AC1: SKILL.md's description and compatibility line require no single harness Verify: `pytest tools/tests/test_skill_metadata_neutral.py::SkillMetadataNeutralTests::test_skill_md_requires_no_single_harness`
  - AC2: llms.txt names the six harnesses and links the two new pages Verify: `pytest tools/tests/test_skill_metadata_neutral.py::SkillMetadataNeutralTests::test_llms_txt_names_six_harnesses_and_links_the_new_pages`
  - AC3: epic help states the --agentic fallback Verify: `pytest tools/tests/test_skill_metadata_neutral.py::SkillMetadataNeutralTests::test_epic_help_states_the_agentic_fallback`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1320: A sweep of the public docs leaves no generic Claude Code or Anthropic requirement, INSTALL.md links the harness page, and a guard keeps the public docs that way

- What changed: A sweep of the public docs leaves no generic Claude Code or Anthropic requirement, INSTALL.md links the harness page, and a guard keeps the public docs that way (3 points).
- Criteria passed:
  - AC1: No public document says Claude Code or Anthropic is required Verify: `pytest tools/tests/test_harness_neutral_docs.py::HarnessNeutralDocsTests::test_no_public_document_says_claude_code_or_anthropic_is_required`
  - AC2: INSTALL.md installs a skill, not a Claude Code skill, and links the harness page Verify: `pytest tools/tests/test_harness_neutral_docs.py::HarnessNeutralDocsTests::test_install_md_is_neutral_and_links_the_harness_page`
  - AC3: The why page states the agentic fallback Verify: `pytest tools/tests/test_harness_neutral_docs.py::HarnessNeutralDocsTests::test_the_why_page_states_the_agentic_fallback`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### US1321: The evidence page shows the model each signed run used, regenerated through RPT0035

- What changed: The evidence page shows the model each signed run used, regenerated through RPT0035 (3 points).
- Criteria passed:
  - AC1: Each evidence row names the model its report priced Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py::EvidencePageTests::test_each_row_names_the_model_its_report_priced`
  - AC2: The committed page is regenerated through RPT0035 Verify: `pytest tools/tests/test_evidence_page_committed.py`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-18).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0535, on 2026-11-18 over fingerprint 6a1aad45b3ecb41d.
- Report: RPT0036.

### BG1605: A run driven from a session started in another repository records no token stamp, so its report states no cost at all

- What changed: A run driven from a session started in another repository records no token stamp, so its report states no cost at all (2 points).
- Criteria passed:
  - AC1: Plan warns when no token stamp can be taken Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::CrossRepoMeterTests::test_plan_warns_when_no_token_stamp_can_be_taken`
  - AC2: A run in another repository is priced from the named store Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::CrossRepoMeterTests::test_a_cross_repository_run_is_priced_from_the_named_store`
- Independent review: agent-a8c7f01e013300e92 (qa) APPROVE (2026-11-19); agent-a1170afcf1edb3efe (engineering) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### BG1607: sprint sign rewrites RETRO0001's accuracy block and velocity row when the run state names no scaffolded retro, ignoring --retro

- What changed: sprint sign rewrites RETRO0001's accuracy block and velocity row when the run state names no scaffolded retro, ignoring --retro (2 points).
- Criteria passed:
  - AC1: Sign writes the named retro and leaves RETRO0001 alone Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_retro.py::SignRetroTests::test_sign_writes_the_named_retro_and_leaves_retro0001`
  - AC2: Sign falls back to the close's retro, and writes none when no retro is known Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_retro.py::SignRetroTests::test_sign_uses_the_close_retro_and_writes_none_when_unknown`
- Independent review: agent-a8c7f01e013300e92 (qa) APPROVE (2026-11-19); agent-a1170afcf1edb3efe (engineering) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1192: Lane land takes several worktrees and lands them as one commit with a Refs trailer for each unit

- What changed: Lane land takes several worktrees and lands them as one commit with a Refs trailer for each unit (5 points).
- Criteria passed:
  - AC1: Two staged worktrees land as one commit with a Refs trailer for each unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandSeveralWorktreesTests::test_two_worktrees_land_as_one_commit_with_a_refs_trailer_each`
  - AC2: Each unit keeps its own hand-in, self-check, brief and price Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandSeveralWorktreesTests::test_each_unit_keeps_its_own_hand_in_and_price`
  - AC3: A conflict or a refused commit lands nothing and names what to resume Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandSeveralWorktreesTests::test_a_conflict_or_a_refused_commit_lands_nothing`
- Independent review: agent-a1170afcf1edb3efe (engineering) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1193: Lane land resumes a landing whose commit was refused without repeating the steps already done

- What changed: Lane land resumes a landing whose commit was refused without repeating the steps already done (3 points).
- Criteria passed:
  - AC1: A refused commit is resumed with one commit and the hand-in kept Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_resume.py::LaneLandResumeTests::test_a_refused_commit_resumes_with_one_commit_and_the_kept_hand_in`
  - AC2: A landing stopped after the fast-forward is resumed without its worktree Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_resume.py::LaneLandResumeTests::test_a_landing_stopped_after_the_fast_forward_resumes_without_its_worktree`
  - AC3: A resume with nothing to resume is refused and changes nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_resume.py::LaneLandResumeTests::test_a_resume_with_no_stopped_landing_is_refused`
  - AC4: Every landing leaves a land record of the steps it completed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_resume.py::LaneLandResumeTests::test_each_landing_records_the_steps_it_completed`
- Independent review: agent-af8839eba0697d3b1 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1195: A refused landing or a REJECT yields a repair brief carrying the refusal and the findings verbatim

- What changed: A refused landing or a REJECT yields a repair brief carrying the refusal and the findings verbatim (3 points).
- Criteria passed:
  - AC1: A refused landing's repair brief carries the refusal output verbatim Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py::LaneBriefRepairScopeTests::test_a_refused_landing_yields_a_repair_brief_with_the_refusal_verbatim`
  - AC2: A REJECT's repair brief carries the reviewer's findings verbatim Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py::LaneBriefRepairScopeTests::test_a_reject_yields_a_repair_brief_with_the_findings_verbatim`
  - AC3: A unit with no refusal and no REJECT gets no repair brief Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py::LaneBriefRepairScopeTests::test_a_unit_with_nothing_to_repair_is_refused_a_repair_brief`
  - AC4: The runbook routes every repair to a fresh agent holding the repair brief Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py::LaneBriefRepairScopeTests::test_the_runbook_routes_a_repair_to_a_fresh_agent`
- Independent review: agent-a8c7f01e013300e92 (qa) APPROVE (2026-11-19); agent-a1170afcf1edb3efe (engineering) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1196: Sprint drive walks one unit's lane from build to paperwork and stops with a decision record at any refusal

- What changed: Sprint drive walks one unit's lane from build to paperwork and stops with a decision record at any refusal (5 points).
- Criteria passed:
  - AC1: Drive walks one unit from build to paperwork Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_a_clean_unit_is_driven_from_build_to_paperwork`
  - AC2: A step that exits non-zero stops the walk with a one-screen decision record Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_a_refused_step_stops_the_walk_with_a_decision_record`
  - AC3: A REJECT stops the walk and names the repair Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_a_reject_stops_the_walk_and_names_the_repair_brief`
  - AC4: The help and the reference name drive and each of its stops Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_the_help_and_reference_name_each_stop`
- Independent review: agent-acb8bbef9e5854b71 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1197: Sprint drive runs a wave's independent units in parallel and stops at a warning, a conflict or the wave end

- What changed: Sprint drive runs a wave's independent units in parallel and stops at a warning, a conflict or the wave end (3 points).
- Criteria passed:
  - AC1: Independent units build in parallel and a unit sharing a file waits Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_disjoint_units_build_together_and_a_shared_file_waits`
  - AC2: A warning from a step that exited 0 stops that unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_a_warning_on_a_green_step_stops_the_unit`
  - AC3: A rebase conflict stops the wave and leaves the first landing standing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_a_rebase_conflict_stops_the_wave_and_keeps_the_first_landing`
  - AC4: Drive stops at the wave end, and the doctrine says when the model is woken Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py::SprintDriveWaveTests::test_the_wave_end_stops_drive_and_the_doctrine_names_the_stops`
- Independent review: agent-acb8bbef9e5854b71 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1198: Sprint drive step performs the whole chain after a hand-back in one command and prints the next prompt path

- What changed: Sprint drive step performs the whole chain after a hand-back in one command and prints the next prompt path (5 points).
- Criteria passed:
  - AC1: One command handles a builder's hand-back and prints the reviewer's prompt path Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_builders_hand_back_is_landed_briefed_and_the_review_prompt_named`
  - AC2: One command handles a reviewer's hand-back and names what is next Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_reviewers_hand_back_is_accepted_and_the_next_prompt_named`
  - AC3: A refusal inside the chain stops it and prints no prompt path Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_refused_step_prints_a_decision_record_and_no_prompt_path`
  - AC4: One command handles a reviewer's REJECT and names the repair builder's prompt Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_reject_hand_back_briefs_the_repair_and_names_its_prompt`
  - AC5: One command handles a repair's hand-back and names the round-two reviewer's prompt Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_repair_hand_back_is_landed_and_the_round_two_prompt_named`
  - AC6: A REJECT at the review round cap stops and prints no prompt path Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::SprintDriveStepTests::test_a_reject_at_the_round_cap_stops_with_a_decision_record`
- Independent review: agent-acb8bbef9e5854b71 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1200: A mutation runner applies a list of file edits in a scratch copy and prints one verdict line for each

- What changed: A mutation runner applies a list of file edits in a scratch copy and prints one verdict line for each (3 points).
- Criteria passed:
  - AC1: Each listed edit gets one verdict line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_each_edit_gets_one_line_with_its_verdict_and_the_tests_last_line`
  - AC2: The edits run in a scratch copy and the working tree is never touched Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_the_working_tree_is_byte_identical_after_a_run_and_an_interrupt`
  - AC3: An edit that cannot be applied is reported, never counted as killed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_an_edit_that_does_not_apply_is_reported_and_not_counted`
- Independent review: agent-af8839eba0697d3b1 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1201: Self-check record takes the runner's report and mutant list, and the author brief names the runner command

- What changed: Self-check record takes the runner's report and mutant list, and the author brief names the runner command (5 points).
- Criteria passed:
  - AC1: The record takes the runner's report and keeps the mutant list Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_record.py::SelfCheckRecordTests::test_the_runners_report_is_recorded_with_its_full_mutant_list`
  - AC2: A survivor with no answer is refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_record.py::SelfCheckRecordTests::test_a_report_with_an_unanswered_survivor_is_refused`
  - AC3: The author's brief prints the runner command for the unit's Verify selectors Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_record.py::SelfCheckRecordTests::test_the_author_brief_names_the_runner_command_for_the_units_selectors`
  - AC4: Lane land records the self-check through the runner's report Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_record.py::SelfCheckRecordTests::test_lane_land_records_through_the_runners_report`
- Independent review: agent-a7f30bfa01097c233 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1202: The critic brief prints the author's recorded mutants and their replay, labelled as the author's

- What changed: The critic brief prints the author's recorded mutants and their replay, labelled as the author's (2 points).
- Criteria passed:
  - AC1: The brief prints the author's mutants and their replay, labelled as the author's Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefAuthorMutantsTests::test_the_brief_lists_the_authors_mutants_with_their_replay`
  - AC2: A replay that disagrees with the record is marked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefAuthorMutantsTests::test_a_replay_that_disagrees_with_the_record_is_marked`
  - AC3: The author's replayed mutants are not the reviewer's own pass Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefAuthorMutantsTests::test_the_replay_is_never_counted_as_the_reviewers_own_pass`
- Independent review: agent-a570a997d417f8da2 (engineering) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1236: The trunk guidance tells the agent to wait on its CI run with one blocking watch and to read a red main first

- What changed: The trunk guidance tells the agent to wait on its CI run with one blocking watch and to read a red main first (2 points).
- Criteria passed:
  - AC1: The trunk guidance waits on the push's CI run with one blocking command Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_trunk_ci_wait_guidance.py::TrunkCiWaitGuidanceTests::test_the_trunk_section_waits_with_one_blocking_watch_under_a_timeout`
  - AC2: A red main is read before the next push Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_trunk_ci_wait_guidance.py::TrunkCiWaitGuidanceTests::test_a_red_main_is_read_before_the_next_push`
  - AC3: The agent instructions template carries the rule within its budget Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_trunk_ci_wait_guidance.py::TrunkCiWaitGuidanceTests::test_the_agent_instructions_template_carries_the_wait_rule`
- Independent review: agent-a2694268f4b83f790 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1237: A project sets the CI wait timeout and the rerun limit in config, with the defaults documented

- What changed: A project sets the CI wait timeout and the rerun limit in config, with the defaults documented (2 points).
- Criteria passed:
  - AC1: The defaults carry a wait timeout and a rerun limit of one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_wait_config.py::CiWaitConfigTests::test_the_defaults_and_a_project_override_are_read`
  - AC2: The config reference documents both keys with the defaults the file holds Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_wait_config.py::CiWaitConfigTests::test_the_reference_states_the_defaults_the_file_holds`
- Independent review: agent-a2694268f4b83f790 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### US1238: A red CI run is recorded against its filed flaky bug and rerun once, or filed as a regression holding pushes

- What changed: A red CI run is recorded against its filed flaky bug and rerun once, or filed as a regression holding pushes (5 points).
- Criteria passed:
  - AC1: A red run on a filed flaky test is recorded against its bug and rerun once Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_red_run_policy.py::CiRedRunPolicyTests::test_a_filed_flake_is_recorded_on_its_bug_and_rerun_once`
  - AC2: Without a token that can rerun, the agent stops and asks the operator Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_red_run_policy.py::CiRedRunPolicyTests::test_a_token_that_cannot_rerun_stops_and_asks_the_operator`
  - AC3: A red run matching no filed flake is a regression that holds pushes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_red_run_policy.py::CiRedRunPolicyTests::test_a_red_run_matching_no_filed_flake_is_a_regression`
  - AC4: The gate help and the test reference state the policy Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_red_run_policy.py::CiRedRunPolicyTests::test_the_help_and_the_reference_state_the_red_run_policy`
  - AC5: A configured rerun limit changes the red-run answer Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_red_run_policy.py::CiRedRunPolicyTests::test_a_configured_rerun_limit_of_zero_stops_at_the_first_red_run`
- Independent review: agent-a2694268f4b83f790 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0539, on 2026-11-19 over fingerprint 37a01f3d6c94675d.
- Report: RPT0037.

### BG1516: The TRD calls agentic waves the only harness-specific feature and never describes the headless lane runner

- What changed: The TRD calls agentic waves the only harness-specific feature and never describes the headless lane runner (3 points).
- Criteria passed:
  - AC1: Given `sdlc-studio/trd.md`, when its execution architecture section is read, then it has a subsection for the headless lane runner that says what `sprint.py lane run` starts and in which worktree, and names every harness `headless_command` in `lib/lanes.py` builds a command for, with the permission flags each is given. Fails on: a harness the code drives that the TRD does not name, or a TRD with no lane runner subsection. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdLaneRunnerTests::test_every_headless_harness_is_named_with_its_flags`
  - AC2: Given the Agentic execution subsection and open question 3 of the TRD, when they are read, then neither calls the Agent-tool wave fan-out the one or only harness-specific part of the skill, and open question 3 is closed or says which harnesses the lane runner already drives. Fails on: either passage still calling agentic waves the only part that is not harness-neutral. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdLaneRunnerTests::test_agentic_waves_are_not_called_the_only_harness_specific_part`
  - AC3: Given the Network paths table in section 5 and the Threat Model table in section 9, when they are read, then each has a row for the agent CLI the lane runner spawns (a networked process holding write tools), and each row names the control that bounds it. Fails on: either table without the row, or a row whose control cell is empty. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdLaneRunnerTests::test_the_spawned_agent_has_a_network_row_and_a_threat_row`
- Independent review: agent-afbbc1102d122b883 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1517: The TRD threat model omits Verify-line shell execution and wrongly says Verify tools are host-bounded

- What changed: The TRD threat model omits Verify-line shell execution and wrongly says Verify tools are host-bounded (2 points).
- Criteria passed:
  - AC1: Given the Network paths prose and the Network exfiltration row of `sdlc-studio/trd.md`, when they are read beside `_restricted_http_hosts` in `verify_ac.py`, then both say the `SDLC_VERIFY_HTTP_HOSTS` allow-list is unset by default, applies to the `http` verb only and bounds nothing until a project sets it. Fails on: a sentence still saying a project's Verify-line tools are bounded to the hosts the variable names. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdVerifierAuthorityTests::test_the_http_allow_list_is_described_as_unset_and_http_only`
  - AC2: Given the Threat Model table in section 9, when it is read, then it has a row for the verifier running artefact text through a shell, naming the `Provenance: external` stamp, `--no-shell` and `--allow-external` as the control and stating the limit: the stamp is self-declared and an absent stamp permits shell. Fails on: no row for Verify-line execution, or a row that names the control without its limit. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdVerifierAuthorityTests::test_the_threat_model_has_a_verify_line_execution_row`
- Independent review: agent-afbbc1102d122b883 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1525: PRD section 9 says every gate-bearing key defaults on with one exception, but several shipped gate keys default off

- What changed: PRD section 9 says every gate-bearing key defaults on with one exception, but several shipped gate keys default off (2 points).
- Criteria passed:
  - AC1: Given the Feature Flags introduction in section 9 of `sdlc-studio/prd.md` and `templates/config-defaults.yaml`, when the two are compared, then the introduction names every gate-bearing key the defaults file ships off or advisory (`review.line_coverage`, `review.author_self_check`, `require_ac_verification`, `constitution.enforce`, `two_backlog.enforce` and `quality.require_full_sections` today), each with its incremental-adoption reason, and no longer calls `two_backlog.enforce` the one exception. Fails on: a PRD that names fewer default-off gate keys than the defaults file holds. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdFlagDefaultsTests::test_section_9_names_every_gate_key_that_ships_off`
  - AC2: Given `reference-config.md`, when its statement of the gate-key default rule is read, then it carries the same correction and no single-exception sentence. Fails on: the reference still saying every gate-bearing key defaults on with one exception. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdFlagDefaultsTests::test_reference_config_does_not_claim_a_single_exception`
- Independent review: agent-a3c160ee55fb04e80 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1526: The PRD flags table gives wrong defaults for lessons.loop and schema_version

- What changed: The PRD flags table gives wrong defaults for lessons.loop and schema_version (1 point).
- Criteria passed:
  - AC1: Given the Feature Flags table of `sdlc-studio/prd.md` and `templates/config-defaults.yaml`, when the `lessons.loop` and `schema_version` rows are compared with the defaults file, then `lessons.loop` gives enforce, and `schema_version` gives the fallback default 2 and says `init` stamps 3 on a new project. Fails on: either row giving a default the defaults file does not hold. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdFlagDefaultsTests::test_the_lessons_loop_and_schema_version_rows_match_the_defaults_file`
- Independent review: agent-a3c160ee55fb04e80 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1527: The PRD section 3 status note still calls the shipped token forecast a falsified hypothesis

- What changed: The PRD section 3 status note still calls the shipped token forecast a falsified hypothesis (1 point).
- Criteria passed:
  - AC1: Given the Complete versus calibrated note in section 3 of `sdlc-studio/prd.md`, when it is read, then it keeps that distinction and describes the present state: the earlier token predictor was falsified and replaced, the points-based forecast cleared the pre-registered bar, and the section 10 reference stays. Fails on: the phrase falsified hypothesis describing the shipped forecast. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdRefreshTests::test_the_status_note_does_not_call_the_shipped_forecast_falsified`
- Independent review: agent-a3c160ee55fb04e80 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1528: The PRD Context section still calls the installed copy the back-port source and cites CLAUDE.md for it

- What changed: The PRD Context section still calls the installed copy the back-port source and cites CLAUDE.md for it (1 point).
- Criteria passed:
  - AC1: Given the Context paragraph of section 2 of `sdlc-studio/prd.md`, when it is read, then it says this repository is the source, that fixes land here and are mirrored to the installed copy by `tools/forward-port.sh`, and cites the Forward-porting section of `AGENTS.md`. Fails on: the phrase back-port source, or a PRD that does not name `forward-port.sh`. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdRefreshTests::test_the_context_names_forward_port_as_the_direction_of_flow`
- Independent review: agent-a306e1b6af879e204 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1529: The TRD promises sub-second reconcile and status, which this repository misses by more than tenfold

- What changed: The TRD promises sub-second reconcile and status, which this repository misses by more than tenfold (2 points).
- Criteria passed:
  - AC1: Given sections 8 and 10 of `sdlc-studio/trd.md`, when they are read, then neither states a sub-second target for reconcile or status; in its place they say how the census cost scales with artefact count, give the measured figures for this corpus with the date taken and the command that prints the live figure, and name the pre-commit `settle` cost. Fails on: a sub-second claim for reconcile or status with no measuring command beside it. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdPerformanceClaimTests::test_no_unmeasured_sub_second_target_for_reconcile_or_status`
  - AC2: Given the cost-model paragraph of section 10, when it is read, then the sentence that ended 'is never a gate: a script' and the one that began 'the meter reads the store of the harness' are two complete sentences. Fails on: the spliced fragment still present. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdPerformanceClaimTests::test_the_spliced_cost_model_sentence_is_repaired`
- Independent review: agent-afbbc1102d122b883 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1530: ADR-012 says persona learning approval, close listing and signature are unbuilt while they are Done and shipped

- What changed: ADR-012 says persona learning approval, close listing and signature are unbuilt while they are Done and shipped (2 points).
- Criteria passed:
  - AC1: Given ADR-012 in `sdlc-studio/trd.md`, when its Status line and Built so far paragraph are read, then they name approval (US1066), the close's listing (US1067) and the signed-close gate (US1068) as built, Not yet built holds only what is absent from the tree, and a revision row records the change. Fails on: a Status line ending not yet built, or the sentence saying no learning is live yet. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdAdr012Tests::test_adr_012_names_the_built_learning_stories_as_built`
  - AC2: Given an ADR text that calls a story open, when the ADR-012 check reads that story's Status line under `sdlc-studio/stories/`, then it fails for a story whose Status is Done and passes for one still open. Fails on: a check that stays green while the ADR calls a Done story open. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdAdr012Tests::test_a_done_story_called_open_fails_the_check`
- Independent review: agent-ad28e4612365f431e (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1531: The TRD lists critic brief, gate and review_prep as read-only helpers although each one writes

- What changed: The TRD lists critic brief, gate and review_prep as read-only helpers although each one writes (3 points).
- Criteria passed:
  - AC1: Given sections 2, 3, 5 and 9 of `sdlc-studio/trd.md`, when they are read, then `critic brief`, `gate` and `review_prep` are in no read-only list, each is described as writing only its named state with the files and whether each is tracked, section 2 does not call the script layer read-only, and the section 9 mitigation cites the corrected lists. Fails on: any of the three still listed as never mutating the workspace. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdReadOnlyHelperTests::test_the_writing_helpers_are_not_listed_as_read_only`
  - AC2: Given a snapshot of a fixture workspace, when `critic.py brief`, `gate.py` and `review_prep.py` are each run through their CLI, then each changes only the paths the TRD names for it (the verdict folder, `briefs.jsonl` and the brief note; state under `.local/`; `review-state.json`). Fails on: a write outside the named paths, or a named path the helper does not write. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::WritingHelperConfinementTests::test_each_writing_helper_writes_only_its_named_state`
  - AC3: Given the helpers the TRD still calls read-only, when the list is compared with the read-only assertions in `test_confinement.py`, then every one has an assertion there. Fails on: a helper claimed read-only that no confinement test runs. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdReadOnlyHelperTests::test_every_helper_called_read_only_has_a_confinement_assertion`
- Independent review: agent-ad28e4612365f431e (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1533: ADR-001 and ADR-005 cite validate.py instructions as enforcement, but it is advisory and nothing runs it

- What changed: ADR-001 and ADR-005 cite validate.py instructions as enforcement, but it is advisory and nothing runs it (2 points).
- Criteria passed:
  - AC1: Given ADR-001 and ADR-005 in `sdlc-studio/trd.md`, when they are read, then ADR-005 says `validate.py instructions` reports the AGENTS.md hygiene as warnings at init and upgrade and is not a gate, and ADR-001 no longer says it keeps the loading guide and type tables in sync, naming the check that does or stating that none does. Fails on: the word enforces used for a check that exits 0 on its own warnings. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdInstructionsCheckTests::test_the_adrs_do_not_call_the_advisory_check_enforcement`
  - AC2: Given this repository, when `validate.py instructions` runs from its root, then it reports no warning, with the doctrine pointer and the integration rule present in `AGENTS.md`. Fails on: `no-doctrine-pointer` or `no-integration-rule` still reported. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdInstructionsCheckTests::test_the_instructions_check_reports_no_warning_here`
  - AC3: Given `AGENTS.md` after the two additions, when its length is measured, then it stays within the 7,000 character cap the page states for itself. Fails on: the warnings cleared by growing the page past its cap. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdInstructionsCheckTests::test_agents_md_stays_within_its_character_cap`
- Independent review: agent-ad28e4612365f431e (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1543: install.sh reads a failed fetch of the sha256 sidecar as no digest published and installs unverified

- What changed: install.sh reads a failed fetch of the sha256 sidecar as no digest published and installs unverified (3 points).
- Criteria passed:
  - AC1: Given a local server answering 200 for the release asset and 503 for the same address with .sha256 appended, when install.sh runs with neither `SDLC_STUDIO_SHA256` nor `SDLC_STUDIO_REQUIRE_CHECKSUM` set, then it refuses, saying the digest could not be fetched and naming the fault, installs nothing and exits non-zero. Fails on: the 'no sha256 published' warning followed by an unverified install. Verify: `pytest tools/tests/test_install_sidecar_fault.py::InstallSidecarFaultTests::test_a_faulted_sidecar_beside_a_good_asset_refuses_the_install`
  - AC2: Given the sidecar answering 404 on the source archive fallback, when install.sh runs, then it warns that no digest is published and proceeds; and given a correct sidecar beside the release asset, the install verifies and completes. Fails on: a refusal of a true absence on the fallback, or the absence warning printed for anything but a 404. Verify: `pytest tools/tests/test_install_sidecar_fault.py::InstallSidecarFaultTests::test_a_true_absence_still_warns_and_a_good_sidecar_verifies`
  - AC3: Given install.ps1 and docs/INSTALL.md, when their handling of the digest is read, then install.ps1 tells a failed fetch of the sidecar from a 404 and refuses on the former, and the install page states that a digest which cannot be fetched refuses the install. Fails on: the PowerShell installer reading a transport fault as an absence, or the page claiming verification the default path can skip. Verify: `pytest tools/tests/test_install_sidecar_fault.py::InstallSidecarFaultTests::test_install_ps1_and_the_install_page_tell_a_fault_from_an_absence`
- Independent review: agent-a266764b35f493a4b (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1546: install.sh prints the installed banner and exits 0 when every target was skipped or refused

- What changed: install.sh prints the installed banner and exits 0 when every target was skipped or refused (3 points).
- Criteria passed:
  - AC1: Given a scratch HOME whose .claude/skills/sdlc-studio holds only notes.txt, when install.sh runs with `--from` this repository's skill folder, `--no-sweep` and `--target claude`, then no installed banner is printed, the closing line says nothing was installed and why, the exit status is non-zero and notes.txt is untouched. Fails on: 'SDLC Studio installed for: claude' and exit 0 over a skipped foreign folder. Verify: `pytest tools/tests/test_install_atomic.py::NothingInstalledOutcome::test_a_skipped_foreign_folder_ends_with_no_banner_and_a_failing_exit`
  - AC2: Given an existing copy whose version.yaml is stamped 99.0.0, when the same install runs, then the downgrade is refused, no installed banner is printed, the closing line names the refusal, the exit status is non-zero and version.yaml still reads 99.0.0. Fails on: the banner and exit 0 after a refused downgrade. Verify: `pytest tools/tests/test_install_atomic.py::NothingInstalledOutcome::test_a_refused_downgrade_ends_with_no_banner_and_a_failing_exit`
  - AC3: Given two targets of which one is written and one is skipped, when install.sh finishes, then it exits 0, the banner and next steps name only the target written, the skipped target is named with its reason, and the list handed to the sweep holds only the written one. Fails on: a skipped target named as installed or trusted by the sweep. Verify: `pytest tools/tests/test_install_atomic.py::NothingInstalledOutcome::test_a_partly_skipped_run_names_only_what_it_wrote`
  - AC4: Given an empty scratch HOME, when the same install runs, then the banner names the target and the exit status is 0. Fails on: a clean install reported as nothing installed. Verify: `pytest tools/tests/test_install_atomic.py::NothingInstalledOutcome::test_a_clean_install_still_prints_the_banner_and_exits_zero`
- Independent review: agent-a266764b35f493a4b (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1547: install.sh uninstall deletes any folder named sdlc-studio without the identity guard the install paths apply

- What changed: install.sh uninstall deletes any folder named sdlc-studio without the identity guard the install paths apply (2 points).
- Criteria passed:
  - AC1: Given a scratch HOME whose .claude/skills/sdlc-studio holds only notes.txt and no SKILL.md, when install.sh runs with `--uninstall --target claude`, then it warns that the folder is not an sdlc-studio copy, leaves the folder and notes.txt in place and its closing line says nothing was removed. Fails on: the folder deleted and reported as removed. Verify: `pytest tools/tests/test_install_uninstall_guard.py::UninstallGuardTests::test_a_foreign_folder_is_left_alone_and_said_so`
  - AC2: Given a real installed copy, and separately an empty folder of that name, when the same uninstall runs, then each is removed and reported as removed. Fails on: the guard refusing the installer's own copy or an empty folder. Verify: `pytest tools/tests/test_install_uninstall_guard.py::UninstallGuardTests::test_a_real_copy_and_an_empty_folder_are_removed`
  - AC3: Given the target path is a symbolic link to a skill copy elsewhere, when the uninstall runs, then the link is removed and the directory it pointed at is intact. Fails on: the uninstall following the link and deleting its target. Verify: `pytest tools/tests/test_install_uninstall_guard.py::UninstallGuardTests::test_a_symbolic_link_is_removed_and_its_target_kept`
  - AC4: Given docs/INSTALL.md, when its uninstall section is read, then it states that uninstall removes only a folder that is an sdlc-studio copy or is empty. Fails on: the page silent on the guard. Verify: `pytest tools/tests/test_install_uninstall_guard.py::UninstallGuardTests::test_the_install_page_states_the_uninstall_guard`
- Independent review: agent-a266764b35f493a4b (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### US1296: Both installers refuse on a machine that cannot import PyYAML, naming it and how to install it

- What changed: Both installers refuse on a machine that cannot import PyYAML, naming it and how to install it (3 points).
- Criteria passed:
  - AC1: install.sh refuses where PyYAML cannot be imported Verify: `pytest tools/tests/test_install_requires_pyyaml.py::InstallRequiresPyYamlTests::test_install_sh_refuses_when_pyyaml_cannot_be_imported`
  - AC2: install.sh still installs where PyYAML imports Verify: `pytest tools/tests/test_install_requires_pyyaml.py::InstallRequiresPyYamlTests::test_install_sh_installs_when_pyyaml_imports`
  - AC3: install.ps1 makes the same refusal before its first copy Verify: `pytest tools/tests/test_install_requires_pyyaml.py::InstallRequiresPyYamlTests::test_install_ps1_checks_pyyaml_before_its_first_copy`
  - AC4: The install page names PyYAML as required Verify: `pytest tools/tests/test_install_requires_pyyaml.py::InstallRequiresPyYamlTests::test_the_install_page_names_pyyaml_as_required`
- Independent review: agent-ae374964f51c47a1f (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### US1297: The config reader refuses without PyYAML, so no command reads a present config as the shipped defaults

- What changed: The config reader refuses without PyYAML, so no command reads a present config as the shipped defaults (5 points).
- Criteria passed:
  - AC1: The library reader refuses a present config when PyYAML is absent Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RequiredPyYamlTests::test_a_present_config_is_refused_not_defaulted_without_pyyaml`
  - AC2: config.py prints no defaults for a config it cannot read Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::RequiredPyYamlTests::test_config_refuses_without_pyyaml_and_prints_no_defaults`
  - AC3: A shipped command exits non-zero with one refusal line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RequiredPyYamlTests::test_a_shipped_command_exits_non_zero_with_one_refusal_line`
  - AC4: A config is still honoured where PyYAML imports Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RequiredPyYamlTests::test_a_readable_config_is_still_honoured_with_pyyaml`
- Independent review: agent-a0aea659a819369a3 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### US1298: The gate prerequisite check and every gate-bearing command exit non-zero when PyYAML is absent

- What changed: The gate prerequisite check and every gate-bearing command exit non-zero when PyYAML is absent (3 points).
- Criteria passed:
  - AC1: The gate refuses before any lane when PyYAML is absent Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::RequiredPyYamlTests::test_the_gate_refuses_before_any_lane_without_pyyaml`
  - AC2: The refusal does not depend on a project config being present Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::RequiredPyYamlTests::test_the_gate_refuses_without_pyyaml_even_with_no_project_config`
  - AC3: The gate runs its lanes where PyYAML imports Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::RequiredPyYamlTests::test_the_gate_runs_its_lanes_when_pyyaml_imports`
- Independent review: agent-ae2b8e8240f39db3c (engineering) APPROVE (2026-11-19); agent-a96abd07a95e92bdf (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### US1299: The PRD, TRD and README drop the standard-library-only claim, the TRD gains the ADR and the notes name the break

- What changed: The PRD, TRD and README drop the standard-library-only claim, the TRD gains the ADR and the notes name the break (2 points).
- Criteria passed:
  - AC1: No spec page claims a standard-library-only runtime Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdRequiredPyYamlTests::test_no_spec_page_claims_a_standard_library_only_runtime`
  - AC2: The TRD records the ruling as an ADR and carries the threat row Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdRequiredPyYamlTests::test_the_trd_records_the_pyyaml_ruling_and_its_threat_row`
  - AC3: The notes for the next version name the break Verify: `` manual changelog.d/US1299.md opens with the Breaking section marker and says PyYAML is now required, that install.sh, install.ps1 and the gate refuse a machine without it, and gives `python3 -m pip install pyyaml` ``
- Independent review: agent-a3ec9336340f1a70d (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1096: The TRD says verify_ac run --coverage refuses under block and reports under report when coverage is absent; the split is the Done gate's

- What changed: The TRD says verify_ac run --coverage refuses under block and reports under report when coverage is absent; the split is the Done gate's (1 point).
- Criteria passed:
  - AC1: The TRD's coverage clause names the Done gate as the block/report split, and the run's own exit without coverage Verify: `pytest tools/tests/test_trd_coverage_soft_dependency.py::TrdCoverageSoftDependencyTests`
- Independent review: agent-ab994989a02a5cfc1 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1162: PrdRulesTests' protections are thinner than its claims: four PRD facts can drift past it

- What changed: PrdRulesTests' protections are thinner than its claims: four PRD facts can drift past it (2 points).
- Criteria passed:
  - AC1: A script given a git ls-remote or a gh tuple call fails the Security NFR check until the PRD lists it. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
  - AC2: The PRD's breakdown rule and US1104's fragment name the split ceiling for any pointed unit. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
  - AC3: Reversing the override-versus-rate order, or reassigning a held criterion to another open bug, fails PrdRulesTests. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
- Independent review: agent-a306e1b6af879e204 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1168: The PRD test's unreleased-marker check strips code spans from the whole row, and PRD edits land with no Revision History row

- What changed: The PRD test's unreleased-marker check strips code spans from the whole row, and PRD edits land with no Revision History row (2 points).
- Criteria passed:
  - AC1: A Status cell or details Status line that carries the unreleased marker inside a code span fails `test_lean_prd_refresh.py`, and the release-cut row's Description still passes. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
  - AC2: The PRD's Revision History holds a row for every commit since 6.1.0 that changed its content. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
- Independent review: agent-a306e1b6af879e204 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1180: The PRD's section 8 says git fetch origin serves remote-aware id allocation, which section 5 and next_id.py contradict: id allocation never fetches

- What changed: The PRD's section 8 says git fetch origin serves remote-aware id allocation, which section 5 and next_id.py contradict: id allocation never fetches (1 point).
- Criteria passed:
  - AC1: No PRD sentence says id allocation fetches, and the PRD refresh test fails if one does. Verify: `pytest tools/tests/test_lean_prd_refresh.py`
- Independent review: agent-a60af4fb31f8124f0 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1553: The PRD Environment Variables table omits variables the PRD itself relies on, including the one secret the skill sends

- What changed: The PRD Environment Variables table omits variables the PRD itself relies on, including the one secret the skill sends (2 points).
- Criteria passed:
  - AC1: Given the Section 9 Environment Variables table of sdlc-studio/prd.md, when the test collects every environment variable name the shipped scripts and their lib folder read, then each one has a row in the table, including `SDLC_STUDIO_HARNESS`, `CURSOR_API_KEY`, `SDLC_STUDIO_CURSOR_AGENT_ID` and `SDLC_STUDIO_CURSOR_API`. Fails on: a variable a shipped script reads having no row, which is how the table fell behind the Cursor meter. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests::test_every_variable_the_scripts_read_has_a_row`
  - AC2: Given the same table, when the rows for `CURSOR_API_KEY` and `SDLC_STUDIO_CURSOR_API` are read, then the first is marked as a secret and the second as a network endpoint override, and the `CLAUDE_SKILL_DIR` row says the harness sets it and no script reads it. Fails on: the one secret the skill sends being listed as an ordinary setting, or a row claiming a script reads a variable none does. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests::test_the_secret_and_the_endpoint_override_are_marked`
  - AC3: Given a copy of the PRD with one variable's row removed, when the same collector runs over it, then it names the missing variable; and a row naming a variable no script reads and the PRD does not mark as harness-set is reported too. Fails on: a collector that passes whatever the table holds. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests::test_a_dropped_row_is_named`
- Independent review: agent-a60af4fb31f8124f0 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1554: The PRD row Sprint close-down gate is Complete but credits a Stop-hook installer that does not exist

- What changed: The PRD row Sprint close-down gate is Complete but credits a Stop-hook installer that does not exist (1 point).
- Criteria passed:
  - AC1: Given the Section 3 row of sdlc-studio/prd.md that describes the sprint close-down nudge, when it is read, then it describes an optional Stop hook a project wires by hand that reminds once at a turn end without locking, names scripts/hooks/`close_guard.py` in its source column, and its feature name no longer calls the advisory a gate. Fails on: the row crediting a Stop-hook installer, or saying the hook redefines when a sprint is done. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdRefreshTests::test_the_close_down_row_describes_the_hand_wired_reminder`
  - AC2: Given the shipped scripts, when the test searches them for a writer of a Stop hook entry into a settings file and finds none, then the PRD contains no claim of a Stop-hook installer; with such a writer present the claim is allowed. Fails on: the PRD naming an installer while no script installs the hook. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdRefreshTests::test_no_stop_hook_installer_is_claimed_while_none_ships`
- Independent review: agent-a60af4fb31f8124f0 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1555: The PRD gives three different accounts of what the sprint close runs and none matches the shipped chain

- What changed: The PRD gives three different accounts of what the sprint close runs and none matches the shipped chain (2 points).
- Criteria passed:
  - AC1: Given `_CLOSE_CHAIN` in `sprint.py`, when the test reads it and the PRD's single account of the sprint close, then every chain step is named in that account (the three retro steps may be grouped where the grouping is said), including persona-memory, checklist and review-anchor. Fails on: a shipped chain step absent from the PRD's account. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdCloseChainTests::test_every_close_chain_step_is_named`
  - AC2: Given the Mission paragraph, the Sprint report and sign row and Section 4 Core Behaviours, when each is read, then the sprint goal and the goal verdict are described as preconditions that refuse the close, none lists the goal verdict as a chain step, and the rule that a failed chain step is carried to the report is kept. Fails on: any passage listing the goal verdict among the chain steps, or two passages giving different step lists. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdCloseChainTests::test_the_goal_verdict_is_a_precondition_in_all_three_passages`
  - AC3: Given a copy of the PRD with one chain step's name removed from the account, when the same check runs over it, then it names the missing step. Fails on: a check that passes a PRD the chain has outgrown. Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdCloseChainTests::test_a_dropped_chain_step_is_named`
- Independent review: agent-a60af4fb31f8124f0 (qa) APPROVE (2026-11-19).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1556: The TRD storage inventory omits both committed decision stores and does not tell the two decisions ledgers apart

- What changed: The TRD storage inventory omits both committed decision stores and does not tell the two decisions ledgers apart (2 points).
- Criteria passed:
  - AC1: Given the committed evidence and records table in section 6 of sdlc-studio/trd.md, when it is read, then it holds a row for the decision log at sdlc-studio/decisions.md written by `decisions.py` and a row for the per-tranche ledger under sdlc-studio/decisions/ written by `ledger.py`, each with its purpose. Fails on: either decision store missing from the table. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_both_decision_stores_are_listed_with_their_writers`
  - AC2: Given the tracked files under sdlc-studio/decisions/ and the decision log, when the storage test matches tracked files against the listed paths, then every one matches a listed path, as the four directories it already scans do. Fails on: the decision stores staying exempt from the scan by enumeration. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_every_tracked_decision_file_matches_a_listed_path`
  - AC3: Given rule 5 of section 5, when it is read, then `decisions.py` is named with the decision log, `ledger.py` is named with the per-tranche ledger, and both appear in the write-surface list. Fails on: one script credited with the other's store, or `ledger.py` absent from the write surface. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_rule_five_names_each_script_with_its_own_store`
- Independent review: agent-ab994989a02a5cfc1 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1557: Stale summary sentences and tables in the TRD contradict its own detailed sections and the code

- What changed: Stale summary sentences and tables in the TRD contradict its own detailed sections and the code (2 points).
- Criteria passed:
  - AC1: Given section 3 System Context and section 2 Pattern Used of sdlc-studio/trd.md, when they are read against the external-service rows of sections 4, 5 and 7, then System Context names the Cursor usage API and the direct HTTPS request to the GitHub API, and section 2 no longer calls the script layer read-only. Fails on: the summary saying the only external service is GitHub through the `gh` CLI, or a read-only script layer beside a rule that says the scripts write. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSummaryAgreementTests::test_the_summary_names_every_external_service_the_detail_lists`
  - AC2: Given the C4 note and the Deployment Topology table, when the test resolves the C4 path under the skill directory and reads the local install directory `install.sh` holds for each target, then the named path exists and each table row gives that target's local path (a global path only under a column labelled global). Fails on: a module path that does not exist, or a home-directory path under a local heading. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSummaryAgreementTests::test_the_c4_path_exists_and_the_install_table_matches_install_sh`
  - AC3: Given `POINTS_RATE_SEED_BASIS` and `NO_BASE_TERM_CONDITION` in `sprint.py`, when the cost model in section 10 and its echo in section 12 are read, then both state the unit count and the measured count the basis string holds and carry the build-only condition. Fails on: the TRD citing 20 units where the shipped basis says 21 with 19 measured, or dropping the condition. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdSummaryAgreementTests::test_the_cost_model_count_matches_the_shipped_basis`
- Independent review: agent-ab994989a02a5cfc1 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1565: The TRD stamped 6.4.0 still says persona-learning approval and signing are open stories and no learning is live

- What changed: The TRD stamped 6.4.0 still says persona-learning approval and signing are open stories and no learning is live (2 points).
- Criteria passed:
  - AC1: Given the Built so far paragraph of ADR-012 in sdlc-studio/trd.md, when it is read, then it states what 6.4.0 ships (a seat proposes a learning, another seat approves or rejects it, the close lists every learning about to go live, and a learning reaches a brief only once the run is signed) and names US1065 to US1068 beside US1058 and US1059, with a revision row for the change. Fails on: the TRD saying approval and signing are open stories and no learning is live. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdBuiltStateTests::test_adr_012_states_the_learning_loop_as_shipped`
  - AC2: Given every story id the TRD calls open or not yet built, when the test reads each story's Status line, then none reads Done. Fails on: a story the TRD calls open whose file reads Done. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdBuiltStateTests::test_no_story_called_open_reads_done`
  - AC3: Given a fixture TRD passage calling one Done story open and one Draft story open, when the same check runs, then only the Done story is reported. Fails on: a check that reports every story id, or one that passes the stale claim. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdBuiltStateTests::test_a_done_story_called_open_is_reported_and_a_draft_one_passes`
- Independent review: agent-a3ec9336340f1a70d (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1621: The TRD's table of committed records does not list the author mutant lists that critic.py self-check record now keeps under sdlc-studio/reviews/author-mutants/

- What changed: The TRD's table of committed records does not list the author mutant lists that critic.py self-check record now keeps under sdlc-studio/reviews/author-mutants/ (1 point).
- Criteria passed:
  - AC1: Given trd.md section 6's table of committed records, when it is read, then it has a row for `sdlc-studio/reviews/author-mutants/<id>.json` that names `critic.py self-check record --mutants-from` as its writer and the QA brief's replay of the author's mutants as its reader Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_the_committed_records_table_lists_the_author_mutant_lists`
- Independent review: agent-a3ec9336340f1a70d (qa) APPROVE (2026-11-20).
- Known issues:
  - BG1621 (Low): The TRD's table of committed records does not list the author mutant lists that critic.py self-check record now keeps under sdlc-studio/reviews/author-mutants/ - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-20 over fingerprint 5218da07956fd93a.
- Report: RPT0038.

### BG1002: goal-review brief ignores the plan's --serves and the batch changes made after plan --write

- What changed: goal-review brief ignores the plan's --serves and the batch changes made after plan --write (2 points).
- Criteria passed:
  - AC1: `sprint goal-review brief` names a persona the run declares with `plan --serves` as served, under "Goal serves" and among the personas designed for, whatever the goal's own wording traces to Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_live_state.py -k serves_declared_at_plan_reaches_the_brief`
  - AC2: The brief's batch line counts the live run's batch, including units added with `sprint batch add` after `plan --write` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_live_state.py -k batch_line_reads_the_live_run`
- Independent review: agent-a9e59124a6bde435b (engineering) APPROVE (2026-11-20); agent-a75ef8f1026f43f49 (qa) APPROVE (2026-11-20).
- Known issues:
  - BG1653 (Low): BG1002's _live_run comment claims a missing run state is handled, and four branches of the live-run read have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG1015: persona_resolve.py resolve refuses a seat role the project declares (sre), though validate seats and critic.py brief accept it

- What changed: persona_resolve.py resolve refuses a seat role the project declares (sre), though validate seats and critic.py brief accept it (2 points).
- Criteria passed:
  - AC1: `persona_resolve.py resolve --seat <role>` frames a worker from a project seat card declaring that role, for a role outside the shipped three Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve_declared_roles.py::DeclaredRoleTests::test_a_declared_sre_seat_resolves`
  - AC2: A role no card declares and the skill does not ship is still refused, naming the declared roles Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve_declared_roles.py::DeclaredRoleTests::test_an_undeclared_role_is_refused`
- Independent review: agent-a57a08653bac27553 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG1472: Five branches of the close's learning review and the sign's strike are right by execution but no test fails without them

- What changed: Five branches of the close's learning review and the sign's strike are right by execution but no test fails without them (2 points).
- Criteria passed:
  - AC1: Given a closed run in which one seat has adverse evidence and a learning, a second has only a round found after approval, and a third has only a bug it approved over its own finding, when the close writes its learning review, then the first seat is not named as owing a learning and the second and third each are. Fails on: the `role not in learned` qualifier, the found-after-approval keys or the approved-over-own-finding keys removed with every test still green. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro_persona_learnings.py::RetroLearningsTests::test_each_adverse_kind_is_named_and_a_learned_seat_is_not`
  - AC2: Given a run sealed STOPPED with no signature, by `sprint boundary` or `--file-and-close`, whose close listed a learning, when the seat is next briefed, then the learning is held as awaiting its run's signature and is not carried. Fails on: the signature check in `signed_record` removed, so a sealed, unsigned run's learning reaches the brief against D0488. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_strike_learning.py::StrikeLearningTests::test_a_run_sealed_without_a_signature_holds_its_learning`
  - AC3: Given a signed run that struck a learning, when the run is closed again, then the close's list of learnings about to go live does not name the struck one. Fails on: the Struck-field check in `standing` removed with every test still green. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_strike_learning.py::StrikeLearningTests::test_a_reclose_does_not_list_a_struck_learning`
- Criteria not ticked: AC4.
- Independent review: agent-a57a08653bac27553 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG1535: Two shipped templates define the Served cast differently, and consult stakeholders reads a folder this repo lacks

- What changed: Two shipped templates define the Served cast differently, and consult stakeholders reads a folder this repo lacks (3 points).
- Criteria passed:
  - AC1: Given the shipped `persona-template.md`, `stakeholder-template.md` and `reference-consult.md`, when the three are read, then they name one and the same home and schema for a Customer or Served party, and the consult page's stakeholder review reads that home. Fails on: one template placing a Served party under `personas/stakeholders/` while the other makes it a flat design card, or the consult reading a folder neither template names. Verify: `pytest tools/tests/test_persona_coherence.py::ServedHomeTests::test_both_templates_and_the_consult_page_name_one_home_for_the_served_cast`
  - AC2: Given this repository's persona cards, when every card declaring the Served or Customer cast is listed, then each sits where `reference-consult.md` says the stakeholder consult reads and carries the schema that home requires. Fails on: `graham-doyle-change-approver.md` sitting outside what the consult loads, so the D0374 consult has an empty panel. Verify: `pytest tools/tests/test_persona_coherence.py::ServedHomeTests::test_every_served_card_here_sits_where_the_consult_reads`
- Independent review: agent-a75ef8f1026f43f49 (qa) APPROVE (2026-11-20).
- Known issues:
  - BG1656 (Low): The consult's load step never classifies a flat Served card, and BG1535's tests accept the stakeholder declaration anywhere on the card - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG1536: The persona index that init seeds is mostly dead: unfilled placeholders, unread sections and a broken link

- What changed: The persona index that init seeds is mostly dead: unfilled placeholders, unread sections and a broken link (2 points).
- Criteria passed:
  - AC1: Given an empty scratch project, when `init.py` seeds `sdlc-studio/personas/index.md`, then the seeded file holds no unfilled double-brace placeholder. Fails on: any literal placeholder left in a consuming project's index. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeededPersonaIndexTests::test_the_seeded_index_holds_no_placeholder`
  - AC2: Given the same seeded index, when its headings are read, then every one is a cast heading that `sdlc_md.persona_registry` recognises and `persona-template.md` declares, and the Team Personas, Stakeholder Personas, Consultation Defaults, Custom Personas and Persona Sources tables are absent. Fails on: a seeded section no script or reference page reads, or a cast role the template declares that the index cannot hold. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeededPersonaIndexTests::test_every_seeded_heading_is_one_the_registry_reads`
  - AC3: Given the same seeded index, when each Markdown link in it is resolved from the seeded location, then it reaches an existing file, or the page is named in plain text with no link. Fails on: the relative link to `reference-persona.md` resolving to the project root, where no such file exists. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeededPersonaIndexTests::test_no_seeded_link_resolves_to_a_missing_file`
- Independent review: agent-a57a08653bac27553 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1036: goal-review brief --seat briefs each seat through its own review card

- What changed: goal-review brief --seat briefs each seat through its own review card (3 points).
- Criteria passed:
  - AC1: Given a project with qa and sre seat cards, when `goal-review brief --seat qa` and `--seat sre` run over the same worklist and goal, then each brief names its own seat and card path and the two texts differ Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_each_seat_is_briefed_through_its_own_card`
  - AC2: Given `--seat security` on a project and skill carrying no security card, when the brief runs, then it exits 2 naming the seats that have cards and prints no brief Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_an_unknown_seat_is_refused_naming_the_roster`
  - AC3: Given no `--seat`, when the brief runs, then it ends by naming the project's review seats and the `--seat <role>` form that frames one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_the_unframed_brief_names_the_per_seat_form`
- Independent review: agent-ab56b3ec441e5875e (qa) APPROVE (2026-11-20); agent-a4b06d6813f08cb30 (engineering) APPROVE (2026-11-20).
- Known issues:
  - BG1658 (Low): The goal brief's no-current-batch answer names a goal-review flag that does not exist, and two of US1036's framing branches have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1039: A persona End goal can carry Verify and Applies-to lines, and validate personas checks them

- What changed: A persona End goal can carry Verify and Applies-to lines, and validate personas checks them (3 points).
- Criteria passed:
  - AC1: Given a persona card whose End goal 1 carries an unfilled `{{...}}` Verify, End goal 2 a Verify `verify_ac` lint flags (`npm test`), End goal 3 a well-formed Verify, and a `- **Verify:**` line under its Scenario, when `validate.py personas` runs, then it warns `persona-goal-verify` for End goals 1 and 2 by card and number, and not for End goal 3 or the Scenario line. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::GoalVerifyLintTests::test_validate_personas_lints_each_end_goal_verify`
  - AC2: Given End goals carrying `Applies-to: ha/rooms/` with no Verify, `Applies-to: ha/rooms/**` with a Verify, and `Applies-to: ha/rooms/` with a Verify, when `validate.py personas` runs, then it warns `persona-goal-scope` for the first (no check) and the second (naming `**` and the trailing-`/` form that replaces it), and not for the third. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::GoalScopeLintTests::test_validate_personas_warns_on_an_unchecked_or_misdialected_scope`
  - AC3: Given the End goal example `templates/personas/persona-template.md` carries in an `<!-- end-goal-example ... -->` comment under End Goals, when the test fills a fixture card's End Goals from it and runs `validate.py personas` and `sprint.py goal-review brief`, then the card draws no `persona-goal-*` warning, and a second card that keeps the comment unfilled lists only its own End goals in the brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::TemplateExampleTests::test_template_example_is_read_and_its_comment_is_not`
  - AC4: Given the `persona-goal-*` rule names `validate.py personas --format json` prints for the fixtures above, when the test reads the persona rule table in `reference-persona.md`, then every printed rule has a row naming it and the Applies-to dialect is stated beside it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::RuleTableTests::test_every_printed_persona_goal_rule_has_a_row`
- Independent review: agent-a9e59124a6bde435b (engineering) APPROVE (2026-11-20); agent-a75ef8f1026f43f49 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1040: The goal review lists each traced persona's testable End goals and names a Sprint Goal nothing can check

- What changed: The goal review lists each traced persona's testable End goals and names a Sprint Goal nothing can check (3 points).
- Criteria passed:
  - AC1: Given a traced persona whose End goal 1 carries no Verify, End goal 2 an executable Verify and End goal 3 `Verify: manual walk each room`, when `sprint.py goal-review brief --goal` runs on a goal naming that persona, then End goal 2 is listed with its Verify, End goal 3 as checked by hand and End goal 1 as not testable, each under its number as on the card. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_testable_goals.py::TestableListingTests::test_brief_lists_each_end_goal_with_its_check`
  - AC2: Given a Sprint Goal that traces to one or more personas none of whose End goals carries an executable Verify, when the goal-review brief and `sprint.py plan --sprint-goal` run, then each prints one goal-check line naming those personas and saying nothing can check the goal, while the plan's exit code and batch are the same as without the line. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_testable_goals.py::GoalCheckTests::test_goal_with_no_executable_end_goal_is_named_on_brief_and_plan`
  - AC3: Given a goal tracing to Maya Okafor, whose End goals carry no Verify, while an untraced persona's End goal carries one, when `sprint.py plan --format json` runs, then `goal_trace.checkable` is false, and once Maya's End goal 1 gains an executable Verify the same plan reports it true and names that goal. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_testable_goals.py::GoalCheckTests::test_checkable_reads_only_the_traced_personas`
  - AC4: Given a goal that traces only to a PRD outcome, and a goal that traces to nothing, in a project whose End goals carry no Verify lines, when the goal-review brief and `sprint.py plan` run, then the outcome-only goal prints no goal-check line, and the untraced goal prints only today's single `Goal serves: NONE` line. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_testable_goals.py::GoalCheckBoundaryTests::test_outcome_only_and_untraced_goals_print_no_goal_check`
- Independent review: agent-adc1b93d9d3a12912 (qa) APPROVE (2026-11-20); agent-a66af32d347274788 (engineering) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1046: validate seats warns when a seat card names a persona the cast does not declare in that role

- What changed: validate seats warns when a seat card names a persona the cast does not declare in that role (3 points).
- Criteria passed:
  - AC1: Given a product seat card whose Proficiency line is cold on 'the primary persona (Darren)' and no persona card names Darren, when `validate.py seats` runs, then it warns `seat-persona-unknown` naming the card and that line, and exits 0. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatCastTests::test_unknown_primary_named_with_card_and_line`
  - AC2: Given a seat card calling Jonah Reyes the Primary persona while `personas/index.md` declares him Secondary and his card's Cast role says Primary, when `validate.py seats` runs, then it warns `seat-persona-role` naming the card, the line and Secondary as the role the registry declares. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatCastTests::test_role_the_registry_does_not_declare_warns`
  - AC3: Given seat cards consistent with the cast, including a claim wrapped across a line break ('the Primary' then 'design persona is Maya Okafor') and the phrase 'a Primary design persona's End goal', when `validate.py seats` runs, then no persona warning is printed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatCastTests::test_consistent_cards_draw_no_persona_warning`
  - AC4: Given the three shipped amigo cards copied in as a project's seats, when `validate.py seats` runs against a cast whose Primary is named Sam, then no persona warning is printed, and against a cast with no Sam the product card's scenario draws `seat-persona-unknown`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::ShippedCardTests::test_shipped_amigo_cards_read_without_false_positives`
- Independent review: agent-a75ef8f1026f43f49 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1052: The persona standard names every rule a card is held to, and persona_review check reports each card against it

- What changed: The persona standard names every rule a card is held to, and persona_review check reports each card against it (5 points).
- Criteria passed:
  - AC1: Given a fixture project whose seat and persona cards are each built to break one rule, when `persona_review.py check --format json` runs, then every rule it prints appears on `best-practices/persona.md` under exactly one standard heading with its severity (blocks or reported), and every rule the page names is printed for at least one fixture card. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard.py::PersonaStandardTests::test_every_printed_rule_is_on_the_standard_page_and_back`
  - AC2: Given a project seat card carrying a demographic token and a persona card with no Evidence section, when `persona_review.py check --card` runs on each, then the first prints `seat-demographic-fluff` as blocks and exits 1, the second prints `persona-evidence` as reported and exits 0, and `validate.py seats` prints `blocks resolve` beside the first rule from the same table. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard.py::PersonaStandardTests::test_blocking_and_reported_rules_are_told_apart_from_one_table`
  - AC3: Given a persona card whose Evidence section cites US0001 (a story on disk) and D9999 (in no decisions row), and another whose Evidence cites only ids that resolve to nothing, when `persona_review.py check` runs, then only the second is reported `persona-evidence`, naming its unresolved ids. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard.py::PersonaStandardTests::test_evidence_must_cite_something_that_resolves`
  - AC4: Given `personas/index.md` declaring Jonah Reyes Secondary while his card's Cast role says Primary, when `persona_review.py check` runs, then it reports `persona-registry-role` as blocks on Jonah's card, naming both roles. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard.py::PersonaStandardTests::test_a_card_contradicting_the_registry_blocks`
- Independent review: agent-aacb9598745fe99e9 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1053: persona_review briefs another seat to review a card against the standard and records its verdict against the card's bytes

- What changed: persona_review briefs another seat to review a card against the standard and records its verdict against the card's bytes (5 points).
- Criteria passed:
  - AC1: Given project qa and product seat cards, when `persona_review.py brief --card sdlc-studio/personas/seats/qa.md --seat product` runs, then the brief names the product card to adopt, the standard page, the card under review, each rule `persona_review.py check` reports for that card with its severity, and the record command, while `--seat qa` exits 2 naming the rule that a seat never reviews its own card and prints no brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py::PersonaReviewRecordTests::test_the_brief_frames_another_seat_with_the_cards_findings`
  - AC2: Given that card, when `persona_review.py record --card <qa card> --outcome fail --reviewer "Lena Marsh (product)" --run-by "Dana Fox" --rule persona-evidence` runs, then `sdlc-studio/reviews/persona-reviews.md` gains one row carrying the card's path, its body hash (the card without its generation stamp or reviewed marker), FAIL, the reviewer, product, the person who ran it (Dana Fox), the date and persona-evidence; with no `--run-by` the row names the repository's `git config user.name`, and recording again after `persona_gen.py stamp` adds a generation stamp writes the same hash. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py::PersonaReviewRecordTests::test_a_review_is_recorded_against_the_cards_body_hash`
  - AC3: Given a FAIL naming no rule, a rule the standard does not hold, a reviewer naming no `(role)` group, no `--run-by` with no git user name to default to, a `--run-by` that is only a `(role)` group, the card's own seat, or a PASS while a blocking rule still fails on the card, when `persona_review.py record` runs, then each exits 2 naming its reason and the ledger is byte-identical. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py::PersonaReviewRecordTests::test_an_unsound_review_is_refused_and_nothing_is_written`
  - AC4: Given a generated seat card still carrying its provisional stamp, when a PASS is recorded for it, then the stamp becomes the dated reviewed marker `persona_gen.py accept` writes, and `persona_gen.py classify` no longer reports it provisional. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py::PersonaReviewRecordTests::test_a_pass_clears_a_generated_cards_provisional_stamp`
  - AC5: Given a recorded review in a project whose cards include Maya Okafor, when `validate.py personas` runs and `sprint.py goal-review brief --goal "Persona Reviews land for Maya"` runs, then neither reads the ledger as a persona card: no warning names it and the goal traces to Maya alone. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py::PersonaReviewRecordTests::test_the_review_ledger_is_never_read_as_a_persona_card`
- Independent review: agent-af5db2514964cf4fd (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1054: The shipped product card names no Primary, so a project's copy of it passes the standard after an upgrade

- What changed: The shipped product card names no Primary, so a project's copy of it passes the standard after an upgrade (2 points).
- Criteria passed:
  - AC1: Given a fixture project upgraded with `project_upgrade.py --apply --with-default-amigos` and a cast with no persona named Sam, when `persona_review.py check` runs, then no blocking rule fires on any of the three copied cards. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_shipped_card_passes_standard.py::ShippedCardStandardTests::test_an_upgraded_projects_copied_cards_trip_no_blocking_rule`
  - AC2: Given the reworded shipped product card copied into a project, when `validate.py seats` runs, then it reports errors=0 and no seat-persona finding, and the card still carries its Scenario and every review-render section. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_shipped_card_passes_standard.py::ShippedCardStandardTests::test_the_reworded_card_keeps_its_scenario_and_review_render`
- Independent review: agent-adc1b93d9d3a12912 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1055: A persona card that fails the standard is refused at every entry point that resolves it, naming each failed rule and its remedy

- What changed: A persona card that fails the standard is refused at every entry point that resolves it, naming each failed rule and its remedy (5 points).
- Criteria passed:
  - AC1: Given a project qa seat card carrying a demographic token, when `persona_resolve.py resolve --seat qa` runs with `--render review` and with `--render build`, `resolve-consult --role qa` runs, `critic.py brief --unit US0001 --seat qa` runs and `refine.py apply` and `triage.py` run in dry-run on fixture requests, then resolve and resolve-consult exit 1 and the other three exit 2, each naming the card, seat-demographic-fluff and the remedy as one command to run next (`persona_review.py brief --card <card> --seat <another seat>`), printing no framing or brief and never naming the shipped qa card. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::PersonaReviewBlockTests::test_a_card_breaking_a_blocking_rule_is_refused_at_every_entry_point`
  - AC2: Given a card that passes every blocking rule but whose latest row in the review ledger is a FAIL naming persona-evidence, when the card is edited and `persona_resolve.py resolve --seat qa` runs, then it is still refused naming that review's reviewer, date and rule, and once a PASS is recorded for the edited card it resolves. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::PersonaReviewBlockTests::test_a_failed_review_holds_until_a_later_review_passes`
  - AC3: Given a card with no review row, and another edited since its PASS, both passing every blocking rule but reported persona-evidence, when `persona_resolve.py resolve --seat qa` runs on each, then each frames the card with exit 0 and prints one stderr line naming the persona review as owed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::PersonaReviewBlockTests::test_an_unreviewed_card_resolves_and_is_named_owed`
  - AC4: Given `--skip-personas`, and a project with no qa card so the shipped default resolves, when `persona_resolve.py resolve --seat qa` runs with a FAIL row in the ledger for a since-deleted card, then each prints exactly what it prints with no ledger present. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py::PersonaReviewBlockTests::test_the_default_card_and_skip_personas_are_untouched`
  - AC5: Given this repository's own cards under `sdlc-studio/personas/` and `sdlc-studio/personas/seats/`, when `persona_review.py check` runs over them on the commit that turns the refusal on, then no card breaks a blocking rule, so no review brief, refine or triage in this repository is refused by its own cards; the check runs in a test the push gate's full suite selects. Fails on: one of this repository's seat cards carrying a demographic token, or the test reading a fixture in place of the repository's own cards. Verify: `pytest tools/tests/test_own_persona_cards_pass_standard.py::OwnPersonaCardsTests::test_this_repositorys_cards_break_no_blocking_rule`
- Independent review: agent-a269360a5d371904d (qa) APPROVE (2026-11-20); agent-a59109cfb0d928d16 (engineering) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1056: The goal review refuses to brief from a traced persona card that fails the standard

- What changed: The goal review refuses to brief from a traced persona card that fails the standard (2 points).
- Criteria passed:
  - AC1: Given a Sprint Goal naming Maya Okafor, whose card's latest persona review is FAIL, when `sprint.py goal-review brief --goal` runs, then it exits 2 naming Maya's card, the failed rules and the remedy and prints no brief, while a goal naming only Jonah Reyes, whose card passes, is briefed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_persona_block.py::GoalReviewPersonaBlockTests::test_a_goal_traced_to_a_failed_card_is_not_briefed`
  - AC2: Given the same goal, when `sprint.py plan --sprint-goal` runs, then it prints one line naming Maya's card as refused by the persona standard and lists none of its End goals, with the plan's exit code and batch unchanged. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_persona_block.py::GoalReviewPersonaBlockTests::test_the_plan_names_the_refused_card_and_still_plans`
- Independent review: agent-a481d669fa84a0165 (qa) APPROVE (2026-11-20); agent-a1a01a77c81315a98 (engineering) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1057: Sprint plan names each blocked persona card with its remedy and each card owed a review, and the release cut names the owed reviews

- What changed: Sprint plan names each blocked persona card with its remedy and each card owed a review, and the release cut names the owed reviews (5 points).
- Criteria passed:
  - AC1: Given a project seat card naming a persona the cast does not declare, when `sprint.py plan` runs, then it prints one `persona card blocked:` line naming the card, the rule, the line and the remedy, with the plan's exit code and batch unchanged. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_owed.py::PersonaReviewOwedTests::test_the_plan_names_each_blocked_card_with_its_remedy`
  - AC2: Given three cards in a repository with no tags, one with a PASS at its current bytes, one edited since its PASS and one never reviewed, when `persona_review.py owed` runs, then it names the second as changed since its review of that date and the third as never reviewed, and not the first. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_owed.py::PersonaReviewOwedTests::test_changed_and_unreviewed_cards_are_owed`
  - AC3: Given a card whose PASS is dated the day before the newest release tag's commit, and an unchanged card whose PASS is dated the tag commit's own day, when `persona_review.py owed` runs, then it names the first as not reviewed since that tag and not the second, and the line says the comparison is by day (the PASS date against the tag commit's date). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_owed.py::PersonaReviewOwedTests::test_a_card_not_reviewed_since_the_latest_tag_is_owed_by_day`
  - AC4: Given an owed card, when `sprint.py plan` and `release_cut.py changelog-cut --version 9.9.9` run, then the plan prints one `persona reviews owed: <count>` line naming `persona_review.py owed` as the command that lists them, the cut prints one `persona review owed:` line per owed card, and the plan's exit code and batch and the cut's CHANGELOG.md are the same as with no card owed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_review_owed.py::PersonaReviewOwedTests::test_the_plan_and_the_release_cut_name_owed_reviews`
- Independent review: agent-a481d669fa84a0165 (qa) APPROVE (2026-11-20); agent-a1a01a77c81315a98 (engineering) APPROVE (2026-11-20).
- Known issues:
  - BG1672 (Low): changelog.d/US1057.md says validate.py personas and seats exited with a UnicodeDecodeError traceback, though they printed a one-line Error and aborted the check - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### US1322: A project upgrading to the persona standard is set to report mode, so its own cards are named, not refused, until it switches the standard on

- What changed: A project upgrading to the persona standard is set to report mode, so its own cards are named, not refused, until it switches the standard on (3 points).
- Criteria passed:
  - AC1: Given `personas.standard: report` in a project's config and a project qa seat card carrying a demographic token, when `persona_resolve.py resolve --seat qa --render review` and `critic.py brief --unit US0001 --seat qa` run, then each frames the card and exits 0, printing one stderr line that starts `persona card blocked (report mode):` and names the card, the rule and the remedy command; with the key set to `block`, or absent, both refuse as US1055 AC1 says. Fails on: report mode printing no line, or block mode framing the card. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard_mode.py::PersonaStandardModeTests::test_report_mode_names_a_blocked_card_and_frames_it`
  - AC2: Given a project whose config has no `personas.standard` key and that holds its own seat or persona cards, and a second project holding none, when `project_upgrade.py` upgrades each to this release, then the first gains `personas.standard: report` in its config and the upgrade reports that change with the one setting that switches the standard on, and the second's config is unchanged. Fails on: the upgrade leaving the first without the key, or writing it for the second. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard_mode.py::PersonaStandardModeTests::test_an_upgrade_sets_report_mode_only_for_a_project_with_its_own_cards`
  - AC3: Given `templates/config-defaults.yaml` and `reference-config.md`, when they are read, then each documents `personas.standard` with the values `block` and `report`, its default `block`, and the upgrade's `report` setting; and given an unknown value such as `warn`, when `persona_resolve.py resolve --seat qa` runs on the token-carrying card, then it refuses as under `block` and prints one stderr line naming the key and its two values. Fails on: an unknown value read as report, or the key undocumented in either file. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard_mode.py::PersonaStandardModeTests::test_the_key_is_documented_and_an_unknown_value_fails_safe`
- Independent review: agent-a481d669fa84a0165 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG1655: seat-persona-unknown reads a capitalised word after a seat card's role phrase as a persona name, and US1052's standard makes the rule block

- What changed: seat-persona-unknown reads a capitalised word after a seat card's role phrase as a persona name, and US1052's standard makes the rule block (3 points).
- Criteria passed:
  - AC1: Given a cast of Maya Okafor (Primary) and a seat card holding `Ask the Primary persona: Is it simpler?`, `the Primary persona: When they arrive` and `Serve the CLI (Primary) before the web UI`, when `validate.py seats` runs, then it prints no `seat-persona-unknown` finding; and a card holding `the Primary persona, Zed Quill` still warns `seat-persona-unknown` naming Zed Quill Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatClaimNameTests::test_a_word_after_the_role_that_is_no_name_is_not_read_as_one`
  - AC2: Given the cast holds only Maya Okafor, when a seat card says `the Primary persona is Maya Smith`, then `validate.py seats` warns `seat-persona-unknown` naming Maya Smith, while `the Primary persona is Maya` and `the Primary persona is Maya Okafor` resolve with no finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatClaimNameTests::test_a_first_name_with_the_wrong_surname_is_unknown`
  - AC3: Given a `personas/index.md` that omits Hana Ito while her card's Cast role is Primary, when a seat card says `the Secondary persona, Hana`, then `validate.py seats` warns `seat-persona-role` naming Primary and Secondary Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatClaimNameTests::test_a_card_the_registry_omits_is_role_checked_against_its_card`
  - AC4: Given a cast of Maya Okafor and Jonah Reyes and a seat card holding `As the Primary persona, I want a quick start.`, `Lead with the Primary persona, She decides.`, `the Primary persona, If pressed`, `the Primary persona, Then the rest` and `the Primary persona is Not yet chosen`, when `validate.py seats` runs, then it prints no `seat-persona-unknown` finding; and `Primary persona: Zed Quill` and `Ask the Primary persona: Zed Quill would refuse this.` each warn `seat-persona-unknown` naming Zed Quill, and `the primary persona (Darren)` still warns naming Darren (D0554, D0556) Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_seats_cast.py::SeatClaimNameTests::test_only_a_cast_name_or_a_full_name_run_is_read_as_a_name`
- Independent review: agent-aacb9598745fe99e9 (qa) APPROVE (2026-11-20).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-21 over fingerprint c091c6110ebbbc71.
- Report: RPT0039.

### BG0954: A Draft story transitions straight to Done - the Definition of Ready is never required

- What changed: A Draft story transitions straight to Done - the Definition of Ready is never required (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1679 (Low): transition.py moves a story from Draft to Ready without checking its Definition of Ready, so Draft to Ready to Done skips the gate BG0954 adds - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0956: transition set reports index synced but leaves archived index rows stale, and reconcile apply refuses them

- What changed: transition set reports index synced but leaves archived index rows stale, and reconcile apply refuses them (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0961: A Verify line cannot name the skill: <skill> is a shell redirect, not a path

- What changed: A Verify line cannot name the skill: <skill> is a shell redirect, not a path (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0983: `review_coverage` and `verdict_for` read a unit's whole per-unit ledger, so an APPROVE from an earlier delivery covers a re-delivered unit that nobody reviewed in this run

- What changed: `review_coverage` and `verdict_for` read a unit's whole per-unit ledger, so an APPROVE from an earlier delivery covers a re-delivered unit that nobody reviewed in this run (3 points).
- Criteria passed:
  - AC1: A unit whose only APPROVE predates the open run's `REVIEW_BASE` for it is not covered, and closing-review holds it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_coverage_scoped_to_the_run.py -k an_earlier_delivery_approve_does_not_cover`
  - AC2: An APPROVE recorded in the open run still covers the unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_coverage_scoped_to_the_run.py -k an_approve_in_the_run_covers`
  - AC3: Outside a run, coverage still reads the whole ledger Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_coverage_scoped_to_the_run.py -k outside_a_run_the_whole_ledger_counts`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0985: sprint close --dry-run reports a non-blocking pre-flight row as a STOP refusal and exits 1, so a close that would proceed previews as refused

- What changed: sprint close --dry-run reports a non-blocking pre-flight row as a STOP refusal and exits 1, so a close that would proceed previews as refused (1 point).
- Criteria passed:
  - AC1: A dry run whose only pre-flight row is non-blocking prints no STOP line, counts no refusal, and exits 0, while still showing the advisory row Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py -k advisory_row_not_a_refusal`
  - AC2: A blocking pre-flight row still previews as a refusal and exits 1 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py -k blocking_row_still_refuses`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0987: The close's goal judgement reaches only the terminal, not the sprint report the signer is told to read, and says 'blocks the close' of defects that did not block it

- What changed: The close's goal judgement reaches only the terminal, not the sprint report the signer is told to read, and says 'blocks the close' of defects that did not block it (5 points).
- Criteria passed:
  - AC1: The sprint report filed by a close contains the goal panel verdict, each defect ruled blocking with its reason, and the caller-check count Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_goal_judgement_in_report.py -k report_carries_goal_judgement`
  - AC2: `critic.judge_defects_against_goal` tags each blocking defect with a `basis` of `clause` or `priority`, the close's printed line and the report's section are labelled from that basis, and a close whose only blocking defects have basis `priority` exits 0 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_goal_judgement_in_report.py -k blocking_defects_carry_a_structured_basis`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1021: A CR declared Size L is not flagged for decomposition

- What changed: A CR declared Size L is not flagged for decomposition (2 points).
- Criteria passed:
  - AC1: A Proposed CR declared Size L or XL, with one resolvable Affects path, no Points and no citing story, is listed by `sprint.py breakdown` for decomposition, while Size S and M are not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_breakdown_size_l_decompose.py::SizeLDecomposeTests::test_a_size_l_cr_is_flagged_for_decomposition`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1023: verify_ac's vitest and jest verbs fold the whole tail into the -t pattern and call a bare binary, so `vitest <file> -t "name"` can never select its test

- What changed: verify_ac's vitest and jest verbs fold the whole tail into the -t pattern and call a bare binary, so `vitest <file> -t "name"` can never select its test (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1051: The close's chain report cuts every refusal line at 160 characters, hiding which unit is blocked and why

- What changed: The close's chain report cuts every refusal line at 160 characters, hiding which unit is blocked and why (2 points).
- Criteria passed:
  - AC1: Given a close whose known-issues refusal names three units with their reasons, when it runs with --dry-run, then each unit's id, status and reason is printed in full Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_uncut.py::DryRunUncutTests::test_every_unit_of_a_long_refusal_is_printed_whole`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1058: The close's dry run names a unit the run cannot end over that the real tree answers

- What changed: The close's dry run names a unit the run cannot end over that the real tree answers (2 points).
- Criteria passed:
  - AC1: Given an open run whose every batch unit meets the seal bar on the real tree, when `sprint.py close --dry-run` runs, then its known-issues line names no unit the live predicate answers Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_read_root.py::DryRunReadRootTests::test_the_dry_run_names_no_unit_the_live_predicate_answers`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1107: sprint._end_goals keeps only the first line of a wrapped End goal, so the goal-review brief and the goal trace show Rowan's goals cut off mid-sentence

- What changed: sprint._end_goals keeps only the first line of a wrapped End goal, so the goal-review brief and the goal trace show Rowan's goals cut off mid-sentence (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1399: lane land commits and lands the code, then refuses a self-check missing a required surface, when the builder can no longer be resumed

- What changed: lane land commits and lands the code, then refuses a self-check missing a required surface, when the builder can no longer be resumed (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1400: lane accept takes --reviewer as free text, so a carried unit's re-review under the wrong id strands an APPROVE that only an operator supersession retires

- What changed: lane accept takes --reviewer as free text, so a carried unit's re-review under the wrong id strands an APPROVE that only an operator supersession retires (2 points).
- Criteria passed:
  - AC1: Given a carried unit, when `lane accept` runs without a matching --reviewer, then it defaults to or names the required id. Fails on: an APPROVE stranded under a wrong id. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_carried_reviewer_id.py::CarriedReviewerIdTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1406: lane run accepts a home-isolated unit and hands its worktree builder the main-checkout brief, and 'Isolation: no home' reads as home

- What changed: lane run accepts a home-isolated unit and hands its worktree builder the main-checkout brief, and 'Isolation: no home' reads as home (2 points).
- Criteria passed:
  - AC1: Given a unit with Isolation: home, when `lane run` selects it, then it refuses or runs it in the main checkout, and 'no home' is not home. Fails on: a worktree run. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_home_isolation_lane_run.py::HomeIsolationLaneRunTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1409: lane land's rebase uses --empty=keep --reapply-cherry-picks, so a commit a builder made that main already holds becomes an empty commit

- What changed: lane land's rebase uses --empty=keep --reapply-cherry-picks, so a commit a builder made that main already holds becomes an empty commit (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1413: A Ctrl-C during lane run's 2 s kill grace drops the SIGKILL that follows, so a SIGTERM-ignoring child stages after the run, and nothing pins that SIGKILL

- What changed: A Ctrl-C during lane run's 2 s kill grace drops the SIGKILL that follows, so a SIGTERM-ignoring child stages after the run, and nothing pins that SIGKILL (2 points).
- Criteria passed:
  - AC1: Given a child ignoring SIGTERM and a Ctrl-C in the grace, when lane run exits, then the child is SIGKILLed. Fails on: the child alive. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_kill_grace_interrupt.py::KillGraceInterruptTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1448: lane land spends its full hook run before a rebase conflict, and a replayed generated page merges into drift

- What changed: lane land spends its full hook run before a rebase conflict, and a replayed generated page merges into drift (5 points).
- Criteria passed:
  - AC1: Given a lane whose rebase onto main conflicts, when `lane land` runs, then it refuses before the commit hooks run. Fails on: a hook run spent first. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py::LaneLandReplayTests`
  - AC2: Given two lanes that each regenerated the surface page, when the second lands, then its commit carries the page regenerated over both. Fails on: a drift refusal. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py::LaneLandSurfaceRegenTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1470: lane land runs the full commit hooks, then refuses the rebase over an unstaged author-self-checks.md the builder's self-check left in the worktree

- What changed: lane land runs the full commit hooks, then refuses the rebase over an unstaged author-self-checks.md the builder's self-check left in the worktree (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1477: lane accept --agent on a multi-unit lane charges the builder's whole transcript to each unit, overriding the land's split by points

- What changed: lane accept --agent on a multi-unit lane charges the builder's whole transcript to each unit, overriding the land's split by points (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1491: lane accept on an APPROVE prints that the unit moved to Fixed and then that its return is blocked, when one criterion has no Verify line

- What changed: lane accept on an APPROVE prints that the unit moved to Fixed and then that its return is blocked, when one criterion has no Verify line (2 points).
- Criteria passed:
  - AC1: Given a landed bug in a batch with one criterion that has no Verify line, when `sprint.py lane accept` records an APPROVE for it, then accept refuses before any move, names the criterion, exits non-zero, and the bug's Status and the lane record are as they were. Fails on: the unit moved to Fixed and its return then reported blocked. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_an_approve_on_a_criterion_with_no_verify_line_moves_nothing`
  - AC2: Given the same bug with every criterion carrying a Verify line that passes, when `lane accept` records an APPROVE, then the unit moves to Fixed and its lane is returned in the one command. Fails on: the new check refusing a fully specified unit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_an_approve_with_every_criterion_specified_transitions_and_returns`
  - AC3: Given a unit with one criterion that has no Verify line, when `sprint.py batch add` or `sprint plan` takes it, then the output names the unit and the criterion that has no Verify line. Fails on: the gap first surfacing at accept, after the build. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::UnspecifiedCriterionNamedAtPlanTests::test_batch_add_and_plan_name_a_criterion_with_no_verify_line`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1512: A lane builder's self-check hand-in is refused only after lane land has committed the unit, for surfaces, rulings and mutant results the brief names only in passing

- What changed: A lane builder's self-check hand-in is refused only after lane land has committed the unit, for surfaces, rulings and mutant results the brief names only in passing (5 points).
- Criteria passed:
  - AC1: Given a staged lane whose hand-in holds a claim `critic.py self-check record` refuses (surface 'page prose', ruling 'TRUE in substance' or result 'SURVIVED'), when `sprint.py lane land` runs, then it refuses before any commit, names each refused value with the allowed ones, and main and the worktree are as they were. Fails on: the unit committed and fast-forwarded first and the hand-in refused after. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_hand_in_the_record_would_refuse_stops_the_land_before_the_commit`
  - AC2: Given a lane brief written for a builder, when it is read, then it lists the allowed claim surfaces, rulings and mutant results word for word from the constants `critic.py` checks against. Fails on: a brief that names them in passing, or a list that drifts from what the record accepts. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_brief_lists_the_surfaces_rulings_and_results_the_record_accepts`
  - AC3: Given a docs-only unit whose Affects names a page, when its hand-in makes a claim whose surface is that page's path, then `self-check record` accepts it, and a claim on a page outside the unit's Affects is still refused. Fails on: a unit unable to cite the page its claims live in, or any path at all accepted as a surface. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_record.py::SelfCheckRecordTests::test_a_page_in_the_unit_s_affects_is_a_claim_surface`
  - AC4: Given a staged lane with a hand-in the record accepts, when `lane land` runs, then it commits, fast-forwards main, records the self-check and writes the brief as before. Fails on: the earlier validation refusing or skipping a valid hand-in. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_each_landed_unit_gets_its_self_check_and_brief`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1539: The run report states the effort agents were dispatched at, but a headless lane is never passed that effort

- What changed: The run report states the effort agents were dispatched at, but a headless lane is never passed that effort (5 points).
- Criteria passed:
  - AC1: Given a project with `routing.effort.builder` set to low and a run whose lane ran headless on a command that carried no effort flag, when the report of record is written, then that unit's Effort line does not read as dispatched at low: it says the effort was configured and not applied, with the reason, unless the command did carry it. Fails on: the configured value reported as the effort the agent ran at. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py::ReportEffortTests::test_a_headless_unit_is_never_reported_dispatched_at_an_effort_not_passed`
  - AC2: Given each harness `headless_command` supports and a plan row stamped with an effort, when the lane command is built and the lane row is recorded, then the row records exactly the effort the command carried: the flag and the record together, or neither. Fails on: a lane row recording an effort the command line does not carry, or a flag passed to a harness that does not accept one. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::HeadlessEffortTests::test_the_lane_row_records_the_effort_the_command_carried`
  - AC3: Given a unit dispatched in session at the stamped effort, when the report is written, then its Effort line still reads as dispatched at that effort. Fails on: the correction for headless lanes degrading the line for a unit whose effort was applied. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py::ReportEffortTests::test_an_in_session_unit_still_reads_as_dispatched`
  - AC4: Given `reference-evidence-schema.md`, `reference-config.md` and `reference-sprint.md`, when their accounts of `routing.effort` are read, then each says what a headless lane does with the setting and none describes the reported figure as the effort every agent was spawned at. Fails on: a page still presenting the stamped intent as the fact for a headless lane. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py::ReportEffortDocsTests::test_the_three_pages_say_what_a_headless_lane_does_with_effort`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1582: Once HEAD moves past the close commit, sprint sign skips the whole-tree check, so an uncommitted edit to a unit's file seals with no later run open

- What changed: Once HEAD moves past the close commit, sprint sign skips the whole-tree check, so an uncommitted edit to a unit's file seals with no later run open (3 points).
- Criteria passed:
  - AC1: Given a run closed and committed, then one empty commit on top and no later run open, and an uncommitted edit to a file a batch unit declares, when `sprint.py sign --report <the run's report> --principal <operator>` runs, then it refuses and names the edited file, and seals nothing. Fails on: sign seals the run with the edit still uncommitted. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_uncommitted_edit_after_close.py::SignRefusesUncommittedEditAfterCloseTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1582 (Medium): Once HEAD moves past the close commit, sprint sign skips the whole-tree check, so an uncommitted edit to a unit's file seals with no later run open - deferred, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1590: Once HEAD has moved past the close commit, sprint sign judges the tree against that commit but still re-derives the page from the working tree, so a ruling recorded after the close blocks the seal

- What changed: Once HEAD has moved past the close commit, sprint sign judges the tree against that commit but still re-derives the page from the working tree, so a ruling recorded after the close blocks the seal (3 points).
- Criteria passed:
  - AC1: Given a run closed awaiting signature and a later commit adding a not-stop-ship row to the retro's Known issues carried table, when `sprint.py sign --report <the run's report> --principal <operator>` runs in a clone, then it judges both the tree and the re-derived page against the close commit and seals, with no 'no longer matches what it re-derives to' refusal. Fails on: sign refuses on `issue_detail[0]` because the page is re-derived from the working tree. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_ruling_after_close.py::SignJudgesPageFromCloseCommitTests`
  - AC2: Given the same run where the later commit changes a file the report's page is built from in a way the close did not describe, when `sprint.py sign` runs, then it still refuses on the page that the close commit derives, as a positive control. Fails on: the page check is dropped when sign judges against the close commit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_ruling_after_close.py::SignJudgesPageFromCloseCommitTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1609: A high-risk unit's second review seat defaults to engineering, the seat that built it, so the engineering brief's printed record command is a self-review

- What changed: A high-risk unit's second review seat defaults to engineering, the seat that built it, so the engineering brief's printed record command is a self-review (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1609 (Medium): A high-risk unit's second review seat defaults to engineering, the seat that built it, so the engineering brief's printed record command is a self-review - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1610: lane land's commit timeout kills git but leaves the hooks' test run running orphaned, holding the host's CPU after the land reports nothing committed

- What changed: lane land's commit timeout kills git but leaves the hooks' test run running orphaned, holding the host's CPU after the land reports nothing committed (2 points).
- Criteria passed:
  - AC1: Given a commit-msg hook stub that spawns a long-lived child and a shrunk `COMMIT_TIMEOUT`, when `sprint.py lane land --worktree <wt> --units <id>` runs and the bound fires, then it reports nothing committed and no hook or child process of the commit is left running, so 'were stopped' is true. Fails on: the hook and its children are reparented to init and keep running after the land exits. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1610 (Medium): lane land's commit timeout kills git but leaves the hooks' test run running orphaned, holding the host's CPU after the land reports nothing committed - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1614: lane accept records a second seat's verdict against the unit's saved qa brief, not the brief the verdict file names

- What changed: lane accept records a second seat's verdict against the unit's saved qa brief, not the brief the verdict file names (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1614 (Medium): lane accept records a second seat's verdict against the unit's saved qa brief, not the brief the verdict file names - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1624: Flaky: test_lane_run's timed-out git add test can find index.lock left behind on the gate host

- What changed: Flaky: test_lane_run's timed-out git add test can find index.lock left behind on the gate host (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1624 (Medium): Flaky: test_lane_run's timed-out git add test can find index.lock left behind on the gate host - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1627: When lane land's bound on critic.py brief fires, critic is killed and the mutation runner its replay started is left running

- What changed: When lane land's bound on critic.py brief fires, critic is killed and the mutation runner its replay started is left running (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1627 (Medium): When lane land's bound on critic.py brief fires, critic is killed and the mutation runner its replay started is left running - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG1629: lane land prices a landed lane's tokens from the agent transcript but records no minutes, so every unit with a repair round reads minutes NOT MEASURED in the report

- What changed: lane land prices a landed lane's tokens from the agent transcript but records no minutes, so every unit with a repair round reads minutes NOT MEASURED in the report (2 points).
- Criteria passed:
  - AC1: Given a unit landed, REJECTed and its repair landed with `sprint.py lane land`, when the run is closed, then the unit's Minutes cell shows minutes taken from the builder transcript's first and last message times, split by points as the tokens are, not NOT MEASURED. Fails on: the land records tokens but no `--delegated-minutes`, so the cell reads NOT MEASURED. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_delegated_minutes.py::LaneLandRecordsMinutesTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-21).
- Known issues:
  - BG1629 (Medium): lane land prices a landed lane's tokens from the agent transcript but records no minutes, so every unit with a repair round reads minutes NOT MEASURED in the report - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0154: 1,364,891 priced input-equivalent tokens per gate-cleared point (107,826,355 over 79 point(s)) is 1.71 x the baseline 799,859 per point, the median of the 5 most recent priced runs (RETRO0149, RETRO0150, RETRO0151, RETRO0152, RETRO0153), over 1.5 x. Per unit (priced span): BG0983 81,757,212; BG0985 70,914,462; BG0987 81,814,720; BG1021 29,881,394; BG1051 30,136,217; BG1058 31,414,144; BG1400 69,170,973; BG1406 67,767,986; BG1413 44,820,462; BG1448 67,767,986; BG1491 69,170,973; BG1512 67,767,986; BG1539 67,767,986; BG1582 71,037,848; BG1590 71,037,848; BG1610 75,131,048; BG1629 104,051,439; BG0981 57,172,993; BG0961 NOT MEASURED; BG1023 NOT MEASURED; BG0954 NOT MEASURED; BG0956 NOT MEASURED; BG1107 NOT MEASURED; BG1399 NOT MEASURED; BG1409 NOT MEASURED; BG1614 NOT MEASURED; BG1624 NOT MEASURED; BG1627 NOT MEASURED; BG1609 NOT MEASURED; BG1470 NOT MEASURED; BG1477 NOT MEASURED; unattributed remainder 0, clamped from -1,050,757,322: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-22 over fingerprint 125fd680af35edeb.
- Report: RPT0040.

### BG0970: `critic.py brief` says nothing when the unit's Affects carry uncommitted changes, though it sends the reviewer to an isolated worktree that cannot see them

- What changed: `critic.py brief` says nothing when the unit's Affects carry uncommitted changes, though it sends the reviewer to an isolated worktree that cannot see them (2 points).
- Criteria passed:
  - AC1: `critic.py brief` on a unit whose Affects hold uncommitted changes names those paths on stderr and says an isolated reviewer will not see them Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_uncommitted_affects.py -k brief_warns_on_uncommitted_affects`
  - AC2: A brief over a clean tree prints no such warning Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_uncommitted_affects.py -k brief_on_a_clean_tree_is_silent`
  - AC3: The brief records the commit it was cut at, so a verdict can be matched to the revision it judged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_uncommitted_affects.py -k brief_records_its_commit`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG0982: critic brief's diff scope is the unit's Affects only - files the unit changed but did not declare are invisible to the reviewer

- What changed: critic brief's diff scope is the unit's Affects only - files the unit changed but did not declare are invisible to the reviewer (3 points).
- Criteria passed:
  - AC1: For a unit whose commits since the run's base change a file its Affects does not declare, `critic.py brief` names that file in a 'changed but not declared' block in the brief the reviewer reads Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_undeclared_changes.py -k undeclared_change_is_named`
  - AC2: A unit whose changes all sit inside its Affects gets no such block Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_undeclared_changes.py -k declared_changes_print_no_block`
  - AC3: The brief's diff scope stays the unit's Affects; the block informs the reviewer and suggests correcting Affects, it does not widen the bounded review Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_undeclared_changes.py -k diff_scope_stays_bounded`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG0999: Caller-check cannot resolve a skill script named as the consumer

- What changed: Caller-check cannot resolve a skill script named as the consumer (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1012: The sprint checklist reads a run only from .local, so in any other clone a signed run's rows read 'no run record could be read'

- What changed: The sprint checklist reads a run only from .local, so in any other clone a signed run's rows read 'no run record could be read' (2 points).
- Criteria passed:
  - AC1: `sprint_report.py checklist --id <retro>` in a clean clone holding the run's committed record reads that record, so no row says no run record could be read Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_checklist_reads_tracked_record.py::ChecklistTrackedRecordTests::test_a_clean_clone_reads_the_committed_run`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1050: A reviewer id carrying a carriage return or line separator tears its own verdict row

- What changed: A reviewer id carrying a carriage return or line separator tears its own verdict row (2 points).
- Criteria passed:
  - AC1: Given a delivery verdict whose reviewer id carries a carriage return, a form feed and U+2028, when it is recorded and the ledger read back, then the row reads whole with its reviewer folded to spaces. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_clean_line_breaks.py::CleanLineBreakTests::test_a_reviewer_id_with_every_splitlines_break_reads_back_whole`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1059: A retro's Batch field is never compared with the run's batch, so a unit added after the retro was scaffolded is left out of the run's measurement and its close accounting

- What changed: A retro's Batch field is never compared with the run's batch, so a unit added after the retro was scaffolded is left out of the run's measurement and its close accounting (3 points).
- Criteria passed:
  - AC1: With a retro naming a run whose batch holds a unit its Batch field omits, `retro.py validate` and the close's retro-validate step refuse, naming the omitted id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro_batch_matches_run.py -k omitted_unit_is_refused`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1060: retro extract starts a new project lessons log when the committed one is missing, though the committed digest lists the lessons that log holds

- What changed: retro extract starts a new project lessons log when the committed one is missing, though the committed digest lists the lessons that log holds (2 points).
- Criteria passed:
  - AC1: With retros/LESSONS.md absent and LESSONS-SUMMARY.md listing lessons, `retro.py extract` writes no log and names the missing log and the digest's count Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_extract_needs_the_log.py -k extract_refuses_to_start_a_log_the_digest_outlives`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1108: A carried unit whose repair landed before the new run's base has an empty review diff, so its redelivery review cannot block

- What changed: A carried unit whose repair landed before the new run's base has an empty review diff, so its redelivery review cannot block (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1120: A self-check record reads an author's own edit made in a merge commit as another unit's, so the brief gate admits a changed diff in a project that merges

- What changed: A self-check record reads an author's own edit made in a merge commit as another unit's, so the brief gate admits a changed diff in a project that merges (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1124: critic.py brief's practice and claim-inventory refusals read the whole brief, so the unit diff US1094 embeds can satisfy them, and a unit whose own commit removes a practice gets its brief issued

- What changed: critic.py brief's practice and claim-inventory refusals read the whole brief, so the unit diff US1094 embeds can satisfy them, and a unit whose own commit removes a practice gets its brief issued (2 points).
- Criteria passed:
  - AC1: Given a brief whose practices block is missing a practice and whose unit diff quotes that practice's text, when the brief is issued, then it is refused naming the practice Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_checks_ignore_the_diff.py::BriefChecksIgnoreTheDiffTests::test_a_practice_quoted_only_in_the_diff_does_not_satisfy_the_check`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1125: The review brief's unit diff is the whole run's diff over the unit's files, not the unit's own change, so on a shared file the 400-line cap is spent on other units' work and the unit's own hunks are cut

- What changed: The review brief's unit diff is the whole run's diff over the unit's files, not the unit's own change, so on a shared file the 400-line cap is spent on other units' work and the unit's own hunks are cut (3 points).
- Criteria passed:
  - AC1: Given two units' commits to one Affects file since the run's base, when one is briefed, then its UNIT DIFF holds only the hunks of commits naming that unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_unit_diff_is_the_units_own.py::UnitDiffOwnTests::test_the_diff_holds_only_the_units_own_commits`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1229: critic.py's self-check and verdict records refuse shapes authors and reviewers write naturally, and record has no dry run

- What changed: critic.py's self-check and verdict records refuse shapes authors and reviewers write naturally, and record has no dry run (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1265: Reviewers' throwaway copies of the repository are never removed and carry no history, so they fill the temp quota and fail history-dependent tests each reviewer must then triage

- What changed: Reviewers' throwaway copies of the repository are never removed and carry no history, so they fill the temp quota and fail history-dependent tests each reviewer must then triage (2 points).
- Criteria passed:
  - AC1: Given the shipped `sdlc-reviewer` definition and this repository's copy, when each is read, then it tells the reviewer to mutate in a detached `git worktree add` under the scratchpad, to run suites the way the project's gate runs them, and to remove the worktree with `git worktree remove --force` before handing back. Fails on: any of the three instructions absent, or the two copies differing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_reviewer_mutates_in_a_worktree_and_removes_it`
  - AC2: Given a unit briefed with `critic.py brief`, when the mutation-pass text is read, then it names the detached worktree as the place to mutate and its removal before the verdict. Fails on: a brief that leaves the clean-up unstated or still allows an archive copy. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefStatesTheIsolatedCheckoutRuleTests::test_the_brief_tells_the_reviewer_to_remove_its_worktree`
  - AC3: Given a detached worktree under the scratchpad still registered with the repository, when `critic.py record` records a verdict, then it names that worktree, and with none registered it says nothing. Fails on: a leftover worktree passing in silence, or the record being refused over it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::RecordTests::test_record_names_a_leftover_scratch_worktree`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1332: No command writes a retro's 'Known issues carried' rows, so the orchestrator types them by hand and run nine's two late rows landed outside the table

- What changed: No command writes a retro's 'Known issues carried' rows, so the orchestrator types them by hand and run nine's two late rows landed outside the table (2 points).
- Criteria passed:
  - AC1: Given a run that raised two open bugs, and a retro whose accuracy section follows its 'Known issues carried' table, when `retro.py known-issues --write --retro <id>` is run, then one row per bug is inside the table and the close's known-issues reader returns both. Fails on: a row written after a later section, which the report reads as unruled. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::KnownIssuesWriteTests::test_one_row_per_open_bug_of_the_run_is_written_inside_the_table`
  - AC2: Given a table that already holds one of those bugs with a ruling, when the command is run again, then that ruling is kept word for word, no row is doubled, and the new row is left for the operator to rule. Fails on: a recorded ruling overwritten, or a second run duplicating rows. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::KnownIssuesWriteTests::test_a_recorded_ruling_is_kept_and_a_second_run_adds_nothing`
  - AC3: Given a bug of the run that is Fixed, and an open bug whose Raised-in-batch names another run, when the command is run, then neither gets a row. Fails on: a closed bug or another run's finding carried into this retro. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::KnownIssuesWriteTests::test_a_closed_bug_and_another_runs_bug_get_no_row`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1436: A lesson class recorded with no run open retires at the next close in a clone with more than the quiet-run count of archived runs, from class-add and from retro extract alike

- What changed: A lesson class recorded with no run open retires at the next close in a clone with more than the quiet-run count of archived runs, from class-add and from retro extract alike (2 points).
- Criteria passed:
  - AC1: Given six archived runs and no open run, when a class is recorded by class-add or by retro extract and the next run closes without a hit, then the class is still active. Fails on: it retiring at that close. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lesson_no_run_retire.py::NoRunRetireTests`
  - AC2: Given class-add with any one required field blank, or an unreadable run state, when it runs, then it refuses and the store is byte-identical. Fails on: any field accepted blank. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lesson_no_run_retire.py::ClassAddRefusalTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1463: retro.py seats drops an Escaped-via bug silently when its unit's approval names no seat, has only a REJECT, or post-dates the bug

- What changed: retro.py seats drops an Escaped-via bug silently when its unit's approval names no seat, has only a REJECT, or post-dates the bug (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1465: retro.py seat_misses reads each cited unit's file uncached, so an unbounded window does not finish in ten minutes

- What changed: retro.py seat_misses reads each cited unit's file uncached, so an unbounded window does not finish in ten minutes (2 points).
- Criteria passed:
  - AC1: Given a window of many bugs that each cite the same reviewed units, when `seat_misses` runs, then each distinct unit id is resolved to its file at most once in the call, however many bugs cite it. Fails on: one `sdlc_md.find_by_id` lookup per bug per cited unit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro_seat_misses.py::SeatMissTests::test_each_cited_unit_is_resolved_once_per_call`
  - AC2: Given the same window, when `retro.py seats` runs, then the seats charged, the shared Affects files named and the uncharged list equal those of a lookup made per bug. Fails on: a cached lookup that returns a stale or wrong unit file, or drops a charge. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro_seat_misses.py::SeatMissTests::test_the_charges_are_unchanged_by_the_single_lookup`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1482: A build-injected lesson class can no longer retire, so once more than INJECT_MAX build classes are live the digest cap drops the oldest builder traps

- What changed: A build-injected lesson class can no longer retire, so once more than INJECT_MAX build classes are live the digest cap drops the oldest builder traps (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1483: A run's repeat of a lesson class is counted only from a cited REJECT or retro Try item, so a repeat caught by the land or the push gate goes unrecorded

- What changed: A run's repeat of a lesson class is counted only from a cited REJECT or retro Try item, so a repeat caught by the land or the push gate goes unrecorded (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1492: Nothing stops the orchestrator committing a reviewer's half-written verdict: git add of the records sweeps in a verdict file still being written

- What changed: Nothing stops the orchestrator committing a reviewer's half-written verdict: git add of the records sweeps in a verdict file still being written (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1534: TS0002 marks four matrix rows Pass against tests that no longer exist, and ts-check reports no finding

- What changed: TS0002 marks four matrix rows Pass against tests that no longer exist, and ts-check reports no finding (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - BG1682 (Medium): BG1534 did not converge in review: round 2 REJECT findings - deferred, ruled by orchestrator.
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1578: The weekly corpus verify of 2026-11-16 read US0926 AC1 and US0996 AC3 red on CI, and both pass locally at HEAD

- What changed: The weekly corpus verify of 2026-11-16 read US0926 AC1 and US0996 AC3 red on CI, and both pass locally at HEAD (2 points).
- Criteria passed:
  - AC1: Given a corpus verify run in which a criterion is red, when `bash tools/verify-corpus.sh full` runs, then the job output prints that criterion's id and the verifier's own output under it, so the red can be read without re-running. Fails on: the red criteria named only by id, with no detail in the log. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_corpus_verify_red_detail.py::CorpusVerifyRedDetailTests`
  - AC2: Given US0926 AC1's migrate.py check on a runner slower than the workstation, when `python3 .claude/skills/sdlc-studio/scripts/verify_ac.py run --id US0926` runs, then the check's time budget is the one the runner's measured speed sets, and it passes within it. Fails on: a fixed budget that timed out once under load. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_corpus_verify_red_detail.py::CorpusVerifyBudgetTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - BG1578 (Medium): The weekly corpus verify of 2026-11-16 read US0926 AC1 and US0996 AC3 red on CI, and both pass locally at HEAD - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1623: sprint drive and drive step: an oversized brief exits 2 after work ran, a refused paperwork commit re-runs to exit 0, any agent id is accepted as the reviewer, and several guards have no test

- What changed: sprint drive and drive step: an oversized brief exits 2 after work ran, a refused paperwork commit re-runs to exit 0, any agent id is accepted as the reviewer, and several guards have no test (5 points).
- Criteria passed:
  - AC1: Given a unit with a written verdict whose builder has agent id B, when `sprint.py drive step --after B` runs, then it exits non-zero naming the builder and records no reviewer; an id no brief names is refused the same way. Fails on: the builder or any unknown id recorded as the reviewer. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py::DriveStepReviewerTests`
  - AC2: Given a wave whose paperwork commit was refused, when `sprint.py drive` is run again, then it stops naming the refused commit and exits non-zero, not 0 with the paperwork uncommitted. Fails on: a re-run exiting 0 over uncommitted paperwork. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py::DriveRerunAfterRefusedPaperworkTests`
  - AC3: Given a brief over the size limit, when `sprint.py drive` runs, then it refuses before build, or its help states that exit 2 can follow work that ran, matching the behaviour; swapping the return and paperwork steps, the return-step stop, the landing lock and the shared-file hold each fail a test. Fails on: exit 2 after build and land ran, against help saying nothing ran. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py::DriveGuardCoverageTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - BG1623 (Medium): sprint drive and drive step: an oversized brief exits 2 after work ran, a refused paperwork commit re-runs to exit 0, any agent id is accepted as the reviewer, and several guards have no test - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1626: drive step names lane accept as the resume of a warning stop at accept, which lane accept refuses because the verdict is already recorded

- What changed: drive step names lane accept as the resume of a warning stop at accept, which lane accept refuses because the verdict is already recorded (2 points).
- Criteria passed:
  - AC1: Given a unit whose APPROVE accept stopped on a warning under `sprint.py drive step`, when the resume command the step prints is run, then it succeeds and resumes from the recorded accept, as `sprint.py drive` does. Fails on: the printed `lane accept` exiting 2 with 'a verdict file is recorded once'. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_step_accept_resume.py::DriveStepAcceptResumeTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - BG1626 (Medium): drive step names lane accept as the resume of a warning stop at accept, which lane accept refuses because the verdict is already recorded - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG1628: critic.py record escapes a verdict's underscores but not its asterisks, so a ledger row reads a glob such as `name_*` or `other_*` as emphasis and markdownlint (MD037) refuses the commit

- What changed: critic.py record escapes a verdict's underscores but not its asterisks, so a ledger row reads a glob such as `name_*` or `other_*` as emphasis and markdownlint (MD037) refuses the commit (2 points).
- Criteria passed:
  - AC1: Given a verdict whose findings say `a_* or b_*` outside backticks, when `critic.py record` writes it and markdownlint runs on sdlc-studio/reviews/critic-verdicts.md, then the row passes MD037 and reads back as the original text, asterisks and underscores intact. Fails on: `a\_* or b\_*` read as emphasis, refusing the commit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_asterisk_escape.py::CriticRecordAsteriskEscapeTests`
  - AC2: Given the ledger's markdownlint disable line, when markdownlint runs on the ledger, then MD037 is no longer disabled and the ledger still passes. Fails on: MD037 disabled as an interim. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_asterisk_escape.py::CriticLedgerMd037Tests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-22).
- Known issues:
  - BG1628 (Medium): critic.py record escapes a verdict's underscores but not its asterisks, so a ledger row reads a glob such as `name_*` or `other_*` as emphasis and markdownlint (MD037) refuses the commit - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0155: 1,774,629 priced input-equivalent tokens per gate-cleared point (117,125,516 over 66 point(s)) is 1.84 x the baseline 964,368 per point, the median of the 5 most recent priced runs (RETRO0150, RETRO0151, RETRO0152, RETRO0153, RETRO0154), over 1.5 x. Per unit (priced span): BG0970 61,456,467; BG0982 61,987,305; BG1012 59,417,560; BG1050 28,131,437; BG1059 81,069,112; BG1060 81,132,710; BG1124 65,884,429; BG1125 51,474,154; BG1265 51,492,312; BG1332 81,319,672; BG1436 81,439,705; BG1465 81,728,880; BG1578 52,507,288; BG1623 72,357,955; BG1626 72,484,236; BG1628 39,338,283; BG1700 50,797,851; BG1701 50,988,895; BG1702 51,071,907; BG1534 NOT MEASURED; BG0999 NOT MEASURED; BG1108 NOT MEASURED; BG1120 NOT MEASURED; BG1463 NOT MEASURED; BG1482 NOT MEASURED; BG1483 NOT MEASURED; BG1229 NOT MEASURED; BG1492 NOT MEASURED; unattributed remainder 0, clamped from -1,058,954,642: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint 60ac2d7a65abc6b1.
- Report: RPT0041.

### BG0948: A migrating project cannot baseline pre-existing placeholder findings, and v3 ids can never be baselined

- What changed: A migrating project cannot baseline pre-existing placeholder findings, and v3 ids can never be baselined (3 points).
- Criteria passed:
  - AC1: `validate.py check --emit-baseline` can produce the `ID:{{token}}` placeholder baseline record from the checker's own output, redirectable separately from the criteria record Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PlaceholderBaselineTests::test_emit_baseline_emits_the_placeholder_record`
  - AC2: A placeholder finding in a v3-id artefact (`US-01JQK3F8`) listed in the placeholder baseline is reported as a warning, not an error Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PlaceholderBaselineTests::test_a_v3_placeholder_in_the_baseline_is_a_warning`
  - AC3: A placeholder token absent from the baseline still errors, in an artefact whose other tokens are baselined Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PlaceholderBaselineTests::test_a_new_placeholder_beside_baselined_ones_still_errors`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG0959: The engagement floor rejects a ULID adopt_after cutoff and tells you to set a sequential one

- What changed: The engagement floor rejects a ULID adopt_after cutoff and tells you to set a sequential one (2 points).
- Criteria passed:
  - AC1: A ULID `adopt_after` exempts an earlier-bucket unit and still judges a later one, and does not raise Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::CutoffTests::test_id_at_or_below_cutoff_is_exempt_for_a_v3_ulid`
  - AC2: `engagement_floor.py check` on a schema-v3 fixture whose `adopt_after` is a ULID exits without a traceback, grandfathers the earlier-bucket shipped units and still reports a later one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::CutoffTests::test_check_honours_a_ulid_cutoff_through_the_cli`
  - AC3: A numeric `adopt_after` judges exactly as today, and the remedy text names a v3 id as a legal cutoff beside the integer and the prefixed sequential id Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::CutoffTests::test_a_numeric_cutoff_is_unchanged_and_the_remedy_names_a_v3_id`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG0968: CI runs tools/tests in the same step as the skill suite, so a red skill suite hides every tools/tests failure

- What changed: CI runs tools/tests in the same step as the skill suite, so a red skill suite hides every tools/tests failure (1 point).
- Criteria passed:
  - AC1: A failing skill suite no longer prevents tools/tests from running in the same workflow run, and both results are reported Verify: `pytest tools/tests/test_ci_suites_unchained.py -k tools_tests_run_when_the_skill_suite_fails`
  - AC2: A test fails if the workflow again runs the two suites so that one's failure stops the other Verify: `pytest tools/tests/test_ci_suites_unchained.py -k suites_are_not_chained`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG0995: refine leaves the bold **ACn** label in seeded AC headings, so a request written by the skill's own filer seeds '### AC1: **AC1** ...' (BG0291 incomplete)

- What changed: refine leaves the bold **ACn** label in seeded AC headings, so a request written by the skill's own filer seeds '### AC1: **AC1** ...' (BG0291 incomplete) (1 point).
- Criteria passed:
  - AC1: Refining a request whose criteria are written `**ACn** text` or `**ACn:** text` seeds headings `### ACn: text` with no duplicated label, and the BG0291 forms still strip Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine_bold_ac_label.py -k every_filer_form_strips`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG0997: A per-unit engagement-floor waiver pasted with the dashed v3 id does not waive the unit

- What changed: A per-unit engagement-floor waiver pasted with the dashed v3 id does not waive the unit (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1417: CI's lint.yml sets up Node 20 while markdownlint-cli and markdownlint declare node >=22, so the gap is invisible until a dependency uses a Node 22 API

- What changed: CI's lint.yml sets up Node 20 while markdownlint-cli and markdownlint declare node >=22, so the gap is invisible until a dependency uses a Node 22 API (2 points).
- Criteria passed:
  - AC1: Given lint.yml and package-lock.json, when compared, then the Node version meets every engines requirement. Fails on: Node 20 against a node >=22 engine. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ci_node_version.py::CiNodeVersionTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1452: reconcile derives a request Complete when every child of a partial refine resolves, though its unrefined criteria are undelivered

- What changed: reconcile derives a request Complete when every child of a partial refine resolves, though its unrefined criteria are undelivered (2 points).
- Criteria passed:
  - AC1: Given a request refined in part, when all its children resolve, then reconcile does not derive it Complete and names the criteria still unrefined. Fails on: a derived Complete. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine_partial.py::RefinePartialTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1475: sprint close --dry-run takes about half an hour and prints nothing until it ends, mostly one git log per artefact in the review-current check

- What changed: sprint close --dry-run takes about half an hour and prints nothing until it ends, mostly one git log per artefact in the review-current check (3 points).
- Criteria passed:
  - AC1: Given a repository of many tracked artefacts, when `review_prep.staleness` runs, then the number of git processes it starts does not grow with the number of artefacts. Fails on: one `git log -1` per artefact. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::StalenessTests::test_the_git_calls_do_not_grow_with_the_artefacts`
  - AC2: Given tracked artefacts committed at different times and one untracked artefact, when `review_prep.staleness` runs, then each tracked record carries its own last commit time with method git and the untracked one its file time with method mtime. Fails on: the single pass giving a file another file's time, or losing the untracked fallback. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::StalenessTests::test_the_single_pass_reads_each_files_own_commit_time`
  - AC3: Given an open run, when `sprint.py close --dry-run` runs, then it prints a line naming each close step as that step starts, before the step's result. Fails on: no output until the verdict, so a slow close cannot be told from a hung one. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseProgressTests::test_the_close_names_each_step_as_it_starts`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1707 (Medium): BG1475 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1510: The generated release pages and the evidence pack lag every signature and filing after the cut, and the release-gate workflow names no step to regenerate them before the tag

- What changed: The generated release pages and the evidence pack lag every signature and filing after the cut, and the release-gate workflow names no step to regenerate them before the tag (2 points).
- Criteria passed:
  - AC1: Given a release cut whose generated evidence page was written before a later run report was signed, when `release_cut.py tag-check` judges the commit, then it refuses, names the page and the report it does not carry, and prints the command that regenerates it. Fails on: a tag whose evidence page names an earlier last report. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::GeneratedPagesFreshTests::test_tag_check_refuses_an_evidence_page_that_lags_a_later_signature`
  - AC2: Given a cut whose version has no evidence pack, or one built before the records it summarises last changed, when `tag-check` runs, then it refuses naming the pack and the `evidence-pack` command. Fails on: a release tagged with no pack written, as 6.4 nearly was. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::GeneratedPagesFreshTests::test_tag_check_refuses_a_missing_or_stale_evidence_pack`
  - AC3: Given the pages and the pack regenerated from the records at the commit, with the gate green on it, when `tag-check` runs, then it passes. Fails on: the freshness check refusing a correctly regenerated release. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::GeneratedPagesFreshTests::test_tag_check_passes_once_the_pages_and_pack_are_regenerated`
  - AC4: Given the shipped release-gate workflow template, when it is read, then it carries a pre-tag step to regenerate the evidence page, the known-issues page and the evidence pack after the last signature and filing, naming `tag-check` as what refuses a stale one. Fails on: the refusal existing with no step in the workflow that tells the operator when to regenerate. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::GeneratedPagesFreshTests::test_the_release_gate_workflow_names_the_pre_tag_regeneration_step`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1532: The TRD atomic-write guarantee for shared files is false for the signed report, story files and others

- What changed: The TRD atomic-write guarantee for shared files is false for the signed report, story files and others (5 points).
- Criteria passed:
  - AC1: Given a signed run report on disk, when `sprint_report.py` rewrites the report JSON and its Markdown twin and the write is interrupted before it completes, then both files still hold their previous content in full. Fails on: a truncated or half-written report left where a signature is recorded. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportWriteIsAtomicTests::test_an_interrupted_write_leaves_the_previous_report_whole`
  - AC2: Given the scripts under `.claude/skills/sdlc-studio/scripts`, when they are scanned for whole-file rewrites of tracked workspace paths, then every site goes through `sdlc_md.atomic_write`, sits on the explicit allowlist of scratch or untracked targets, or sits on the separate not-yet-moved list that `sdlc-studio/trd.md` names with each writer's reason (D0587; the moves are BG1712), and the story Verified rewrite in `verify_ac.py`, `write_project_file` in `lessons.py`, the epic rewrite in `artifact.py` and the artefact stamp in `github_sync.py` are on neither list because each now goes through `sdlc_md.atomic_write`. Fails on: a whole-file rewrite of a committed file that bypasses the atomic helper. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests::test_no_tracked_workspace_file_is_rewritten_with_write_text`
  - AC3: Given a script fixture with a planted truncating `write_text` on a tracked workspace path, when the same scan runs over it, then it names that site; the same write to a scratch path on the allowlist is not named. Fails on: a scan that cannot see the defect it exists to catch. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests::test_the_sweep_catches_a_planted_truncating_write`
  - AC4: Given rule 5 of the script contract and the scripts row of the component table in `sdlc-studio/trd.md`, when they are read, then a shared file is defined as any tracked workspace file a script rewrites whole, and every writer left outside the guarantee is listed with its reason. Fails on: the guarantee stated with no definition of a shared file, or the ledgers still called the one exception while others exist. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_a_shared_file_is_defined_and_every_exception_is_listed`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1714 (Medium): BG1532 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1537: validate personas passes an unfilled copy of the persona template, and status then reports personas present

- What changed: validate personas passes an unfilled copy of the persona template, and status then reports personas present (3 points).
- Criteria passed:
  - AC1: Given a scratch root whose only persona card is a byte-for-byte copy of `persona-template.md`, when `validate.py --root <root> personas` runs, then it warns naming the file and each section that holds only template placeholders, and does not print 'personas look well-formed.'. Fails on: a clean pass over an unfilled template. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PersonaWellFormedTests::test_a_verbatim_template_copy_warns_on_each_unfilled_section`
  - AC2: Given the same card, whose cast-role cell is still the template's list of all six roles, when the personas check runs, then the missing-cast-role warning fires and the card is not counted as a declared Primary. Fails on: `_persona_cast_role` reading the unfilled list as Primary. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PersonaWellFormedTests::test_the_template_role_list_is_not_a_declared_cast_role`
  - AC3: Given a filled persona card beside the template copy, when the personas check runs, then the filled card draws no warning and the findings on the copy are warnings, not errors. Fails on: a placeholder warning on a filled card, or the advisory check turned blocking. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PersonaWellFormedTests::test_a_filled_card_beside_it_passes_clean_and_the_check_stays_advisory`
  - AC4: Given two Primary persona cards that are both unfilled copies of `persona-template.md`, so each Quick Reference `Interface` cell still holds the template's placeholder, when the personas check runs, then no error says the two Primaries declare the same Interface: a placeholder Interface is no Interface, as a placeholder cast-role cell is no role. Fails on: the shared-Interface error over two template placeholders, or a real shared Interface no longer erroring. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py -k placeholder_interface`
  - AC5: Given a scratch root whose only persona card is a byte-for-byte copy of `persona-template.md` and no registry entry, when `status.py` gathers requirements, then `personas` reads no (`personas=no` in the human line), and a root holding one filled card reads yes. Fails on: `personas_present` counting an unfilled template copy as a declared persona. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py -k status_personas_template_copy`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1541: Filing accepts a Shipped-in release by its CHANGELOG heading that escape.py trace then refuses as not a git tag

- What changed: Filing accepts a Shipped-in release by its CHANGELOG heading that escape.py trace then refuses as not a git tag (3 points).
- Criteria passed:
  - AC1: Given a project tagged v6.4.0 whose CHANGELOG.md carries a [6.4.0] heading, when a bug is filed with `--escaped --shipped-in 6.4.0` and `escape.py trace` is then run on it, then the bug's Shipped-in holds the tag spelling v6.4.0 and the trace reads the release instead of exiting 2. Fails on: filing storing a release name the trace refuses as not a git tag. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_escape_trace.py::EscapeTraceTests::test_a_bug_filed_by_the_changelog_spelling_of_a_tag_is_traced`
  - AC2: Given a version that has a CHANGELOG.md heading and no git tag in either spelling, when a bug is filed with `--escaped --shipped-in` naming it, then filing refuses, saying the trace needs a tag, and writes nothing; the same filing against a tagged version is accepted. Fails on: an escape record stored that can never be traced. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_escape_fields.py::BugEscapeFieldTests::test_a_changelog_heading_with_no_tag_behind_it_is_refused`
  - AC3: Given `--escaped-via` naming a story or bug on disk that the commits of the named release do not ship, when the bug is filed, then the filer prints a note naming the unit and the release, or its help and `reference-scripts-review.md` state that the trace's confirm step accepts only a unit that release shipped. Fails on: filing accepting silently a unit the confirm step will refuse, with the rule written nowhere. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::EscapedViaOutsideTheReleaseTests::test_a_unit_the_release_did_not_ship_is_not_accepted_silently`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1542: release_cut.py tag-check passes a symbolic ref recorded green at one commit and checked at another

- What changed: release_cut.py tag-check passes a symbolic ref recorded green at one commit and checked at another (2 points).
- Criteria passed:
  - AC1: Given a throwaway repository with no remote where the gate was recorded green with `--commit HEAD` and a second commit was then made, when `release_cut.py tag-check --commit HEAD` runs, then it refuses, naming the first commit as the one the gate ran on. Fails on: 'green on HEAD' matching a tree the gate never ran on. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::TagCheckResolvesCommitsTests::test_a_symbolic_ref_recorded_at_one_commit_is_refused_at_another`
  - AC2: Given `record-green` called with a symbolic ref or an abbreviated sha, when the stamp is read, then it holds the full commit sha; and `tag-check` given an abbreviated sha of that same commit is allowed. Fails on: an unresolved name stored in the stamp, or a false refusal of the same commit spelt differently. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::TagCheckResolvesCommitsTests::test_both_sides_are_compared_as_full_shas`
  - AC3: Given an argument git cannot resolve to a commit, when `record-green` or `tag-check` is run with it, then the verb refuses naming the argument and `record-green` writes no stamp. Fails on: a stamp holding a name that is not a commit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::TagCheckResolvesCommitsTests::test_an_unresolvable_commit_is_refused_and_stamps_nothing`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1544: changelog-cut reports nothing cut after it has already folded and deleted every pending fragment

- What changed: changelog-cut reports nothing cut after it has already folded and deleted every pending fragment (2 points).
- Criteria passed:
  - AC1: Given a CHANGELOG.md with an Unreleased section and a [1.0.0] section, and one pending fragment under changelog.d, when `release_cut.py changelog-cut --version 1.0.0` runs, then it refuses with exit 2 and CHANGELOG.md and the fragment file are byte for byte as they were. Fails on: a refused cut that folded the fragment into Unreleased and deleted it while reporting nothing cut. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::ChangelogCutTests::test_a_refused_second_cut_leaves_the_changelog_and_fragments_untouched`
  - AC2: Given a CHANGELOG.md with no Unreleased section and one pending fragment, when `changelog-cut` runs, then it refuses and both the changelog and the fragment are unchanged. Fails on: the fragment consumed before the missing section is noticed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::ChangelogCutTests::test_a_cut_with_no_unreleased_section_consumes_no_fragment`
  - AC3: Given the first fixture, when the cut is made as version 1.1.0, then the fragment is folded, its file is removed and the new section carries its entry. Fails on: the reordered checks stopping a cut that should go ahead. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_cut.py::ChangelogCutTests::test_a_new_version_still_folds_the_pending_fragment`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1545: The tag push gate never compares the pushed tag name with the version the tagged tree declares

- What changed: The tag push gate never compares the pushed tag name with the version the tagged tree declares (3 points).
- Criteria passed:
  - AC1: Given a clone whose version homes declare 6.4.0 and a tag named v6.5.0 on that commit, when the pre-push hook is fed the ref line for refs/tags/v6.5.0 with the gate lanes stubbed green, then it refuses the push, saying the tag names 6.5.0 and the tagged tree declares 6.4.0. Fails on: exit 0 for a tag whose name the tree does not declare. Verify: `pytest tools/tests/test_pre_push_hook.py::TagNameMatchesTheTreeTests::test_a_tag_naming_another_version_is_refused`
  - AC2: Given the same clone, when the hook is fed a tag named v6.4.0 on that commit, or a branch push, then the new check passes it. Fails on: a matching tag or an ordinary branch push refused by the name check. Verify: `pytest tools/tests/test_pre_push_hook.py::TagNameMatchesTheTreeTests::test_a_matching_tag_and_a_branch_push_pass`
  - AC3: Given `tools/check_versions.py` called with an expected version and a commit to read, when the version homes at that commit all declare the expected version, then it exits 0, and when any home declares another or the homes disagree, it exits non-zero naming the home. Fails on: the option reading the working tree instead of the commit, or passing a home that declares a different version. Verify: `pytest tools/tests/test_check_versions.py::ExpectedVersionTests::test_an_expected_version_is_compared_with_every_home_at_the_named_commit`
  - AC4: Given a tagged commit whose docs/known-issues.md is headed for a series other than the tag's, when the hook is fed that tag, then the push is refused naming both series. Fails on: a tag that publishes another release's disclosure page. Verify: `pytest tools/tests/test_pre_push_hook.py::TagNameMatchesTheTreeTests::test_a_known_issues_page_for_another_series_is_refused`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1549: The public why page says a bug reaches Fixed only when its criteria pass, but the gate accepts a Verify line never run

- What changed: The public why page says a bug reaches Fixed only when its criteria pass, but the gate accepts a Verify line never run (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1550: Public docs say the evidence pack refuses to name an agent as accountable, but the check is a word match on agent

- What changed: Public docs say the evidence pack refuses to name an agent as accountable, but the check is a word match on agent (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1551: EP0246 stands at Done with all four stories Superseded, and reconcile detect reports no drift on a terminal epic

- What changed: EP0246 stands at Done with all four stories Superseded, and reconcile detect reports no drift on a terminal epic (3 points).
- Criteria passed:
  - AC1: Given a fixture epic at Done whose declared children are all Superseded, when `reconcile.py detect` runs, then it reports a drift item naming the epic as Done where its children derive Superseded. Fails on: zero drift items over a terminal epic that no child delivered. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicStatusStaleTests::test_a_done_epic_over_all_superseded_children_is_drift`
  - AC2: Given a fixture epic at Done with at least one Done child, when `detect` runs, then no drift item names it. Fails on: every terminal epic with a ruled-out child reported. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicStatusStaleTests::test_a_done_epic_over_a_delivered_child_is_not_drift`
  - AC3: Given the first fixture, when `reconcile.py` applies its fixes, then the epic's Status line is left as written and the item stays reported. Fails on: a terminal status that may record a ruling rewritten unasked. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicStatusStaleTests::test_apply_reports_a_terminal_epic_and_does_not_rewrite_it`
  - AC4: Given the corpus after the fix, when EP0246 and CR0561 are read, then EP0246 reads Superseded naming US0908, or names the decision that keeps it Done, and CR0561's Revision History carries a row recording its completion and what delivered it. Fails on: a request reading as delivered by an epic none of whose stories was built, with no row saying how. Verify: `shell grep -q '^> \*\*Status:\*\* Superseded' sdlc-studio/epics/EP0246-the-declared-python-floor-is-a-gate-not.md && grep -q 'Superseded by US0908' sdlc-studio/epics/EP0246-the-declared-python-floor-is-a-gate-not.md && grep -q 'Complete, delivered by US0908' sdlc-studio/change-requests/CR0561-the-declared-python-3-10-floor-is-stated.md`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1552: EP0287 and EP0312 stand at Draft with stories Done and shipped in 6.4.0, and reconcile detect reports no drift

- What changed: EP0287 and EP0312 stand at Draft with stories Done and shipped in 6.4.0, and reconcile detect reports no drift (3 points).
- Criteria passed:
  - AC1: Given a fixture workspace holding an epic at Draft whose breakdown declares one Done story and one Draft story, when `reconcile.py detect` runs, then it reports one drift item naming the epic, its recorded status and the derived status In Progress, and exits non-zero. Fails on: a partly delivered epic passing detect with zero drift items. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicPartialDeliveryTests::test_a_draft_epic_with_a_done_child_is_reported_as_in_progress`
  - AC2: Given the same fixture with an epic at Ready whose only moved child is In Progress, an epic whose every child is Draft, and an epic already at In Progress with a Done child, when `reconcile.py detect` runs, then the Ready epic is reported and the other two are not. Fails on: an untouched epic or an epic already In Progress being reported, or a Ready epic with an In Progress child being missed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicPartialDeliveryTests::test_an_all_draft_epic_and_an_in_progress_epic_are_not_reported`
  - AC3: Given the Draft epic with a Done child, when `reconcile.py apply` runs and detect runs again, then the epic's Status line reads In Progress, its index row agrees, the second detect reports nothing for it, and an epic whose every child is terminal is still left to the existing lane unchanged. Fails on: apply leaving the epic at Draft, or apply closing an all-terminal epic the existing lane only reports. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicPartialDeliveryTests::test_apply_writes_in_progress_and_a_second_detect_is_clean`
  - AC4: Given the fix has landed, when reconcile is applied in this repository, then EP0287 and EP0312 read In Progress in their own files and in the epic index, and reference-epic.md states the derived rule for Done children beside its In Progress line. Fails on: either epic still reading Draft, or the reference page stating a rule the script does not hold. Verify: `shell grep -q '^> \*\*Status:\*\* In Progress' sdlc-studio/epics/EP0287-personas-become-accountable-team-members-a-review-standard.md && grep -q '^> \*\*Status:\*\* In Progress' sdlc-studio/epics/EP0312-the-commit-hook-runs-the-cheap-repo-wide.md && grep -Eq '^\| \[EP0287\].*\| In Progress \|' sdlc-studio/epics/_index.md && grep -Eq '^\| \[EP0312\].*\| In Progress \|' sdlc-studio/epics/_index.md && python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicPartialDeliveryTests::test_reference_epic_states_the_rule_the_script_holds`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1567: A finding from the default project audit profile cannot be attributed to its lens

- What changed: A finding from the default project audit profile cannot be attributed to its lens (3 points).
- Criteria passed:
  - AC1: Given a recorded audit run and a bug fields file carrying the lens PRD and that run, when `file_finding.py file` runs with `--fields-file`, then the finding is filed with its Audit-lens, Audit-profile (project) and Audit-run fields stamped. Fails on: the refusal that no pack declares the lens PRD. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::ProjectProfileLensTests::test_a_project_profile_lens_is_accepted_and_stamped`
  - AC2: Given the lenses `readiness.py profile --name project` lists, when a finding is filed under each one, then every one is accepted and stamped with the project profile. Fails on: the filer and the profile resolver disagreeing on any lens of the default profile. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::ProjectProfileLensTests::test_every_lens_the_project_profile_lists_is_accepted`
  - AC3: Given a lens no profile or pack declares, and a lens that the project profile and a pack both declare filed with no profile, when each is filed, then the first is refused naming the lens and listing the project profile among what exists, and the second is refused as ambiguous as two packs already are. Fails on: an unknown lens stamped, or an ambiguous lens resolved silently to one owner. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::ProjectProfileLensTests::test_an_unknown_lens_is_still_refused_and_an_ambiguous_one_is_not_guessed`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1625: The recorded runner report and the replayed mutants: a -k 'a or b' selector prints bogus ids, a malformed kept list crashes the brief, a failed list write is reported as nothing written, and several checks have no test

- What changed: The recorded runner report and the replayed mutants: a -k 'a or b' selector prints bogus ids, a malformed kept list crashes the brief, a failed list write is reported as nothing written, and several checks have no test (5 points).
- Criteria passed:
  - AC1: Given a Verify line using `-k 'a or b'`, when `critic.py brief` prints the replay of the author's mutants, then it prints the real selected tests or refuses the expression by name, never ids such as `a` and `b` as selectors. Fails on: bogus selectors printed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticReplaySelectorTests`
  - AC2: Given a read-only sdlc-studio/reviews/author-mutants/ directory, when `critic.py self-check record --mutants-from <report>` runs, then it exits non-zero saying the kept list was not written and adds no self-check row; a malformed kept list is refused with a named error, not a crash. Fails on: the row added while the message says nothing was written, and a malformed kept list crashing the brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticKeptListWriteTests`
  - AC3: Given a kept list written for a unit, when its file is read, then it holds a path relative to the repository root, and a report of the wrong kind or version is refused. Fails on: an absolute local path in a committed file. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticKeptListPathTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1625 (Medium): The recorded runner report and the replayed mutants: a -k 'a or b' selector prints bogus ids, a malformed kept list crashes the brief, a failed list write is reported as nothing written, and several checks have no test - not-stop-ship, ruled by orchestrator.
  - BG1717 (Medium): BG1625 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1707: BG1475 did not converge in review: round 2 REJECT findings

- What changed: BG1475 did not converge in review: round 2 REJECT findings (3 points).
- Criteria passed:
  - AC2: BG1475 AC1 still passes: Given a repository of many tracked artefacts, when `review_prep.staleness` runs, then the number of git processes it starts does not grow with the number of artefacts. Fails on: one `git log -1` per artefact. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::StalenessTests::test_the_git_calls_do_not_grow_with_the_artefacts`
  - AC3: BG1475 AC2 still passes: Given tracked artefacts committed at different times and one untracked artefact, when `review_prep.staleness` runs, then each tracked record carries its own last commit time with method git and the untracked one its file time with method mtime. Fails on: the single pass giving a file another file's time, or losing the untracked fallback. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::StalenessTests::test_the_single_pass_reads_each_files_own_commit_time`
  - AC4: BG1475 AC3 still passes: Given an open run, when `sprint.py close --dry-run` runs, then it prints a line naming each close step as that step starts, before the step's result. Fails on: no output until the verdict, so a slow close cannot be told from a hung one. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseProgressTests::test_the_close_names_each_step_as_it_starts`
  - AC5: Given a project in a folder whose name holds a `"`, a `\` or a tab, below its repository top, when `review_prep.py prep` reads its artefacts' commit times, then each artefact reads its commit time, not its file time. Fails on: git quoting the history paths (`review_prep.py:83` and `:87`), so no path matches and every artefact falls back to its file time (round three, verdict 7a83a2e7510b-7b61087e). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::QuotedAndRelativePathTests`
  - AC6: Given the user's git setting `diff.relative = true` and a project folder at the repository top, when `review_prep.py prep` runs, then commit times are read as without the setting, and the docstring's account of the paths git prints is true under it. Fails on: the setting rewriting the history paths so they no longer match (`review_prep.py:63-64`). The reviewer's likely fix for both: `git log -z --no-relative`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep.py::QuotedAndRelativePathTests`
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1707 (Medium): BG1475 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1714: BG1532 did not converge in review: round 2 REJECT findings

- What changed: BG1532 did not converge in review: round 2 REJECT findings (5 points).
- Criteria passed:
  - AC2: BG1532 AC1 still passes: Given a signed run report on disk, when `sprint_report.py` rewrites the report JSON and its Markdown twin and the write is interrupted before it completes, then both files still hold their previous content in full. Fails on: a truncated or half-written report left where a signature is recorded. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReportWriteIsAtomicTests::test_an_interrupted_write_leaves_the_previous_report_whole`
  - AC3: BG1532 AC2 still passes: Given the scripts under `.claude/skills/sdlc-studio/scripts`, when they are scanned for whole-file rewrites of tracked workspace paths, then every site goes through `sdlc_md.atomic_write`, sits on the explicit allowlist of scratch or untracked targets, or sits on the separate not-yet-moved list that `sdlc-studio/trd.md` names with each writer's reason (D0587; the moves are BG1712), and the story Verified rewrite in `verify_ac.py`, `write_project_file` in `lessons.py`, the epic rewrite in `artifact.py` and the artefact stamp in `github_sync.py` are on neither list because each now goes through `sdlc_md.atomic_write`. Fails on: a whole-file rewrite of a committed file that bypasses the atomic helper. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests::test_no_tracked_workspace_file_is_rewritten_with_write_text`
  - AC4: BG1532 AC3 still passes: Given a script fixture with a planted truncating `write_text` on a tracked workspace path, when the same scan runs over it, then it names that site; the same write to a scratch path on the allowlist is not named. Fails on: a scan that cannot see the defect it exists to catch. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests::test_the_sweep_catches_a_planted_truncating_write`
  - AC5: BG1532 AC4 still passes: Given rule 5 of the script contract and the scripts row of the component table in `sdlc-studio/trd.md`, when they are read, then a shared file is defined as any tracked workspace file a script rewrites whole, and every writer left outside the guarantee is listed with its reason. Fails on: the guarantee stated with no definition of a shared file, or the ledgers still called the one exception while others exist. Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_a_shared_file_is_defined_and_every_exception_is_listed`
- Criteria not ticked: AC1, AC6.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1714 (Medium): BG1532 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1717: BG1625 did not converge in review: round 2 REJECT findings

- What changed: BG1625 did not converge in review: round 2 REJECT findings (5 points).
- Criteria passed:
  - AC2: BG1625 AC1 still passes: Given a Verify line using `-k 'a or b'`, when `critic.py brief` prints the replay of the author's mutants, then it prints the real selected tests or refuses the expression by name, never ids such as `a` and `b` as selectors. Fails on: bogus selectors printed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticReplaySelectorTests`
  - AC3: BG1625 AC2 still passes: Given a read-only sdlc-studio/reviews/author-mutants/ directory, when `critic.py self-check record --mutants-from <report>` runs, then it exits non-zero saying the kept list was not written and adds no self-check row; a malformed kept list is refused with a named error, not a crash. Fails on: the row added while the message says nothing was written, and a malformed kept list crashing the brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticKeptListWriteTests`
  - AC4: BG1625 AC3 still passes: Given a kept list written for a unit, when its file is read, then it holds a path relative to the repository root, and a report of the wrong kind or version is refused. Fails on: an absolute local path in a committed file. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticKeptListPathTests`
  - AC5: The round 3 REJECT finding no longer holds: an attached value holding an `=` that is not directly after the option letter is read whole, pinned by a case such as `-m'device(serial=1)'` and its cluster `-qm'device(serial=1)'` in `test_a_cluster_of_short_flags_is_read_as_pytest_reads_it`; the mutant that splits at the first `=` (`attached.partition("=")[2]`) fails it (critic.py:3072, 3095-3096; verdict aa5575a8c536-f9c40d5c, D0591). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py::CriticReplaySelectorTests::test_a_cluster_of_short_flags_is_read_as_pytest_reads_it`
- Criteria not ticked: AC1, AC6.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1717 (Medium): BG1625 did not converge in review: round 2 REJECT findings.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### US1324: file_finding refuses a finding that duplicates an artefact of its type, sharing every Affects path and scoring at or above the duplicate bar, before it mints an id, unless the filer names it with --distinct-from

- What changed: file_finding refuses a finding that duplicates an artefact of its type, sharing every Affects path and scoring at or above the duplicate bar, before it mints an id, unless the filer names it with --distinct-from (3 points).
- Criteria passed:
  - AC1: A duplicate sharing every Affects path at or above the bar is refused before an id is minted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_a_full_affects_duplicate_is_refused_before_an_id_is_minted`
  - AC2: --distinct-from files the finding and records the ruling on it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_distinct_from_files_and_records_the_ruling`
  - AC3: --distinct-from does not unlock a filing it does not rule on Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_distinct_from_naming_another_or_no_artefact_still_refuses`
  - AC4: The refusal reads the declared paths and the lens's bar, at or above Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_the_refusal_reads_declared_paths_and_the_lens_bar_at_or_above`
  - AC5: A partial overlap, or no Affects at all, keeps today's warning Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_a_partial_or_absent_affects_overlap_still_only_warns`
  - AC6: A machine caller of the library filer is not refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::DuplicateRefusalTests::test_the_library_filer_still_files_and_warns`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### US1326: sprint plan lists, per unit, the test modules outside its Affects that import or run a script its Affects names, as an advisory grooming list

- What changed: sprint plan lists, per unit, the test modules outside its Affects that import or run a script its Affects names, as an advisory grooming list (3 points).
- Criteria passed:
  - AC1: The plan lists each test module outside a unit's Affects that imports or runs a script it declares Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_the_plan_lists_test_modules_that_import_or_run_a_declared_script`
  - AC2: The list rides beside the registry advice and refuses nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_the_list_rides_beside_the_registry_advice_and_refuses_nothing`
  - AC3: A test module the unit already declares is not listed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_a_test_module_in_the_units_affects_is_not_listed`
  - AC4: A unit that declares no script, or a script no test reaches, prints nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_a_unit_with_no_script_or_no_reaching_test_prints_nothing`
  - AC5: Only the project's own tracked test modules are read Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_only_the_projects_own_tracked_test_modules_are_read`
  - AC6: A script many test modules reach is listed to a cap, with the rest counted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanTestModuleAdvisoryTests::test_a_script_many_modules_reach_is_listed_to_a_cap`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23); agent-ad860498de35b7642 (engineering) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG0974: The filing tools do not markdown-safe the title or the Evidence line, so a bare snake_case identifier fails MD037 at commit or in CI

- What changed: The filing tools do not markdown-safe the title or the Evidence line, so a bare snake_case identifier fails MD037 at commit or in CI (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### BG1718: The duplicate lens counts a v3 artefact's own ULID suffix as a word, so two v3 duplicates score lower than the same pair with v2 ids

- What changed: The duplicate lens counts a v3 artefact's own ULID suffix as a word, so two v3 duplicates score lower than the same pair with v2 ids (1 point).
- Criteria passed:
  - AC1: A v3 id suffix is not a token: given two bugs in a v3 project whose H1 titles differ only in their ids (`BG-01JQK3F8` and `BG-01JQK3G2`), when the duplicate lens scores the pair, then the score equals the score of the same pair titled `BG0001` and `BG0002`. Fails on: the v3 pair scoring lower, or either suffix appearing in `_tokens`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_backlog_triage.py::V3IdTokenTests::test_a_v3_id_suffix_is_not_a_token`
  - AC2: A word that only looks like a suffix is kept: given a title holding an eight-character word of digits and letters that is not the artefact's id (for example `sha256ab`), when `_tokens` reads it, then the word is kept. Fails on: dropping every eight-character alphanumeric word. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_backlog_triage.py::V3IdTokenTests::test_a_non_id_word_is_kept`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-23 over fingerprint d84571dc94cb9a92.
- Report: RPT0042.

### US1190: remote-gate judges a staged tree's selected test modules on the gate host and returns their verdict

- What changed: remote-gate judges a staged tree's selected test modules on the gate host and returns their verdict (5 points).
- Criteria passed:
  - AC1: The host judges exactly the staged tree and runs only the selected modules Verify: `pytest tools/tests/test_remote_gate_selected.py::RemoteGateSelectedTests::test_the_host_judges_the_staged_tree_and_only_the_selected_modules`
  - AC2: A red module refuses with its output relayed Verify: `pytest tools/tests/test_remote_gate_selected.py::RemoteGateSelectedTests::test_a_red_selected_module_exits_1_with_its_output`
  - AC3: A host that cannot be reached or cannot start is not a test verdict Verify: `pytest tools/tests/test_remote_gate_selected.py::RemoteGateSelectedTests::test_an_unreachable_or_unready_host_is_not_a_verdict`
  - AC4: The host's run directory is removed and runs there stay serialised Verify: `pytest tools/tests/test_remote_gate_selected.py::RemoteGateSelectedTests::test_runs_are_serialised_and_leave_no_tree_on_the_host`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### US1191: The commit hook sends its selected suites to the named gate host, and runs them locally when the host cannot be reached

- What changed: The commit hook sends its selected suites to the named gate host, and runs them locally when the host cannot be reached (3 points).
- Criteria passed:
  - AC1: With a gate host named the selected suites run there and not here Verify: `pytest tools/tests/test_commit_suites_remote.py::CommitSuitesRemoteTests::test_a_named_host_runs_the_selected_suites_and_the_laptop_runs_none`
  - AC2: An unreachable or unready host falls back to a local run, and says so Verify: `pytest tools/tests/test_commit_suites_remote.py::CommitSuitesRemoteTests::test_an_unreachable_host_falls_back_to_the_local_suites`
  - AC3: With no host, or with SDLC_GATE_LOCAL=1, nothing connects Verify: `pytest tools/tests/test_commit_suites_remote.py::CommitSuitesRemoteTests::test_no_host_or_the_local_override_runs_the_suites_here`
  - AC4: CONTRIBUTING says where a commit's suites run Verify: `pytest tools/tests/test_commit_suites_remote.py::CommitSuitesRemoteTests::test_contributing_says_where_the_commit_suites_run`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1514: Two serial-phase tests go red in the release boundary's module-alone lane under load and pass alone on the same host, so a tag push can be refused by a flake

- What changed: Two serial-phase tests go red in the release boundary's module-alone lane under load and pass alone on the same host, so a tag push can be refused by a flake (2 points).
- Criteria passed:
  - AC1: Given a sibling process that starts late, as it does when the module-alone lane loads every worker, when the leak check's test runs, then it waits on the sibling's write up to a bounded deadline before judging, and passes. Fails on: a fixed window the sibling outlasts, read as 'the sibling never wrote'. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SchedulingTests::test_the_leak_check_waits_for_a_sibling_that_writes_late`
  - AC2: Given a parallel phase slowed the same way, when the serial-only mark's test runs, then it waits on the phase's output up to a bounded deadline, and a phase that never produces one fails with its whole message rather than a clipped one. Fails on: the test reading red under load and green alone on the same host. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_batch.py::ProjectConfigurationTests::test_a_serial_only_mark_is_judged_once_a_slow_parallel_phase_has_reported`
  - AC3: Given a boundary run the gate host refuses, when the refusal names its full log, then that log exists at the named path and is still there until the next boundary run for the clone replaces it. Fails on: a refusal naming a log that is gone minutes later, so a flake cannot be told from a fault. Verify: `pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_the_log_a_refusal_names_is_kept_until_the_next_run`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1731: US1112 AC4 reads red in CI: a batched node over its per-verifier ceiling is also spawned on its own

- What changed: US1112 AC4 reads red in CI: a batched node over its per-verifier ceiling is also spawned on its own (3 points).
- Criteria passed:
  - AC1: Given `SDLC_VERIFY_RED_DETAIL` set to a scratch file, as the corpus-verify step sets it, when US1112 AC4's test runs, then it passes. Fails on: HEAD, where the lane logs `('test_slow', 'spawn')` beside the two batch entries (measured locally on Python 3.14.8, the CI failure's exact diff). Verify: `shell f="$(mktemp)"; SDLC_VERIFY_RED_DETAIL="$f" python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_batch.py::VerifyLaneBatchTests::test_a_batched_node_over_the_per_verifier_ceiling_reads_red; rc=$?; rm -f "$f"; exit $rc`
  - AC2: Given a lane run with `SDLC_VERIFY_RED_DETAIL` set to a scratch file and a batched node over its per-verifier ceiling, then the node is never spawned on its own, and the file records it once as `red: US9101::AC1` with the batch's timeout answer and exit 124. This is the root cause found: `_record_red`'s rerun for the record, active only when the variable is set. Fails on: HEAD's rerun, which spawns the node again for a ceiling's length to record `timeout`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_batch.py::VerifyLaneBatchTests::test_a_ceiling_timeout_is_recorded_without_its_own_run`
  - AC3: Given a red the batch answered by a failing test, with the variable set, then it is still run alone and its own output (`rerun-marker`) is recorded under the batch's answer. Fails on: a fix that drops the rerun for every batch answer, undoing BG1578. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_corpus_verify_red_detail.py::CorpusVerifyRedDetailTests::test_a_red_the_batch_answered_is_run_alone_for_its_output`
  - AC4: Given `SDLC_VERIFY_RED_DETAIL` set to a file in the environment that starts the test session, as CI's corpus-verify step sets it, when a test verifies a Done fixture story whose criterion is red, then nothing is written to that file: the repository's `conftest.py` unsets the variable for the session as it unsets the harness homes, so only the corpus lane's own reds reach the record. Fails on: HEAD, where fixture stories wrote 129 of the 131 red blocks in run 45196238545's red-detail file (US0001 46 times, US9101 15, US0002 14), burying US0253::AC2 and US1112::AC4. Verify: `shell f="$(mktemp)"; SDLC_VERIFY_RED_DETAIL="$f" python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_verify_lane_batch.py tools/tests/test_conftest_env.py; rc=$?; test "$rc" -eq 0 && test ! -s "$f"; r=$?; rm -f "$f"; exit $r`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1731 (Low): US1112 AC4 reads red in CI: a batched node over its per-verifier ceiling is also spawned on its own - deferred, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1027: The commit-time links lane resolves a link against the working tree, so a staged index row linking to an untracked file passes the commit and turns CI red

- What changed: The commit-time links lane resolves a link against the working tree, so a staged index row linking to an untracked file passes the commit and turns CI red (2 points).
- Criteria passed:
  - AC1: Given a staged markdown file linking to a file that exists only untracked in the working tree, when the pre-commit links lane runs, then it refuses and names the untracked target Verify: `pytest tools/tests/test_check_links_staged_targets.py::StagedTargetTests::test_an_untracked_target_is_refused`
  - AC2: Given the same link with its target staged, when the lane runs, then it passes Verify: `pytest tools/tests/test_check_links_staged_targets.py::StagedTargetTests::test_a_staged_target_passes`
  - AC3: Given a link to a tracked file deleted in the working tree but not in the index, when the lane runs, then it passes, because the commit still carries the target Verify: `pytest tools/tests/test_check_links_staged_targets.py::StagedTargetTests::test_an_unstaged_deletion_still_resolves`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1272: The pre-push check reads only the latest Lint run, so a push made while the previous run is still in progress never sees it fail

- What changed: The pre-push check reads only the latest Lint run, so a push made while the previous run is still in progress never sees it fail (2 points).
- Criteria passed:
  - AC1: Given the newest push-triggered Lint run on main still in progress and the most recent concluded run a success, when the pre-push hook runs, then it names the in-progress run by id and the commit it judges, and says its result is not yet read. Fails on: an unfinished run over the parent commit passing in silence. Verify: `pytest tools/tests/test_pre_push_red_main.py::PrePushRedMainTests::test_an_in_progress_run_is_named_with_the_commit_it_judges`
  - AC2: Given the newest run in progress and the most recent concluded run a failure nobody acknowledged, when the pre-push hook runs, then the push is refused naming the concluded run. Fails on: the in-progress run masking the red before it. Verify: `pytest tools/tests/test_pre_push_red_main.py::PrePushRedMainTests::test_a_red_concluded_run_behind_an_in_progress_one_refuses`
  - AC3: Given no run in progress and the latest concluded run a success, when the pre-push hook runs, then it prints no in-progress line and does not refuse. Fails on: the new notice printed on every push. Verify: `pytest tools/tests/test_pre_push_red_main.py::PrePushRedMainTests::test_a_green_main_with_nothing_in_progress_says_nothing`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1574: No gate refuses a unit's commit that ships no changelog fragment, so run sixteen landed twelve of fourteen units without one

- What changed: No gate refuses a unit's commit that ships no changelog fragment, so run sixteen landed twelve of fourteen units without one (5 points).
- Criteria passed:
  - AC1: Given a clone with a `changelog.d/` directory, when a commit whose subject names one unit (`fix(BG9001): ...`) stages a skill script and no `changelog.d/BG9001.md` is staged or tracked, then commit-msg refuses, naming BG9001 and the missing path `changelog.d/BG9001.md`. Fails on: HEAD, which passes it (measured: exit 0, `message rules green - 1 lane(s) passed`). Verify: `pytest tools/tests/test_commit_msg_hook.py::ChangelogFragmentRequiredTests::test_a_unit_commit_with_a_code_change_and_no_fragment_is_refused`
  - AC2: Given the same clone, when the commit stages its fragment, or the fragment is already tracked at HEAD from an earlier commit of the unit, or the commit stages only files under `sdlc-studio/`, or its subject names no unit, then commit-msg passes. Fails on: a fix that refuses a repair-round commit whose fragment landed earlier, or a paperwork commit such as a run close. Verify: `pytest tools/tests/test_commit_msg_hook.py::ChangelogFragmentRequiredTests::test_a_staged_or_tracked_fragment_or_a_paperwork_commit_passes`
  - AC3: Given a shared commit whose subject names BG9001 and BG9002, each owning a staged code file (`Refs:`), with only `changelog.d/BG9001.md` staged, then commit-msg refuses naming BG9002 alone; a `Mentions:` id needs no fragment; a `Changelog: none - <reason>` trailer passes the commit and a bare `Changelog: none` refuses. Fails on: HEAD, which passes all of them; a fix that reads only the subject's first id or accepts an exemption with no reason. Verify: `pytest tools/tests/test_commit_msg_hook.py::ChangelogFragmentRequiredTests::test_each_owning_id_needs_its_fragment_and_an_exemption_needs_a_reason`
  - AC4: Given a project with a `changelog.d/` directory, when `refine.py apply` mints stories, then each story's Affects ends with `changelog.d/<its id>.md`; in a project with no `changelog.d/` no fragment path is added. Fails on: HEAD's refine, which mints Affects with no fragment. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::FragmentInAffectsAtRefineTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1574 (Medium): No gate refuses a unit's commit that ships no changelog fragment, so run sixteen landed twelve of fourteen units without one - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1101: test_repo_hygiene writes probe fixtures into the real scripts/tests directory, so a parallel test copying that tree can fail

- What changed: test_repo_hygiene writes probe fixtures into the real scripts/tests directory, so a parallel test copying that tree can fail (1 point).
- Criteria passed:
  - AC1: Given the repository's `scripts/tests/` directory, when ProbeMechanismTests runs, then no file is created in it or removed from it and its `__pycache__` is left as it was. Fails on: HEAD's `_fixture`, which writes `_probe_fixture_deferred.py` and `_probe_fixture_correct.py` into it and removes `tests/__pycache__` whole (measured in a copy). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::ProbeIsolationTests::test_the_probe_fixtures_write_nothing_into_the_repository_tree`
  - AC2: Given fixtures built outside the tree, when the probe runs, then it still reports the module whose `gitutil` import is deferred with no path set up, naming `gitutil`, and passes the module that sets its path up. Fails on: a fix that moves the fixtures but leaves `_probe` running from the real `scripts/`, where the fixture module is not found and the catch is of the wrong import. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::ProbeMechanismTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1511: A test that swaps a module in sys.modules without restoring it reads green alone and in a selection, and red only in the batched release gate

- What changed: A test that swaps a module in sys.modules without restoring it reads green alone and in a selection, and red only in the batched release gate (5 points).
- Criteria passed:
  - AC1: Given a test source that assigns to `sys.modules[...]` with no restoring `addCleanup`, `patch.dict` or `finally`, when the hygiene scanner reads it, then it reports the assignment by file and line. Fails on: an unrestored module swap passing the scan. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::SysModulesRestoreTests::test_an_unrestored_assignment_is_reported_by_file_and_line`
  - AC2: Given three sources that make the same assignment and restore it, one with `addCleanup`, one inside `patch.dict(sys.modules, ...)` and one in a `try` with a restoring `finally`, when the scanner reads them, then it reports none. Fails on: a scanner that refuses every assignment and so gets silenced. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::SysModulesRestoreTests::test_a_restored_assignment_is_not_reported`
  - AC3: Given the skill's own test tree at HEAD, when the hygiene test scans every test module, then it finds no unrestored assignment made inside a class's methods (the test-time swap BG1506 was), each earlier offender having been given its restore and none merely exempted by name; an assignment at module level or in a module-level loader function, which registers a module at import, is reported as an advisory count and does not fail the test. Fails on: the shipped tests still holding a test-time swap that reads red only in the batched release gate. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::SysModulesRestoreTests::test_the_skill_s_tests_restore_every_module_they_swap`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1732: `test_persona_coherence` writes a stub registry into the real personas folder, so a parallel persona-card test reads it and the push gate goes red

- What changed: `test_persona_coherence` writes a stub registry into the real personas folder, so a parallel persona-card test reads it and the push gate goes red (1 point).
- Criteria passed:
  - AC1: Given `tools/tests/test_persona_coherence.py`, when its registry-parser test runs, then it writes its stub registry under a temporary directory and nothing under the repository's `sdlc-studio/` tree, so the listing of `sdlc-studio/personas/` is the same before, during and after it. Fails on: `REPO / "sdlc-studio" / "personas" / ".stub-registry.md"` written and unlinked in place, which a parallel test globbing that folder reads. Verify: `shell ! grep -q 'personas" / ".stub-registry.md"' tools/tests/test_persona_coherence.py && python3 -m pytest -q tools/tests/test_persona_coherence.py`
  - AC2: Given the coherence test and `tools/tests/test_own_persona_cards_pass_standard.py`, when both run in one parallel session, then both pass. Fails on: the persona-card test's premise failing on a stub card another test left in the folder. Verify: `shell python3 -m pytest -q -n 4 tools/tests/test_persona_coherence.py tools/tests/test_own_persona_cards_pass_standard.py`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG0957: `test_epic_index_derived`'s negative control needs a live epic row with a count, so an archive that empties the live epic index turns it red

- What changed: `test_epic_index_derived`'s negative control needs a live epic row with a count, so an archive that empties the live epic index turns it red (1 point).
- Criteria passed:
  - AC1: With a live epic index holding no epic row, every row archived, the negative control still mutates a row and the sweep reports exactly that row Verify: `pytest tools/tests/test_epic_index_derived.py::EpicIndexNegativeControlTests::test_an_emptied_live_index_still_has_a_target`
  - AC2: With live rows present, the test behaves as it does today Verify: `pytest tools/tests/test_epic_index_derived.py::EpicIndexRepoTests::test_every_row_is_derived_and_a_mutated_row_fails`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1256: test_lane_run.py runs git unconfined through a local name and inside its fake CLI script, where the unconfined-git sweep cannot see it

- What changed: test_lane_run.py runs git unconfined through a local name and inside its fake CLI script, where the unconfined-git sweep cannot see it (2 points).
- Criteria passed:
  - AC1: Given `GIT_INDEX_FILE` set to a scratch file, as a git hook sets it, when a lane run and its fake CLI stage a file in the timeout case, then the case passes and the scratch index is never written. Fails on: `src/lane.py` staged into the caller's index. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_a_callers_git_index_is_never_written_by_a_lane_or_its_fake_cli`
  - AC2: Given a module that runs git with no `env` through a local name bound to a subprocess runner, when the unconfined-git detector reads it, then the call is counted, and the same call passing an `env` is not. Fails on: a count of zero for the aliased call. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil.py::UnconfinedRawGitCallSweepTests::test_the_detector_counts_a_call_through_a_local_name`
  - AC3: Given a module holding a generated script whose text runs git with no `env`, when the detector reads it, then the script's call is counted, while a string that only mentions git is not. Fails on: git inside a generated script staying invisible to the sweep. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gitutil.py::UnconfinedRawGitCallSweepTests::test_the_detector_counts_git_run_inside_a_generated_script`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1310: `tools/skill-tests.sh`, the unittest runner `npm test` uses, loads no conftest, so the harness-variable scrub BG1197 added never runs there and the meter tests fail under a Cursor session

- What changed: `tools/skill-tests.sh`, the unittest runner `npm test` uses, loads no conftest, so the harness-variable scrub BG1197 added never runs there and the meter tests fail under a Cursor session (2 points).
- Criteria passed:
  - AC1: Given a shell that exports `CURSOR_AGENT=1`, when a meter-reaching test module is run through `tools/skill-tests.sh`, then it passes as it does under pytest. Fails on: the runner handing the caller's harness variable to the tests, so a Claude transcript fixture is read by the Cursor meter. Verify: `pytest tools/tests/test_skill_tests_env.py::HarnessScrubTests::test_a_meter_module_passes_through_the_runner_with_cursor_agent_set`
  - AC2: Given a shell that exports `CLAUDECODE=1` and one variable the fixtures own, when the runner starts its child, then the child sees none of the names `token_meters.selection_variables()` lists and still sees the fixture's variable. Fails on: a scrub that omits a harness, or one that clears a variable the tests set for themselves. Verify: `pytest tools/tests/test_skill_tests_env.py::HarnessScrubTests::test_the_runner_clears_every_selection_variable_and_nothing_else`
  - AC3: Given the root `conftest.py` and `tools/skill-tests.sh`, when the names each clears are read, then both come from one helper, so a harness added to the meter is cleared by both runners. Fails on: a second hand-written list in the runner that drifts from the conftest's. Verify: `pytest tools/tests/test_skill_tests_env.py::HarnessScrubTests::test_the_runner_and_the_conftest_clear_the_same_names_from_one_helper`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1581: test_a_refused_message_never_reaches_the_unit_suites fails by 4 ms on the gate host under the nested unittest run, refusing a push

- What changed: test_a_refused_message_never_reaches_the_unit_suites fails by 4 ms on the gate host under the nested unittest run, refusing a push (1 point).
- Criteria passed:
  - AC1: Given the refused commit's measured time is raised by a 1.2 s scheduling spike and the hooks run unchanged, when the refusal test runs, then it passes, judging the skip from the lane log. Fails on: HEAD's `assertLess(refused_secs, ok_secs - SUITE_COST_SECONDS / 2)` (measured: `2.61 not less than 2.46` with `ran=[]`). Verify: `pytest tools/tests/test_message_first_gate.py::SpikedRefusalTests::test_a_refused_message_never_reaches_the_unit_suites`
  - AC2: Given the unspiked fixture, when a subject naming two ids with no `Refs:` refuses, then the lane log records no suite lane, and the same staged change with both trailers commits and records `skill-tests` and `tool-tests`. Fails on: a fix that drops the lane-log assertions or the accepted control along with the clock. Verify: `pytest tools/tests/test_message_first_gate.py::MessageBeforeSuitesTests::test_a_refused_message_never_reaches_the_unit_suites`
  - AC3: Given CI's nested `python3 -m unittest` order, when `test_lean_refusal_log` and `test_message_first_gate` run in one process, then every test passes. Fails on: the clock assertion, which refused commit 3777e27e at the push by 4 ms. Verify: `pytest tools/tests/test_lean_ci_unittest_run.py::CiUnittestRunTests::test_the_gate_fixture_survives_an_importers_teardown`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1581 (Medium): test_a_refused_message_never_reaches_the_unit_suites fails by 4 ms on the gate host under the nested unittest run, refusing a push - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1407: A builder's mutation probe in a scratch copy of the tests runs without the repo-root conftest.py, so without HOME confinement

- What changed: A builder's mutation probe in a scratch copy of the tests runs without the repo-root conftest.py, so without HOME confinement (1 point).
- Criteria passed:
  - AC1: Given a unit whose Affects declare a test file, when its author self-check is printed, then the sentence sending a mutant the runner cannot run to MUTANTS.json also says to run it in the lane's worktree or a detached worktree of the repository, never a copy of the tests alone. Fails on: HEAD, whose sentence names no place (measured: a bare copy's probe sees the operator's real HOME). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_author_self_check.py::AuthorStepsTests::test_a_mutant_the_runner_cannot_run_is_sent_to_a_worktree`
  - AC2: Given the lane brief `sprint lane` prints for the same unit, then the hand-in instruction for MUTANTS.json carries the same where-to-run sentence. Fails on: a fix that puts the sentence on a line naming `self-check record`, which `_hand_in_self_check` replaces, so the brief drops it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_brief_says_where_a_hand_run_mutant_runs`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1569: The RFC accept workflow spawns CRs and then sets Accepted, which the transition gate refuses

- What changed: The RFC accept workflow spawns CRs and then sets Accepted, which the transition gate refuses (5 points).
- Criteria passed:
  - AC1: Given a fixture RFC whose every decision is resolved and one CR spawned from it at Proposed, when the accept steps reference-rfc.md documents are followed through `transition.py set` in the order written, then every step exits 0 without `--force` and the RFC holds the status the page names for a decided RFC. Fails on: the documented happy path refused, so that every accepted RFC is accepted by override. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::RfcAcceptWorkflowTests::test_the_documented_accept_steps_pass_without_force`
  - AC2: Given the same RFC with its spawned CR unresolved, when it is moved to the status that claims its workstreams are delivered, then the transition is refused naming the unresolved CR; once the CR is terminal the same transition succeeds. Fails on: the fix removing the derived gate instead of placing it at the status that claims delivery. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::RfcAcceptWorkflowTests::test_the_delivery_claim_is_still_refused_over_an_unresolved_cr`
  - AC3: Given reference-rfc.md and help/rfc.md, when the test reads the status each names for an RFC between decision and delivery and whether each calls Accepted terminal, then both agree with the RFC statuses and terminal set the tool holds, and an RFC with an Open decision row is still refused at the decided status. Fails on: the pages and the tool giving different accounts of what Accepted means, or the open-decision gate lost in the change. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::RfcAcceptWorkflowTests::test_the_pages_and_the_tool_agree_on_what_accepted_means`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1678 (Medium): This repo's RFCs need migrating to BG1569's Delivered status, and the 20 with no change requests need a status ruling - deferred, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1678: This repo's RFCs need migrating to BG1569's Delivered status, and the 20 with no change requests need a status ruling

- What changed: This repo's RFCs need migrating to BG1569's Delivered status, and the 20 with no change requests need a status ruling (3 points).
- Criteria passed:
  - AC1: Given BG1569's Delivered status is in, when reconcile.py detect runs on this repository, then it reports 0 drift items across sdlc-studio/rfcs/. Fails on: the 56 request-derivable and undecomposed items lane T measured. Verify: `shell python3 .claude/skills/sdlc-studio/scripts/reconcile.py detect | grep -q 'drift_items=0'`
  - AC2: Given an Accepted RFC with no change request, when the ruling is read in sdlc-studio/decisions.md, then it names that RFC state and what reconcile reports for it. Fails on: no ruling recorded, so 20 RFCs read as undecomposed with no decision behind them. Verify: `shell grep -E '^[|] D[0-9]{4} [|].*BG1678' sdlc-studio/decisions.md | grep -i 'accepted' | grep -qi 'reconcile'`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1678 (Medium): This repo's RFCs need migrating to BG1569's Delivered status, and the 20 with no change requests need a status ruling - deferred, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG0949: An inline `ruled:` or `decided:` ruling is never recognised - `_RULING_RE` puts a word boundary after the colon

- What changed: An inline `ruled:` or `decided:` ruling is never recognised - `_RULING_RE` puts a word boundary after the colon (1 point).
- Criteria passed:
  - AC1: `- [x] <q> - ruled: <answer>` and `- [x] <q> - decided: <answer>` (a space after the colon, any case, bold or plain) are accepted by `unresolved_questions`, shown by a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ruling_inline_forms.py -k colon_forms`
  - AC2: A test pins each `_RULING_RE` alternative written the way prose writes it, so a boundary regression on any one of them goes red Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ruling_inline_forms.py -k every_alternative`
  - AC3: A ruling that names a destination is still held to that destination (the BG0456 guard keeps passing) Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ruling_inline_forms.py -k destination_still_held`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG0986: `tools/forward-port.sh` deletes the CHANGELOG.md the installer ships into the skill, so `project upgrade` loses its changelog digest after every forward-port

- What changed: `tools/forward-port.sh` deletes the CHANGELOG.md the installer ships into the skill, so `project upgrade` loses its changelog digest after every forward-port (1 point).
- Criteria passed:
  - AC1: A forward-port into a copy that holds the installer's CHANGELOG.md leaves it in place, or replaces it with the repository's current one, and never deletes it Verify: `pytest tools/tests/test_forward_port_changelog.py -k changelog_survives_the_sweep`
  - AC2: Every other file absent from the source is still swept, so the mirror stays exact Verify: `pytest tools/tests/test_forward_port_changelog.py -k other_strays_are_still_swept`
  - AC3: Given an installed copy holding the repository's current CHANGELOG.md, when `bash tools/forward-port.sh --check` runs, then it reports no drift for CHANGELOG.md Verify: `pytest tools/tests/test_forward_port_changelog.py -k check_does_not_count_the_changelog_as_drift`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1455: escape.py trace counts a Mentions: trailer id as a unit the release shipped, so a commit that only names a unit puts it among the suspects

- What changed: escape.py trace counts a Mentions: trailer id as a unit the release shipped, so a commit that only names a unit puts it among the suspects (2 points).
- Criteria passed:
  - AC1: Given a release whose only commit names US0005 in a `Mentions:` trailer, when `escape.py trace` runs for a bug sharing US0005's file, then US0005 is not proposed and the trace refuses with `tags no unit`. Fails on: HEAD (measured: `units` is `['US0005']` and it is proposed). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_escape_trace.py::EscapeTraceUnitsTests::test_a_unit_named_only_in_a_mentions_trailer_is_not_proposed`
  - AC2: Given a release with a shared commit whose subject names US0001 and US0003 and whose trailers are `Refs: US0001` and `Refs: US0003`, and a commit whose subject alone names US0006, when trace runs for a bug sharing all three units' file, then all three are proposed. Fails on: a fix that reads only the subject line or drops every trailer line, so a `Refs:` unit is lost. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_escape_trace.py::EscapeTraceUnitsTests::test_a_subject_or_refs_unit_is_still_proposed`
  - AC3: Given a unit whose ledger holds an APPROVE then a later REJECT, a release commit naming the escaped bug itself, and a bug with no Affects, when trace runs on each, then the proposal carries the APPROVE, the bug is never proposed as its own cause, and the bug with no Affects is refused with `names no Affects`. Fails on: HEAD's suite, under which the three mutants (latest row, own id kept, refusal dropped) each survive (measured). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_escape_trace.py::EscapeTraceDocumentedRulesTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1540: US1173 is Done with AC3 verified, yet AC3 reads the live bug corpus and is red at HEAD

- What changed: US1173 is Done with AC3 verified, yet AC3 reads the live bug corpus and is red at HEAD (1 point).
- Criteria passed:
  - AC1: Given a corpus in which a High bug was filed after commit C and none was open at C, when `tools/known_issues.py bar --at C` runs, then the bar is met and the exit status is 0. Fails on: a finding filed after a release turning that release's bar red. Verify: `pytest tools/tests/test_known_issues.py::ReleaseBarTests::test_a_high_filed_after_the_named_commit_does_not_break_the_bar_at_it`
  - AC2: Given a corpus with a High bug open at commit C, when `bar --at C` runs, then the bar is not met, the bug is named and the exit status is non-zero; and `bar` with no `--at` still judges the working tree. Fails on: `--at` passing a finding that was open at the commit, or changing what the plain verb reads. Verify: `pytest tools/tests/test_known_issues.py::ReleaseBarTests::test_a_high_open_at_the_named_commit_still_breaks_the_bar`
  - AC3: Given the US1173 story file after the fix, when AC3 is read, then its Verify line judges the bar at the commit that cut 6.4.0, the Notes line defending the live read is corrected, the Revision History records the change, and each earlier release-cut story found with the same live Verify line is filed. Fails on: a Done story whose criterion reddens when a High is filed between releases. Verify: `shell grep -A1 -E '^- [*][*]AC3:[*][*]' "$(ls sdlc-studio/stories/US1173-*.md)" | grep 'Verify:' | grep -q -- 'known_issues.py bar --at '`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1373: A NUL byte in a transcript's file path makes critic.py record refuse the unit

- What changed: A NUL byte in a transcript's file path makes critic.py record refuse the unit (1 point).
- Criteria passed:
  - AC1: Given a transcript whose recording context's only Edit names `src/unit.py` with a NUL appended, when `critic.py record` records US0001's verdict, then it exits 0, the row is written, and the row is independent (the NUL record is skipped). Fails on: HEAD (measured: exit 2, `lstat: embedded null character in path`, no row). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_review_by_context.py::SelfReviewByContextTests::test_a_nul_path_in_a_transcript_is_skipped`
  - AC2: Given the same NUL Edit followed by a clean Edit of `src/unit.py` before the brief, when the verdict is recorded, then the row's Source carries `self-review:src/unit.py`. Fails on: a fix that abandons the transcript, or the whole check, at the first path it cannot resolve. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_review_by_context.py::SelfReviewByContextTests::test_a_nul_path_does_not_hide_a_later_edit_of_the_unit`
  - AC3: Given a Write whose `file_path` is the verdict path with a NUL appended, before the context's real write of the verdict, when the verdict is recorded, then it exits 0 and the writer is found from the real write. Fails on: HEAD's `_names` (measured: the same refusal, no row). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_self_review_by_context.py::SelfReviewByContextTests::test_a_nul_path_beside_the_verdict_write_is_skipped`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1570: The evidence pack trusts the run record as committed at the build revision, so one commit that edits a report's figures, its signature and its run record together still passes

- What changed: The evidence pack trusts the run record as committed at the build revision, so one commit that edits a report's figures, its signature and its run record together still passes (3 points).
- Criteria passed:
  - AC1: Given a signed report and run record sealed in one commit, when a later commit changes a figure on the report, re-stamps both fingerprints on it and sets the run record's signature fingerprint to agree, then `evidence-pack` refuses, writes no pack and names the report and the seal commit. Fails on: HEAD, which builds the pack and lists the forged figure (measured: US0001 at 13 points). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_figures_and_signature_rewritten_after_the_seal_refuse_the_pack`
  - AC2: Given the same sealed project, when a later commit changes the signature's principal on the report and on the run record together, then `evidence-pack` refuses and names the report. Fails on: HEAD, which builds and names the new principal as accountable (measured). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_a_principal_rewritten_after_the_seal_refuses_the_pack`
  - AC3: Given the same sealed project, when later commits change only other files (a story, the verdict ledger), then the pack builds and each accountable line names the principal and fingerprint the seal commit's record holds. Fails on: a fix that refuses any commit after the seal, or reads the signature from the record at the build revision. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_commits_after_the_seal_that_leave_the_signature_alone_still_build`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues:
  - BG1570 (Medium): The evidence pack trusts the run record as committed at the build revision, so one commit that edits a report's figures, its signature and its run record together still passes.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1538: US1168 cannot be built as written because the D0495 ruling was never written back to the story or its epic

- What changed: US1168 cannot be built as written because the D0495 ruling was never written back to the story or its epic (2 points).
- Criteria passed:
  - AC1: Given US1168 as dropped from 6.4 under D0495, when it is regroomed under D0507, then its criteria have the census-marker check run inside an existing commit-hook lane's script, the lane count stays at 31, and its `Depends on` line no longer names a finished unit. Fails on: a criterion that adds a 32nd lane, or the story still reading as it did when it was dropped. Verify: `shell f="$(ls sdlc-studio/stories/US1168-*.md)"; grep -q 'D0495' "$f" && grep -E '^> [*][*]Affects:[*][*]' "$f" | grep -q 'tools/check_census_marker.py' && ! sed '/^## Revision History/,$d' "$f" | grep -qE 'run fourteen|the new lane is listed'`
  - AC2: Given EP0312's completion criteria, when the epic is corrected under D0512, then the run-six replay and the before-and-after report reading are marked retired with the decision named, and the epic's bar is US1168 alone. Fails on: either criterion left open with no owner. Verify: `shell e="$(ls sdlc-studio/epics/EP0312-*.md)"; grep 'Replayed in a throwaway clone' "$e" | grep -q 'D0512' && grep 'Before and after' "$e" | grep -q 'D0512'`
  - AC3: Given the corrected story, when the planner's readiness report is run over US1168, then it lists US1168 as groomed. Fails on: a regroom that leaves a criterion with no executable Verify line (passes at HEAD: a positive control). Verify: `shell f="$(ls sdlc-studio/stories/US1168-*.md)"; n="$(grep -cE '^- [*][*]AC[0-9]+' "$f")"; test "$n" -ge 1 && test "$n" -eq "$(grep -cE '^  - [*][*]Verify:[*][*] (pytest|shell) ' "$f")"`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-23).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1548: RFC0063 and RFC0064 read Accepted while their Decision sections still say pending and four workstreams have no CR

- What changed: RFC0063 and RFC0064 read Accepted while their Decision sections still say pending and four workstreams have no CR (3 points).
- Criteria passed:
  - AC1: Given a fixture corpus holding an Accepted RFC whose Decision Outcome still reads pending, when `tools/lint_corpus.py` runs, then it reports a finding naming that RFC; a Proposed RFC with a pending Outcome and an Accepted RFC with a filled Decision beside it are not reported. Fails on: an Accepted RFC with an unfilled Decision reading as clean, or a finding against an RFC not yet decided. Verify: `pytest tools/tests/test_lint_corpus.py::AcceptedRfcDecisionTests::test_an_accepted_rfc_with_a_pending_outcome_is_reported`
  - AC2: Given this repository's RFCs after the fix, when the new rule reads them, then it reports nothing: the Decision sections of RFC0063 and RFC0064 state the outcome, the date, the rationale, the decisions that resolved each open question and the spawned CRs. Fails on: either RFC still reading pending under Status Accepted. Verify: `pytest tools/tests/test_lint_corpus.py::CorpusLaneRunsOnThisRepo::test_no_accepted_rfc_here_has_a_pending_decision`
  - AC3: Given RFC0063's workstream table after the fix, when rows WS2, WS5 (the monthly budget view), WS6 (the model scorecard) and WS7 are read, then each names a CR that is also in the Decomposed-into line, or the decision that defers it, and each RFC carries a Revision History row for the correction. Fails on: a workstream row promising a new CR that no unit or recorded deferral carries. Verify: `pytest tools/tests/test_lint_corpus.py::CorpusLaneRunsOnThisRepo::test_rfc0063_deferred_workstreams_name_a_request_or_ruling`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG1063: `require_ac_verification` is documented as a gate that aborts the completion cascade on a failed verification, but no code reads it

- What changed: `require_ac_verification` is documented as a gate that aborts the completion cascade on a failed verification, but no code reads it (3 points).
- Criteria passed:
  - AC1: Given a project `.config.yaml` holding `require_ac_verification: true` beside `quality: done_requires_verified: false`, when `migrate.py --apply` runs, then the key is removed and the removal reported, and `quality.done_requires_verified` is kept. Fails on: HEAD, whose `sdlc_md.RETIRED_CONFIG_KEYS` lacks the key, so migrate keeps a line that changes nothing (measured: with it set true, a story with `shell false` reached Done). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py::ConfigKeysReadTests::test_require_ac_verification_is_retired_by_migrate`
  - AC2: Given the shipped skill, when every reference-*.md, help page and template is read, then none names `require_ac_verification`, config-defaults.yaml declares no such key, and reference-verify.md's gated-completion section names `quality.done_requires_verified`. Fails on: HEAD's config-defaults.yaml:117, reference-verify.md, reference-outputs.md:770, reference-config.md:298 and help/verify.md:311. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py::ConfigKeysReadTests::test_require_ac_verification_is_not_documented`
  - AC3: Given the key registered as retired, when the breaking inventory reads the pending fragments, then a `Breaking` line names `require_ac_verification`. Fails on: a fix that registers the key and files its fragment under `Fixed`. Verify: `pytest tools/tests/test_lean_breaking_inventory.py::BreakingInventoryTests::test_every_registered_retirement_is_disclosed`
  - AC4: Given BG1063 at Fixed, when the PRD rules are read, then the Verify AC criterion names `quality.done_requires_verified`, is ticked and held by no bug, its block and Feature row read Complete, and the held-criterion test no longer depends on a BG1063 hold. Fails on: a fix that reaches Fixed with the PRD untouched (`criterion 3 is held by BG1063, which is Fixed`). Verify: `shell python3 -m pytest -q -p no:cacheprovider tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_the_engagement_floor_tracks_bg0959 tools/tests/test_lean_prd_refresh.py::PrdRulesTests::test_a_held_criterion_names_the_bug_its_words_describe`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG0967: The finding filer backtick-wraps identifiers inside Steps to Reproduce, corrupting the shell commands a repro depends on

- What changed: The finding filer backtick-wraps identifiers inside Steps to Reproduce, corrupting the shell commands a repro depends on (3 points).
- Criteria passed:
  - AC1: Given a Steps value its author did not fence, each of: BG0967's one-line `python3 -c "import sys; from lib import sdlc_md; print(sdlc_md.__name__)"`; that program over lines inside double quotes; a `python3 - <<'EOF'` heredoc; a backslash-continued `python3 -c`; `export A_B=1` then `echo my_var`; a heredoc under a numbered item with an unindented body; and the three prose lines `Run git status && check the users' list`, `Then read Bob's note on my_x`, `and the my_y value`; when each is filed through `file_finding.py file`, then its Steps to Reproduce section is the value byte for byte, and each of the four `python3` commands, copied out of that section and run from the scripts folder, prints `lib.sdlc_md`. Fails on: HEAD, which wraps the `python3` commands in a `text` fence, back-ticks `A_B` and `my_var` inside their commands, pulls `Then read Bob's note on my_x` into the first line's fence, and files the item's heredoc under a `<!-- -->` marker with three spaces added to its first line. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_steps_commands.py::StepsAsWrittenTests`
  - AC2: Given BG0967's one-line command, the heredoc, and `export A_B=1` then `echo my_var`, when each is created through `artifact.py new`, `artifact.py new --template full`, `artifact.py batch` and `file_finding.py file --type cr` (whose Steps section the lander adds), then each Steps to Reproduce section is the value byte for byte. Fails on: HEAD, which fences the two `python3` commands and back-ticks `A_B` and `my_var` on all four paths. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_steps_commands.py::StepsAsWrittenEveryCreatorTests`
  - AC3: Given an author's `markdown` fence holding a `Status` declaration line, a `Depends on` declaration line and `plain my_line`; a blockquoted `Waived` declaration followed by `yes && true`; a list item whose `printf` argument holds a middle dot and then a `Verified` declaration; and an author's backtick fence and tilde fence each left open; when each is filed through `file_finding.py file`, then every line is kept byte for byte save that each declaration's bold markers are escaped, `extract_field` reads Status as `Open` and reads no Waived, Verified or Depends on field, and an open fence is closed on its own marker after the value, so `verify_ac.py run --id <the bug> --dry-run` still parses the bug's criterion. Fails on: nothing at HEAD, which holds all of this; it fails on a fix that drops the guard or the fence close along with the classifier, which reopens round one's injection finding. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_steps_commands.py::StepsGuardTests`
  - AC4: Given the prose `Read the __init__ module, my_file.md and https://example.com/a_b` as both the Steps and the Summary, when filed through `file_finding.py file`, then the Steps to Reproduce section is that text byte for byte while the Summary has `__init__`, `my_file.md` and the URL each in a code span: the filer adds no backtick to the Steps, and every other prose field keeps `_prose_safe`. Fails on: HEAD, which back-ticks all three in the Steps. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_steps_commands.py::StepsProseTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1723 (Medium): BG0967 did not converge in review: round 2 REJECT findings - deferred, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint 255e8c030ad05c74.
- Report: RPT0043.

### BG0975: critic.py brief --rejoinder derives a light tier from the risk band even when the round it answers was taken at an explicit full tier

- What changed: critic.py brief --rejoinder derives a light tier from the risk band even when the round it answers was taken at an explicit full tier (1 point).
- Criteria passed:
  - AC1: Given a light-band unit whose standing REJECT was recorded with `--tier full --tier-explicit`, when `critic.py brief --rejoinder <verdict file>` runs without `--tier`, then stderr reads `review tier: full` naming the REJECT it answers as the source, the printed record command carries `--tier full`, and the brief carries CLAIM INVENTORY. Fails on: `review tier: light (derived from the unit's risk band)` and a light brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py::RejoinderTierTests::test_a_rejoinder_from_a_verdict_file_inherits_the_full_tier`
  - AC2: Given the same unit and REJECT, when `critic.py brief --rejoinder` quotes the prior verdict from the ledger, then the tier is full as in AC1. Fails on: the derived light tier. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py::RejoinderTierTests::test_a_rejoinder_from_the_ledger_inherits_the_full_tier`
  - AC3: Given the same REJECT, when the rejoinder is briefed with an explicit `--tier light`, then it is light and printed as chosen; and a rejoinder answering a light-tier REJECT on a light-band unit stays light. Fails on: a fix that overrides the operator's explicit tier or forces every rejoinder to full (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py::RejoinderTierTests::test_an_explicit_tier_and_a_light_round_are_kept`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG0996: The finding filer's identifier wrapper pulls trailing punctuation into the code span: (`API_KEY_2`, `TOKEN_V2)` and `keep_alive.`

- What changed: The finding filer's identifier wrapper pulls trailing punctuation into the code span: (`API_KEY_2`, `TOKEN_V2)` and `keep_alive.` (1 point).
- Criteria passed:
  - AC1: Given the text `keys carry digits (API_KEY_2, TOKEN_V2) is reported` and `ends with keep_alive.`, when `file_finding._md_safe` wraps it, then each identifier is wrapped without the trailing `)` or `.`. Fails on: `TOKEN_V2)` and `keep_alive.` wrapped with the punctuation inside the span (reproduced at HEAD). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_md_safe_punctuation.py -k trailing_punctuation_outside_span`
  - AC2: Given `uses resolve_canonical(x) and f(a_b).`, when `_md_safe` wraps it, then a call keeps its balanced parentheses and the sentence's full stop stays outside the span. Fails on: a fix that strips every `)` and so breaks a call's own parentheses. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_md_safe_punctuation.py -k balanced_call_keeps_its_parentheses`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1062: sprint sign names no commit trailers for the paperwork it writes, so its commit draws one engagement-floor attribution advisory per unit it moved

- What changed: sprint sign names no commit trailers for the paperwork it writes, so its commit draws one engagement-floor attribution advisory per unit it moved (2 points).
- Criteria passed:
  - AC1: Given a run whose seal moves one story to Done and one bug to Fixed, and a third unit already terminal, when `sprint sign` seals it, then its stdout carries one trailer block naming exactly `Refs: <id>` for the two units it moved. Fails on: the sign printing no trailer at all, so the operator has to work the ids out from the batch. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py::SignNamesItsTrailersTests::test_sign_prints_a_refs_trailer_per_unit_it_moved`
  - AC2: Given the moved units' files staged in a git fixture and a commit message naming another bug, when `engagement_floor.unnamed_unit_attribution` reads that message with the printed trailers appended, then it returns no note for a moved unit, and the same message without them (the control) returns one note per moved unit. Fails on: one `engagement floor (attribution)` advisory per unit the sign moved. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py::SignNamesItsTrailersTests::test_the_printed_trailers_satisfy_the_attribution_advisory`
  - AC3: Given a run whose every unit is already terminal before the sign, when `sprint sign` seals it, then it prints no trailer block and no bare `Refs:` line. Fails on: a mutant printing the whole batch, or an empty block, as the trailers. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py::SignNamesItsTrailersTests::test_a_seal_that_moves_nothing_prints_no_trailers`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1069: critic escalation reads verdicts across a reopen: a reopened unit's first new-round REJECT is reported as a panel split against the previous delivery's APPROVE

- What changed: critic escalation reads verdicts across a reopen: a reopened unit's first new-round REJECT is reported as a panel split against the previous delivery's APPROVE (1 point).
- Criteria passed:
  - AC1: Given a unit whose previous delivery closed on seat A's APPROVE, when seat B's REJECT is recorded through `critic.py record` as round 1 of the new delivery, then no escalation is printed. Fails on: `ESCALATED for the operator - <unit>: the panel split: B rejected while A approved`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_reopen_escalation.py::ReopenEscalationTests::test_a_reject_after_a_reopen_is_judged_against_the_new_delivery_only`
  - AC2: Given a unit whose earlier delivery recorded seat A's REJECT then APPROVE, and an open run holding it, when seat B's REJECT is recorded as round 1 of the run's delivery, then no escalation is printed. Fails on: the closed delivery's REJECT is counted and `the panel rejected this unit twice (2 REJECTs)` is printed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_reopen_escalation.py::ReopenEscalationTests::test_a_closed_deliverys_reject_is_not_counted_in_a_new_run`
  - AC3: Given two REJECTs by one seat within one delivery, when the second is recorded, then the escalation `the panel rejected this unit twice` is still printed. Fails on: a fix that stops counting the current delivery's REJECTs too (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_reopen_escalation.py::ReopenEscalationTests::test_two_rejects_in_one_delivery_still_escalate`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1073: critic.py record writes a reviewer's findings verbatim into a ledger the repository's markdownlint refuses, so a finding quoting an email-shaped name blocks the next commit

- What changed: critic.py record writes a reviewer's findings verbatim into a ledger the repository's markdownlint refuses, so a finding quoting an email-shaped name blocks the next commit (1 point).
- Criteria passed:
  - AC1: Given a fresh project, when `critic.py record` writes a REJECT whose finding quotes `boundary-push@gatehost.test` outside a code span, then the ledger passes markdownlint under the repository's config with no MD034 finding, and the recorded finding still names the token. Fails on: the token is written bare and markdownlint reports MD034/no-bare-urls. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_ledger_lints.py::CriticLedgerBareUrlTests::test_an_email_shaped_finding_lints`
  - AC2: Given a fresh project, when `critic.py record` writes a finding quoting `www.example.com` outside a code span, then the ledger passes markdownlint with no MD034 finding. Fails on: the address is written bare and markdownlint reports MD034. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_ledger_lints.py::CriticLedgerBareUrlTests::test_a_www_address_finding_lints`
  - AC3: Given findings quoting an email inside a code span, an email in angle brackets and an `https://` URL, when `critic.py record` writes them, then each is written exactly as it is written today and the ledger lints clean. Fails on: a widened escape that wraps an already spanned or bracketed token again, writing nested backticks that break the row (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_ledger_lints.py::CriticLedgerBareUrlTests::test_a_spanned_or_bracketed_token_is_left_as_written`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1121: An author self-check record still reads stale in landing orders the per-file own-change view cannot see through: work recorded before its own commit, a cherry-pick, or another unit's hunk in a file the author also changed

- What changed: An author self-check record still reads stale in landing orders the per-file own-change view cannot see through: work recorded before its own commit, a cherry-pick, or another unit's hunk in a file the author also changed (3 points).
- Criteria passed:
  - AC1: Given US0101's self-check recorded over its uncommitted edit to `src/shared.py`, then US0102's commit of only its own hunk to that file, then US0101's commit of the recorded edit, when US0101 is briefed under `review.author_self_check: block`, then the brief is admitted. Fails on: the per-file view reads US0101's newest commit, which holds US0102's hunk, so the brief exits 2 as stale. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_self_check_hunk_binding.py::HunkBindingTests::test_a_record_before_the_units_commit_survives_a_sibling_landing_first`
  - AC2: Given US0101's self-check recorded at its commit on a side branch, and that commit cherry-picked onto main, where US0102 then commits its own hunk to `src/shared.py`, when US0101 is briefed on main under `block`, then the brief is admitted. Fails on: the record's commit is not an ancestor of HEAD, so the gate falls back to the content as it stands and exits 2 as stale. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_self_check_hunk_binding.py::HunkBindingTests::test_a_cherry_picked_commit_keeps_its_record`
  - AC3: Given either order above followed by one more edit of US0101's own to `src/shared.py` (uncommitted, or committed under US0101's id), or a side-branch record whose commit never reached main, when US0101 is briefed under `block`, then it is refused as stale. Fails on: a binding that checks only that the recorded hunks are present admits work the author never checked (this guard holds today and must still hold after the fix). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_self_check_hunk_binding.py::HunkBindingTests::test_an_unrecorded_hunk_of_the_units_own_still_stales_the_record`
  - AC4: Given the fix, when a reader reads help/review.md, reference-review.md's author self-check section, reference-config.md's `review.author_self_check` row and the self-check log header (`_SELF_CHECK_HEADER` and `sdlc-studio/reviews/author-self-checks.md`), then each describes the binding to the unit's own change and none says uncommitted recorded work is staled by another unit's commit landing first. Fails on: help/review.md:48-49 says a record of uncommitted work can still read as stale, reference-review.md:494-495 says it is staled by another unit's commit landing first, and reference-config.md:238 and the header describe the per-file view. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_self_check_hunk_binding.py::HunkBindingTests::test_the_pages_and_the_log_header_describe_the_hunk_binding`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1126: A seat-requested amendment of an open run's goal leaves the run state on the old goal, so the close's goal read reports 'a different goal'

- What changed: A seat-requested amendment of an open run's goal leaves the run state on the old goal, so the close's goal read reports 'a different goal' (1 point).
- Criteria passed:
  - AC1: Given a run opened on goal G with every seat's verdict recorded on G, when `goal-review record --goal G2 --amend-from G --requesting-seat qa` runs, then the run state's `sprint_goal` is G2, its `sprint_goal_amendments` entry records G to G2 with the qa seat as the requester (not `operator`), and `close_goal_judgement` judges G2 and not G. Fails on: the run state left on G, so the close judges the wording the amendment replaced. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::SeatAmendOpenRunTests::test_a_seat_requested_amendment_moves_the_goal_the_close_judges`
  - AC2: Given the same run after its goal verdict is recorded, when a seat-requested amendment of G is recorded, then it exits 2 naming that verdict and neither goal-review.json nor run-state.json changes. Fails on: rc 0 with a round recorded on G2 while the run's judged goal stays G. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::SeatAmendOpenRunTests::test_a_seat_requested_amendment_after_the_goal_verdict_is_refused`
  - AC3: Given an open run whose goal is G and a seat-requested amendment from another reviewed goal, or a closed run on G, when the amendment is recorded, then run-state.json is byte for byte unchanged. Fails on: a mutant moving the run's goal to whatever `--amend-from` names, or moving a closed run's goal. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::SeatAmendOpenRunTests::test_a_seat_requested_amendment_leaves_another_or_a_closed_run_alone`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1131: The close checklist's cost row never reads a run holding only its legacy baseline, and its main-thread-only re-derivation note has no test

- What changed: The close checklist's cost row never reads a run holding only its legacy baseline, and its main-thread-only re-derivation note has no test (2 points).
- Criteria passed:
  - AC1: Given a run holding only its legacy session_token_baseline and a readable closing session, when the close checklist is built, then its cost row reads the same measured figure as the report page. Fails on: `_ck_cost` calls `run_token_total(metered)` with no closing reading (`_ck_cost` in sprint_report.py), so the row reads 'unattributed' while the page reads a figure. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_checklist_cost_paths.py::CloseChecklistCostPathsTests::test_a_legacy_baseline_only_run_reads_as_the_page_does`
  - AC2: Given a measured run whose total re-derived one reading on an earlier counting basis, when the checklist's cost row is built, then its detail carries `run_state.rebased_note` for that total. Fails on: no test pins the note, so removing `rebased` from the `_ck_cost` detail leaves every module green. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_checklist_cost_paths.py::CloseChecklistCostPathsTests::test_the_cost_detail_names_the_re_derivation`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1204: A run metered by two harnesses adds the supplied delegated totals in full, even over a reading that already holds delegated spend

- What changed: A run metered by two harnesses adds the supplied delegated totals in full, even over a reading that already holds delegated spend (3 points).
- Criteria passed:
  - AC1: Given a run with a Claude main-thread session, an opencode session stamped includes_subagents True, and a delegated record tagged to the opencode harness, when `_run_tokens_actual` and the page's Tokens figure (both over every session's stamps) are read, then the tagged record is not added and an untagged record still is. Fails on: the whole delegated total is added because `includes_subagents` is an all() over the meters, so the opencode session's delegated spend counts twice. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_a_record_tagged_to_a_subagent_reading_harness_is_not_added`
  - AC2: Given a delegated record recorded with a harness, when `record_delegated_tokens` writes it, then the record carries that harness and `delegated_total` can exclude it by harness. Fails on: `record_delegated_tokens` has no harness field, so records cannot be split by harness. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_the_record_carries_its_harness`
  - AC3: Given a mixed run whose delegated records are all untagged, when the total is read, then they are added as before. Fails on: a fix that stops adding untagged records understates a Claude-only fan-out. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_untagged_records_are_added_as_before`
  - AC4: Given `sprint.py lane return` recording a lane run's usage under any harness (`claude`, `codex`, `opencode`), when the delegated record is written, then it carries no harness and the run's total adds it, because no shipped reader counts a lane worktree's session: a `claude -p` lane is its own session, the Codex reader leaves threads under the lane worktrees out, and the OpenCode reader matches only the repository root's own directory. Fails on: the call site tagging the lane's harness, which `subagent_readers` then drops, so the lane's spend is counted nowhere (round two's qa probe: a `codex` lane run of 1000 tokens read 4600 where the base read 5600). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_a_lane_run_return_leaves_its_record_untagged`
  - AC5: Given `retro.py` recording a delegated total with `--delegated-tokens 300 --delegated-harness opencode` in a run whose opencode session's reading holds its subagents, when the run's total is read (`_run_tokens_actual`, the page's Tokens figure and retro's accuracy total), then the 300 is not added; the same record without `--delegated-harness` is added as before; a `--delegated-harness` naming no known harness is refused with nothing recorded; and help/sprint.md names the flag beside `--delegated-tokens`. Fails on: no shipped command writing a harness-tagged record, so AC1's exclusion is reachable only through the Python API and the double count in this bug's title still happens (round three's qa probe: a 300-token record beside such a session read 4900 at HEAD and at base). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_a_delegated_total_recorded_with_its_harness_is_not_added_twice`
  - AC6: Given the same run, when retro's accuracy total is read from one capture (`accuracy --tokens-from-harness`), then a record tagged to a harness is left out only when that capture is that harness's own reading and holds its subagents, and the basis then says adding it would count that spend twice; under a capture of another harness (a Claude close beside an opencode-tagged record) the record is added, since that figure does not read the tagged harness's session, and no sentence says it is already counted. Fails on: a Claude capture of 4,000 leaving an opencode-tagged 300 out, so the retro states a figure that holds that spend nowhere, and the basis calling it counted twice (round five's qa probe). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::DelegatedHarnessTests::test_a_capture_of_another_harness_adds_a_tagged_record`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1219: migrate's dry run leaves its private bytecode directory behind when verify_ac's ceiling kills it, and BG1183 AC1 cannot pass verify_ac at its 120 s default

- What changed: migrate's dry run leaves its private bytecode directory behind when verify_ac's ceiling kills it, and BG1183 AC1 cannot pass verify_ac at its 120 s default (1 point).
- Criteria passed:
  - AC1: Given a `migrate.py run` whose collection guard has made its `sdlc-migrate-pyc-*` directory, when the process is killed with SIGKILL, then a later `migrate.py` start under the same TMPDIR removes the stale directory (a dead owner's) and leaves a live run's directory alone. Fails on: the directory left behind: SIGTERM is handled at migrate.py line 1132 but no hook runs on SIGKILL or on the timeout wrapper being killed by verify_ac. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_migrate.py::QuietCollectionTests::test_a_killed_runs_bytecode_directory_is_swept_by_the_next_run`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1311: `sprint.py lane land` removes the builder's worktree, so the builder cannot be resumed for a repair after a REJECT and a fresh builder must re-read the unit from cold

- What changed: `sprint.py lane land` removes the builder's worktree, so the builder cannot be resumed for a repair after a REJECT and a fresh builder must re-read the unit from cold (3 points).
- Criteria passed:
  - AC1: Given a unit built in an isolated worktree, landed with `sprint.py lane land` and then given a REJECT, when its repair is briefed with `sprint.py lane brief --units <id>`, then a worktree exists at the path it was built in, on the landed commit with a clean tree. Fails on: the path being gone after `lane land` (the `remove` step, `LAND_STEPS`), so the original builder cannot be resumed (reproduced by reading `_remove`: it runs `git worktree remove` and `branch -d` unconditionally). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_repair_brief_recreates_the_landed_worktree_at_its_path`
  - AC2: Given a unit whose land record is missing or whose original path is occupied, when its repair is briefed, then the brief still prints and names why no worktree was recreated; nothing is overwritten. Fails on: a repair brief that fails or overwrites a directory it did not create. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_repair_brief_with_no_land_record_or_an_occupied_path_still_prints`
  - AC3: Given the landing rows of `reference-sprint-toolchain.md`, when read, then they say `lane land` removes the worktree and `lane brief` for a repair recreates it at the same path. Fails on: the runbook silent on how a landed builder is resumed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_the_runbook_says_a_repair_brief_recreates_the_worktree`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1323: The commit-msg hook misses git's scissors line under a non-default `core.commentChar`, the multi-id rule still reads trailers below it, and `_ledger_rows` and BG1264's fragment say an edited ledger row owns nothing

- What changed: The commit-msg hook misses git's scissors line under a non-default `core.commentChar`, the multi-id rule still reads trailers below it, and `_ledger_rows` and BG1264's fragment say an edited ledger row owns nothing (3 points).
- Criteria passed:
  - AC1: Given a clone with `core.commentChar` set to `;`, when the commit-msg hook runs on a verbose message naming two ids, then the hook reads nothing below git's scissors line and writes its trailers above it. Fails on: `_SCISSORS_RE` (`^# -+ >8 -+$`) never matching `; ---- >8 ----`: `_scissors_cut` returned the line count, i.e. no cut (reproduced at HEAD). Verify: `pytest tools/tests/test_commit_msg_hook.py::DerivedTrailerTests::test_the_scissors_line_is_found_under_a_non_default_comment_character`
  - AC2: Given a verbose message whose subject names two ids and whose diff below the scissors line carries a `Refs:` diff context line naming both, when `check_commit_message` judges it, then it warns that the ids lack a trailer. Fails on: `check_commit_message` reading the whole message, so a trailer in git's diff satisfies the rule (reproduced at HEAD: returns `(0, None)`). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::CommitMsgCheckTests::test_a_refs_line_below_the_scissors_accounts_for_no_subject_id`
  - AC3: Given a commit editing one existing `critic-verdicts.md` row and leaving another untouched, when `_ledger_rows` is read, then the edited row's unit owns the ledger and the untouched row's unit does not, and its docstring says an added or edited row owns. Fails on: the docstring saying only an added row counts while an edited row (a `+` line in the -U0 diff) owns. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::RefsTrailerAttributionTests::test_an_edited_ledger_row_owns_and_an_untouched_one_does_not`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1361: US1001's note says 'this clone's refusal log', which misleads in a fresh clone

- What changed: US1001's note says 'this clone's refusal log', which misleads in a fresh clone (1 point).
- Criteria passed:
  - AC1: Given a run record that froze its lane-yield tally, when the lane-yield section is built from it, then the note names the closing clone's refusal log, not 'this clone's'. Fails on: `_lane_yield_section` appends "This clone's refusal log as the close read it", which in a fresh clone reads as that clone's own log when the tally came from the closing clone. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_yield.py::LaneYieldTests::test_a_frozen_tally_names_the_closing_clones_log`
  - AC2: Given a run record that froze nothing, when the section is built live, then the note adds no closing-clone sentence. Fails on: a reword applied to both branches would claim a closing clone where none froze a tally. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_yield.py::LaneYieldTests::test_a_live_tally_names_no_closing_clone`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1398: The tool-call budget in a multi-unit lane brief is printed once per unit and nothing states the lane's total

- What changed: The tool-call budget in a multi-unit lane brief is printed once per unit and nothing states the lane's total (1 point).
- Criteria passed:
  - AC1: Given an open run whose batch holds two Ready units of 1 and 5 points, when `sprint lane brief --units` names both, then the output states the lane's total once, after both briefs, as 128 tool calls over 2 units (38 + 90). Fails on: two per-unit `Budget:` lines and no total. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_total_budget.py::LaneTotalBudgetTests::test_a_multi_unit_brief_states_the_lane_total_once`
  - AC2: Given the same run, when `sprint lane brief --units` names one unit, then no lane-total line is printed and the brief still carries exactly one `Budget: N tool calls` line. Fails on: a mutant printing a total for a lane of one unit, which repeats its budget as a second figure. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_total_budget.py::LaneTotalBudgetTests::test_a_single_unit_brief_states_no_separate_total`
  - AC3: Given a two-unit lane in which one unit declares no Points, when the brief is printed, then the total line says no lane total is derived and names that unit, and states no number. Fails on: no statement at all, or a mutant summing only the sized unit and understating the lane. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_total_budget.py::LaneTotalBudgetTests::test_an_unsized_unit_leaves_the_lane_total_underived`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1404: critic.py record splits a verdict's ISSUES at every semicolon, so a semicolon inside one finding becomes an untagged finding and the record is refused

- What changed: critic.py record splits a verdict's ISSUES at every semicolon, so a semicolon inside one finding becomes an untagged finding and the record is refused (1 point).
- Criteria passed:
  - AC1: Given `--issues "[new] a; b"`, when `critic.py record` runs, then it exits 2, writes no ledger row, and its refusal names `\;` as the way to keep a semicolon inside one finding. Fails on: the refusal names only the three origin tags, never the escape. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_issues_semicolon.py::IssuesSemicolonTests::test_the_origin_refusal_names_the_escape`
  - AC2: Given a verdict file whose ISSUES line is `[new] a; b`, when `critic.py record --from-verdict <file>` runs, then it exits 2, writes no row, and the refusal names `\;`. Fails on: the same refusal without the escape, on the entry point reviewers use. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_issues_semicolon.py::IssuesSemicolonTests::test_the_from_verdict_refusal_names_the_escape`
  - AC3: Given `--issues "[new] a\; b"`, when `critic.py record` runs, then it records one finding that reads back as `a; b`. Fails on: a fix that changes the split or the escape instead of the message, against D0536 (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_issues_semicolon.py::IssuesSemicolonTests::test_an_escaped_semicolon_keeps_one_finding`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1429: A project Grok price entry with a lower long-context threshold is still booked at the shipped 200,000 threshold, so a long prompt is priced at the short rate and reads exact

- What changed: A project Grok price entry with a lower long-context threshold is still booked at the shipped 200,000 threshold, so a long prompt is priced at the short rate and reads exact (2 points).
- Criteria passed:
  - AC1: Given a project `pricing.models` grok-4.7 entry with a long-context threshold of 128000 and a Cursor hook ledger holding one 150,000-token prompt, when `meter_cursor.read` meters it for that repo root, then the prompt is booked under the long-context id. Fails on: `read_cli` calls `read_ledger(ledger)`, whose `_rates()` loads the shipped table only, so the prompt is booked at the short rate and the figure reads exact. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cursor_project_threshold.py::CursorProjectThresholdTests::test_a_project_threshold_moves_the_booking`
  - AC2: Given a Cursor ledger and no project pricing block, when it is metered, then the booking is the shipped table's, unchanged. Fails on: a threading of repo_root that breaks the default table. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cursor_project_threshold.py::CursorProjectThresholdTests::test_no_project_block_books_by_the_shipped_threshold`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1450: A reviewer's verdict file is refused by critic.py record over one code span with a leading space, and the review brief does not warn

- What changed: A reviewer's verdict file is refused by critic.py record over one code span with a leading space, and the review brief does not warn (1 point).
- Criteria passed:
  - AC1: Given a full-tier first-round brief from `critic.py brief`, when a reviewer reads its return contract, then the contract states that a code span must not begin or end with whitespace. Fails on: the contract says nothing about a code span's edges. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_code_span_warning.py::BriefCodeSpanWarningTests::test_the_return_contract_states_the_code_span_rule`
  - AC2: Given a light-tier brief and a `--rejoinder` brief for the same unit, when a reviewer reads each return contract, then each states the same code-span rule. Fails on: neither says anything about it, and a fix placed in one tier's section only leaves the other silent. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_code_span_warning.py::BriefCodeSpanWarningTests::test_every_brief_kind_states_the_code_span_rule`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1473: A damaged tracked run record reads on the brief as awaits its run's signature, not as damaged

- What changed: A damaged tracked run record reads on the brief as awaits its run's signature, not as damaged (2 points).
- Criteria passed:
  - AC1: Given a signed run whose listed learning is live, and its tracked record then corrupted so it no longer parses, when the seat is briefed, then the brief says the run's record is unreadable and names its path, and the learning is not carried. Fails on: the damaged record reading as awaits its run's signature. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_strike_learning.py::StrikeLearningTests::test_a_damaged_run_record_is_named_as_unreadable_on_the_brief`
  - AC2: Given a learning whose run's record is readable and unsigned, or absent, when the seat is briefed, then it still reads as awaiting its run's signature and names no damage. Fails on: the damaged state reported for a record that is only unsigned or absent. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_strike_learning.py::StrikeLearningTests::test_an_unsigned_or_absent_record_still_awaits_its_signature`
  - AC3: Given a tracked run record whose bytes are not UTF-8, when `read_tracked` or `signed_record` reads it, then `RunStateError` (or the unreadable state) names its path, with no traceback. Fails on: `read_tracked` catches OSError and JSONDecodeError only, so `UnicodeDecodeError` escapes (reproduced at HEAD cecc9dfe7: both `read_tracked` and `signed_record` raise it). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::TrackedRecordTests::test_a_non_utf8_record_is_named_as_unreadable`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1513: lane return --agent cannot price a builder spawned from another project's session: it looks for the transcript only under the lane repository's own projects directory

- What changed: lane return --agent cannot price a builder spawned from another project's session: it looks for the transcript only under the lane repository's own projects directory (3 points).
- Criteria passed:
  - AC1: Given a builder whose transcript lies under another project's directory in the harness's projects store, and none under the lane repository's own, when `sprint.py lane return --agent` names it, then the lane is priced from that transcript and the output names the directory it was read from. Fails on: a cross-repository lane left unpriced with a warning that no transcript exists. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::LanePricedTests::test_an_agent_spawned_from_another_project_s_session_is_priced`
  - AC2: Given a transcript for the agent under the lane repository's own project directory and another of the same name under a second project, when `lane return --agent` runs, then the lane repository's own is the one read. Fails on: the wider search preferring a foreign transcript over the local one. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::LanePricedTests::test_the_lane_repository_s_own_transcript_wins_over_another_project_s`
  - AC3: Given an agent id with no transcript under any project directory, and a second project directory in the store beside the lane repository's own, when `lane return --agent` runs, then it warns naming the agent, the lane repository's directory and the other project's directory it searched, and records no priced cost. Fails on: a warning that names only the lane repository's directory (today's), or a missing agent priced as nought. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::LanePricedTests::test_an_unknown_agent_names_every_directory_searched`
  - AC4: Given a throwaway HOME whose session store holds the session's main thread and reviewer `r1`'s transcript, with its Write of the verdict file, under project A's folder only, and a verdict file a brief issued for a unit in repository B, when `critic.py record --from-verdict <path> --root B` runs with `CLAUDE_CODE_SESSION_ID` naming that session and `SDLC_STUDIO_TRANSCRIPTS` unset, then the row's Source cell carries `session:<id> agent:r1` and the printed note names agent r1 and A's folder. Fails on: `provenance:unknown` with `session <id> has no transcript in <B's folder>`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py::VerdictProvenanceTests::test_a_reviewer_in_another_project_s_session_is_named`
  - AC5: Given the same session under repository B's own folder, and a decoy transcript of the same session id under project A's folder in which another agent wrote the file, when `critic.py record` runs for B, then the Source cell carries `session:<id> agent:r1` read from B's folder, as today, and the decoy is not read. Fails on: the wider search reading another project's session ahead of the repository's own. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_verdict_provenance.py::VerdictProvenanceTests::test_a_same_project_reviewer_resolves_from_its_own_folder`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1562: archive.py builds its output path from an unvalidated release label and can write outside the workspace

- What changed: archive.py builds its output path from an unvalidated release label and can write outside the workspace (2 points).
- Criteria passed:
  - AC1: Given a fixture workspace with one terminal row in the live story index, when `archive.py archive` runs with a `--release` label made of parent-directory segments, then it exits non-zero with a message naming the label, creates no file or directory inside or outside the workspace, and leaves the live index byte-identical. Fails on: exit 0, `escaped/story.md` written above the workspace and the row removed from the live table (reproduced at HEAD). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ReleaseLabelTraversalTests::test_a_label_with_parent_segments_is_refused_and_nothing_is_written`
  - AC2: Given the same fixture, when the label holds a path separator, is absolute, or is a bare dot or double-dot, then each is refused the same way with nothing written. Fails on: a traversal that survives by a spelling the first check missed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ReleaseLabelTraversalTests::test_a_separator_an_absolute_label_and_a_dot_segment_are_refused`
  - AC3: Given the same fixture, when the label is a plain single segment such as r2.5, then the row is archived under the type's archive folder and the census still counts it. Fails on: the validation refusing a legitimate release label. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ReleaseLabelTraversalTests::test_a_plain_label_still_archives`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1564: plan.py archive accepts a slug with parent segments and moves a file from outside the plans directory

- What changed: plan.py archive accepts a slug with parent segments and moves a file from outside the plans directory (2 points).
- Criteria passed:
  - AC1: Given a scratch directory holding a file beside the plans directory, when `plan.py archive` runs with a slug that begins with a parent-directory segment and names that file, then it exits 1 with a message naming the slug, the file is still where it was, and nothing is created under the archive folder. Fails on: exit 0, the file moved to `plans/archive/<name>.md` beside the month folder (reproduced at HEAD with slug `../CLAUDE`). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_plan.py::ArchiveTests::test_archive_refuses_a_slug_with_a_parent_segment`
  - AC2: Given a plans directory holding a plan, when the slug holds a path separator or is absolute, then each is refused with exit 1 and no file moved. Fails on: a traversal that survives by a spelling the first check missed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_plan.py::ArchiveTests::test_archive_refuses_a_separator_and_an_absolute_slug`
  - AC3: Given a plain slug naming an active plan, when `plan.py archive` runs, then the plan moves into the month folder as before. Fails on: the validation refusing a legitimate slug. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_plan.py::ArchiveTests::test_archive_happy_path`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1583: sprint sign names the wrong page when the later run has also closed, and three of US1290's guards have no test

- What changed: sprint sign names the wrong page when the later run has also closed, and three of US1290's guards have no test (2 points).
- Criteria passed:
  - AC1: Given run A closed and awaiting RPT0001 in its tracked record, and a later run B closed in the same checkout so its live state records RPT0002, when `sprint sign --report RPT0001` runs, then A's tracked record is sealed over RPT0001 and B's live state is byte for byte as it was, still awaiting RPT0002. Fails on: rc 2 with `RPT0001 is not this run's report - <B> records RPT0002. Sign the page the close filed.`, which sends the signer to B's page. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_sign_seals_the_named_waiting_run_while_a_later_run_awaits_too`
  - AC2: Given a closed run awaiting its signature in this checkout, when `sprint plan --write` names a batch overlapping its batch, then the live state still holds the waiting run's id and nothing is archived; a disjoint batch (the control) archives it and opens a new run id. Fails on: the mutant `batch is not None` in place of `_disjoint(state, batch)` in `open_run`'s archive branch surviving every test. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_an_overlapping_plan_never_archives_a_run_awaiting_its_signature`
  - AC3: Given a later run open in this checkout, a waiting tracked record, and `run_state.adopt_tracked` raising `RunStateError` (stubbed, as a lock or write failure raises it), when `sprint sign` names its report, then it exits 2 and the later run's live state is byte for byte as it was. Fails on: dropping `run_state.put_back(root, beside)` from the refused take-up branch surviving every test, which leaves the open run's state deleted. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py::RunOpenAcrossCheckoutsTests::test_a_refused_take_up_puts_the_open_run_back`
  - AC4: Given a tracked run record that cannot be parsed, when `status.awaiting_signature_lines` reads the project, then it returns one line starting `Awaiting signature: UNREADABLE` naming the record, and a readable record (the control) returns its sign command. Fails on: a mutant returning `[]` for the unreadable record surviving every test, so status reads a possible waiting run as none. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_awaiting_signature_status.py::AwaitingSignatureStatusTests::test_an_unreadable_record_is_named_not_read_as_none`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1583 (Low): sprint sign names the wrong page when the later run has also closed, and three of US1290's guards have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1591: The author self-check refuses a documentation page the unit's Affects declares as a claim surface, so a docs unit's claims in its own page cannot be recorded and the land refuses its self-check

- What changed: The author self-check refuses a documentation page the unit's Affects declares as a claim surface, so a docs unit's claims in its own page cannot be recorded and the land refuses its self-check (1 point).
- Criteria passed:
  - AC1: Given a unit whose Affects declare `docs/evidence.md`, `docs/guide.mdx` and its changelog fragment, when `critic.py brief --unit <id> --seat qa` runs, then the AUTHOR SELF-CHECK section's `1. Claim inventory, over:` line names both pages. Fails on: the line lists only the commit message, the four prose surfaces and the fragment. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_author_self_check.py::AuthorStepsTests::test_a_declared_page_is_named_in_the_inventory`
  - AC2: Given units declaring no page, an `.md` page, an `.mdx` page, and a page beside a fragment, when `author_self_check` prints step 1, then its surfaces, each read as `_surface_key` reads a claim's surface, are exactly the commit message, then `claim_surfaces(affects)`'s optional surfaces in order, then its fragments; and with `claim_surfaces` patched to return one more optional surface, the line names it. Fails on: the section's list is copied from `CLAIM_SURFACES` and the fragments, so it omits the pages `claim_surfaces` returns and ignores the patch. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_author_self_check.py::AuthorStepsTests::test_the_inventory_is_read_from_claim_surfaces`
  - AC3: Given a unit declaring `src/widget.py, tests/test_widget.py, changelog.d/US0802.md` and no page, when `critic.py brief` runs, then step 1 reads exactly `1. Claim inventory, over: the commit message; Resolutions; docstrings; comments; CHANGELOG; changelog.d/US0802.md.` as today. Fails on: a fix that lists the changelog fragment again as a page, or reorders or renames the existing surfaces (this control holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_author_self_check.py::AuthorStepsTests::test_a_unit_declaring_no_page_prints_as_before`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1591 (Low): The author self-check refuses a documentation page the unit's Affects declares as a claim surface, so a docs unit's claims in its own page cannot be recorded and the land refuses its self-check - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1598: README install table labels the GitHub Copilot row 'Copilot' because test_install_copilot_global.py pins that exact label, so the README and docs/harnesses.md name the harness differently

- What changed: README install table labels the GitHub Copilot row 'Copilot' because test_install_copilot_global.py pins that exact label, so the README and docs/harnesses.md name the harness differently (2 points).
- Criteria passed:
  - AC1: Control, passes today and must stay green: given the README Copilot row relabelled `GitHub Copilot`, when `test_install_copilot_global` and `test_readme_front_door` run, then both still pass, matching the row by label set (`Copilot` or `GitHub Copilot`) or by its `copilot` target. Fails on: a relabel that leaves either existing pin matching only the short label (no failure today, as README line 95 still reads Copilot). Verify: `pytest tools/tests/test_install_copilot_global.py::CopilotGlobalTests::test_docs_do_not_call_copilot_repo_scoped`
  - AC2: Given README.md, when its install table is read, then the Copilot row's first cell is `GitHub Copilot`, the name docs/harnesses.md uses. Fails on: the row's first cell reading Copilot today (README line 95). The test is new. Verify: `pytest tools/tests/test_readme_front_door.py::ReadmeFrontDoorTests::test_the_copilot_row_is_labelled_github_copilot`
  - AC3: Pin on behaviour that is already correct, so it cannot fail before the fix: given a report whose Cost model figure reads `NOT MEASURED`, when the evidence page row is built, then the models cell names no model. Fails on: a mutant dropping `NOT_MEASURED` from `_NO_MODEL` (sprint_report.py line 6821), which no test kills today; the test is new. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_page.py::EvidencePageTests::test_a_not_measured_model_figure_names_no_model`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1598 (Low): README install table labels the GitHub Copilot row 'Copilot' because test_install_copilot_global.py pins that exact label, so the README and docs/harnesses.md name the harness differently - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1606: The close's caller-check reads a static site's page and component changes as mechanisms no caller consumes

- What changed: The close's caller-check reads a static site's page and component changes as mechanisms no caller consumes (2 points).
- Criteria passed:
  - AC1: Given a unit whose Affects are `src/content/blog/post.mdx` and its changelog fragment, when `critic.py caller-check --unit <id>` runs, then it reports no finding and exits 0. Fails on: `[caller-unnamed]` naming `post.mdx` as a mechanism, exit 1. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_caller_check_rendered_paths.py::CallerCheckRenderedPathsTests::test_an_mdx_page_is_not_a_mechanism`
  - AC2: Given a project whose `sdlc-studio/.config.yaml` sets `review.rendered_paths` to globs covering `src/pages/`, `src/components/` and `src/data/`, when `critic.py caller-check` runs over units changing only `src/pages/index.astro`, `src/components/Card.astro` and `src/data/nav.json`, then it reports no finding and exits 0. Fails on: `[caller-unnamed]` for each unit, exit 1. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_caller_check_rendered_paths.py::CallerCheckRenderedPathsTests::test_a_declared_rendered_path_is_consumed_by_the_build`
  - AC3: Given the same config, a unit changing `src/lib/util.ts` is still reported `[caller-unnamed]`; and given no `review.rendered_paths`, a unit changing `src/pages/index.astro` is still reported. Fails on: a fix that exempts by file suffix or exempts every unit, so the check stops catching an unconsumed mechanism (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_caller_check_rendered_paths.py::CallerCheckRenderedPathsTests::test_code_outside_the_rendered_paths_is_still_asked_for_a_caller`
  - AC4: Given the shipped defaults, when a reader looks up `review.rendered_paths`, then config-defaults.yaml sets it to an empty list and reference-config.md documents it with that default. Fails on: the key exists in neither. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_caller_check_rendered_paths.py::CallerCheckRenderedPathsTests::test_the_key_is_documented_with_an_empty_default`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1608: goal-review brief and a first-round record accept a goal over the 20-word limit that sprint plan and an amendment refuse

- What changed: goal-review brief and a first-round record accept a goal over the 20-word limit that sprint plan and an amendment refuse (1 point).
- Criteria passed:
  - AC1: Given a project ready to brief, when `goal-review brief --goal <21 words> --seat qa` runs, then it exits 2 with the goal-length refusal and prints no brief on stdout; the same command with a 20-word goal (the control) exits 0 with the brief. Fails on: rc 0 with a brief for a goal the plan will refuse. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::GoalLengthAtReviewTests::test_the_brief_refuses_a_goal_over_twenty_words`
  - AC2: Given no goal-review round recorded, when a first-round `goal-review record` names a 21-word goal, by `--goal` and again by a `--fields-file` goal, then each exits 2 with the goal-length refusal and goal-review.json is not written; a 20-word goal (the control) is recorded. Fails on: rc 0 with the round written, so the seats judge wording the plan can never take. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::GoalLengthAtReviewTests::test_a_first_round_record_refuses_a_goal_over_twenty_words`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1650: persona_goals reads an unclosed <!-- inside code as a comment that hides a card's End goals, and attaches a nested Verify to whichever goal came last

- What changed: persona_goals reads an unclosed <!-- inside code as a comment that hides a card's End goals, and attaches a nested Verify to whichever goal came last (3 points).
- Criteria passed:
  - AC1: Given a card with a fenced html block holding `<!--` above `## End Goals` with goals 1 and 2 below, when `persona_goals.end_goals` reads it, then both goals are returned; an inline code span holding `<!--` likewise hides nothing. Fails on: `end_goals` returning `[]` because the comment scan ignores fences and spans (reproduced at HEAD). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::CommentInsideCodeTests::test_an_unclosed_comment_opener_in_code_hides_no_goal`
  - AC2: Given goal 2 followed by a `Notes:` paragraph with an indented `- **Verify:** npm test`, when `end_goals` reads it, then goal 2 has no Verify and the nested line attaches to no goal. Fails on: goal 2 taking the Verify of a later note (reproduced at HEAD: `verify='npm test'`). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::NestedLineAttachmentTests::test_a_nested_line_under_a_note_attaches_to_no_goal`
  - AC3: Given a goal with two nested Verify lines, when the card is validated, then `persona-goal-verify` warns of the second, named by card and goal number, and `reference-persona.md`'s rule table says so. Fails on: the second Verify silently replacing the first (reproduced at HEAD: `verify='b'`). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_goal_lines.py::NestedLineAttachmentTests::test_a_second_verify_on_one_goal_is_a_finding`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1650 (Low): persona_goals reads an unclosed <!-- inside code as a comment that hides a card's End goals, and attaches a nested Verify to whichever goal came last - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1658: The goal brief's no-current-batch answer names a goal-review flag that does not exist, and two of US1036's framing branches have no test

- What changed: The goal brief's no-current-batch answer names a goal-review flag that does not exist, and two of US1036's framing branches have no test (1 point).
- Criteria passed:
  - AC1: Given a project with no current plan, when `goal-review brief` answers `NO CURRENT BATCH TO BRIEF`, then the command the answer names, run as written with a worklist file in place of `<file>`, exits 0 and prints a brief. Fails on: the answer naming `--worklist`, which argparse refuses as an unrecognised argument. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_the_stale_plan_answer_names_a_command_that_runs`
  - AC2: Given the fixture's worklist and goal, when `goal-review brief --seat qa` runs, then the first line of its output is `You are the qa review seat. Read and adopt the charter at`, and the unframed brief (the control) does not open with it. Fails on: a mutant appending the framing after the body surviving every test. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_a_framed_brief_opens_with_its_seat`
  - AC3: Given a project with no plan written and no worklist, when `goal-review brief --seat security` names a seat no card fills, then it exits 2 naming the roster, prints nothing on stdout and writes no plan; `--seat qa` there (the control) gives the NO CURRENT BATCH answer with exit 0. Fails on: a mutant resolving the card after the stale-plan check, which answers the unknown seat with exit 0. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py::GoalReviewSeatBriefTests::test_an_unknown_seat_with_no_plan_is_refused`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1658 (Low): The goal brief's no-current-batch answer names a goal-review flag that does not exist, and two of US1036's framing branches have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1673: verdict_polarity reads a seat's 'partial' as unclear, so a goal clause every seat answered partial reads UNANSWERED at the close

- What changed: verdict_polarity reads a seat's 'partial' as unclear, so a goal clause every seat answered partial reads UNANSWERED at the close (1 point).
- Criteria passed:
  - AC1: Given the answers `partial - two cards lack a lens`, `Partly` and `partially, see notes`, when `sprint.verdict_polarity` reads each, then it returns `partial`, while `yes`, `no - not at the stated appetite` and `maybe later` still read `yes`, `no` and `unclear`. Fails on: every partial answer read as `unclear`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_partial_clause_verdict.py::PartialClauseVerdictTests::test_partial_reads_as_its_own_polarity`
  - AC2: Given a goal-review round whose three seats answer clause A `partial - <reason>`, clause B `yes` and clause C `no`, and one seat answers clause D `maybe`, when `sprint._recorded_clause_verdicts` reads the four clauses, then A is `partial` for each seat, B `achieved`, C `missed`, and D absent. Fails on: clause A absent, so the panel reads it UNANSWERED. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_partial_clause_verdict.py::PartialClauseVerdictTests::test_a_clause_answered_partial_reaches_the_panel_as_partial`
  - AC3: Given a run whose goal has that clause A and a round answering it partial, when `sprint.close_goal_judgement` runs, then the panel line reports A as `partial` and does not print `UNANSWERED` for it. Fails on: `UNANSWERED (3 seat(s) silent): <clause A>` at the close. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_partial_clause_verdict.py::PartialClauseVerdictTests::test_the_close_reports_a_partial_clause_not_unanswered`
  - AC4: Given a whole-goal seat verdict whose achievable answer is `partial - the appetite is tight`, when `sprint.goal_review_status` reads it, then the seat is not listed in `objections`. Fails on: a mutant mapping partial to `no`, which turns a hedge into an objection on the plan. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_partial_clause_verdict.py::PartialClauseVerdictTests::test_a_whole_goal_partial_is_not_an_objection`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1673 (Low): verdict_polarity reads a seat's 'partial' as unclear, so a goal clause every seat answered partial reads UNANSWERED at the close - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1692: The close's goal judgement never rules a defect on the clause basis: _open_defects never reads Falsifies

- What changed: The close's goal judgement never rules a defect on the clause basis: _open_defects never reads Falsifies (2 points).
- Criteria passed:
  - AC1: Given a run whose goal is one clause and an open Low bug whose file carries `> **Falsifies:** <that clause>`, when `sprint close` runs with `_open_defects` unpatched, then the close prints `BLOCKS THE GOAL CLAIM <id>: falsifies the goal clause: <clause>`, the report's goal judgement row reads `blocks the goal claim` for it, and the close exits 0. Fails on: the bug ruled leavable, `falsifies no goal clause`, with `0 BLOCKING`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_goal_judgement_in_report.py::CloseGoalJudgementInReportTests::test_a_falsifies_field_in_the_bug_file_blocks_the_goal_claim`
  - AC2: Given three bugs, one Open with a `Falsifies` field, one Open with none and one Fixed with a `Falsifies` field, when `sprint._open_defects` reads the project, then only the first carries `falsifies`, with the field's text, and the Fixed bug is not listed. Fails on: no defect ever carrying `falsifies`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_goal_judgement_in_report.py::OpenDefectsFalsifiesTests::test_open_defects_reads_falsifies_only_where_declared`
  - AC3: Given `critic.judge_defects_against_goal`'s docstring, when it is read, then it no longer says a defect blocks because it names a clause, which no code checks. Fails on: the docstring's `it names one, or an explicit` clause still present. Verify: `shell ! grep -q "it names one, or" .claude/skills/sdlc-studio/scripts/critic.py`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1692 (Low): The close's goal judgement never rules a defect on the clause basis: _open_defects never reads Falsifies - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1698: A unit approved in a ruled round past the cap stays dropped from the batch, so the close and the report do not credit it

- What changed: A unit approved in a ruled round past the cap stays dropped from the batch, so the close and the report do not credit it (2 points).
- Criteria passed:
  - AC1: Given an open run whose batch dropped US0101 as carried at the review cap (carry bug BG0001), when the rejecting reviewer's APPROVE is recorded through `critic.py record`, then the run's batch holds US0101 again and `batch_changes` ends with an add for US0101 whose reason names BG0001. Fails on: the batch stays without US0101 and `batch_changes` holds only the drop. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py::CarryDischargeRejoinsBatchTests::test_the_discharging_approve_returns_the_unit_to_the_batch`
  - AC2: Given the same carried unit and an accepted decision naming it, when the APPROVE is recorded with `--ruling DNNNN`, then the unit rejoins the batch as in AC1 and the add's reason names the ruling too. Fails on: the batch stays without the unit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py::CarryDischargeRejoinsBatchTests::test_a_ruled_approve_returns_the_unit_to_the_batch`
  - AC3: Given a carried unit discharged in a later run whose batch already holds it, or an APPROVE recorded with no open run, when `critic.py record` writes it, then the batch is unchanged and no add is recorded. Fails on: a fix that adds on every APPROVE of a once-carried unit, writing a duplicate entry or a run state where none was open (this guard holds today). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py::CarryDischargeRejoinsBatchTests::test_no_add_outside_the_carrying_run`
  - AC4: Given the discharge in AC1, when the operator reads the record's output and reference-review.md's carry and discharge paragraph, then both say the unit rejoins the carrying run's batch, and the output names BG0001 as still Open with the command that closes it. Fails on: the output says only that the APPROVE was recorded, and the page names no rejoin. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_carry_discharge_rejoins_batch.py::CarryDischargeRejoinsBatchTests::test_the_output_and_the_review_reference_name_the_rejoin`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1698 (Low): A unit approved in a ruled round past the cap stays dropped from the batch, so the close and the report do not credit it - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG1736: The commit-msg attribution note advises a schema 3 id by its dashless key

- What changed: The commit-msg attribution note advises a schema 3 id by its dashless key (1 point).
- Criteria passed:
  - AC1: Given a fixture project whose `BG-01JQK3F8` record declares `src/v3.py` in its Affects, when `src/v3.py` is staged with the message `fix(BG9002): b`, then `unnamed_unit_attribution`'s note advises `Refs: BG-01JQK3F8`, the id spelt as its artefact spells it. Fails on: the note ending `Refs: BG01JQK3F8`, a spelling no artefact carries. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::UnnamedUnitAttributionTests::test_the_note_spells_a_schema_3_id_dashed`
  - AC2: Given the same fixture with a sequential id (BG0042) owning the staged file, when the note is built, then it still advises `Refs: BG0042`. Fails on: a fix that re-spells every id and changes the sequential form. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::UnnamedUnitAttributionTests::test_the_note_keeps_a_sequential_id_unchanged`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1736 (Low): The commit-msg attribution note advises a schema 3 id by its dashless key - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-24 over fingerprint c554d224c96c99c8.
- Report: RPT0044.

### BG0952: An Open Questions item declaring None after a dash is read as unanswered - `_DECLARES_NONE_RE` does not allow a leading dash

- What changed: An Open Questions item declaring None after a dash is read as unanswered - `_DECLARES_NONE_RE` does not allow a leading dash (1 point).
- Criteria passed:
  - AC1: `- [ ] <U+2014> None ...` (em dash), `- [ ] <U+2013> None` (en dash) and `- [ ] - None.` are not reported as open questions, shown by a test. Fails on: `_DECLARES_NONE_RE` has no leading-dash allowance, so the em dash, en dash and hyphen forms are reported as unresolved. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_declares_none_forms.py -k dash_forms`
  - AC2: `- [ ] Nonetheless, should we ...?` is still reported (the word boundary still holds). Fails on: nothing yet pins the word boundary, so a loosened pattern that also swallowed `Nonetheless` would pass unnoticed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_declares_none_forms.py -k word_boundary`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG0960: A plan refused for a missing Verify line tells you to add Affects and Points

- What changed: A plan refused for a missing Verify line tells you to add Affects and Points (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG0969: sprint close --file-and-close silently drops a supplied --goal-verdict, then refuses because the goal is unjudged - a hard blocker it cannot file

- What changed: sprint close --file-and-close silently drops a supplied --goal-verdict, then refuses because the goal is unjudged - a hard blocker it cannot file (1 point).
- Criteria passed:
  - AC1: --file-and-close with --goal-verdict and --note either records the verdict or refuses up front naming the flag it ignored. Fails on: `cmd_close` sets the supplied verdict to None under `--file-and-close`, so the flag is dropped silently and the close is refused as goal unjudged. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_file_and_close_goal_verdict.py -k supplied_verdict_not_silently_dropped`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG0973: artifact.py new --type review warns 'its acceptance criteria are still the scaffold placeholder' although the review scaffold has no Acceptance Criteria section

- What changed: artifact.py new --type review warns 'its acceptance criteria are still the scaffold placeholder' although the review scaffold has no Acceptance Criteria section (1 point).
- Criteria passed:
  - AC1: Minting a review record prints no grooming warning about a section its template lacks. Fails on: `artifact.py new --type review` prints the NOT FINISHED grooming line for a template that has no Acceptance Criteria section. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact_review_scaffold.py -k no_ac_warning_for_review`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1006: sprint batch add prints a refusal for an unresolvable Affects path but adds the unit anyway

- What changed: sprint batch add prints a refusal for an unresolvable Affects path but adds the unit anyway (2 points).
- Criteria passed:
  - AC1: In `warn` mode, `sprint batch add` labels an Affects finding as a warning on a line that says the unit was added anyway, so no line of its output reads as a refusal. Fails on: in `warn` mode the Affects finding prints after the add with no warning label and no added-anyway wording, so it reads as a refusal. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::BatchAddWordingTests::test_a_warned_add_says_it_added_the_unit`
  - AC2: An Affects entry that is not a path at all (words and spaces, no file shape) is named as not a path, and never told that "a file the unit CREATES is fine". Fails on: a non-path entry such as `HA scripts foo / bar` is printed with `(a file the unit CREATES is fine)` and is not named as not a path. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::BatchAddWordingTests::test_a_non_path_affects_is_named_as_not_a_path`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1013: The waiver remedy the close and the checklist print omits --authorised-by, so the command as printed is refused

- What changed: The waiver remedy the close and the checklist print omits --authorised-by, so the command as printed is refused (1 point).
- Criteria passed:
  - AC1: Every waiver remedy the close or the checklist prints, run as printed with its placeholders filled, records the waiver. Fails on: the three remedies print `decisions.py waive` without `--authorised-by`, so the command as printed is refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_waiver_remedy_runs.py::WaiverRemedyTests::test_each_printed_remedy_records_as_printed`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1017: validate warns pseudo-verify on the Verify line a request's own writers put beneath each criterion

- What changed: validate warns pseudo-verify on the Verify line a request's own writers put beneath each criterion (2 points).
- Criteria passed:
  - AC1: Given a CR filed by `file_finding.py file --type cr` with a `verify` entry, and a CR whose criterion prose ends `Verify: rg -qi effort sprint.py`, when `validate.py check --file` runs on each, then the first draws no pseudo-verify warning and the second does, advising a `- **Verify:**` line beneath the criterion. Fails on: `scan_prose_acs` judging every line of the section (today), or an exemption keyed on the word Verify rather than the parsed block. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_request_verify_line.py::RequestVerifyLineTests::test_only_a_command_in_criterion_prose_is_warned`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1026: An AC heading with a suffix after its id (`### AC3 (DEFERRED)`) is not parsed as a criterion, so its Verify line is folded into the criterion above

- What changed: An AC heading with a suffix after its id (`### AC3 (DEFERRED)`) is not parsed as a criterion, so its Verify line is folded into the criterion above (1 point).
- Criteria passed:
  - AC1: Given a story whose third criterion heading is `### AC3 (DEFERRED)` with its own `Verify: manual` line, when `verify_ac` lists the story's criteria, then AC3 is listed with the manual Verify line and AC2 keeps only its own. Fails on: `AC_HEADING_RE` accepts only a colon and title after the id, so `### AC3 (DEFERRED)` opens no criterion and its Verify line folds into AC2. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ac_heading_with_suffix.py::AcHeadingWithSuffixTests::test_a_suffixed_heading_opens_its_own_criterion`
  - AC2: Given a heading `### AC10: title`, when the criteria are parsed, then it opens AC10, never AC1 with a suffix. Fails on: a loosened heading pattern that matches the id prefix would read `AC10` as AC1 with a suffix; today nothing tests it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_ac_heading_with_suffix.py::AcHeadingWithSuffixTests::test_ac10_is_not_ac1_with_a_suffix`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1068: artifact.py retitle rewrites an inbound link's target but leaves its link text naming the old title, so an epic's story breakdown reads the retired title

- What changed: artifact.py retitle rewrites an inbound link's target but leaves its link text naming the old title, so an epic's story breakdown reads the retired title (1 point).
- Criteria passed:
  - AC1: After `retitle`, an epic's breakdown link to the retitled story carries the new title as its text as well as the new path. Fails on: retitle rewrites the link target only, so the epic breakdown link text still reads `US1080: <old title>`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_link_text.py -k breakdown_link_text_follows_the_retitle`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1103: The close binds the untracked files it leaves into the signature without naming them, so tidying one refuses the sign

- What changed: The close binds the untracked files it leaves into the signature without naming them, so tidying one refuses the sign (1 point).
- Criteria passed:
  - AC1: A close over a tree holding an untracked file names that file as bound into the signature, and a close over a tree with none names no file. Fails on: the close records its tree with `git add -A` and names no untracked file it binds, so tidying one later refuses the sign without warning. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_names_bound_untracked.py::CloseNamesBoundUntrackedTests::test_a_close_names_each_untracked_file_it_binds`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1128: The close's goal panel and the next amendment's carry read only the latest goal-review round, while the plan reads every round on the latest wording, so after an owing seat records alone they disagree on which verdicts stand

- What changed: The close's goal panel and the next amendment's carry read only the latest goal-review round, while the plan reads every round on the latest wording, so after an owing seat records alone they disagree on which verdicts stand (2 points).
- Criteria passed:
  - AC1: Given a goal amended with one seat asking to re-review and that seat's verdict recorded alone, when the close's goal panel is read, then it names every seat's verdict on the latest wording, as the plan does. Fails on: `_recorded_goal_seats` and `_recorded_clause_verdicts` read only the latest round, so the panel shows the one seat that recorded alone while the plan shows every seat answered. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::ClosePanelRoundsTests::test_the_close_panel_reads_every_round_on_the_latest_wording`
  - AC2: Given G reviewed by three seats with qa asking to re-review, amended to G2 at engineering's request, and qa's verdict on G2 recorded alone, when G2 is amended to G3, then every seat's standing verdict on G2 carries (none is owed but a seat that asked), and `--requesting-seat product` is accepted, as the plan's read says product's verdict on G2 stands. Fails on: the amendment's carry reads only the last round on the prior wording (sprint.py:11452), so amending again re-opens standing seats and refuses `--requesting-seat product` as having no verdict on G2. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_goal_review_one_round.py::ClosePanelRoundsTests::test_the_next_amendment_carries_from_every_round_on_the_prior_wording`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1151: The interface-path persona router reads a template placeholder as a declared interface, cuts a row at an escaped pipe, leaves ./ unpinned, and disagrees with validate on overlap

- What changed: The interface-path persona router reads a template placeholder as a declared interface, cuts a row at an escaped pipe, leaves ./ unpinned, and disagrees with validate on overlap (3 points).
- Criteria passed:
  - AC1: A card whose Interface row still carries the template's `{{...}}` slot is treated as declaring no interface, and the missing-interface warning names it. Fails on: `persona_interface_paths` reads the example code spans in the unfilled `{{optional ...}}` slot as declared paths, so the card declares src and bin/run with no warning. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::PersonaInterfacePathsTests::test_a_row_with_the_template_slot_declares_no_interface`
  - AC2: An escaped pipe in the Interface cell does not end the row, so every span after it is read. Fails on: `_INTERFACE_ROW_RE` stops at an escaped pipe, so the spans after it are lost. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::PersonaInterfacePathsTests::test_an_escaped_pipe_does_not_end_the_interface_row`
  - AC3: Dropping the ./ normalisation on either side fails a test. Fails on: dropping `removeprefix('./')` at `sdlc_md.py`:2842 or artifact.py:368 leaves every test green. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::InterfacePrimaryTests::test_a_dot_slash_path_matches_on_both_sides`
  - AC4: validate reports two Primaries whose declared paths are equal or nested, whatever their prose. Fails on: validate.py compares the row text, so two Primaries with different prose and the same or nested paths pass. Verify: `pytest tools/tests/test_persona_coherence.py::TwoPrimaryCastTests::test_validate_reports_two_primaries_with_overlapping_declared_paths`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1152: artifact.py batch writes a list-valued affects as a Python repr, so the Affects line reads ['hooks/pre-push']

- What changed: artifact.py batch writes a list-valued affects as a Python repr, so the Affects line reads ['hooks/pre-push'] (1 point).
- Criteria passed:
  - AC1: A batch spec item with a list-valued affects renders `> **Affects:** a, b`, and the minted unit's Affects parses to those paths. Fails on: `artifact.py batch` renders a list-valued affects as a Python repr, so the Affects line reads `['hooks/pre-push']` and parses to one bracketed token. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BatchAffectsTests::test_a_list_valued_affects_renders_as_a_path_list`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1193: sdlc_md.corpus_cache hands later callers the path spelling of the first walk, so a relative root then an absolute one raises ValueError in reconcile

- What changed: sdlc_md.corpus_cache hands later callers the path spelling of the first walk, so a relative root then an absolute one raises ValueError in reconcile (1 point).
- Criteria passed:
  - AC1: Inside `corpus_cache()`, a relative-root read followed by an absolute-root `reconcile._census_filenames` returns the same names as outside the cache, with no ValueError. Fails on: the cache hands later callers the first walk's path spelling, so a relative root then an absolute one raises ValueError in `_census_filenames`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_corpus_cache_roots.py::CorpusCacheRootsTests::test_a_relative_then_an_absolute_root_returns_the_same_names`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1237: Orchestration frictions: batch add takes an id with no file, and a re-review's prior-finding notes parse as a blocking item

- What changed: Orchestration frictions: batch add takes an id with no file, and a re-review's prior-finding notes parse as a blocking item (2 points).
- Criteria passed:
  - AC1: batch add refuses an id with no artefact file, naming it. Fails on: `batch add` accepts an id with no artefact file and reports it added. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestration_frictions.py::OrchestrationFrictionsTests::test_batch_add_refuses_an_id_with_no_artefact_file`
  - AC2: A verdict with BLOCKING: none followed by a further section records as having no blocking item. Fails on: `critic.py record` parses the prior-finding section after `BLOCKING: none` as the blocking item `none PRIOR FINDING RULING` and refuses. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestration_frictions.py::OrchestrationFrictionsTests::test_blocking_none_before_a_further_section_records_no_blocking_item`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1251: Three lane frictions each cost a hand-fix: an in-flight warning per sibling lane on every brief, a hand-in fragment not linted before the commit, and a hand-in line that names its fields but not the values the record accepts

- What changed: Three lane frictions each cost a hand-fix: an in-flight warning per sibling lane on every brief, a hand-in fragment not linted before the commit, and a hand-in line that names its fields but not the values the record accepts (2 points).
- Criteria passed:
  - AC1: Given two lanes in flight, when `sprint.py lane brief` briefs a third unit, then one line names the units in flight, and the full restart warning is printed only for the briefed unit when it is itself in flight. Fails on: one WARNING per sibling lane. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneInFlightTests::test_a_brief_names_sibling_lanes_in_one_line`
  - AC2: Given a hand-in whose changelog fragment has a wrapped line opening `+ 3`, when `sprint.py lane land` runs, then it refuses before the commit, naming the file and the markdown rule, and a clean hand-in beside it lands. Fails on: the refusal arriving from the commit hook, or an absent linter read as a pass without saying so. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_hand_in_fragment_that_fails_markdownlint_is_refused_before_the_commit`
  - AC3: Given a unit whose Affects declares test files, when its lane brief is printed, then the hand-in line names the accepted rulings TRUE, FALSE and UNVERIFIABLE, written bare, and says each mutant's test is a `path::name` in one of those test files, naming them. Fails on: a line naming only the field names. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_hand_in_line_names_the_accepted_rulings_and_test_files`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1269: `sprint plan` puts every unit in one shared-file cluster when they share a reference doc, so a collision in one code file is hidden and nothing keeps those units sequential

- What changed: `sprint plan` puts every unit in one shared-file cluster when they share a reference doc, so a collision in one code file is hidden and nothing keeps those units sequential (2 points).
- Criteria passed:
  - AC1: Given a batch whose units all declare one reference doc and two of which also declare one code file, when `sprint.py plan` prints its shared-file report, then a line of its own names that pair and the code file they share. Fails on: the code file listed only inside the batch-wide cluster. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SharedFileClusterTests::test_a_pair_sharing_a_code_file_is_named_on_its_own_line`
  - AC2: Given the same batch, when the lane partition is computed, then the two units sharing the code file sit in one lane or in strictly sequential waves. Fails on: both units placed in parallel lanes of one wave. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LanePartitionTests::test_units_sharing_a_code_file_are_never_parallel`
  - AC3: Given units that share only a prose file, when the batch is planned, then the share is reported as advisory and the partition is unchanged. Fails on: a shared reference doc forcing the units sequential. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SharedFileClusterTests::test_a_shared_prose_file_stays_advisory`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1287: Every lane brief's standing obligation hard-codes `main` and tells the builder to fast-forward, contradicting the same brief's 'do not commit'

- What changed: Every lane brief's standing obligation hard-codes `main` and tells the builder to fast-forward, contradicting the same brief's 'do not commit' (1 point).
- Criteria passed:
  - AC1: Given any batch unit in a worktree lane, when `sprint lane brief` prints its standing obligations, then the landing obligation says the lane is landed by `sprint lane land` onto the root's branch (a unit declaring `Isolation: home` is instead committed by the orchestrator onto the root's branch), with no PR opened and no branch pushed, and no obligation holds the literal `main` or tells the builder to fast-forward. Fails on: a brief that tells the builder to fast-forward onto `main` beside its own 'Do not commit', or names `main` in a project whose trunk is called something else. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_landing_obligation_names_lane_land_and_no_branch`
  - AC2: Given the reworded obligation, when the brief is printed, then it still excepts a project whose `release_strategy` is `pr-required`. Fails on: the rewording dropping the exception, so a PR project's builder is told to open no PR. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_landing_obligation_keeps_the_pr_required_exception`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1292: `sprint lane brief` run in a builder worktree that is behind the root's branch prints the worktree's stale copy of the unit without a warning

- What changed: `sprint lane brief` run in a builder worktree that is behind the root's branch prints the worktree's stale copy of the unit without a warning (2 points).
- Criteria passed:
  - AC1: Given a linked worktree whose HEAD is not a descendant of the main worktree's branch tip, where that tip holds a newer commit to the unit's criteria, when `sprint.py lane brief --units <unit>` runs in the worktree, then stderr carries a WARNING naming both commits and the `git merge --ff-only <branch>` that brings the unit up to date. Fails on: the worktree's stale copy of the unit briefed with no warning. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_a_worktree_behind_the_roots_branch_is_warned_with_the_fast_forward`
  - AC2: Given a linked worktree at or ahead of the main worktree's branch tip, and the main worktree itself, when `lane brief` runs in each, then no such warning is printed and the brief is the one printed today. Fails on: a warning on every brief, which a builder learns to ignore. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_an_up_to_date_worktree_and_the_root_are_not_warned`
  - AC3: Given a builder briefed by `lane brief` in a harness worktree that starts at origin's commit, the brief names the fast-forward step and the base the builder must be at before building (carried from BG1338). Fails on: the brief names neither the step nor the base, so a harness worktree builds on origin's stale commit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_brief_names_the_fast_forward_step_and_the_base_to_build_on`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1296: `sprint lane land` names a unit's brief and no-brief note by the unit id as typed, so `--units us0101` writes `us0101-qa.none` beside `US0101-qa.txt` and leaves the canonical brief in place

- What changed: `sprint lane land` names a unit's brief and no-brief note by the unit id as typed, so `--units us0101` writes `us0101-qa.none` beside `US0101-qa.txt` and leaves the canonical brief in place (1 point).
- Criteria passed:
  - AC1: Given `US0101-qa.txt` left by an earlier landing, when `sprint lane land --units us0101` lands a repair with no self-check, then `US0101-qa.txt` is removed, the note is written as `US0101-qa.none`, and no file named for the lower-case spelling exists under the briefs directory. Fails on: `us0101-qa.none` written beside the earlier round's `US0101-qa.txt`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_lower_case_unit_id_names_the_canonical_brief_and_note`
  - AC2: Given that landing, under `review.author_self_check: report`, when `sprint lane accept --unit US0101` is given an APPROVE, then it is refused for want of a brief and nothing is recorded, and `--unit us0101` is refused the same way. Fails on: the verdict recorded against the earlier round's brief. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_accept_reads_the_brief_by_the_normalised_unit_id`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1304: `artifact.py new` wraps a file name inside a path in backticks, so tools/tests/x.py in a CR's Impact or criteria is written as tools/tests/`x.py`

- What changed: `artifact.py new` wraps a file name inside a path in backticks, so tools/tests/x.py in a CR's Impact or criteria is written as tools/tests/`x.py` (1 point).
- Criteria passed:
  - AC1: Given a fields file whose impact, summary and one criterion each name a path with a directory in prose (the tools/tests path of a test module), when `artifact.py new --type cr --fields-file` writes the request in a scratch root, then each section holds the path whole, inside one code span or untouched, and nowhere a directory followed by a backticked file name. Fails on: one path split into prose and a code span, which breaks a reader's copy of it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::SuppliedContentLandsTests::test_a_path_with_a_directory_is_never_split_by_a_code_span`
  - AC2: Given the one prose escaper, `file_finding._md_safe`, when it is given a slash-joined path, a bare underscored identifier and a path already inside a code span, then the path comes back as one token, the identifier is still wrapped and the spanned path is unchanged. Fails on: the fix switching off the identifier pass, or re-wrapping a span. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::MdSafeProseTests::test_a_slash_joined_path_is_one_token`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1307: The shipped persona registry reader parses only the Primary, Secondary and Negative headings of `personas/index.md`, so a Served persona such as RFC0063's change approver is invisible to `status` and `hint`

- What changed: The shipped persona registry reader parses only the Primary, Secondary and Negative headings of `personas/index.md`, so a Served persona such as RFC0063's change approver is invisible to `status` and `hint` (2 points).
- Criteria passed:
  - AC1: Given a `personas/index.md` with a `## Served` heading listing one card beside Primary, Secondary and Negative entries, when `sdlc_md.persona_registry` reads it, then the Served entry is returned with role `served` and its card path, beside the other three. Fails on: a Served persona invisible to every command that reads the registry. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::PersonaRegistryTests::test_a_served_entry_is_returned_beside_the_three_roles`
  - AC2: Given an index that also holds Supplemental and Customer headings, a `## Secondary (served, never at the Primary's expense)` heading and a `## Review seats` heading, when the reader parses it, then every cast role the persona guide declares is read under its own name, the parenthesis names no role, and no seat card is returned as a persona. Fails on: a role read from a heading's parenthesis, or a non-role heading's bullets registered. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::PersonaRegistryTests::test_every_declared_cast_role_is_read_and_a_parenthesis_names_none`
  - AC3: Given the control index holding only Primary, Secondary and Negative, when the reader parses it, then it returns exactly the entries and roles it returns today. Fails on: the wider grammar changing what an existing registry declares. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::PersonaRegistryTests::test_registry_parses_each_declared_role`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1328: `artifact.py new --type story --epic <a Done epic>` leaves the epic Done, so its parent request derives Complete although the new story is Draft, and `refine apply` refuses to add the deferred slice of an already-decomposed request

- What changed: `artifact.py new --type story --epic <a Done epic>` leaves the epic Done, so its parent request derives Complete although the new story is Draft, and `refine apply` refuses to add the deferred slice of an already-decomposed request (2 points).
- Criteria passed:
  - AC1: Given an epic that is Done with every story Done, when `artifact.py new --type story --epic <epic>` mints a Draft story into it, then the epic's Status is no longer Done. Fails on: an epic reading Done over a story nobody has built. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::DoneEpicReopensTests::test_a_draft_story_minted_into_a_done_epic_reopens_it`
  - AC2: Given that epic's parent request reading Complete, when the story is minted and `reconcile apply` then runs, then the request is In Progress and stays so. Fails on: the request derived Complete again while a slice of it is Draft. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::DoneEpicReopensTests::test_the_parent_request_is_not_derived_complete_after_the_mint`
  - AC3: Given a request already decomposed into an epic, when `refine.py apply --request <request> --into <that epic>` gives a further slice, then the stories are minted into the epic, the request lists the epic once and a Done epic is reopened; `--into` an epic the request does not name is still refused as before. Fails on: 'already decomposed' leaving a hand mint as the only route. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::BreakdownFileTests::test_apply_into_an_epic_the_request_already_names_adds_the_slice`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1335: sprint.py decision defer --block cannot mark a bug Blocked, so an autonomous run's blocked bug reads as an ordinary open unit

- What changed: sprint.py decision defer --block cannot mark a bug Blocked, so an autonomous run's blocked bug reads as an ordinary open unit (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-ae6aa6dce0ac8e256 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1342: sprint.py plan --write --format json prints its run-opening lines on stdout before the JSON

- What changed: sprint.py plan --write --format json prints its run-opening lines on stdout before the JSON (1 point).
- Criteria passed:
  - AC1: Given --write --format json, when sprint plan runs, then stdout is one JSON document and the human lines go to stderr. Fails on: any non-JSON line on stdout. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::PlanJsonTests::test_plan_write_json_stdout_is_one_document`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1389: sdlc_md.extract_field reads an empty field on into the next line and returns '>', and two is_swallowed_run branches are unpinned

- What changed: sdlc_md.extract_field reads an empty field on into the next line and returns '>', and two is_swallowed_run branches are unpinned (1 point).
- Criteria passed:
  - AC1: Given a header whose field is empty and recurs later, when `extract_field` and `metadata_fields` read it, then both give the same empty answer. Fails on: '>' returned. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_empty_field_read.py::EmptyFieldReadTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1424: A bare sprint close runs its whole pre-flight report before scaffolding the retro, so the scaffold takes many minutes

- What changed: A bare sprint close runs its whole pre-flight report before scaffolding the retro, so the scaffold takes many minutes (1 point).
- Criteria passed:
  - AC1: Given an open run with no retro, when `sprint.py close` runs with no --retro, then the retro is scaffolded before any slow pre-flight work, and the scaffold survives the process being stopped afterwards. Fails on: no retro on disk after an interrupted bare close. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_scaffold_first.py::ScaffoldFirstTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1427: file_finding.py --parent writes the parent's Decomposed-into but not its index row's spawned-work cell, so the next commit is refused for reconcile drift

- What changed: file_finding.py --parent writes the parent's Decomposed-into but not its index row's spawned-work cell, so the next commit is refused for reconcile drift (1 point).
- Criteria passed:
  - AC1: Given a finding filed with --parent naming an RFC that has an index row, when the filer returns, then reconcile detect reports no spawned-column drift for that parent. Fails on: a parent row whose spawned-work cell omits the new child. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_parent_index_cell.py::ParentIndexCellTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1449: lane accept refuses to record a REJECT when the unit's self-check is stale, though a REJECT moves nothing

- What changed: lane accept refuses to record a REJECT when the unit's self-check is stale, though a REJECT moves nothing (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1454: sprint lane return --agent agent-<id> leaves the unit unpriced, while lane land prints the builder as agent-<id>

- What changed: sprint lane return --agent agent-<id> leaves the unit unpriced, while lane land prints the builder as agent-<id> (1 point).
- Criteria passed:
  - AC1: Given a builder transcript agent-<id>.jsonl, when `lane return --agent agent-<id>` runs, then the unit is priced. Fails on: unpriced. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_return_agent_prefix.py::LaneReturnAgentPrefixTests`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1476: file_finding stamps Raised-in-batch as none open for a finding filed while a run is open

- What changed: file_finding stamps Raised-in-batch as none open for a finding filed while a run is open (1 point).
- Criteria passed:
  - AC1: Given a run opened with `sprint.py plan --write`, when `file_finding.py file --type bug` files a finding, then its Raised-in-batch line names that run's id and ends with the moment of filing. Fails on: the stamp reading none open while a run is open, or the moment no longer being the stamp's last token. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::RaisedInBatchStampTests::test_a_finding_filed_in_an_open_run_names_the_run`
  - AC2: Given no open run, when a finding is filed, then the stamp reads none open with the moment of filing; and given a caller that names its own batch, that value is stamped unchanged. Fails on: a closed or absent run named as open, or the close's own stamp overwritten. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::RaisedInBatchStampTests::test_no_open_run_still_reads_none_open`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1495: sprint plan warns a wave is not safely parallel when its units share no file, because the cluster joins them through a unit in a later wave

- What changed: sprint plan warns a wave is not safely parallel when its units share no file, because the cluster joins them through a unit in a later wave (2 points).
- Criteria passed:
  - AC1: Given a wave whose units share no file pairwise, joined in one cluster only through a unit in a later wave, when `sprint plan` prints the waves, then it prints no NOT-safely-parallel warning for that wave. Fails on: the warning printed for EP0314's wave 2 shape. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::WaveClusterWarningTests::test_a_wave_joined_only_through_a_later_unit_is_not_warned`
  - AC2: Given a wave in which two units declare the same file, then the warning names those two units and that file. Fails on: a real same-wave collision left unwarned. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::WaveClusterWarningTests::test_a_same_wave_shared_file_is_warned_by_pair`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1589: A run closed to await the operator's signature is stamped 'closed running' on reviews/LATEST.md, because the anchor prints the raw outcome the record keeps until sign seals it

- What changed: A run closed to await the operator's signature is stamped 'closed running' on reviews/LATEST.md, because the anchor prints the raw outcome the record keeps until sign seals it (1 point).
- Criteria passed:
  - AC1: Given a run closed under the deferred-signature default (outcome `running`, no signature, goal verdict partial), when `sprint close` stamps the anchor, then the block in `sdlc-studio/reviews/LATEST.md` reads `closed, awaiting signature` and carries the recorded goal verdict, and never the words `closed running`. Fails on: `anchor_status_block` prints the raw outcome, so the block reads `RUN-X closed running.` with no verdict. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py::SignSealsOnceTests::test_the_close_anchor_of_an_awaiting_run_says_awaiting_signature_and_the_verdict`
  - AC2: Given the same run, when `sprint sign` seals it, then the block reads `closed <outcome>` with the sealed outcome (the signed case, the control beside AC1) and `closed, awaiting signature` is gone. Fails on: a fix that rewords the signed block too, or leaves the awaiting wording after the seal. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py::SignSealsOnceTests::test_the_sealed_anchor_says_the_sealed_outcome_not_awaiting`
  - AC3: Given a `design` rung run (no Done sign-off owed), when the anchor is stamped, then it still carries no owed-signature wording and no `closed running`. Fails on: a fix that applies the awaiting wording to a rung that owes no signature. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_awaiting_signature_status.py::AwaitingSignatureStatusTests::test_a_design_rung_anchor_owes_no_signature_and_never_reads_running`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1594: sprint lane land records the builder's agent id as the self-check author instead of the building seat, so lane accept writes a verdict row the retro cannot score as a seat's

- What changed: sprint lane land records the builder's agent id as the self-check author instead of the building seat, so lane accept writes a verdict row the retro cannot score as a seat's (3 points).
- Criteria passed:
  - AC1: Given a unit landed with `sprint lane land` from a worktree whose directory is not a seat name and no `--author`, when the self-check is recorded, then its author is the building seat of the lane brief in `holder (role)` form, not the worktree directory name or agent id. Fails on: `lanes._steps` records `author or lane.name`, so the self-check author is the directory name. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_the_self_check_is_recorded_under_the_briefed_building_seat`
  - AC2: Given that landing, when `sprint lane accept --unit <id> --verdict <file> --reviewer 'Sam Eriksson (qa)'` runs with no `--author`, then the verdict row names the building seat in `holder (role)` form and `critic.py record` prints no `lacks the <holder> (<role>) form` warning. Fails on: accept reads the self-check author back, so the row carries `agent-<id>` and the warning prints. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_an_accept_after_a_land_names_the_building_seat_and_prints_no_author_warning`
  - AC3: Given a land with an explicit `--author 'Dani Okafor (engineering)'`, when it is accepted, then that author is kept and the brief's seat does not override it (the control beside AC1). Fails on: a fix that ignores `--author`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_an_explicit_author_wins_over_the_briefed_seat`
  - AC4: Given `lane land` then `lane accept` with no `--author`, when the verdict is recorded, then it is under the building seat in holder (role) form, the agent id kept as a separate field, and `critic.py record` prints no author-form warning (carried from BG1462). Fails on: the agent id is the only author on the row and no separate field keeps it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_the_agent_id_is_kept_in_its_own_field_beside_the_seat_author`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues:
  - BG1594 (Low): sprint lane land records the builder's agent id as the self-check author instead of the building seat, so lane accept writes a verdict row the retro cannot score as a seat's - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1595: sprint lane brief --units joins comma-separated ids into one id and refuses it, instead of splitting on commas or saying the ids are space-separated

- What changed: sprint lane brief --units joins comma-separated ids into one id and refuses it, instead of splitting on commas or saying the ids are space-separated (1 point).
- Criteria passed:
  - AC1: Given `sprint.py lane brief --units US1315,US1319,US1320` over three real units, when it runs, then it briefs the three ids and exits 0. Fails on: `_lane_unit_ids` keeps the comma list as one id and refuses `US1315,US1319,US1320`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py::LaneBriefBudgetTests::test_a_comma_separated_units_list_briefs_each_unit`
  - AC2: Given `--units US1315 US1319,US1320` (a mix of space and comma), when it runs, then three ids are briefed in order, and a stray trailing comma or empty piece is dropped. Fails on: only whitespace splitting. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py::LaneBriefBudgetTests::test_mixed_space_and_comma_units_split_in_order`
  - AC3: Given the space-separated form that works today, when `--units US1315 US1319` runs, then it behaves as before (the control beside AC1). Fails on: a split that breaks the existing form. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py::LaneBriefBudgetTests::test_a_space_separated_units_list_still_briefs_each_unit`
  - AC4: Given `sprint.py lane land --worktree <w> --units US1315,US1319` naming two units of a landable lane, when it runs, then it lands both units as the space-separated form does. Fails on: the comma list is kept as one id, so the land refuses it as a unit it does not know. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_comma_separated_units_list_lands_each_unit`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues:
  - BG1595 (Low): sprint lane brief --units joins comma-separated ids into one id and refuses it, instead of splitting on commas or saying the ids are space-separated - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1616: lane land's several-worktree landing moves a body line shaped like a trailer into the trailers, and three of its refusals have no test

- What changed: lane land's several-worktree landing moves a body line shaped like a trailer into the trailers, and three of its refusals have no test (2 points).
- Criteria passed:
  - AC1: Given two worktrees whose commit-msg.txt hold a body paragraph `Note: keep this` placed last, before the `Refs:` trailer paragraph, when `_combined_message` joins them, then `Note: keep this` stays in the body and the trailer block holds only the known trailers (`Refs:`, `Mentions:`). Fails on: the last paragraph is moved into the trailers whenever every line matches `_TRAILER`, so the note joins `Refs:` (reproduced at HEAD). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_body_line_shaped_like_a_trailer_stays_in_the_body`
  - AC2: Given the same two worktrees with a real `Refs: BG1616` and `Mentions: X` trailer paragraph, when they are joined, then both trailers still reach the trailer block once each (positive control). Fails on: a fix that stops reading any trailer. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_known_trailers_still_reach_the_trailer_block`
  - AC3: Given a later worktree holding commits ahead of main, when the land refuses and the operator re-runs it naming that worktree first, then the land succeeds, which is what the refusal's advice relies on. Fails on: no test pins the advised re-run (the test at test_lane_land.py:1589 pins only the refusal). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_naming_a_worktree_with_commits_ahead_first_lands_it`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues:
  - BG1616 (Low): lane land's several-worktree landing moves a body line shaped like a trailer into the trailers, and three of its refusals have no test - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1619: sprint sign prints nothing when its retro write fails, so a mistyped --retro id now reaches that silence, and the close tail still prefers the scaffolded retro

- What changed: sprint sign prints nothing when its retro write fails, so a mistyped --retro id now reaches that silence, and the close tail still prefers the scaffolded retro (2 points).
- Criteria passed:
  - AC1: Given a run whose retro is RETRO0002, when `sprint.py sign --retro RETRO9999` runs (no such file), then it exits non-zero naming RETRO9999 as missing and writes no seal. Fails on: sign completes silently with the accuracy write refused inside `_cascade_after_signature`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_retro.py::SignRetroTests::test_a_mistyped_retro_id_is_refused_before_the_seal`
  - AC2: Given a retro that exists but whose `retro.py accuracy --write` exits non-zero, when `sprint sign` runs, then stderr says `velocity row NOT recorded` with the exit and its output. Fails on: only `rc == 0` is handled, so a non-zero return prints nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_retro.py::SignRetroTests::test_a_failed_accuracy_write_is_said_on_stderr`
  - AC3: Given a run state with `scaffolded_retro` RETRO0001 and `sign --retro RETRO0002`, when the close tail (`_apply_signoff_tail`) runs, then it writes RETRO0002, the same retro `_sign_retro` picks. Fails on: the tail prefers the scaffolded retro, so it writes RETRO0001. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_retro.py::SignRetroTests::test_the_close_tail_writes_the_retro_sign_chooses`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues:
  - BG1619 (Low): sprint sign prints nothing when its retro write fails, so a mistyped --retro id now reaches that silence, and the close tail still prefers the scaffolded retro - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1641: A repair's QA brief does not name the reviewer whose REJECT it answers, so a fresh reviewer's round two is refused at record

- What changed: A repair's QA brief does not name the reviewer whose REJECT it answers, so a fresh reviewer's round two is refused at record (2 points).
- Criteria passed:
  - AC1: Given a unit with an unanswered REJECT from reviewer R whose repair is landed with `sprint.py lane land`, when the QA brief `sdlc-studio/.local/briefs/<ID>-qa.txt` is read, then it opens with a line naming R and telling the orchestrator to resume R rather than spawn a new reviewer. Fails on: no line of the brief names the reviewer. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_repair_brief_opens_with_the_reviewer_whose_reject_it_answers`
  - AC2: Given the same landing, when `lane land` prints the brief path, then the same reviewer line is printed beside it. Fails on: the output names only the path. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_lane_land_prints_the_reviewer_beside_the_brief_path`
  - AC3: Given a unit with no REJECT, when its first-round QA brief is written, then no reviewer line is added and the brief is byte-identical to `critic.py brief` output (positive control). Fails on: a fix that adds the line to every brief, which also changes the fingerprint `_brief_of` hashes from the saved text. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LaneLandTests::test_a_first_round_brief_carries_no_reviewer_line`
  - AC4: Given a landed repair whose saved QA brief opens with the reviewer line and a REJECT recorded against it, when the resume brief reads the lane's state, then it reads the lane as rejected, not landed. Fails on: `resume_brief._approved` hashes the saved brief with its reviewer line, so the fingerprint matches no verdict and the lane reads as landed with the wrong next step. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_brief.py::RepairBriefApprovalTests::test_a_repair_brief_with_a_reviewer_line_reads_its_reject`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues:
  - BG1641 (Low): A repair's QA brief does not name the reviewer whose REJECT it answers, so a fresh reviewer's round two is refused at record - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1649: lane accept returns before lane return when its transition fails, so a unit finished by hand stays in flight and its span reads NOT MEASURED

- What changed: lane accept returns before lane return when its transition fails, so a unit finished by hand stays in flight and its span reads NOT MEASURED (3 points).
- Criteria passed:
  - AC1: Given an APPROVE whose `transition.py set` refuses, when `lane accept` prints its refusal, then it names the finishing step (`transition.py set ...` then `sprint.py lane return --units <ID>`). Fails on: the `transition.py set` branch of `_accept` names no next step. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_a_refused_transition_names_the_lane_return_that_finishes_the_unit`
  - AC2: Given a unit finished by hand after that refusal and still in `lanes_in_flight`, when `sprint.py close` runs, then its in-flight note names `sprint.py lane return --units <ID>` as the command that clears a lane whose unit is already terminal. Fails on: the note says only that the span reads NOT MEASURED. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneInFlightCloseTests::test_a_terminal_unit_in_flight_names_the_lane_return_that_clears_it`
  - AC3: Given the same unit, when `sprint.py lane return --units <ID>` is run after the hand transition, then the unit leaves `lanes_in_flight` and its span closes (positive control for the named command). Fails on: a named command that does not clear the lane. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py::LaneAcceptTests::test_lane_return_after_a_hand_transition_clears_the_lane`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1657: file_finding writes a title's bare double asterisk unescaped into the artefact and its index row, which markdownlint refuses

- What changed: file_finding writes a title's bare double asterisk unescaped into the artefact and its index row, which markdownlint refuses (1 point).
- Criteria passed:
  - AC1: Given a bug filed with a title and summary holding a bare ` ** ` between spaces, when `file_finding.py` writes it, then the H1, the body and the `bugs/_index.md` row hold the marker code-spanned or escaped, and markdownlint passes on both files. Fails on: `_md_safe` leaves `**` as written, so MD037 refuses the bug file and the index. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_filing_markdown_safe_title.py::TitleMarkdownTests::test_a_bare_double_asterisk_in_the_title_passes_markdownlint_in_file_and_index`
  - AC2: Given a summary, steps and fix each holding a bare ` ** `, when the bug is filed, then none holds an unescaped `**` outside a code span. Fails on: only the title path is safed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_filing_markdown_safe_title.py::TitleMarkdownTests::test_a_bare_double_asterisk_in_summary_steps_and_fix_is_safed`
  - AC3: Given a real `**bold**` pair, a `**Field:**` declaration line and a marker already in a code span, when filed, then each is written as given (the controls beside AC1). Fails on: a fix that escapes every asterisk pair. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_filing_markdown_safe_title.py::TitleMarkdownTests::test_real_bold_a_field_declaration_and_a_spanned_marker_are_kept`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues:
  - BG1657 (Low): file_finding writes a title's bare double asterisk unescaped into the artefact and its index row, which markdownlint refuses - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1661: A high-risk unit moves to Done on the first seat's APPROVE, so the second seat's REJECT lands past the round cap and carries the unit instead of repairing it

- What changed: A high-risk unit moves to Done on the first seat's APPROVE, so the second seat's REJECT lands past the round cap and carries the unit instead of repairing it (5 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25); agent-a5ff50ac77d8044c9 (engineering) APPROVE (2026-11-25).
- Known issues:
  - BG1661 (Low): A high-risk unit moves to Done on the first seat's APPROVE, so the second seat's REJECT lands past the round cap and carries the unit instead of repairing it - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1677: lane land's sibling-script timeout stops only the script, leaving its child processes running

- What changed: lane land's sibling-script timeout stops only the script, leaving its child processes running (1 point).
- Criteria passed:
  - AC1: Given `lanes._script` runs a sibling script that starts a child which outlives the bound, when the bound passes, then the LandError is raised and the child is no longer running. Fails on: `subprocess.run` kills only the direct child, so the grandchild keeps running. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_script_timeout_group.py::LaneScriptTimeoutGroupTests::test_a_timed_out_script_leaves_no_child_running`
  - AC2: Given a script that exits within the bound, when `_script` runs it, then it returns the CompletedProcess with stdout, stderr and returncode as before (positive control). Fails on: a fix that drops the captured output. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_script_timeout_group.py::LaneScriptTimeoutGroupTests::test_a_script_inside_the_bound_returns_its_output`
  - AC3: Given `lanes._script`, when its source is read, then it runs through `lanes._bounded`, not `subprocess.run`. Fails on: `_script` still calling `subprocess.run`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_script_timeout_group.py::LaneScriptTimeoutGroupTests::test_script_runs_through_the_bounded_runner`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues:
  - BG1677 (Low): lane land's sibling-script timeout stops only the script, leaving its child processes running - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1695: lane land names a conflicting path that holds a space as two paths

- What changed: lane land names a conflicting path that holds a space as two paths (1 point).
- Criteria passed:
  - AC1: Given a lane and main that both edit `docs/release notes.md` so the replay conflicts, when `sprint.py lane land` refuses, then the refusal's Conflicting files names `docs/release notes.md` once. Fails on: `.stdout.split()` at the replay refusal names `docs/release` and `notes.md`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py::LaneLandReplayTests::test_a_replay_conflict_names_a_path_holding_a_space_once`
  - AC2: Given the same conflict met by `_rebase` (a lane committed on its branch), when lane land refuses, then it names `docs/release notes.md` once. Fails on: `_rebase` splits the same listing on whitespace. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py::LaneLandReplayTests::test_a_rebase_conflict_names_a_path_holding_a_space_once`
  - AC3: Given a conflict in `plain.md`, when either refusal fires, then it names `plain.md` alone (positive control). Fails on: a NUL split that returns an empty trailing name. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py::LaneLandReplayTests::test_a_replay_conflict_still_names_an_ordinary_path`
  - AC4: Given a lane run whose worktree stages `docs/release notes.md`, when `sprint.py lane run` records and prints its staged paths, then the path is recorded and printed once. Fails on: `lanes._run` reads `diff --cached --name-only` with `.split()`, the same split AC1 and AC2 remove. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::LaneRunTests::test_a_staged_path_holding_a_space_is_recorded_once`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues:
  - BG1695 (Low): lane land names a conflicting path that holds a space as two paths - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1713: Two lanes of one parallel drive wave create their worktrees at the same moment, and git's concurrent worktree add can refuse one, stopping that unit at build

- What changed: Two lanes of one parallel drive wave create their worktrees at the same moment, and git's concurrent worktree add can refuse one, stopping that unit at build (2 points).
- Criteria passed:
  - AC1: Given six threads each calling `lanes._lane_worktree` for a distinct unit on one repository, with a short delay forced inside the add so the race is deterministic, when they run together, then every call returns its worktree and none raises LandError. Fails on: concurrent `git worktree add` can refuse one add with the commondir error (CI run 45068223727). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_worktree_concurrent.py::LaneWorktreeConcurrentTests::test_parallel_adds_all_succeed`
  - AC2: Given a lock held by another process under the git common dir, when `_lane_worktree` runs, then it waits for the lock and adds the worktree after it is released, and the lock is released after the add, also when the add fails. Fails on: no lock is taken. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_worktree_concurrent.py::LaneWorktreeConcurrentTests::test_the_add_waits_for_the_common_dir_lock_and_releases_it`
  - AC3: Given an existing worktree for the unit, when `_lane_worktree` runs, then it is reused with no lock taken and no add run (positive control). Fails on: a fix that locks or re-adds on the reuse path. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_worktree_concurrent.py::LaneWorktreeConcurrentTests::test_an_existing_worktree_is_reused_without_the_lock`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-25).
- Known issues:
  - BG1713 (Low): Two lanes of one parallel drive wave create their worktrees at the same moment, and git's concurrent worktree add can refuse one, stopping that unit at build.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1719: artifact.py new and batch, and the Low-finding consolidator, write a title's bare snake_case identifier into the H1 and the index row, so markdownlint refuses the file

- What changed: artifact.py new and batch, and the Low-finding consolidator, write a title's bare snake_case identifier into the H1 and the index row, so markdownlint refuses the file (2 points).
- Criteria passed:
  - AC1: Given a title holding two bare identifiers that begin or contain underscores, when artifact.py new and artifact.py batch create a bug from it, then the new file and the index row pass markdownlint and each identifier sits inside a code span. Fails on: MD037 on the H1 or the row. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py -k title_identifier_is_markdown_safe`
  - AC2: Given Low findings the consolidator merges under such a title, when `consolidate_low_finding` writes the consolidated artefact, then its file and index row pass markdownlint. Fails on: MD037 on either. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_noise.py -k consolidated_title_is_markdown_safe`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1719 (Low): artifact.py new and batch, and the Low-finding consolidator, write a title's bare snake_case identifier into the H1 and the index row, so markdownlint refuses the file - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### BG1739: critic.py record refuses a finding whose bare URL is followed by an escaped semicolon

- What changed: critic.py record refuses a finding whose bare URL is followed by an escaped semicolon (1 point).
- Criteria passed:
  - AC1: Given the text `see https://example.com/a\; next`, when `file_finding._code_urls` runs, then the code span is `https://example.com/a` and the `\;` stays outside it. Fails on: `_BARE_URL_RE` runs to the next space, so the span is `` `https://example.com/a\` `` and the backslash sits inside it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_bare_url.py::BareUrlTests::test_a_url_stops_before_a_backslash_that_escapes_a_semicolon`
  - AC2: Given `critic.py record --issues '[new] see https://example.com/a\; then more'`, when it runs, then it records the finding and does not refuse it for an odd backtick count. Fails on: the closing backtick follows a backslash, which `critic._TICK_RUN` reads as escaped, so the span never closes and the record is refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_ledger_lints.py::LedgerLintTests::test_a_url_followed_by_an_escaped_semicolon_is_recorded`
  - AC3: Given a URL with a backslash inside its path (`https://example.com/a`) and one ending at a plain `;`, when spanned, then the first is kept whole and the second loses only the `;` (the controls beside AC1). Fails on: a fix that cuts a URL at any backslash. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding_bare_url.py::BareUrlTests::test_an_inner_backslash_stays_in_the_url_and_a_plain_semicolon_stays_outside`
- Independent review: Sam Eriksson (qa) APPROVE (2026-11-24).
- Known issues:
  - BG1739 (Low): critic.py record refuses a finding whose bare URL is followed by an escaped semicolon - not-stop-ship, ruled by orchestrator.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-25 over fingerprint c13eb02cbd5f25dc.
- Report: RPT0045.

### US1327: The v6.5 release notes lead with what changed for the person answering for the release

- What changed: The v6.5 release notes lead with what changed for the person answering for the release (5 points).
- Criteria passed:
  - AC1: Given docs/release-notes-v6.5.0.md, then it opens with a one-sentence headline naming Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_notes_lead_with_what_changed_for_you`
  - AC2: Given the quality theme, then it states D0560's bar (fewer than 50 open defects and none Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_quality_figures_name_their_decisions`
  - AC3: Given the notes' section on changed behaviour, then it names each change a 6.4 user Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_every_changed_behaviour_names_what_to_do`
  - AC4: Given the notes' 'Upgrading from 6.4' section, then it says to install PyYAML Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_64_upgrade_path_is_given`
  - AC5: Given every cost figure the notes state (priced tokens, dollars, dollars per point or Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_every_cost_figure_names_its_signed_report`
  - AC6: Given the notes, then `tools/check_links.py` and `tools/lint-style.sh` pass and the notes Verify: `shell python3 tools/check_links.py && bash tools/lint-style.sh && test "$(grep -cE '^\*\*v6\.5\.0 discloses [0-9]+ open defects: [0-9]+ Medium, [0-9]+ Low\.\*\*$' docs/release-notes-v6.5.0.md)" = 1`
- Independent review: agent-a221a2fa74b4e4a5f (qa) APPROVE (2026-11-25).
- Known issues:
  - cost (close gap): RETRO0160: 3,490,975 priced input-equivalent tokens per gate-cleared point (76,801,452 over 22 point(s)) is 2.29 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0155, RETRO0156, RETRO0157, RETRO0158, RETRO0159), over 1.5 x. Per unit (priced span): US1328 33,046,844; US1329 33,236,321; US1327 38,908,960; US1331 34,107,769; BG1762 11,616,173; BG1763 28,140,204; unattributed remainder 0, clamped from -102,254,819: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-26 over fingerprint 8df94368173562b0.
- Report: RPT0046.

### US1328: The help, upgrade and public pages describe what 6.5 ships

- What changed: The help, upgrade and public pages describe what 6.5 ships (5 points).
- Criteria passed:
  - AC1: Given the help pages a 6.4 user meets a 6.5 refusal from, then: help/upgrade.md's Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_help_pages_name_the_refusals_65_adds`
  - AC2: Given help/review.md's section on the author's self-check, then it names Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_review_help_names_the_authors_replayed_mutants`
  - AC3: Given README.md, llms.txt and docs/engineering-leaders.md, then README has one 'New in Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_public_pages_name_what_65_adds`
  - AC4: Given docs/existing-users.md, then it has a 'From 6.4 to 6.5' section, first, above 'From Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_existing_users_has_the_64_to_65_upgrade_path`
  - AC5: Given the changed pages, then README carries its 'New in 6.5' line within Verify: `shell grep -qE '^- \*\*New in 6\.5' README.md && python3 -m pytest -q tools/tests/test_readme_front_door.py tools/tests/test_lean_docs_v63.py tools/tests/test_lean_docs_v64.py && python3 tools/check_links.py && bash tools/lint-style.sh && python3 tools/check_budgets.py`
- Independent review: agent-afc93be0f3f6f5f5d (qa) APPROVE (2026-11-25).
- Known issues:
  - cost (close gap): RETRO0160: 3,490,975 priced input-equivalent tokens per gate-cleared point (76,801,452 over 22 point(s)) is 2.29 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0155, RETRO0156, RETRO0157, RETRO0158, RETRO0159), over 1.5 x. Per unit (priced span): US1328 33,046,844; US1329 33,236,321; US1327 38,908,960; US1331 34,107,769; BG1762 11,616,173; BG1763 28,140,204; unattributed remainder 0, clamped from -102,254,819: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-26 over fingerprint 8df94368173562b0.
- Report: RPT0046.

### US1329: The PRD, TRD and TSD describe what 6.5 ships

- What changed: The PRD, TRD and TSD describe what 6.5 ships (5 points).
- Criteria passed:
  - AC1: Given the PRD's feature inventory and feature-flags table, then the inventory has a row Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_inventory_and_flags_name_65s_features`
  - AC2: Given the TRD's data architecture, then each record and state file 6.5 writes is named Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_trd_names_every_record_65_writes`
  - AC3: Given the TSD, then its Mutation Testing section names the author's chosen-mutant runner, Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_tsd_names_the_authors_mutants_and_the_red_run_policy`
  - AC4: Given the three specs after this change, then the `.local/` residue test passes, holding Verify: `shell python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py && grep -qF 'mutation-edits-<unit>.json' sdlc-studio/trd.md`
- Independent review: agent-aec7f3a97b842ae46 (qa) APPROVE (2026-11-25).
- Known issues:
  - cost (close gap): RETRO0160: 3,490,975 priced input-equivalent tokens per gate-cleared point (76,801,452 over 22 point(s)) is 2.29 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0155, RETRO0156, RETRO0157, RETRO0158, RETRO0159), over 1.5 x. Per unit (priced span): US1328 33,046,844; US1329 33,236,321; US1327 38,908,960; US1331 34,107,769; BG1762 11,616,173; BG1763 28,140,204; unattributed remainder 0, clamped from -102,254,819: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-26 over fingerprint 8df94368173562b0.
- Report: RPT0046.

### BG1764: The cost anatomy reads no reviewer recorded with its seat, so the report's reviewer row shows 0 agents and review spend lands under other

- What changed: The cost anatomy reads no reviewer recorded with its seat, so the report's reviewer row shows 0 agents and review spend lands under other (1 point).
- Criteria passed:
  - AC1: `cost_anatomy.agent_key` returns the agent id for `agent-<id> (<seat>)` as it does for `agent-<id>` and a bare id, `agent_roles` classes such a recorded reviewer as a reviewer, and a seat name alone still returns None Verify: `shell python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py`
- Independent review: agent-ae57f930a3655e1dd (qa) APPROVE (2026-11-26).
- Known issues:
  - BG1764 (Low): The cost anatomy reads no reviewer recorded with its seat, so the report's reviewer row shows 0 agents and review spend lands under other - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### BG1765: A carry is always filed at Medium, so a unit that checks a release bar barring Medium cannot close its own carry

- What changed: A carry is always filed at Medium, so a unit that checks a release bar barring Medium cannot close its own carry (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: agent-af10ebc5f663207f5 (qa) APPROVE (2026-11-27); agent-a614404161828490e (product) APPROVE (2026-11-27).
- Known issues:
  - BG1765 (Low): A carry is always filed at Medium, so a unit that checks a release bar barring Medium cannot close its own carry - not-stop-ship, ruled by orchestrator.
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1332: `loop_guard` budget stops a run on spend as well as minutes and units, warning at 75 and 95 per cent

- What changed: `loop_guard` budget stops a run on spend as well as minutes and units, warning at 75 and 95 per cent (3 points).
- Criteria passed:
  - AC1: spend at the appetite stops the run and marks nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend.py::LoopGuardSpendTests::test_spend_at_the_appetite_stops_the_run_and_marks_nothing`
  - AC2: the breaker warns at 75 and 95 per cent and keeps going Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend.py::LoopGuardSpendTests::test_spend_warns_at_75_and_95_per_cent`
  - AC3: a meter that cannot read is named, and the other axes still judge Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend.py::LoopGuardSpendTests::test_an_unreadable_meter_is_named_and_minutes_still_stop_the_run`
  - AC4: the spend appetite resolves flag, then run, then config, and ships unbounded Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend.py::LoopGuardSpendTests::test_the_spend_appetite_resolves_flag_then_run_then_config_and_ships_unbounded`
- Independent review: agent-a7be94cced05e3902 (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1334: The report sets each role's cache-read share against its mean over the last five signed runs

- What changed: The report sets each role's cache-read share against its mean over the last five signed runs (3 points).
- Criteria passed:
  - AC1: each role's share stands beside its five-run mean Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py::CacheReadTrendTests::test_each_role_share_stands_beside_its_five_run_mean`
  - AC2: a role no earlier page measures reads not available, never 0 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py::CacheReadTrendTests::test_a_role_with_no_earlier_figure_reads_not_available`
  - AC3: the section holds at sign, and an older page renders as signed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py::CacheReadTrendTests::test_the_section_holds_at_sign_and_an_older_page_renders`
  - AC4: the evidence annex catalogues the section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py::CacheReadTrendTests::test_the_annex_catalogues_the_section_at_version_1_1`
- Independent review: agent-ac00196b9c4b4da14 (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1339: The skill says the person owns the PRD and the PVD, and the seat checks the work under delegated authority

- What changed: The skill says the person owns the PRD and the PVD, and the seat checks the work under delegated authority (3 points).
- Criteria passed:
  - AC1: No page says a seat owns the PRD or the PVD Verify: `pytest tools/tests/test_lean_ownership_wording.py::OwnershipWordingTests::test_no_page_says_a_seat_owns_the_prd_or_the_pvd`
  - AC2: The review legs say the seat signs under delegated authority Verify: `pytest tools/tests/test_lean_ownership_wording.py::OwnershipWordingTests::test_the_review_legs_say_the_seat_signs_under_delegated_authority`
  - AC3: The seats section names the person as owner and the seat as delegate Verify: `pytest tools/tests/test_lean_ownership_wording.py::OwnershipWordingTests::test_the_seats_section_names_the_person_as_owner_and_the_seat_as_delegate`
  - AC4: No shipped page or template calls a seat a document owner Verify: `pytest tools/tests/test_lean_ownership_wording.py::OwnershipWordingTests::test_no_shipped_page_calls_a_seat_a_document_owner`
  - AC5: The wording test proves it can fail Verify: `pytest tools/tests/test_lean_ownership_wording.py::OwnershipWordingTests::test_the_patterns_fail_on_a_planted_owner_sentence`
- Independent review: agent-a5d91f1fac34c64de (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1233: The release cut writes a committed record of each release, with its date and the reports it shipped

- What changed: The release cut writes a committed record of each release, with its date and the reports it shipped (3 points).
- Criteria passed:
  - AC1: the cut records the version, its date and the reports signed since the previous release Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_record.py::ReleaseRecordTests::test_the_cut_records_the_version_date_and_reports_since_the_last_release`
  - AC2: a second cut of one version leaves one unchanged record Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_record.py::ReleaseRecordTests::test_a_second_cut_of_one_version_leaves_one_unchanged_record`
  - AC3: a first release with no signed report, no tag and no git is still recorded Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_release_record.py::ReleaseRecordTests::test_a_release_with_no_signed_report_is_still_recorded`
- Independent review: agent-a030922d58013bbe5 (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1333: sprint plan stamps the spend appetite on the run, and raising it mid-run names a recorded decision

- What changed: sprint plan stamps the spend appetite on the run, and raising it mid-run names a recorded decision (3 points).
- Criteria passed:
  - AC1: the plan stamps the spend appetite it resolved Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_appetite_spend_raise.py::AppetiteSpendTests::test_the_plan_stamps_the_spend_appetite_it_resolved`
  - AC2: a spend raise needs a decision decisions.md records Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_appetite_spend_raise.py::AppetiteSpendTests::test_a_spend_raise_needs_a_recorded_decision`
  - AC3: a units or minutes resize keeps the spend appetite Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_appetite_spend_raise.py::AppetiteSpendTests::test_a_units_resize_keeps_the_spend_appetite`
- Independent review: agent-a7be94cced05e3902 (qa) APPROVE (2026-11-26); agent-a7fbd1895608370a7 (product) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1337: The cost anatomy splits each role's cache writes into growth and re-writes after the cache lifetime

- What changed: The cost anatomy splits each role's cache writes into growth and re-writes after the cache lifetime (3 points).
- Criteria passed:
  - AC1: a 5-minute write after a gap longer than 5 minutes is a re-write Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_rewrites.py::CacheRewriteTests::test_a_five_minute_write_after_a_longer_gap_is_a_rewrite`
  - AC2: the lifetime comes from the write kind Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_rewrites.py::CacheRewriteTests::test_the_lifetime_comes_from_the_write_kind`
  - AC3: a call inside the run's window measures its gap from the call before it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_rewrites.py::CacheRewriteTests::test_a_window_call_measures_its_gap_from_the_call_before_it`
  - AC4: the printed split adds up, and a missing timestamp reads not available Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_rewrites.py::CacheRewriteTests::test_the_printed_split_adds_up_and_an_untimed_record_reads_not_available`
- Independent review: agent-a4fb3a2b0094d2b41 (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1340: A seat corrects a fact in the document it reviews against and proposes any change to what it requires

- What changed: A seat corrects a fact in the document it reviews against and proposes any change to what it requires (1 point).
- Criteria passed:
  - AC1: A seat may correct a fact in its document Verify: `pytest tools/tests/test_lean_seat_change_authority.py::SeatChangeAuthorityTests::test_a_seat_may_correct_a_fact_in_its_document`
  - AC2: A change to a requirement is proposed and the person decides Verify: `pytest tools/tests/test_lean_seat_change_authority.py::SeatChangeAuthorityTests::test_a_change_to_a_requirement_is_proposed_and_the_person_decides`
  - AC3: A seat unsure of the kind of change proposes it and asks Verify: `pytest tools/tests/test_lean_seat_change_authority.py::SeatChangeAuthorityTests::test_a_seat_unsure_of_the_kind_proposes_and_asks`
- Independent review: agent-a5d91f1fac34c64de (qa) APPROVE (2026-11-26).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1336: routing.effort takes per-kind entries, and the plan and the lane brief carry each unit's resolved effort

- What changed: routing.effort takes per-kind entries, and the plan and the lane brief carry each unit's resolved effort (5 points).
- Criteria passed:
  - AC1: each unit is stamped with its kind's effort Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_effort_by_kind.py::EffortByKindTests::test_each_unit_is_stamped_with_its_kinds_effort`
  - AC2: an unknown kind, role or value is refused by name Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_effort_by_kind.py::EffortByKindTests::test_an_unknown_kind_role_or_value_is_refused_by_name`
  - AC3: a reviewer below its builder within a kind needs a recorded decision Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_effort_by_kind.py::EffortByKindTests::test_a_reviewer_below_its_builder_within_a_kind_needs_a_decision`
  - AC4: the lane brief names the unit's own effort Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_effort_by_kind.py::EffortByKindTests::test_the_lane_brief_names_the_units_own_effort`
- Independent review: agent-a93a48438e0218114 (qa) APPROVE (2026-11-26); agent-ae3cd5cc9bcd95200 (product) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1338: The sprint report shows each role's cache-write growth and re-writes after expiry

- What changed: The sprint report shows each role's cache-write growth and re-writes after expiry (3 points).
- Criteria passed:
  - AC1: the page states each role's split from the closing reading Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_the_page_states_each_roles_split_from_the_closing_reading`
  - AC2: a reading with no split reads NOT MEASURED, and an older page renders as signed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_no_split_reads_not_measured_and_an_older_page_renders`
  - AC3: the section is replayed at sign and catalogued in the annex Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_the_section_is_replayed_at_sign_and_catalogued`
- Independent review: agent-ac16929713627b6fb (qa) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1335: The close names a role whose cache-read share fell more than 10 points, and the retro must explain it

- What changed: The close names a role whose cache-read share fell more than 10 points, and the retro must explain it (5 points).
- Criteria passed:
  - AC1: the close records the fall from one reading of the anatomy Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cache_read_fall.py::CacheReadFallTests::test_the_close_records_a_fall_from_one_anatomy_read`
  - AC2: ten points or less, or no baseline, records nothing and says why Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cache_read_fall.py::CacheReadFallTests::test_ten_points_or_less_or_no_baseline_records_nothing`
  - AC3: the retro must name each fallen role Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cache_read_fall.py::CacheReadFallTests::test_retro_validate_demands_each_fallen_role_be_named`
  - AC4: a named fall does not halt a rolling boundary Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cache_read_fall.py::CacheReadFallTests::test_a_named_fall_does_not_halt_a_rolling_boundary`
- Independent review: agent-aa645400859843573 (qa) APPROVE (2026-11-27); agent-a3bd6e2ca6809e4a4 (product) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1294: A shipped command adds a delegation disclosure line to a signed report, and the report check still reads it VALID

- What changed: A shipped command adds a delegation disclosure line to a signed report, and the report check still reads it VALID (5 points).
- Criteria passed:
  - AC1: the command discloses a delegation and the report still checks VALID Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_a_disclosure_leaves_the_signed_report_valid`
  - AC2: a disclosure is refused for an unsigned report, an unaccepted decision or a delegation already recorded Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_a_disclosure_is_refused_for_an_unsigned_report_or_an_unaccepted_decision`
  - AC3: repeating a disclosure changes no byte Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_repeating_a_disclosure_writes_it_once`
  - AC4: the evidence pack states a disclosed delegation Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_the_evidence_pack_states_a_disclosed_delegation`
  - AC5: the evidence page names each delegated signature Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_delegation_disclosure.py::DelegationDisclosureTests::test_the_evidence_page_names_each_delegated_signature`
- Independent review: agent-adc8fc062b9c3787d (qa) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1295: RPT0029 to RPT0034 and the 6.4.0 evidence pack name the decision behind each delegated signature

- What changed: RPT0029 to RPT0034 and the 6.4.0 evidence pack name the decision behind each delegated signature (2 points).
- Criteria passed:
  - AC1: each of the six reports names its decision and checks VALID Verify: `pytest tools/tests/test_lean_delegated_reports_disclosed.py::DelegatedReportsDisclosedTests::test_each_delegated_report_names_its_decision_and_checks_valid`
  - AC2: the 6.4.0 evidence pack and the evidence page name the delegated signatures Verify: `pytest tools/tests/test_lean_delegated_reports_disclosed.py::DelegatedReportsDisclosedTests::test_the_evidence_pack_and_page_name_the_delegated_signatures`
- Independent review: agent-afed95e40f78f4ce0 (qa) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1234: A command derives change failure rate from release records and linked incidents, never reading 0% unmeasured

- What changed: A command derives change failure rate from release records and linked incidents, never reading 0% unmeasured (5 points).
- Criteria passed:
  - AC1: the rate names the releases counted, the failed release with its incident, and the window Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_change_failure_rate.py::ChangeFailureRateTests::test_the_rate_names_the_releases_counted_the_incident_and_the_window`
  - AC2: a release inside the settling period is pending Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_change_failure_rate.py::ChangeFailureRateTests::test_a_release_younger_than_the_settling_period_is_pending`
  - AC3: no release record, or no incident record, reads not measured and never 0% Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_change_failure_rate.py::ChangeFailureRateTests::test_no_release_or_no_incident_record_reads_not_measured`
  - AC4: the help names the command and how its rate differs from the deploy ledger's Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_change_failure_rate.py::ChangeFailureRateTests::test_the_deploy_help_names_the_command_and_its_sources`
- Independent review: agent-ab0abefa2dcc674d4 (qa) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1235: The sprint report and the seat scorecard show the release change failure rate, naming its source records

- What changed: The sprint report and the seat scorecard show the release change failure rate, naming its source records (5 points).
- Criteria passed:
  - AC1: the report states the release rate with its source records, beside an unchanged DORA table Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_the_report_shows_the_release_rate_with_its_source_records`
  - AC2: the seat scorecard shows the figure the command derives Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_the_seat_scorecard_shows_the_figure_the_command_derives`
  - AC3: not measured and pending reach the page Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_not_measured_and_pending_reach_the_report`
  - AC4: a signed page holds when an incident is linked later, and an older page renders Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_a_signed_page_holds_and_an_older_page_renders`
  - AC5: the evidence annex catalogues the section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py::ReportChangeFailureRateTests::test_the_annex_catalogues_the_section`
- Independent review: agent-af45f95ba4b9e8962 (qa) APPROVE (2026-11-27).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1341: The v6.5 release notes describe the whole widened release, from the spend ceiling to the release record

- What changed: The v6.5 release notes describe the whole widened release, from the spend ceiling to the release record (3 points).
- Criteria passed:
  - AC1: the lead names the cost controls the widened release adds Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_lead_names_the_widened_cost_controls`
  - AC2: the lead names ownership, the release record and the disclosure line Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_lead_names_ownership_the_release_record_and_the_disclosure`
  - AC3: the new refusals a 6.4 habit meets are named beside what to do instead Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_widened_release_names_its_new_refusals`
  - AC4: the upgrade path names the keys the widened release adds Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_upgrade_path_names_the_widened_keys`
  - AC5: the cost section names every run that built 6.5, and the count line stays Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_cost_section_names_every_run_that_built_65`
  - AC6: the lead names the solution review, and the upgrade path names its keys Verify: `pytest tools/tests/test_lean_release_notes_v65.py::ReleaseNotesTests::test_the_lead_names_the_solution_review_and_the_upgrade_path_its_keys`
- Independent review: agent-ab6a4d736a9b2d9b0 (qa) APPROVE (2026-11-28).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1342: The help and public pages tell a 6.4 team how to cap a run's spend, answer a cache-read fall and read a release's change failure rate

- What changed: The help and public pages tell a 6.4 team how to cap a run's spend, answer a cache-read fall and read a release's change failure rate (5 points).
- Criteria passed:
  - AC1: help/sprint.md names the spend ceiling and the effort by kind of unit Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_sprint_help_names_the_spend_ceiling_and_effort_by_kind`
  - AC2: the help names the cache measures and what a retro then owes Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_help_names_the_cache_measures_and_the_retro_they_demand`
  - AC3: the help names the release record, the change failure rate and the disclosure verb Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_help_names_the_release_record_failure_rate_and_disclosure`
  - AC4: the public pages say what the widened 6.5 adds and who owns the requirements Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_public_pages_name_what_the_widened_65_adds`
  - AC5: the upgrade page says how to turn on the solution review Verify: `pytest tools/tests/test_lean_docs_v65.py::DocsV65Tests::test_the_upgrade_page_says_how_to_turn_on_the_solution_review`
- Independent review: agent-afc829a896fc85f0a (qa) APPROVE (2026-11-28).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1343: The PRD, TRD and TSD describe the widened 6.5 and no longer say a token figure never stops a run

- What changed: The PRD, TRD and TSD describe the widened 6.5 and no longer say a token figure never stops a run (5 points).
- Criteria passed:
  - AC1: the PRD's inventory names the widened cost controls Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_names_the_widened_cost_controls`
  - AC2: the PRD's inventory names the release record, the disclosure line and the person's ownership Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_names_the_release_record_disclosure_and_ownership`
  - AC3: the PRD's flags table lists the keys the widened release adds Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_flags_list_the_widened_keys`
  - AC4: the TRD records the spend breaker as a decision and names the release record Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_trd_records_the_spend_breaker_and_the_release_record`
  - AC5: the TSD names the spend breaker's tests and the change failure rate Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_tsd_names_the_spend_breaker_and_change_failure_rate`
  - AC6: the PRD and the TRD name the solution review, its keys and its ledger Verify: `pytest tools/tests/test_lean_specs_v65.py::SpecsV65Tests::test_the_prd_and_the_trd_name_the_solution_review`
- Independent review: agent-a0faa38a2e66cee14 (qa) APPROVE (2026-11-28).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

### US1330: v6.5.0 is cut: version, changelog, install pins and the specs' baseline

- What changed: v6.5.0 is cut: version, changelog, install pins and the specs' baseline (5 points).
- Criteria passed:
  - AC1: Given the release commit, then every version home carries 6.5.0: package.json, Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v65.py::ReleaseCutTests::test_every_version_home_and_the_section_name_650`
  - AC2: Given README, docs/INSTALL.md and docs/enterprise.md, then every install and version Verify: `shell grep -qE '[]][(]docs/release-notes-v6[.]5[.]0[.]md[)]' README.md && python3 -m pytest -q tools/tests/test_lean_public_docs_retired.py tools/tests/test_lean_release_cut_v65.py::ReleaseCutTests::test_the_notes_link_the_650_section tools/tests/test_lean_release_cut_v65.py::ReleaseCutTests::test_every_install_pin_names_the_release`
  - AC3: Given the PRD, TRD and TSD at the commit that cut 6.5.0, then each Coverage line, and the Verify: `shell python3 -m pytest -q tools/tests/test_lean_release_cut_v65.py::ReleaseCutTests::test_the_specs_name_650_as_cut tools/tests/test_lean_prd_refresh.py tools/tests/test_lean_trd_refresh.py tools/tests/test_lean_tsd_refresh.py`
- Independent review: agent-ab920963ef2810250 (qa) APPROVE (2026-11-28).
- Known issues:
  - cost (close gap): RETRO0161: 2,437,184 priced input-equivalent tokens per gate-cleared point (246,155,542 over 101 point(s)) is 1.60 x the baseline 1,524,792 per point, the median of the 5 most recent priced runs (RETRO0156, RETRO0157, RETRO0158, RETRO0159, RETRO0160), over 1.5 x. Per unit (priced span): US1332 73,496,065; US1334 63,922,478; US1337 37,766,893; US1340 22,592,049; US1338 60,095,586; US1335 49,228,036; US1294 45,248,604; US1295 43,077,954; US1234 111,041,000; US1235 46,036,812; US1341 50,241,480; US1342 26,465,414; US1343 45,873,572; US1330 NOT MEASURED; US1345 115,149,984; US1346 115,612,015; US1347 42,085,744; US1348 104,629,378; BG1764 42,620,219; US1339 43,773,126; BG1773 47,935,015; US1233 84,885,564; US1349 36,543,047; US1350 54,260,657; US1351 33,180,630; US1352 39,551,009; US1353 45,042,142; BG1765 244,018,062; US1333 112,413,789; BG1772 63,101,447; US1336 121,705,018; BG1768 108,610,327; US1344 200,348,201; unattributed remainder 0, clamped from -2,084,395,775: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0545, on 2026-11-28 over fingerprint f16524d7f0c0d553.
- Report: RPT0047.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0740 (Medium): Prevent or retire lesson LC-021 (lane paperwork the landing refuses).
- BG1572 (Low): The evidence pack crashes with a traceback on a malformed report instead of refusing it by name.
- BG1573 (Low): The second-seat refusal past the round cap names a seat that does not exist when the reviewer id carries no seat word.
- BG1575 (Low): BG0660's unscoped-boundary guard flags a --run-tests call that runs no other lane, and is satisfied by an --only that call ignores.
- BG1576 (Low): The skill-tests lane's serial_only collection may read empty under an inherited -q, so serial tests could be skipped unseen.
- BG1585 (Low): The pre-commit gate lane passes the whole reconcile detect JSON through one environment variable, so on a large corpus it dies with Argument list too long and never prints the drift detail - not-stop-ship, ruled by orchestrator.
- BG1587 (Low): A commit that adds a test file never selects test_test_census.py, whose guards scan every test file, so a new hand-copied script list is first seen by the full suite at push - not-stop-ship, ruled by orchestrator.
- BG1588 (Low): The hand-copied-list guard misses _KNOWN_MIRRORS growing and exempts a whole file on one marker, and BG1586's AC2 cannot tell a marker with no reason - not-stop-ship, ruled by orchestrator.
- checklist (close gap): known-issues: Known issues carried, each with its stop-ship ruling - 8 unruled, 0 malformed row(s).
- BG1593 (Low): tools/check_links.py does not read docs/enterprise.md, so a broken link or anchor on the page exits 0 - not-stop-ship, ruled by orchestrator.
- BG1596 (Low): critic.py record calls a repair builder whose prompt names the verdict path the agent 'briefed with' the verdict, and reports the verdict's provenance as unknown - not-stop-ship, ruled by orchestrator.
- BG1597 (Low): docs/harnesses.md's install-path check accepts the global and project folders in either order, its Claude Code live-reload cell rests on one CLAUDE.md sentence, and two cells cite a file that does not hold the claim - not-stop-ship, ruled by orchestrator.
- BG1600 (Low): test_skill_metadata_neutral.py passes 'must be installed' and 'exclusive to' requirement wordings, cannot tell a fallback from its denial, and leaves four helper branches unpinned - not-stop-ship, ruled by orchestrator.
- BG1601 (Low): sprint plan opened run seventeen although its goal had no seat review, the recorded one being an earlier run's goal, and the close then refuses goal-seat-reviewed past its window - not-stop-ship, ruled by operator.
- CR0746 (Medium): The session meter finds a Claude Code session's transcript store from the session id the harness exports, so a run driven from another repository is priced without SDLC_STUDIO_TRANSCRIPTS - not-stop-ship, ruled by orchestrator.
- BG1611 (Low): gate.py --red-run's regression path over-claims: a failing id that names no file files no bug, and a second red on a different test reuses the first bug without naming that test - not-stop-ship, ruled by orchestrator.
- BG1612 (Low): Two of gate.py --red-run's behaviours hold by probe but no test pins them: the sections after a bug's CI Red Runs section, and the refusal of a negative, boolean or fractional rerun limit - not-stop-ship, ruled by orchestrator.
- BG1613 (Low): ci.wait_timeout_minutes has no reader: the trunk guidance's wait fence hardcodes `timeout 30m`, so a project's override changes nothing - not-stop-ship, ruled by orchestrator.
- BG1615 (Low): mutation.py run --edits counts an edit that does not compile as killed and exits 0, and silently ignores --format and --max-mutations - not-stop-ship, ruled by orchestrator.
- BG1617 (Low): lane land --resume compares unit ids as raw strings, a landing stopped at rebase records no commit, and two refusals have no test - not-stop-ship, ruled by orchestrator.
- BG1618 (Low): The plan's unmetered warning gives a false reason on a re-plan, one of its test assertions cannot fail, and a fallback sentence is reached by no test - not-stop-ship, ruled by orchestrator.
- BG1620 (Low): The verbatim repair brief loses the first-line indentation of a REJECT finding written over several lines, and its newest-landing choice and superseded filter have no test - not-stop-ship, ruled by orchestrator.
- CR0747 (Low): critic.py record has no check mode, so a reviewer cannot confirm its verdict file will record before handing back - not-stop-ship, ruled by orchestrator.
- BG1635 (Low): The installer tests' source reads accept dead or inverted install.ps1 guards - not-stop-ship, ruled by orchestrator.
- BG1636 (Low): Installer tests that run install.sh on PATH=/usr/bin:/bin fail where the system python3 cannot import yaml - not-stop-ship, ruled by orchestrator.
- BG1637 (Low): gate.py's PyYAML refusal says a config is read as defaults, and its release and json routes are unpinned - not-stop-ship, ruled by orchestrator.
- BG1638 (Low): config-defaults.yaml still calls two_backlog.enforce the one gate-bearing key that ships off - not-stop-ship, ruled by orchestrator.
- BG1639 (Low): The PRD drift checkers accept rewordings of the claims they exist to refuse - not-stop-ship, ruled by orchestrator.
- BG1640 (Low): install.sh's sidecar refusals for an empty body, a transport fault and wget are unpinned - not-stop-ship, ruled by orchestrator.
- BG1642 (Low): config.py show prints a RuntimeError traceback without PyYAML instead of the one-line refusal - not-stop-ship, ruled by orchestrator.
- BG1643 (Low): The TRD checks left by run nineteen's TRD repairs accept rewordings and leave three claims unpinned - not-stop-ship, ruled by orchestrator.
- BG1645 (Low): Two more verify_ac lint tests judge the live help/ directory, so a non-markdown file there turns them red - not-stop-ship, ruled by orchestrator.
- BG1646 (Low): The PRD changelog-row check reads committed history, so a commit that changes the PRD without a row passes its own hooks - not-stop-ship, ruled by orchestrator.
- BG1648 (Low): A test leaves a second verify_ac module in sys.modules, so later tests patch an object the code no longer imports - not-stop-ship, ruled by orchestrator.
- CR0749 (Medium): sprint plan names existing tests outside a unit's Affects that exercise the code it changes, so grooming widens Affects before build - not-stop-ship, ruled by orchestrator.
- BG1651 (Low): The End-goal scope lint misdescribes `**` and suggests a replacement for a bare `**` that names no file - not-stop-ship, ruled by orchestrator.
- BG1652 (Low): Five behaviours persona_goals and its reference state have no test: a mutant of each survives - not-stop-ship, ruled by orchestrator.
- BG1654 (Low): A reviewer cannot check a verdict file before hand-back: critic.py record refuses an odd backtick count only when the operator records it - not-stop-ship, ruled by orchestrator.
- BG1659 (Low): Five behaviours persona_review.py and its reference page state have no test: a mutant of each passes test_persona_standard.py - not-stop-ship, ruled by orchestrator.
- BG1662 (Low): seat-persona-unknown still reads a two-word product surface marked with a role, such as Ship the Admin Console (Primary), as an unknown persona - not-stop-ship, ruled by orchestrator.
- BG1665 (Low): critic.py record refuses a parallel second seat's verdict once the first seat's REJECT is recorded, so its REJECT never reaches the ledger - not-stop-ship, ruled by orchestrator.
- BG1666 (Low): This repository's seven persona and seat cards carry no Evidence section, so persona_review.py check reports persona-evidence on each - not-stop-ship, ruled by orchestrator.
- BG1667 (Low): persona_resolve.py resolve tracebacks with UnicodeDecodeError on a seat card that is not valid UTF-8, where critic.py brief refuses it cleanly - not-stop-ship, ruled by orchestrator.
- BG1668 (Low): personas.standard: report does not cover the goal review's refusal of a traced persona card, which still refuses under report mode - not-stop-ship, ruled by orchestrator.
- BG1669 (Low): reference-scripts-review.md does not describe persona_review.py owed - not-stop-ship, ruled by orchestrator.
- BG1670 (Low): persona_review.remedy names a brief command for a card held by a blocking rule, whose PASS persona_review.py record then refuses - not-stop-ship, ruled by orchestrator.
- BG1671 (Low): init.py writes no personas.standard, so a project created at the persona-standard release is switched to report mode by its first later project upgrade - not-stop-ship, ruled by orchestrator.
- BG1674 (Low): No test pins card-not-utf8's severity split (a warning for persona cards, an error for seat cards) or the exit code validate.py seats gives for it - not-stop-ship, ruled by orchestrator.
- BG1675 (Low): The goal trace reads a persona card that is not UTF-8 as empty, so a goal naming that persona is briefed as naming nobody and its card-not-utf8 hold never refuses the goal review - not-stop-ship, ruled by orchestrator.
- BG1676 (Low): reconcile stops on an index that is not UTF-8 without naming the file or how to fix it - not-stop-ship, ruled by orchestrator.
- BG1694 (Low): test_kill_grace_interrupt reads the deaf child's pid file before the child has written it, so it fails under load - not-stop-ship, ruled by orchestrator.
- BG1696 (Low): sprint drive's headless review passes no effort, while the sprint report says the reviewer ran at the plan's stamp - not-stop-ship, ruled by orchestrator.
- CR0750 (Medium): Prevent or retire lesson LC-004 (premise not executed).
- BG1699 (Low): lane land's commit bound is a fixed 1800 seconds that no setting or flag changes, so a lane whose commit selects most of the suite is stopped whenever the host is loaded.
- BG1708 (Low): verify_ac.py ts-check reports two test ids pytest collects: a file under a dotted directory in importlib form, and a def whose decorator gives it a docstring with an example.
- BG1712 (Low): Nine whole-file rewrites of tracked workspace files still truncate in place instead of going through sdlc_md.atomic_write, so an interrupted write can leave the file half-written.
- BG1722 (Low): `conformance.adopt_after` takes a schema v3 cutoff on a schema v2 project, so the conformance lane exempts every sequential unit - not-stop-ship, ruled by orchestrator.
- BG1726 (Low): readiness detector-owed reports a project lens as PRD (None) and would declare a bare pack directory as the owed unit's Affects - not-stop-ship, ruled by orchestrator.
- CR0751 (Medium): Prevent or retire lesson LC-001 (mutant never applied) - not-stop-ship, ruled by orchestrator.
- BG1733 (Low): transition.py drops a status decoration such as '(partially superseded)' on every move - not-stop-ship, ruled by orchestrator.
- BG1738 (Low): A Claude-only run whose sessions all hold their subagents drops a claude -p lane run's delegated total - not-stop-ship, ruled by orchestrator.
- BG1740 (Low): reference-review.md lists the optional claim surfaces without the declared pages - not-stop-ship, ruled by orchestrator.
- BG1741 (Low): The retro judges a run whole from another harness's session when the closing session has no closing stamp, and drops a supplied delegated total - not-stop-ship, ruled by orchestrator.
- BG1753 (Low): A high-risk unit goes Fixed on one seat's round-two APPROVE after the second seat's REJECT - not-stop-ship, ruled by orchestrator.
- BG1754 (Low): A story moved to Blocked by decision defer --block stays Blocked after its last blocking decision is resolved - not-stop-ship, ruled by orchestrator.
- BG1755 (Low): The prose escaper spans a bare URL written straight against an author's code span so the two spans touch - not-stop-ship, ruled by orchestrator.
- BG1756 (Low): A plan refused for a criteria problem other than a missing Verify line names only the Affects and Points template - not-stop-ship, ruled by orchestrator.
- BG1757 (Low): A commit can stage a review-ledger row whose ruling cites a decision the commit does not carry - not-stop-ship, ruled by orchestrator.
- CR0752 (Medium): The run breaker reads spend as well as minutes and units: it warns at 75 and 95 per cent, lets the unit in flight finish, and a raise is a recorded decision - not-stop-ship, ruled by orchestrator.
- CR0753 (Medium): The run report compares each role's cache-read share with the project's earlier runs, and the retro names a fall - not-stop-ship, ruled by orchestrator.
- CR0755 (Medium): Say the person owns the PRD and the PVD, and the seat holds delegated authority to check the work meets them - not-stop-ship, ruled by orchestrator.
- CR0754 (Low): routing.effort takes an effort per kind of unit, as routing.floor takes a tier, set from the bench's effort arm - not-stop-ship, ruled by orchestrator.
- CR0758 (medium): An irreversible action waits for the operator on its own, and the rest of an autonomous run keeps going - not-stop-ship, ruled by orchestrator.
- BG1786 (Low): Two `sprint lane return --agent` calls for one agent transcript count its priced spend twice in the run - not-stop-ship, ruled by orchestrator.
- BG1787 (Low): After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written - not-stop-ship, ruled by orchestrator.
- cache-read (close gap): RETRO0161: builder's cache-read share 50.8% is 10.4 points below its mean 61.2% over 5 signed page(s) (RPT0042, RPT0043, RPT0044, RPT0045, RPT0046), more than 10. The retro names builder under `## Cost`.
- report-hold:index-drift (close gap): 1 index/indexes disagree with the tree - sdlc-studio/rfcs/_index.md: RFC0069 request-derivable.

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
