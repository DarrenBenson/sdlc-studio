# US1488: Every brief marks project text as data in every project, stamped or not

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0800
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/outside_text.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/lib/resume_brief.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/persona_review.py, .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/persona_memory.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py, changelog.d/US1488.md, .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_uncommitted_affects.py, .claude/skills/sdlc-studio/scripts/tests/test_brief_undeclared_changes.py, .claude/skills/sdlc-studio/scripts/tests/test_carried_review_base.py, .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py, .claude/skills/sdlc-studio/scripts/tests/test_command_output_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_author_self_check.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_several_units.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_from_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_rejoinder_tier.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_kept_list.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_load_probe.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_step_accept_resume.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_failure_class_file_match.py, .claude/skills/sdlc-studio/scripts/tests/test_goal_review_brief_per_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_goal_review_persona_block.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_budget.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_land_replay.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_affects_root_files.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_handover.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_file_history.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_seat_prd.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_id_display.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_brief_repair_scope.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_lane_history.py, .claude/skills/sdlc-studio/scripts/tests/test_one_identity_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_review_block.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_review_record.py, .claude/skills/sdlc-studio/scripts/tests/test_resume_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py, .claude/skills/sdlc-studio/scripts/tests/test_review_brief_diff.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_base_ref.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_lane_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_relay.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_depends.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_wave.py, .claude/skills/sdlc-studio/scripts/tests/test_trust_fields.py, .claude/skills/sdlc-studio/scripts/tests/test_unit_diff_is_the_units_own.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/scripts/tests/brief_text.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_self_check_refusal.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_trd_constraints.py, .claude/skills/sdlc-studio/scripts/tests/test_quiet_success.py
> **Epic:** EP0423
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** Every brief marks project text as data in every project, stamped or not
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0800 delivers it)

## Acceptance Criteria

### AC1: No project needs a stamp to be fenced

- **Given** a project in which nothing is, or ever was, stamped `Provenance: external`
- **When** each command that prints or saves a brief is run on it
- **Then** every line that holds text read from the project stands inside a fence marked as data, and the tool's own words, the seat card, ids, hashes and numbers stand outside, as in a stamped project
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::EveryProjectTests::test_a_project_with_no_stamp_is_briefed_in_fences
- **Verified:** yes (2026-12-28)

### AC2: The stamp still does its other work

- **Given** a unit stamped external and one that is not
- **When** each is briefed, planned and verified
- **Then** the stamped unit's fence names its source, `sprint plan` still asks for `--confirm-external`, and the verify shell gate still refuses its `shell` lines; none of these changes for the unstamped unit
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_outside_text.py::EveryProjectTests::test_the_stamp_still_names_its_source_and_gates_its_shell_lines
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
| 2026-12-28 | Claude (v6.9 run 3) | Test files declared from a prototype's full run |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
