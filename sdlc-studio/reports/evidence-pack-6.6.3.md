# Evidence pack: release 6.6.3

Layout: this pack is the earlier layout, written before the risk-class grouping (US1251) and the `evidence_schema` stamp (US1252). It is kept as signed and was not rebuilt.

Built by `release_cut.py evidence-pack` from the records committed at `7e59dadd5987`, over the signed reports RPT0060, RPT0061, RPT0062, RPT0063. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### BG1973: The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next

- What changed: The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next (1 point).
- Criteria passed:
  - AC1: Given the Ctrl-C test's timer, driven deterministically (an injected short deadline or a child that never starts, no real 30 second wait), when the test ends, then the timer thread has stopped without sending SIGINT, and the existing Ctrl-C test joins its timer for no less than the timer's own deadline, so no later test in the process receives one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_the_ctrl_c_timer_never_fires_after_its_test_ends`
- Independent review: qa-seat-BG1973 (qa) APPROVE (2026-12-14).
- Known issues:
  - cost (close gap): RETRO0174: 2,619,737 priced input-equivalent tokens per gate-cleared point (20,957,899 over 8 point(s)) is 2.14 x the baseline 1,226,056 per point, the median of the 5 most recent priced runs (RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173), over 1.5 x. Per unit (priced span): BG1973 3,017,854; BG1970 13,259,050; US1439 9,102,295; BG1969 14,000,603; unattributed remainder 0, clamped from -18,421,903: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
  - unpriced (close gap): BG1973: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1973 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 096db57b2e68d50d.
- Report: RPT0060.

### BG1969: Bugs minted by artifact.py batch and by triage still carry the {{steps}} and {{fix}} placeholders, and the shipped agent template teaches the refused form

- What changed: Bugs minted by artifact.py batch and by triage still carry the {{steps}} and {{fix}} placeholders, and the shipped agent template teaches the refused form (2 points).
- Criteria passed:
  - AC1: Given a batch spec with a bug item whose steps or fix is absent or whitespace only, when `artifact.py batch --type bug` runs (with or without `--dry-run`), then it refuses, names the item and the missing field, and writes nothing: no bug file, no index row and no id reserved Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_batch_refuses_a_bug_item_without_steps_or_fix`
  - AC2: Given an Issue decomposed by triage into bugs, when the bugs are minted, or previewed by a triage dry run, then no bug body holds a `{{steps}}` or `{{fix}}` placeholder that validate reports Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py::TriageBugBodyTests::test_a_decomposed_bug_carries_no_steps_or_fix_placeholder`
  - AC3: Given the shipped templates/agent-instructions.md, when its artifact.py example for a bug is read, then it passes steps and fix (or a fields file) so the command it teaches is one the tool accepts Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_the_agent_template_shows_steps_and_fix_for_a_bug`
  - AC4: Given `artifact.py new` for a story with no steps or fix, when it runs, then it succeeds, and removing the `args.type == "bug"` condition fails this test directly Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_a_non_bug_new_without_steps_or_fix_is_accepted`
- Independent review: qa-seat-BG1969 (qa) APPROVE (2026-12-14).
- Known issues:
  - cost (close gap): RETRO0174: 2,619,737 priced input-equivalent tokens per gate-cleared point (20,957,899 over 8 point(s)) is 2.14 x the baseline 1,226,056 per point, the median of the 5 most recent priced runs (RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173), over 1.5 x. Per unit (priced span): BG1973 3,017,854; BG1970 13,259,050; US1439 9,102,295; BG1969 14,000,603; unattributed remainder 0, clamped from -18,421,903: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
  - unpriced (close gap): BG1969: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1969 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 096db57b2e68d50d.
- Report: RPT0060.

### BG1970: The review-currency carve-out excuses a close-owned key that CommonMark reads as code after a list item's heading line or after a fence opened in another container

- What changed: The review-currency carve-out excuses a close-owned key that CommonMark reads as code after a list item's heading line or after a fence opened in another container (2 points).
- Criteria passed:
  - AC1: Given a bullet or ordered list item (`- # h`, `1. # h`) whose first line is an ATX heading, or an item whose first line is a one-line HTML comment, followed by a line indented four columns past the item's content, when `_fenced_lines` reads it, then that line is code and a close-owned key there is not excused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_an_item_opening_with_a_heading_or_comment_lets_code_open`
  - AC2: Given a fence opened inside a blockquote and a fence line outside that quote, when `_fenced_lines` reads it, then the outer line does not close the quoted fence, and a close-owned key line after it is code and is not excused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_fence_closes_only_in_its_own_container`
  - AC3: Given a top-level fence and a fence line inside a blockquote (for example a fence, then a quoted fence line, then `key: x`), when `_fenced_lines` reads it, then the quoted line does not close the top-level fence and the key line is code, not excused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_quoted_fence_line_does_not_close_a_top_level_fence`
  - AC4: Given a fence closed by a fence line in its own container, at top level and inside one blockquote, when `_fenced_lines` reads it, then the key line after the close is prose and stays excused, so the fix does not widen what is read as code Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_same_container_close_still_ends_the_fence`
- Independent review: qa-seat-BG1970 (qa) APPROVE (2026-12-14); engineering-seat-BG1970-agent-bg1970 (engineering) APPROVE (2026-12-14).
- Known issues:
  - cost (close gap): RETRO0174: 2,619,737 priced input-equivalent tokens per gate-cleared point (20,957,899 over 8 point(s)) is 2.14 x the baseline 1,226,056 per point, the median of the 5 most recent priced runs (RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173), over 1.5 x. Per unit (priced span): BG1973 3,017,854; BG1970 13,259,050; US1439 9,102,295; BG1969 14,000,603; unattributed remainder 0, clamped from -18,421,903: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
  - unpriced (close gap): BG1970: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1970 --agent A`.
  - BG1989 (Low): The carve-out may still excuse a key in one deeply nested quote and fence shape recorded in BG1970's APPROVE - deferred, ruled by Claude (orchestrator).
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 096db57b2e68d50d.
- Report: RPT0060.

### US1439: Cut v6.6.2

- What changed: Cut v6.6.2 (3 points).
- Criteria passed:
  - AC1: Given the tree after the run's other units are Fixed, when the version homes are bumped and `release_cut.py changelog-cut --version 6.6.2` runs, then `check_versions.py --strict` exits 0; package.json, package-lock.json and `sdlc-studio/.version` read 6.6.2; and the CHANGELOG holds a `## [6.6.2] - <date>` section composed from every pending `changelog.d/` fragment, with `[Unreleased]` empty Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_every_version_home_and_the_section_name_662`
  - AC2: Given README, docs/INSTALL.md, docs/enterprise.md, docs/existing-users.md and docs/known-issues.md, when the cut is committed, then every install and version example pins v6.6.2; README links docs/release-notes-v6.6.2.md and calls 6.6.2, and only 6.6.2, the current release; the notes lead with what the release changes for an upgrading project, carry an `## Upgrading from 6.6.1` section and name the runs signed since v6.6.1; docs/existing-users.md gains From 6.6.1 to 6.6.2; and docs/known-issues.md is regenerated by `tools/known_issues.py write --release 6.6.2` with no open finding above Low Verify: `shell python3 tools/known_issues.py check && python3 tools/known_issues.py bar && python3 -m pytest -q tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_the_notes_and_pins_name_662`
  - AC3: Given the three specifications, when the cut is committed, then each Version field reads 6.6.2, its Coverage line or baseline reads v6.6.2 as cut, and each carries a release-cut revision or Changelog row naming this story Verify: `pytest tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_the_specs_read_662`
- Independent review: qa-seat-US1439 (qa) APPROVE (2026-12-14).
- Known issues:
  - cost (close gap): RETRO0174: 2,619,737 priced input-equivalent tokens per gate-cleared point (20,957,899 over 8 point(s)) is 2.14 x the baseline 1,226,056 per point, the median of the 5 most recent priced runs (RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173), over 1.5 x. Per unit (priced span): BG1973 3,017,854; BG1970 13,259,050; US1439 9,102,295; BG1969 14,000,603; unattributed remainder 0, clamped from -18,421,903: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
  - unpriced (close gap): US1439: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1439 --agent A`.
  - BG1996 (Low): US1439 AC1 checks six of the 138 folded fragments - deferred, ruled by Claude (orchestrator).
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 096db57b2e68d50d.
- Report: RPT0060.

### US1446: A filed bug names its reach and an invariant criterion drawn from its Impact

- What changed: A filed bug names its reach and an invariant criterion drawn from its Impact (3 points).
- Criteria passed:
  - AC1: The bug template and every filing input carry a Reach section and an invariant criterion Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::BugReachFilingTests::test_a_filed_bug_carries_its_reach_and_invariant_criterion`
  - AC2: Invariant: No path that writes a bug file writes one without a reach and an invariant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::EveryBugWriterTests::test_no_writer_produces_a_bug_without_reach_and_invariant`
  - AC3: The shipped examples of filing a bug pass the reach and invariant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::BugReachFilingTests::test_shipped_bug_filing_examples_are_accepted`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1440: Validate reports an open bug whose reach or invariant criterion is missing or a placeholder

- What changed: Validate reports an open bug whose reach or invariant criterion is missing or a placeholder (2 points).
- Criteria passed:
  - AC1: Invariant: Validate reports every open bug under the rule that lacks a real reach or invariant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_each_incomplete_open_bug_is_reported_and_the_complete_one_is_not`
  - AC2: Bugs outside the rule are not flagged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_legacy_and_terminal_bugs_are_not_flagged`
  - AC3: This repo's own tree validates clean under the rule Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::BugReachValidateTests::test_this_repo_validates_clean_under_the_rule`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-14).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1441: Every filed finding records its origin and the run report counts them by origin

- What changed: Every filed finding records its origin and the run report counts them by origin (3 points).
- Criteria passed:
  - AC1: A filed bug records its origin; an unknown origin is refused and a missing one is derived and marked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::FilingOriginTests::test_a_bug_records_its_origin_and_an_unknown_one_is_refused`
  - AC2: Invariant: Every path that writes a bug writes a valid origin Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::EveryWriterOriginTests::test_every_bug_writer_records_a_valid_origin_and_validate_checks_it`
  - AC3: The run report counts the run's findings by origin Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::ReportOriginTests::test_the_report_counts_findings_raised_in_the_run_by_origin`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1442: Builder and reviewer briefs carry the bug's reach, and a finding outside it is filed, not blocking

- What changed: Builder and reviewer briefs carry the bug's reach, and a finding outside it is filed, not blocking (3 points).
- Criteria passed:
  - AC1: A bug unit's builder brief quotes its reach and puts every path in it in scope Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BuilderBriefReachTests::test_the_lane_brief_quotes_the_reach_and_scopes_every_path`
  - AC2: Each review seat's brief judges the unit against its reach Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::ReviewBriefReachTests::test_every_seat_brief_quotes_the_reach_and_the_outside_rule`
  - AC3: Invariant: A finding outside the reach never blocks the unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::OutsideReachTests::test_a_pre_existing_finding_blocks_by_neither_route_and_a_new_one_does`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1443: A run's close hands Low follow-ups to the backlog and plans only Medium and higher next

- What changed: A run's close hands Low follow-ups to the backlog and plans only Medium and higher next (2 points).
- Criteria passed:
  - AC1: The signed report hands over Medium and higher to the next run and Low to the backlog Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::HandoverSplitTests::test_the_report_separates_next_run_items_from_low_backlog_items`
  - AC2: Invariant: Planning from a signed report never pulls a Low follow-up in by default Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_the_default_plan_leaves_low_items_and_include_low_takes_them`
  - AC3: The release bar is unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_the_release_bar_still_admits_low_and_refuses_medium`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-14).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1444: `command_audit` runs every shipped command example in a scratch project and reports each that fails

- What changed: `command_audit` runs every shipped command example in a scratch project and reports each that fails (5 points).
- Criteria passed:
  - AC1: command_audit runs every shipped script example and names each that fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleRunTests::test_a_broken_example_is_reported_and_a_marked_one_is_skipped_with_its_reason`
  - AC2: Invariant: Every shipped example runs or is marked with a reason Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleRunTests::test_every_shipped_example_runs_or_is_marked`
  - AC3: The check fails the gate it runs in Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleRunTests::test_the_exit_code_reflects_a_broken_example`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-14).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1445: The bug, review and sprint docs describe reach, origin and the stop rule

- What changed: The bug, review and sprint docs describe reach, origin and the stop rule (1 point).
- Criteria passed:
  - AC1: The bug pages teach reach, invariant and origin Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py::Cr0787DocsTests::test_the_bug_pages_teach_reach_invariant_and_origin`
  - AC2: The review and sprint pages state the reach rule and the stop rule Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py::Cr0787DocsTests::test_the_review_and_sprint_pages_state_the_reach_and_stop_rules`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2002: The PRD's Environment Variables table has no row for PATH, which `command_audit` examples now extends, so the PRD refresh test is red

- What changed: The PRD's Environment Variables table has no row for PATH, which `command_audit` examples now extends, so the PRD refresh test is red (1 point).
- Criteria passed:
  - AC1: Given the PRD at the branch tip, when `tools/tests/test_lean_prd_refresh.py` runs, then all its tests pass and the table names PATH with how `command_audit` examples uses it Verify: `pytest tools/tests/test_lean_prd_refresh.py::PrdEnvironmentVariablesTests`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-14).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2003: The examples runner writes its harness stubs at a site the shared-write sweep does not list

- What changed: The examples runner writes its harness stubs at a site the shared-write sweep does not list (1 point).
- Criteria passed:
  - AC1: Every whole-file rewrite site under the skill's scripts is on the allowlist with its kind and reason, or on the not-yet-moved list, so the sweep test passes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests`
  - AC2: The behaviour described is corrected: Regression from US1444: `command_audit.py` `_scratch_env` writes each harness stub with `write_text` into the run's scratch directory, a site that neither... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests`
  - AC3: Following the recorded steps no longer reproduces the defect: python3 -m pytest -q `.claude/skills/sdlc-studio/scripts/tests/test_confinement.py` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests`
  - AC4: The proposed fix lands, pinned by a test: List `command_audit.py`::`_scratch_env`::stub in `SHARED_WRITE_ALLOWLIST` as SCRATCH: the stub lives in the run's temporary directory. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-14).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2010: US1442 did not converge in review: round 3 REJECT findings

- What changed: US1442 did not converge in review: round 3 REJECT findings (3 points).
- Criteria passed:
  - AC1: Every finding the round 3 REJECT of US1442 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py`
  - AC2: The round 3 REJECT finding no longer holds: BLOCKING: [new] A top-risk-class bug whose REJECT holds only `[pre-existing]` findings is held by `sprint.py lane accept` but moved to Fixed by `critic.py record` then `transition.py set`, so AC3 fails on the lane accept route ("Fails on: either route holding the unit on a pre-existing finding"). Probe at 20c972df6 (Affects identical to d265a243a), fixture from test\_lane\_accept with `risk.components: {src/: high}` and `max_rounds: 2`: lane accept returns 1 with "REJECT recorded; nothing was moved" and the bug stays In Progress while `coverage_state` reads `approved`; the record route moves the same bug to Fixed. `_accept_outside_reach` returns early on `critic.second_seat_owed` (sprint.py:7995), and `second_seat_owed` counts this REJECT as "the qa seat's REJECT stands" (critic.py:1140-1143), so the hold never lifts: a second seat's APPROVE is refused at record ("round 2 ... must be recorded by qa-seat") and a repeat all-pre-existing REJECT is held again. The hold prints no reason and lists nothing for filing. The mutant dropping that guard survives test\_brief\_reach and test\_lane\_accept, so no test covers the high-risk case Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::TopClassOutsideReachTests`
  - AC3: The round 3 REJECT finding no longer holds: [gap] `only_pre_existing` says a REJECT with no findings never qualifies (critic.py:2971), but the mutant `return all(...)` without `bool(parsed) and` survives test\_brief\_reach and test\_critic (242 passed). The base `not parsed` refusal in `sprint_covers_independently` is now unpinned too Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::PlaceholderReachTests::test_an_empty_reject_never_counts_as_only_pre_existing`
  - AC4: The round 3 REJECT finding no longer holds: [gap] the unreadable-run-record branch of `_carried_or_unreadable` (critic.py:3199) is correct (probe: corrupt run-state.json reads `unreviewed`) but untested: making it return False survives test\_brief\_reach Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::CarriedAtCapTests::test_an_unreadable_run_record_holds_the_unit`
  - AC7: US1442 AC1 still passes: A bug unit's builder brief quotes its reach and puts every path in it in scope Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BuilderBriefReachTests::test_the_lane_brief_quotes_the_reach_and_scopes_every_path`
  - AC8: US1442 AC2 still passes: Each review seat's brief judges the unit against its reach Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::ReviewBriefReachTests::test_every_seat_brief_quotes_the_reach_and_the_outside_rule`
  - AC9: US1442 AC3 still passes: Invariant: A finding outside the reach never blocks the unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::OutsideReachTests::test_a_pre_existing_finding_blocks_by_neither_route_and_a_new_one_does`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2012: The run report's Low handover section breaks the evidence annex and two report tests

- What changed: The run report's Low handover section breaks the evidence annex and two report tests (2 points).
- Criteria passed:
  - AC1: Every key the filed report's envelope carries is listed in the evidence annex, and every report test pins the stop rule's order for Low items Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py`
  - AC2: The behaviour described is corrected: The stop rule's page mark `handover_split` is an envelope key the evidence annex does not list, so `test_evidence_annex_report` fails, and the Known issues... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py`
  - AC3: Following the recorded steps no longer reproduces the defect: python3 -m pytest -q `.claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py` `.claude/skills/sdlc-studio/scripts/tests/test_lean_report.py` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py`
  - AC4: The proposed fix lands, pinned by a test: List `handover_split` in the annex's envelope keys and update the two report tests to the stop rule's order, Low last Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py::KnownIssuesPriorityTests`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2013: The bug reach rule starts on a calendar date and ignores `adopt_after`

- What changed: The bug reach rule starts on a calendar date and ignores `adopt_after` (3 points).
- Criteria passed:
  - AC1: A bug is judged by the reach rule only when the rule's writer produced it or it is after the project's `adopt_after` cutoff, never by calendar date alone Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py`
  - AC2: The behaviour described is corrected: validate.py fixes `BUG_REACH_RULE_START` at 2026-12-15 and `_under_reach_rule` applies the reach, invariant and origin rules to every open bug created on or... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py`
  - AC3: Following the recorded steps no longer reproduces the defect: Upgrade a project with a complete bug filed today under 6.6.2, run validate.py check: 3 errors, and setting `conformance.adopt_after` to the bug's id changes... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py`
  - AC4: The proposed fix lands, pinned by a test: Honour `adopt_after` through `cutoff_exempts`, judge a bug by a marker the new writers stamp rather than its Created date, document the rule and its remedy in... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### BG2014: The filers' reach and origin warnings print during passing tests

- What changed: The filers' reach and origin warnings print during passing tests (2 points).
- Criteria passed:
  - AC1: No passing test prints a filer warning: every warning a test provokes is captured and asserted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests`
  - AC2: The behaviour described is corrected: The filers' derived reach, invariant and origin warnings reach stderr in passing tests: a full-suite run under the noise plugin printed 131 diagnostic lines... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests`
  - AC3: Following the recorded steps no longer reproduces the defect: Run the four test files under the noise plugin and compare with tools/test-noise-baseline.json Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests`
  - AC4: The proposed fix lands, pinned by a test: Capture stderr in each test that provokes a warning and assert the warning, without raising the noise budget Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::BugSizeTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputFidelityTests .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::JsonInputNoSideEffectTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ConsolidationCliTests .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::ArtifactJsonInputTests`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0729, on 2026-12-15 over fingerprint 921859cd7ef3152a.
- Report: RPT0061.

### US1447: Cut v6.6.3

- What changed: Cut v6.6.3 (3 points).
- Criteria passed:
  - AC1: Given the tree after CR0787's run and its fixes are on main, when the version homes are bumped and `release_cut.py changelog-cut --version 6.6.3` runs, then `check_versions.py --strict` exits 0; package.json, package-lock.json and `sdlc-studio/.version` read 6.6.3; and the CHANGELOG holds a `## [6.6.3] - <date>` section composed from every pending `changelog.d/` fragment, with `[Unreleased]` empty Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v663.py::ReleaseCutTests::test_every_version_home_and_the_section_name_663`
  - AC2: Given README, docs/INSTALL.md, docs/enterprise.md, docs/existing-users.md and docs/known-issues.md, when the cut is committed, then every install and version example pins v6.6.3; README links docs/release-notes-v6.6.3.md and calls 6.6.3, and only 6.6.3, the current release; the notes lead with what the release changes for an upgrading project, carry an `## Upgrading from 6.6.2` section that names the new bug reach, invariant and origin rule and which bugs it judges, and name the runs signed since v6.6.2; docs/existing-users.md gains From 6.6.2 to 6.6.3; and docs/known-issues.md is regenerated by `tools/known_issues.py write --release 6.6.3` with no open finding above Low Verify: `shell python3 tools/known_issues.py check && python3 tools/known_issues.py bar && python3 -m pytest -q tools/tests/test_lean_release_cut_v663.py::ReleaseCutTests::test_the_notes_and_pins_name_663`
  - AC3: Given the three specifications, when the cut is committed, then each Version field reads 6.6.3, its Coverage line or baseline reads v6.6.3 as cut, and each carries a release-cut revision or Changelog row naming this story Verify: `pytest tools/tests/test_lean_release_cut_v663.py::ReleaseCutTests::test_the_specs_read_663`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): US1447: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1447 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2015: The PRD has no Feature Inventory row for whole-defect bug filing and understates the worklist plan

- What changed: The PRD has no Feature Inventory row for whole-defect bug filing and understates the worklist plan (1 point).
- Criteria passed:
  - AC1: Every user-facing capability CR0787 shipped has a PRD Feature Inventory statement that matches what the tools do Verify: `shell grep '^| Whole-defect bug filing |' sdlc-studio/prd.md | grep 'bug-origin' | grep 'adopt_after' | grep 'all pre-existing covers the unit' | grep -q 'counts a run.s filed bugs by origin' && grep '^| Command-surface audit |' sdlc-studio/prd.md | grep -q 'command_audit.py examples' && grep '^| Handoff guide |' sdlc-studio/prd.md | grep -q 'include-low'`
- Criteria not ticked: AC2, AC3, AC4.
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2015: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2015 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2017: help/sprint.md says an all-pre-existing REJECT moves the unit, omitting the second seat a top-risk-class bug still waits for

- What changed: help/sprint.md says an all-pre-existing REJECT moves the unit, omitting the second seat a top-risk-class bug still waits for (1 point).
- Criteria passed:
  - AC1: Every shipped page that describes the all-pre-existing REJECT route states the second-seat condition for a top-risk-class bug Verify: `shell grep -q 'A top-risk-class bug still waits for its second seat' .claude/skills/sdlc-studio/help/sprint.md && grep -q 'a REJECT whose findings are all pre-existing covers the unit as an APPROVE does' .claude/skills/sdlc-studio/reference-review.md`
- Criteria not ticked: AC2.
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2017: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2017 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2018: The TRD has no word on the bug's Reach, invariant and Origin, their validate rules, or the stop rule's report-to-plan handover

- What changed: The TRD has no word on the bug's Reach, invariant and Origin, their validate rules, or the stop rule's report-to-plan handover (1 point).
- Criteria passed:
  - AC1: Every data shape and data flow CR0787 added is described in the TRD as the code implements it Verify: `shell python3 -c "import re, sys; t=open('sdlc-studio/trd.md').read(); a=t[t.index('**A bug carries its reach'):t.index('#### Two backlogs')]; a=' '.join(a.split()); plan=next(l for l in t.splitlines() if l.startswith('| plan |') and 'sprint.py plan --write' in l); close=next(l for l in t.splitlines() if l.startswith('| close |') and 'sprint.py close' in l and 'file-and-close' not in l); sys.exit(not (all(p in a for p in ['## Reach', 'AC1 (invariant)', 'Origin:', 'bug-reach', 'bug-invariant', 'bug-origin', 'written_under_reach_rule', 'conformance.adopt_after', 'findings_by_origin']) and '--worklist' in plan and '--include-low' in plan and 'handover_split' in close and 'issue_handover' in close))"`
- Criteria not ticked: AC2, AC3.
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2018: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2018 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2019: ADR-016 does not record Reach-scoped review or the all-pre-existing REJECT that passes its seat

- What changed: ADR-016 does not record Reach-scoped review or the all-pre-existing REJECT that passes its seat (1 point).
- Criteria passed:
  - AC1: ADR-016 names every route by which a review verdict lets a unit move Verify: `shell python3 -c "import sys; t=open('sdlc-studio/trd.md').read(); a=t[t.index('### ADR-016:'):t.index('### ADR-017:')]; sys.exit(not all(p in a for p in ['moves a unit whose APPROVE', 'Under D0725 (CR0787) a bug unit is reviewed against its Reach', 'passes its seat as an APPROVE does', 'moves a bug to Fixed the same way', 'holds either verdict until its second seat approves too']))"`
- Criteria not ticked: AC2.
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2019: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2019 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2021: The TSD records none of CR0787's test-level rules and its Medium SLA no longer matches the stop rule

- What changed: The TSD records none of CR0787's test-level rules and its Medium SLA no longer matches the stop rule (1 point).
- Criteria passed:
  - AC1: Every test-level rule the gate enforces is described in the TSD, and its severity SLAs match the stop rule Verify: `shell grep -q '^| Medium | .*| Next run; an open one blocks the release |$' sdlc-studio/tsd.md && grep -q '^| High | .*| Next run; an open one blocks the release |$' sdlc-studio/tsd.md && grep -q '^| Low | .*| Backlog, for the next planned sweep; does not block the release |$' sdlc-studio/tsd.md && grep -q '^Two further static checks run outside .npm run lint.\. The bug-shape rule' sdlc-studio/tsd.md && grep '^| Drift and census |' sdlc-studio/tsd.md | grep -q 'bug-origin' && grep -q '^| 2026-12-15 | BG2021 |' sdlc-studio/tsd.md`
- Criteria not ticked: AC2, AC3.
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2021: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2021 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2034: The 6.6.3 upgrade notes state the bug reach rule by filing date and miscount CR0787's items

- What changed: The 6.6.3 upgrade notes state the bug reach rule by filing date and miscount CR0787's items (1 point).
- Criteria passed:
  - AC1: Every 6.6.3 upgrade page states the bug reach rule as validate.py applies it, by shape with the `adopt_after` exemption Verify: `shell grep -q "keys on a bug's shape, not its date" docs/release-notes-v6.6.3.md && tr -s ' \n' ' ' < docs/existing-users.md | grep -q "keys on a bug's shape, not its date" && grep -q 'conformance.adopt_after' docs/existing-users.md`
  - AC2: The notes and the upgrade page say the rule keys on shape, not date, and name `conformance.adopt_after`, and the notes count CR0787's five items in seven stories Verify: `pytest tools/tests/test_lean_release_cut_v663.py::ReleaseCutTests::test_the_notes_and_pins_name_663`
  - AC3: Item 3 of From 6.6.2 to 6.6.3 says a top-risk-class bug still waits for its second seat Verify: `shell grep -q 'top-risk-class bug still waits for its second seat' docs/existing-users.md`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2034: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2034 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0730, on 2026-12-15 over fingerprint 19ac3c0fe367cab2.
- Report: RPT0062.

### BG2035: The evidence pack refuses a report whose run was reopened and signed again

- What changed: The evidence pack refuses a report whose run was reopened and signed again (2 points).
- Criteria passed:
  - AC1: A report's seal is the first signature after the run's last recorded reopen of it, and any other rewrite of a sealed signature is refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests`
  - AC2: `release_cut.py` evidence-pack accepts a report whose run record records a reopen naming it and signs it again after that reopen Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_a_report_signed_again_after_a_recorded_reopen_builds`
  - AC3: A signature rewritten with no recorded reopen, or rewritten again after the post-reopen seal, is still refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::SealedSignatureTests::test_a_rewrite_after_the_post_reopen_seal_refuses_the_pack`
- Independent review: Claude reviewer (qa) APPROVE (2026-12-15).
- Known issues:
  - unpriced (close gap): BG2035: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2035 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0731, on 2026-12-15 over fingerprint 12cab818057590d8.
- Report: RPT0063.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0788 (Medium): Prevent or retire lesson LC-061 (a reviewer's in-scope pre-existing shape becomes a bug at once) - deferred, ruled by Claude (orchestrator).
- CR0789 (Medium): Spike: a shared test-workspace builder, judged by replaying five fixed bugs before and after - deferred, ruled by Claude (orchestrator).
- CR0790 (Medium): Leaner orchestration: capped hand-backs, a blast-radius note and sprint goal in every brief, and a QUESTION outcome for builders - deferred, ruled by Claude (orchestrator).
- BG1980 (Low): critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the refusal only surfaces at sign or evidence-pack time - deferred, ruled by Claude (orchestrator).
- BG1982 (Low): The PRD has no requirement for the Definition of Ready at transition, the forced Done reopen or the spend-correction ledger, and its transcripts default is stale - deferred, ruled by Claude (orchestrator).
- BG1983 (Low): Four CHANGELOG 6.6.2 entries name no unit id, so two of them cannot be traced to a bug - deferred, ruled by Claude (orchestrator).
- BG1984 (Low): The 6.6.2 notes and CHANGELOG say the meter finds the live transcript wherever the harness filed it, which is broader than the search - deferred, ruled by Claude (orchestrator).
- BG1985 (Low): The TRD's ADR-016, cost model and 6.6.2 revision row predate the delta's two-seat repair, lane-run totals and new ledger - deferred, ruled by Claude (orchestrator).
- BG1986 (Low): The v6.6.1 and v6.6.2 cut modules hard-code the 6.7 Coverage tail and will fail at the 6.7.0 cut - deferred, ruled by Claude (orchestrator).
- BG1987 (Low): Three test modules are never selected by a change to their subject and one is credited to the wrong script - deferred, ruled by Claude (orchestrator).
- BG1988 (Low): Four 6.6.2 commits changed TSD prose with no revision row - deferred, ruled by Claude (orchestrator).
- BG1990 (Low): A `test_gate` comment says an item comment ended by a blank line is CommonMark, where only markdown-it reads it so - deferred, ruled by Claude (orchestrator).
- BG1991 (Low): `review_prep` counts a persona unused when its display name wraps across a line or holds doubled spaces - deferred, ruled by Claude (orchestrator).
- BG1992 (Low): US1362 and US1438 still cast Abena Osei in roles her card does not give her, and BG1977 item 1 is already met - deferred, ruled by Claude (orchestrator).
- BG1993 (Low): A triaged bug can reach Fixed with its triage scaffold lines unreplaced - deferred, ruled by Claude (orchestrator).
- BG1994 (Low): An eval fixture still teaches the bug command without summary, steps or fix, and the doc test that pins them scans only top-level docs - deferred, ruled by Claude (orchestrator).
- BG1995 (Low): A second --force override leaves the first message's tail in the Forced-override field - deferred, ruled by Claude (orchestrator).
- BG1997 (Low): US1427 AC5's stamps-staged clause is pinned by no Verify - deferred, ruled by Claude (orchestrator).
- BG1998 (Low): The release gate's per-verifier ceiling is not measured on the gate host, so a slow criterion reads red - deferred, ruled by Claude (orchestrator).
- BG1999 (Low): The TRD's .local state table omits four files shipped code writes, and no test checks writer to row - deferred, ruled by Claude (orchestrator).
- BG2000 (Low): The carve-out's code reader over-reads a numbered heading item after a paragraph and a line after a nested item's fence - deferred, ruled by Claude (orchestrator).
- BG2001 (Low): The Ctrl-C lane-land test's timer.stop() call site is unpinned - deferred, ruled by Claude (orchestrator).
- BG2004 (Low): artifact batch derives a bug's origin without the warning the other filers print - deferred, ruled by Claude (orchestrator).
- BG2005 (Low): The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch - deferred, ruled by Claude (orchestrator).
- BG2006 (Low): lane land cannot see another clone's gate-host run and its 1800s commit cap has no override - deferred, ruled by Claude (orchestrator).
- BG2007 (Low): The shipped-examples test costs about 53 seconds on every commit that selects it - deferred, ruled by Claude (orchestrator).
- BG2008 (Low): A Reach heading inside a code fence still counts as the bug's Reach - deferred, ruled by Claude (orchestrator).
- BG2009 (Low): The lane criteria parser refuses a story heading of the form AC1 (invariant) - deferred, ruled by Claude (orchestrator).
- BG2011 (Low): Reach and invariant filing has six unpinned or overstated edges - deferred, ruled by Claude (orchestrator).
- BG2032 (Low): A bug edited to drop its Reach heading and invariant label escapes all three bug rules with no record - not-stop-ship, ruled by Claude (orchestrator).
- BG2033 (Low): The test-noise budget has one line of margin and no zero entries for CR0787's new modules - not-stop-ship, ruled by Claude (orchestrator).

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
