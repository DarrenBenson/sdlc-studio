# Evidence pack: release 6.5.1

Built by `release_cut.py evidence-pack` from the records committed at `679c510432eb`, over the signed reports RPT0048. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### US1354: A review finding can be tagged [gap], a test or wording gap on the unit's own diff, and critic.py record refuses one marked blocking

- What changed: A review finding can be tagged [gap], a test or wording gap on the unit's own diff, and critic.py record refuses one marked blocking (3 points).
- Criteria passed:
  - AC1: a [gap] finding is recorded as the unit's own and never blocks Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_a_gap_finding_is_recorded_and_never_blocks`
  - AC2: a [gap] marked blocking is refused, and a [new] one is not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_a_blocking_gap_is_refused_and_a_blocking_new_is_recorded`
  - AC3: the brief's verdict contract says what blocks and what is a [gap] Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_review_gap_tag.py::GapTagTests::test_the_brief_contract_names_gap_and_what_blocks`
- Independent review: qa-seat-US1354-a035c2d015644d981 (qa) APPROVE (2026-11-30); product-seat-US1354-ababba56fd347a83d (product) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1355: An APPROVE whose only findings are [gap] holds the unit until a commit naming it lands and its criteria pass, with no further review round

- What changed: An APPROVE whose only findings are [gap] holds the unit until a commit naming it lands and its criteria pass, with no further review round (8 points).
- Criteria passed:
  - AC1: an APPROVE with only [gap] findings holds the unit Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_an_approve_with_only_gaps_holds_the_unit`
  - AC2: the gaps close on a commit naming the unit, with no review round Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_the_gaps_close_on_a_naming_commit_without_a_review_round`
  - AC3: an APPROVE with no gap moves the unit as before Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py::GapsOwedTests::test_an_approve_without_gaps_moves_as_before`
- Independent review: qa-seat-US1355-a6906a4b13b285c8e (qa) APPROVE (2026-11-30); product-seat-US1355-a82d89e44ab50760b (product) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1356: The shipped seat cards say what blocks and what is a [gap]

- What changed: The shipped seat cards say what blocks and what is a [gap] (2 points).
- Criteria passed:
  - AC1: the shipped seat cards say what blocks Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_seats.py::SeatCardBlockingTests::test_each_shipped_seat_card_says_what_blocks`
  - AC2: this repository's seat cards say the same Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_seats.py::SeatCardBlockingTests::test_the_repository_s_seat_cards_say_what_blocks`
- Independent review: qa-seat-US1356-ae1329b0836c0150b (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1357: A re-review brief judges the repair: the commits since the REJECT and the prior round's probes, at the light tier unless a prior blocking finding was a regression

- What changed: A re-review brief judges the repair: the commits since the REJECT and the prior round's probes, at the light tier unless a prior blocking finding was a regression (8 points).
- Criteria passed:
  - AC1: a re-review brief judges the repair at the light tier Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_re_review_brief_judges_the_repair_at_the_light_tier`
  - AC2: a prior blocking regression keeps the full tier Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_prior_regression_keeps_the_full_tier`
  - AC3: a first review is unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_repair_scope.py::RepairScopeTests::test_a_first_review_brief_is_unchanged`
- Independent review: qa-seat-US1357-a13ef63845ad73964 (qa) APPROVE (2026-11-30); product-seat-US1357-a72ca1e11ab691041 (product) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1358: A high-risk unit's second seat is owed at round one only, so a repair is re-reviewed by the seat whose REJECT stands

- What changed: A high-risk unit's second seat is owed at round one only, so a repair is re-reviewed by the seat whose REJECT stands (3 points).
- Criteria passed:
  - AC1: a repair land briefs only the rejecting seat Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairSeatTests::test_a_repair_land_briefs_only_the_rejecting_seat`
  - AC2: the rejecting seat's APPROVE moves the unit on the standing APPROVE Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_second_seat_brief.py::RepairSeatTests::test_the_rejecting_seat_s_approve_moves_the_unit_on_the_standing_approve`
  - AC3: a first delivery still owes two seats Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairSeatTests::test_a_first_delivery_still_owes_two_seats`
- Independent review: qa-seat-US1358-acb7f7683207de686 (qa) APPROVE (2026-12-01).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1359: The sprint report shows what the review spend bought: rounds per unit, rejections by kind, regressions caught per 100 units and dollars per point beside the last five signed runs

- What changed: The sprint report shows what the review spend bought: rounds per unit, rejections by kind, regressions caught per 100 units and dollars per point beside the last five signed runs (3 points).
- Criteria passed:
  - AC1: the report has a review-yield section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::ReviewYieldTests::test_the_report_shows_what_the_review_spend_bought`
  - AC2: a figure with nothing to measure says so Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::ReviewYieldTests::test_a_figure_with_nothing_to_measure_says_so`
- Independent review: qa-seat-US1359-aa036c2b4dad97d72 (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1361: Builders and repair agents keep their prompt cache for an hour, so a repair after a review round reads its context instead of writing it again

- What changed: Builders and repair agents keep their prompt cache for an hour, so a repair after a review round reads its context instead of writing it again (2 points).
- Criteria passed:
  - AC1: the shipped builder definition keeps a one-hour cache and the reviewer does not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_builder_keeps_its_cache_for_an_hour_and_the_reviewer_does_not`
  - AC2: a new project is seeded with it, and this repository's copy matches Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_init_seeds_the_builder_s_one_hour_cache`
  - AC3: the Build step says why the two agents cache differently, and the limits Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_build_step_says_why_builders_cache_for_an_hour`
- Independent review: qa-seat-US1361-ae7fc937b1c29c233 (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1362: An irreversible action waits for the operator on its own while every independent lane of an autonomous run keeps going

- What changed: An irreversible action waits for the operator on its own while every independent lane of an autonomous run keeps going (2 points).
- Criteria passed:
  - AC1: the sprint reference says only the action waits Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_irreversible_action_waits_alone.py::IrreversibleWaitTests::test_the_sprint_reference_says_only_the_action_waits`
  - AC2: the agent prompt template carries the same rule Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_irreversible_action_waits_alone.py::IrreversibleWaitTests::test_the_prompt_template_carries_the_same_rule`
- Independent review: qa-seat-US1362-a3ee05e6f54769fb4 (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### BG1795: The run meter misses the transcripts of agents a Workflow spawns

- What changed: The run meter misses the transcripts of agents a Workflow spawns (2 points).
- Criteria passed:
  - AC1: the run meter reads a Workflow agent's transcript Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py::WorkflowAgentTests::test_the_meter_reads_a_workflow_agent`
  - AC2: the cost anatomy and verdict provenance read it too Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_workflow_agents.py::WorkflowAgentTests::test_the_anatomy_and_provenance_read_a_workflow_agent`
- Independent review: qa-seat-BG1795-a3c9a757e820e9695 (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### BG1796: The shipped price table lacks Claude Fable 5.2 and Mythos 5.2, and Haiku 5.5's price for prompts over 100,000 tokens

- What changed: The shipped price table lacks Claude Fable 5.2 and Mythos 5.2, and Haiku 5.5's price for prompts over 100,000 tokens (2 points).
- Criteria passed:
  - AC1: Fable 5.2 and Mythos 5.2 are priced at the list Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_fable_and_mythos_5_2_are_priced_at_the_list`
  - AC2: a Haiku 5.5 request over 100,000 prompt tokens is priced at the long rate Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_prices_anthropic_2026_11.py::AnthropicPricesTests::test_a_haiku_request_over_100k_prices_at_the_long_rate`
- Independent review: qa-seat-BG1796-a7a659a64cb9c8dcc (qa) APPROVE (2026-11-30).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

### US1360: Cut v6.5.1

- What changed: Cut v6.5.1 (5 points).
- Criteria passed:
  - AC1: every version home names 6.5.1 and the CHANGELOG has its section Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v651.py::ReleaseCutTests::test_every_version_home_and_the_section_name_651`
  - AC2: the notes and install pins name 6.5.1 Verify: `shell python3 -m pytest -q tools/tests/test_lean_release_cut_v651.py::ReleaseCutTests::test_the_notes_and_pins_name_651 tools/tests/test_lean_public_docs_retired.py`
  - AC3: the TRD records the two 6.5.1 decisions as ADRs Verify: `shell python3 -m pytest -q tools/tests/test_lean_release_cut_v651.py::ReleaseCutTests::test_the_trd_records_adr_016_and_017 tools/tests/test_lean_specs_v65.py`
- Independent review: qa-seat-US1360-ab5b16fcf611225f6 (qa) APPROVE (2026-12-01).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0661, on 2026-12-01 over fingerprint 044157fbcdc9f13e.
- Report: RPT0048.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0760 (High): A land is refused at most once per cause: the builder brief states what the land and commit gates will check, and a builder can run the commit's own selection before hand-back - not-stop-ship, ruled by orchestrator.
- BG1799 (Low): The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling - not-stop-ship, ruled by orchestrator.
- cache-read (close gap): RETRO0162: repair's cache-read share 40.7% is 17.4 points below its mean 58.1% over 5 signed page(s) (RPT0042, RPT0043, RPT0044, RPT0045, RPT0047), more than 10. The retro names repair under `## Cost`.
- cache-read (close gap): RETRO0162: other's cache-read share 41.2% is 10.2 points below its mean 51.4% over 5 signed page(s) (RPT0043, RPT0044, RPT0045, RPT0046, RPT0047), more than 10. The retro names other under `## Cost`.

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
